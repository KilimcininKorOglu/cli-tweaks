#!/usr/bin/env python3
"""
PreToolUse hook: a path listed in the global gitignore can never enter git.

The policy is absolute, so the hook does not look for a force flag. It blocks
every route that could stage a protected path:
  - `git add` naming a protected path, with or without --force
  - `git add` whose operands cannot be proven safe (`.`, `-A`, a glob, a
    directory, a shell variable, --pathspec-from-file), because their contents
    are unknown here
  - `git update-index --add`, which stages without going through `git add`
  - `git -c core.excludesfile=...`, which disables the ignore file for one call
  - `git commit <path>`, `git commit -a` and `git mv` on a protected path, which
    is how an already-tracked protected file keeps moving forward
  - a Bash write to ~/.gitignore_global, or a `!` negation written into a
    repository .gitignore
  - a Write or Edit tool call whose target is ~/.gitignore_global

A path is protected the way git decides it: the last matching pattern wins, a
`!` pattern re-includes the path, and a path under an excluded directory stays
excluded. A pattern with a slash at its start or middle is anchored to the
repository root, and one without a slash matches at any level. Paths are
resolved against the `git -C` directory.

Matching is scoped to the command it belongs to, never the raw command text, and
option values such as a `-m` message are skipped, so a commit message that names
a protected path does not block the commit. Heredoc bodies are dropped for the
same reason. Any parse failure exits 0.
"""
import fnmatch
import json
import os
import re
import shlex
import subprocess
import sys
from pathlib import Path

SETTINGS_KEY = "hookProtectGitignore"
GITIGNORE_GLOBAL = "~/.gitignore_global"

OPERATORS = {"|", "||", "&&", ";", ";;", "&", "(", ")", "{", "}", "!", "\n"}
OPERATOR_CHARS = set("|&;()")
OPERATOR_RUN = re.compile(r"\|\||&&|;;|[|&;()]")
ASSIGNMENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*=")
HEREDOC = re.compile(r"<<-?\s*[\"']?([A-Za-z_][A-Za-z0-9_]*)[\"']?")
WRAPPERS = {"sudo", "command", "env", "time", "nice", "nohup", "builtin", "exec"}

FILE_TOOLS = ("Write", "Edit", "MultiEdit", "NotebookEdit")
GIT_VALUE_OPTS = {"-C", "-c", "--git-dir", "--work-tree", "--namespace"}
STAGE_ALL_FLAGS = {"-A", "--all", "-u", "--update", "--no-ignore-removal"}
MUTATORS = {"rm", "mv", "cp", "tee", "truncate", "install", "dd", "ln", "sed", "gsed"}
# Commands whose last operand is the only file they write.
DESTINATION_LAST = {"cp", "install", "ln"}
# Commands that write their file operands only with an in-place flag.
IN_PLACE_EDITORS = {"sed", "gsed"}
REDIRECTS = {">", ">>", "&>", "&>>"}
# Characters a redirection operator token is made of.
REDIRECT_CHARS = set("<>&|")
GLOB_CHARS = "*?["
# Below the 5 s hook registration timeout: a hook the host kills for running
# too long does not block the call, so a slow git must fail here first.
GIT_TIMEOUT_SECONDS = 2
TOP_LEVELS = {}
IGNORE_CASE = {}

# Options that take the next token as their value, per subcommand. The value is
# a message, a commit or a mode, never a path to check.
SHORT_VALUE_OPTS = {
    "add": "",
    "commit": "mFCct",
    "mv": "",
}
LONG_VALUE_OPTS = {
    "add": {"chmod", "pathspec-from-file"},
    "commit": {
        "message", "file", "reuse-message", "reedit-message", "fixup", "squash",
        "author", "date", "template", "cleanup", "trailer", "pathspec-from-file",
        "inter-hunk-context",
    },
    "mv": set(),
}

ADVICE = (
    "A path in the global gitignore can never enter git. Remove the pattern from "
    "{ignore} if the file really must be tracked; never work around the ignore "
    "file. If the path is already tracked from before, untrack it with "
    "`git rm --cached <path>` instead of staging it again."
)


def isEnabled(settingsFile):
    """Return True unless the settings file explicitly turns the guard off."""
    try:
        data = json.loads(settingsFile.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError, UnicodeDecodeError, OSError):
        return True
    if not isinstance(data, dict) or SETTINGS_KEY not in data:
        return True
    value = data.get(SETTINGS_KEY)
    if value is True or value is False:
        return value
    print(
        f"git-protect: {SETTINGS_KEY} must be true or false, got {value!r}; guard stays on",
        file=sys.stderr,
    )
    return True


def stripHeredocs(command):
    """Drop heredoc bodies so a commit message cannot look like a command."""
    lines = command.splitlines()
    out = []
    index = 0
    while index < len(lines):
        out.append(lines[index])
        match = HEREDOC.search(lines[index])
        index += 1
        if not match:
            continue
        delimiter = match.group(1)
        while index < len(lines) and lines[index].strip() != delimiter:
            index += 1
        index += 1
    return "\n".join(out)


def splitStatements(command):
    """Turn unquoted newlines into `;` so each line stays its own command."""
    out = []
    quote = ""
    escaped = False
    for char in command:
        if escaped:
            out.append(char)
            escaped = False
        elif char == "\\" and quote != "'":
            out.append(char)
            escaped = True
        elif quote:
            out.append(char)
            quote = "" if char == quote else quote
        elif char in "'\"":
            quote = char
            out.append(char)
        else:
            out.append(" ; " if char == "\n" else char)
    return "".join(out)


def splitOperators(tokens):
    """Split a run of operator characters that shlex returns as one token.

    shlex joins adjacent punctuation, so `(cd sub); git add x` yields `);`,
    which is no operator; without the split, the git call would be missed.
    """
    out = []
    for token in tokens:
        if token and token not in OPERATORS and set(token) <= OPERATOR_CHARS:
            out.extend(OPERATOR_RUN.findall(token))
        else:
            out.append(token)
    return out


def tokenize(command):
    """Return shell tokens with operators separated, or None when unparseable."""
    normalized = splitStatements(stripHeredocs(command))
    lexer = shlex.shlex(normalized, posix=True, punctuation_chars=True)
    lexer.whitespace_split = True
    try:
        return splitOperators(list(lexer))
    except ValueError:
        return None


def segments(tokens):
    """Split tokens into (command, words) pairs, one per shell command."""
    groups = []
    current = []
    for token in tokens:
        if token in OPERATORS:
            if current:
                groups.append(current)
            current = []
            continue
        current.append(token)
    if current:
        groups.append(current)

    parsed = []
    for words in groups:
        index = 0
        while index < len(words) and (
            ASSIGNMENT.match(words[index]) or os.path.basename(words[index]) in WRAPPERS
        ):
            index += 1
        if index < len(words):
            parsed.append((os.path.basename(words[index]), words[index:]))
    return parsed


def readIgnoredEntries():
    """Return the patterns of the global gitignore in file order, negations included."""
    path = os.path.expanduser(GITIGNORE_GLOBAL)
    if not os.path.isfile(path):
        return []
    try:
        with open(path, encoding="utf-8") as handle:
            lines = handle.readlines()
    except (OSError, UnicodeDecodeError) as err:
        print(f"git-protect: cannot read {path}: {err}", file=sys.stderr)
        return []
    return [line.strip() for line in lines if line.strip() and not line.startswith("#")]


def pathParts(path):
    """Split a path into its components, dropping empty, "." and ".." parts.

    Only whole components are dropped, never a leading dot, so a path like
    ".claude/settings.json" keeps its first component.
    """
    return [part for part in path.split("/") if part not in ("", ".", "..")]


def anchoredKind(path, pattern):
    """Match a pattern that holds a slash against the repository-relative path.

    git anchors such a pattern to the repository root, and a leading "**/"
    matches in every directory, the root included.
    """
    candidates = [pattern.lstrip("/")]
    if candidates[0].startswith("**/"):
        candidates.append(candidates[0][3:])
    parts = pathParts(path)
    if any(fnmatch.fnmatch("/".join(parts), candidate) for candidate in candidates):
        return "path"
    for index in range(1, len(parts)):
        prefix = "/".join(parts[:index])
        if any(fnmatch.fnmatch(prefix, candidate) for candidate in candidates):
            return "parent"
    return ""


def floatingKind(path, pattern):
    """Match a pattern without a slash against every path component."""
    parts = pathParts(path)
    if parts and fnmatch.fnmatch(parts[-1], pattern):
        return "path"
    if any(fnmatch.fnmatch(part, pattern) for part in parts[:-1]):
        return "parent"
    return ""


def matchKind(path, entry, rel=None, isDir=False):
    """Return "path" when the entry covers the path itself, "parent" when it
    covers a parent directory, else "".

    `rel` is the path relative to the repository root. Without it, the path is
    matched as given. An entry with a trailing slash covers only directories,
    as in git, so it covers the path itself only when isDir is true.
    """
    pattern = entry.rstrip("/")
    if not pattern:
        return ""
    target = rel if rel is not None else path
    if "/" in pattern:
        kind = anchoredKind(target, pattern)
    else:
        kind = floatingKind(target, pattern)
    if kind == "path" and entry.endswith("/") and not isDir:
        return ""
    return kind


def foldCase(text, ignoreCase):
    """Lowercase text when case is ignored; None stays None."""
    if ignoreCase and text is not None:
        return text.lower()
    return text


def protectedEntry(path, entries, rel=None, ignoreCase=False, isDir=False):
    """Return the gitignore entry that excludes this path, else ''.

    The last matching pattern wins. A `!` pattern re-includes the path, but a
    path under an excluded directory stays excluded, as in git. With
    ignoreCase, letter case is folded, as git does under core.ignorecase.
    isDir says whether the path itself is a directory.
    """
    path = foldCase(path, ignoreCase)
    rel = foldCase(rel, ignoreCase)
    byPath = ""
    byParent = ""
    for entry in entries:
        negated = entry.startswith("!")
        pattern = entry[1:] if negated else entry
        kind = matchKind(path, foldCase(pattern, ignoreCase), rel, isDir)
        if kind == "parent":
            byParent = "" if negated else entry
        elif kind == "path":
            byPath = "" if negated else entry
    return byParent or byPath


def isRealDir(path):
    """Return True for a directory that is not a symlink.

    git stages a symlink as one entry and never walks into its target.
    """
    return os.path.isdir(path) and not os.path.islink(path)


def unprovableReason(operand, cwd):
    """Return why an operand's contents cannot be proven safe, else ''."""
    if operand in (".", "..", ":/", ":", "*"):
        return f"`{operand}` stages whatever it contains"
    if any(char in operand for char in GLOB_CHARS):
        return f"the glob `{operand}` can expand onto a protected path"
    if "$" in operand or "`" in operand:
        return f"`{operand}` is expanded by the shell and cannot be checked here"
    if operand.endswith("/") or isRealDir(os.path.join(cwd, operand)):
        return f"the directory `{operand}` stages whatever it contains"
    return ""


def gitSubcommand(words, cwd):
    """Return (subcommand, args, cwd) for a git invocation.

    git's own options are skipped, and every `-C <dir>` moves the directory the
    path operands are resolved against, as git does.
    """
    rest = words[1:]
    cursor = 0
    while cursor < len(rest) and rest[cursor].startswith("-"):
        option = rest[cursor]
        if option == "-C" and cursor + 1 < len(rest):
            cwd = os.path.join(cwd, os.path.expanduser(rest[cursor + 1]))
        cursor += 2 if option in GIT_VALUE_OPTS else 1
    if cursor >= len(rest):
        return "", [], cwd
    return rest[cursor], rest[cursor + 1:], cwd


def shortOption(arg, shortValues):
    """Return (flag letters, consumesNext) for one short option cluster.

    A value letter ends the cluster: its value is the rest of the token, or the
    next token when the letter is last.
    """
    letters = arg[1:]
    for index, letter in enumerate(letters):
        if letter in shortValues:
            return letters[:index], index == len(letters) - 1
    return letters, False


def parseArgs(subcommand, args):
    """Return (operands, flags) of a git subcommand, skipping option values."""
    shortValues = SHORT_VALUE_OPTS.get(subcommand, "")
    longValues = LONG_VALUE_OPTS.get(subcommand, set())
    operands = []
    flags = set()
    index = 0
    while index < len(args):
        arg = args[index]
        index += 1
        if arg == "--":
            operands.extend(args[index:])
            break
        if arg.startswith("--"):
            name = arg[2:].split("=")[0]
            flags.add("--" + name)
            index += 1 if name in longValues and "=" not in arg else 0
        elif arg.startswith("-") and len(arg) > 1:
            letters, consumes = shortOption(arg, shortValues)
            flags.update("-" + letter for letter in letters)
            index += 1 if consumes else 0
        else:
            operands.append(arg)
    return operands, flags


def checkExcludesOverride(words):
    """Block `git -c core.excludesfile=...`, which disables the ignore file."""
    for word in words:
        if word.lower().startswith("core.excludesfile="):
            return f"`{word}` disables the global gitignore for this call"
    return ""


def repoTopLevel(cwd):
    """Return the work tree root that holds cwd, or '' outside a repository.

    The result is cached per directory. Outside a repository the operands are
    matched as given, because no anchor exists there.
    """
    if cwd not in TOP_LEVELS:
        try:
            result = subprocess.run(
                ["git", "rev-parse", "--show-toplevel"],
                cwd=cwd,
                capture_output=True,
                text=True,
                timeout=GIT_TIMEOUT_SECONDS,
            )
            TOP_LEVELS[cwd] = result.stdout.strip() if result.returncode == 0 else ""
        except (OSError, subprocess.TimeoutExpired):
            TOP_LEVELS[cwd] = ""
    return TOP_LEVELS[cwd]


def repoIgnoresCase(cwd):
    """Return True when git folds letter case for cwd (core.ignorecase).

    An unset value is false, as in git. A failed lookup returns True, because
    folding blocks more paths and this hook fails closed.
    """
    if cwd not in IGNORE_CASE:
        try:
            result = subprocess.run(
                ["git", "config", "--type=bool", "--get", "core.ignorecase"],
                cwd=cwd,
                capture_output=True,
                text=True,
                timeout=GIT_TIMEOUT_SECONDS,
            )
        except (OSError, subprocess.TimeoutExpired):
            IGNORE_CASE[cwd] = True
            return True
        if result.returncode == 1:
            IGNORE_CASE[cwd] = False
        else:
            IGNORE_CASE[cwd] = result.returncode != 0 or result.stdout.strip() == "true"
    return IGNORE_CASE[cwd]


def repoRelative(path, cwd):
    """Return the path relative to the repository root, or None outside it.

    Only the parent directory is resolved: git stages a symlink under its own
    name, so the last component stays literal.
    """
    top = repoTopLevel(cwd)
    if not top:
        return None
    parent, name = os.path.split(os.path.normpath(os.path.join(cwd, os.path.expanduser(path))))
    absolute = os.path.join(os.path.realpath(parent), name)
    relative = os.path.relpath(absolute, os.path.realpath(top))
    if relative == ".." or relative.startswith("../"):
        return None
    return relative


def checkOperands(subcommand, operands, entries, cwd):
    """Return the reason one operand names a protected path, else ''."""
    for operand in operands:
        isDir = isRealDir(os.path.join(cwd, os.path.expanduser(operand)))
        entry = protectedEntry(
            operand, entries, repoRelative(operand, cwd), repoIgnoresCase(cwd), isDir
        )
        if entry:
            return f"`git {subcommand}` touches `{operand}`, covered by the gitignore entry `{entry}`"
    return ""


def checkStagingPaths(args, entries, cwd):
    """Block a `git add` that names a protected or unprovable path."""
    operands, flags = parseArgs("add", args)
    if "--pathspec-from-file" in flags:
        return "`git add --pathspec-from-file` reads its paths from a file that cannot be checked here"
    if not operands and flags & STAGE_ALL_FLAGS:
        return "`git add` with a stage-all flag stages whatever is present"
    reason = checkOperands("add", operands, entries, cwd)
    if reason:
        return reason
    for operand in operands:
        reason = unprovableReason(operand, cwd)
        if reason:
            return reason
    return ""


def trackedChanges(cwd):
    """Return the tracked files with changes, which `git commit -a` stages."""
    result = subprocess.run(
        ["git", "diff", "--name-only"],
        cwd=cwd,
        capture_output=True,
        text=True,
        timeout=GIT_TIMEOUT_SECONDS,
    )
    if result.returncode != 0:
        raise OSError(result.stderr.strip() or f"git diff exited {result.returncode}")
    return result.stdout.splitlines()


def checkCommit(args, entries, cwd):
    """Block a commit that moves a protected path forward."""
    operands, flags = parseArgs("commit", args)
    if "--pathspec-from-file" in flags:
        return "`git commit --pathspec-from-file` reads its paths from a file that cannot be checked here"
    if not flags & {"-a", "--all"}:
        return checkOperands("commit", operands, entries, cwd)
    try:
        changed = trackedChanges(cwd)
    except (OSError, subprocess.TimeoutExpired) as err:
        return f"`git commit -a` stages every tracked change, and they cannot be listed here ({err})"
    # `git diff --name-only` prints root-relative paths; make them absolute so
    # they resolve the same way as the cwd-relative operands.
    top = repoTopLevel(cwd)
    changed = [os.path.join(top, name) if top else name for name in changed]
    return checkOperands("commit -a", operands + changed, entries, cwd)


def checkGit(words, entries, cwd):
    """Return the reason a git invocation must be blocked, else ''."""
    override = checkExcludesOverride(words)
    if override:
        return override
    subcommand, args, cwd = gitSubcommand(words, cwd)
    if subcommand == "add":
        return checkStagingPaths(args, entries, cwd)
    if subcommand == "update-index" and "--add" in args:
        return "`git update-index --add` stages without going through `git add`"
    if subcommand == "commit":
        return checkCommit(args, entries, cwd)
    if subcommand == "mv":
        return checkOperands("mv", parseArgs("mv", args)[0], entries, cwd)
    return ""


def touchesGlobalIgnore(words):
    """True when any word names the global gitignore file."""
    return any(namesGlobalIgnore(word) for word in words)


def isWriting(command, words):
    """True when this segment writes a file rather than reading one."""
    return command in MUTATORS or any(word in REDIRECTS for word in words)


def namesGlobalIgnore(word):
    """True when a word names the global gitignore file."""
    return ".gitignore_global" in word


def redirectTargets(words):
    """Return the files a segment's output redirections write."""
    return [words[i + 1] for i in range(len(words) - 1) if words[i] in REDIRECTS]


def isRedirectToken(word):
    """True for a redirection operator such as >, 2>'s >, >&, <, >| or &>>."""
    return bool(word) and set(word) <= REDIRECT_CHARS and word not in OPERATORS


def withoutRedirects(words):
    """Return the words with every redirection removed.

    The operator, its target word and a file-descriptor number written right
    before it (the 2 of 2>/dev/null) all go, so none of them is mistaken for a
    command operand.
    """
    kept = []
    skip = False
    for word in words:
        if skip:
            skip = False
        elif isRedirectToken(word):
            if len(kept) > 1 and kept[-1].isdigit():
                kept.pop()
            skip = True
        else:
            kept.append(word)
    return kept


def isHomeDirectory(dest, cwd):
    """True when a destination resolves to the directory holding the ignore file."""
    home = os.path.realpath(os.path.dirname(os.path.expanduser(GITIGNORE_GLOBAL)))
    return os.path.realpath(os.path.join(cwd, os.path.expanduser(dest))) == home


def hasFlag(args, letter, longName):
    """True when a short flag group holds the letter or the long option is present."""
    for arg in args:
        if arg.startswith(longName):
            return True
        if arg[:1] == "-" and arg[1:2] != "-" and letter in arg:
            return True
    return False


def copyWritesIgnore(args, cwd):
    """True when cp, install or ln writes the ignore file.

    The last operand is the destination. A source named like the ignore file
    writes it when the destination is its directory or cannot be resolved.
    With a target-directory flag, or a single operand, every operand counts.
    """
    operands = [a for a in args if not a.startswith("-")]
    if hasFlag(args, "t", "--target-directory") or len(operands) < 2:
        return touchesGlobalIgnore(args)
    dest = operands[-1]
    if namesGlobalIgnore(dest):
        return True
    if not touchesGlobalIgnore(operands[:-1]):
        return False
    return "$" in dest or "`" in dest or isHomeDirectory(dest, cwd)


def isGlobalIgnorePath(word, cwd):
    """True when a word is a plain path that resolves to the ignore file."""
    target = os.path.realpath(os.path.expanduser(GITIGNORE_GLOBAL))
    path = os.path.expandvars(os.path.expanduser(word))
    return os.path.realpath(os.path.join(cwd, path)) == target


def sedWritesIgnore(args, cwd):
    """True when sed writes the ignore file.

    An in-place flag (-i, -i.bak, -ni, BSD -I, --in-place) writes every file
    operand. A script word that names the file, such as 'w ~/.gitignore_global'
    or s/a/b/w<file>, writes it too, so only a plain path operand is a read.
    """
    if not touchesGlobalIgnore(args):
        return False
    if hasFlag(args, "i", "--in-place") or hasFlag(args, "I", "--in-place"):
        return True
    return any(namesGlobalIgnore(a) and not isGlobalIgnorePath(a, cwd) for a in args)


def writesGlobalIgnore(command, words, cwd):
    """True when this segment writes the global gitignore rather than reading it."""
    if any(namesGlobalIgnore(target) for target in redirectTargets(words)):
        return True
    args = withoutRedirects(words)[1:]
    if command in DESTINATION_LAST:
        return copyWritesIgnore(args, cwd)
    if command in IN_PLACE_EDITORS:
        return sedWritesIgnore(args, cwd)
    return command in MUTATORS and touchesGlobalIgnore(args)


def checkGlobalIgnoreWrite(command, words, cwd):
    """Block a Bash write to the global gitignore file itself."""
    if touchesGlobalIgnore(words) and writesGlobalIgnore(command, words, cwd):
        return f"this command rewrites {GITIGNORE_GLOBAL}"
    return ""


def checkGitignoreNegation(command, words, entries, cwd):
    """Block a `!` negation of a protected path written into a .gitignore."""
    if not any(word.endswith(".gitignore") for word in words):
        return ""
    if not isWriting(command, words):
        return ""
    # A negation re-includes files and directories alike, so it is checked
    # as a directory: a directory-only entry then still counts.
    ignoreCase = repoIgnoresCase(cwd)
    for word in words:
        if word.startswith("!") and protectedEntry(
            word[1:].strip(), entries, ignoreCase=ignoreCase, isDir=True
        ):
            return f"`{word}` would un-ignore a protected path in a .gitignore"
    return ""


def checkIgnoreFileWrite(command, words, entries, cwd):
    """Block any Bash route that weakens the ignore rules themselves."""
    return checkGlobalIgnoreWrite(command, words, cwd) or checkGitignoreNegation(
        command, words, entries, cwd
    )


def analyzeBash(command, entries, cwd):
    """Return every reason this Bash command must be blocked."""
    tokens = tokenize(command)
    if tokens is None:
        return []
    reasons = []
    for name, words in segments(tokens):
        reason = checkGit(words, entries, cwd) if name == "git" else ""
        if not reason:
            reason = checkIgnoreFileWrite(name, words, entries, cwd)
        if reason and reason not in reasons:
            reasons.append(reason)
    return reasons


def analyzeFileTool(toolInput):
    """Block a Write or Edit call whose target is the global gitignore."""
    path = toolInput.get("file_path", "")
    if not isinstance(path, str) or not path:
        return ""
    target = os.path.realpath(os.path.expanduser(GITIGNORE_GLOBAL))
    if os.path.realpath(os.path.expanduser(path)) == target:
        return f"this edit rewrites {GITIGNORE_GLOBAL}"
    return ""


def collectReasons(data):
    """Return every reason this tool call must be blocked."""
    toolInput = data.get("tool_input", {})
    if not isinstance(toolInput, dict):
        return []
    toolName = data.get("tool_name", "")
    if toolName in FILE_TOOLS:
        reason = analyzeFileTool(toolInput)
        return [reason] if reason else []
    if toolName != "Bash":
        return []
    command = toolInput.get("command", "")
    if not isinstance(command, str) or not command.strip():
        return []
    cwd = data.get("cwd") or os.getcwd()
    return analyzeBash(command, readIgnoredEntries(), cwd)


def main():
    try:
        data = json.load(sys.stdin)
    except (json.JSONDecodeError, EOFError):
        return 0
    if not isinstance(data, dict):
        return 0

    if not isEnabled(Path.home() / ".claude" / "settings.json"):
        return 0

    reasons = collectReasons(data)
    if not reasons:
        return 0

    # Exit code 2 forces a PreToolUse block: Claude Code ignores stdout, feeds
    # stderr back to the model as the reason, and aborts the tool call. A
    # {"decision": {"behavior": "block"}} JSON object is not a recognized
    # PreToolUse outcome and is silently ignored, so the action proceeds.
    print(
        "BLOCKED by git-protect: {}.\n\n{}".format(
            "; ".join(reasons), ADVICE.format(ignore=GITIGNORE_GLOBAL)
        ),
        file=sys.stderr,
    )
    return 2


if __name__ == "__main__":
    sys.exit(main())
