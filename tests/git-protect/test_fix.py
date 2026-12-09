"""git-protect decides what git decides, and fails closed when git stalls.

Usage: python3 -I test_fix.py <hook> [group ...]
Groups: case, dironly, negation, symlink, timeout. Default: all.
The hook is git-protect.py or the compiled git-protect binary.

Every expected value comes from git itself (`git check-ignore` and
`git status`) or from the Claude Code hook contract: a PreToolUse hook that
has not exited 2 within the 5 s registration timeout does not block the call.
"""
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fixture import HOOK_TIMEOUT_SECONDS, Fixture, bashPayload  # noqa: E402

FILE_CORPUS = [
    "CLAUDE.md", "claude.md", "sub/Claude.MD", ".env", ".ENV", ".env.example",
    ".Env.Example", "foo.db", "foo.DB", "X.LOG", "plan.md", "Plan.md", ".Claude/x",
    "Node_Modules/x", "DESIGN.md", "design.md", "sub/DESIGN.md", "build/x",
    "Build/x", "sub/build/x", "notes.txt",
]
DIR_ONLY_FILES = ["dist", "build", "sast", "node_modules", ".cache", "sub/dist", "dist/x", "sub/dist/x"]
NEGATIONS = ["!CLAUDE.md", "!claude.md", "!dist/", "!dist", "!notes.txt"]
SYMLINKS = [("dist", "real"), ("tools", "real"), ("CLAUDE.md", "real"), (".env", "real/file"),
            ("plan.md", "real"), ("claude.md", "real/file"), ("sub/.env", "../real/file")]
STALL_DIFF = '#!/bin/sh\nif [ "$1" = "diff" ]; then exec sleep 30; fi\nexec "{git}" "$@"\n'
STALL_ALL = '#!/bin/sh\nexec sleep 30\n'


class Suite:
    """One run of the selected groups against one hook."""

    def __init__(self, hook: str, base: Path) -> None:
        self.hook = hook
        self.base = base
        self.fixture = Fixture(base)
        self.failures = []

    def expect(self, label: str, wantBlock: bool, code: object) -> None:
        if code not in (0, 2, None):
            raise RuntimeError(f"{label}: hook exited {code}")
        if (code == 2) != wantBlock:
            self.failures.append(f"{label}: want {'block' if wantBlock else 'pass'}, hook exit {code}")

    def clear(self, repo: Path) -> None:
        for child in repo.iterdir():
            if child.name == ".git":
                continue
            if child.is_dir() and not child.is_symlink():
                shutil.rmtree(child)
            else:
                child.unlink()

    def materialize(self, repo: Path, rel: str) -> None:
        path = repo / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("x\n", encoding="utf-8")

    def addCase(self, repo: Path, rel: str, label: str) -> None:
        self.clear(repo)
        self.materialize(repo, rel)
        wantBlock = self.fixture.gitIgnores(repo, rel)
        code, _, _ = self.fixture.runChecked(self.hook, bashPayload(f"git add -f -- {rel}", repo), repo)
        self.expect(f"{label} {rel}", wantBlock, code)

    def testCase(self) -> None:
        for ignoreCase in (True, False):
            repo = self.fixture.newRepo(self.base, f"case-{ignoreCase}", ignoreCase)
            for rel in FILE_CORPUS:
                self.addCase(repo, rel, f"case ignorecase={ignoreCase}")

    def testDirOnly(self) -> None:
        repo = self.fixture.newRepo(self.base, "dironly", True)
        for rel in DIR_ONLY_FILES:
            self.addCase(repo, rel, "dir-only")

    def untracked(self, repo: Path) -> set:
        return set(self.fixture.git(repo, "status", "--porcelain", "--untracked-files=all").split())

    def negationCase(self, repo: Path, word: str, label: str) -> None:
        """A `!` line that git would apply to a protected file or directory is blocked."""
        self.clear(repo)
        for rel in ("CLAUDE.md", "dist/x", "notes.txt"):
            self.materialize(repo, rel)
        before = self.untracked(repo)
        (repo / ".gitignore").write_text(word + "\n", encoding="utf-8")
        unIgnoresProtected = bool((self.untracked(repo) - before) - {"??", ".gitignore"})
        (repo / ".gitignore").unlink()
        code, _, _ = self.fixture.runChecked(self.hook, bashPayload(f"echo '{word}' >> .gitignore", repo), repo)
        self.expect(f"{label} {word}", unIgnoresProtected, code)

    def testNegation(self) -> None:
        for ignoreCase in (True, False):
            repo = self.fixture.newRepo(self.base, f"neg-{ignoreCase}", ignoreCase)
            for word in NEGATIONS:
                self.negationCase(repo, word, f"negation ignorecase={ignoreCase}")

    def testSymlink(self) -> None:
        """git stages a symlink under its own name, so the link name decides."""
        repo = self.fixture.newRepo(self.base, "symlink", True)
        for name, target in SYMLINKS:
            self.clear(repo)
            self.materialize(repo, "real/file")
            (repo / name).parent.mkdir(parents=True, exist_ok=True)
            (repo / name).symlink_to(target)
            wantBlock = self.fixture.gitIgnores(repo, name)
            code, _, _ = self.fixture.runChecked(self.hook, bashPayload(f"git add -f -- {name}", repo), repo)
            self.expect(f"symlink {name} -> {target} (git ignores: {wantBlock})", wantBlock, code)

    def testTimeout(self) -> None:
        """A git that never returns must make `git commit -a` block inside the timeout."""
        realGit = shutil.which("git", path=self.fixture.env.get("PATH"))
        if not realGit:
            raise RuntimeError("git is not on PATH")
        repo = self.fixture.newRepo(self.base, "timeout", True)
        self.materialize(repo, "notes.txt")
        self.fixture.git(repo, "add", "--", "notes.txt")
        fake = self.base / "fakegit"
        fake.mkdir()
        original = dict(self.fixture.env)
        self.fixture.env["PATH"] = f"{fake}:{original['PATH']}"
        for label, body in (("diff stalls", STALL_DIFF), ("every git call stalls", STALL_ALL)):
            script = fake / "git"
            script.write_text(body.format(git=realGit), encoding="utf-8")
            script.chmod(0o755)
            code, _, seconds = self.fixture.runChecked(self.hook, bashPayload("git commit -a -m x", repo))
            if code != 2:
                self.failures.append(
                    f"timeout, {label}: want exit 2 within {HOOK_TIMEOUT_SECONDS}s, got {code} after {seconds:.1f}s"
                )
        self.fixture.env = original


GROUPS = {"case": Suite.testCase, "dironly": Suite.testDirOnly, "negation": Suite.testNegation,
          "symlink": Suite.testSymlink, "timeout": Suite.testTimeout}


def main() -> int:
    hook = sys.argv[1]
    names = sys.argv[2:] or list(GROUPS)
    with tempfile.TemporaryDirectory() as base:
        suite = Suite(hook, Path(base))
        for name in names:
            GROUPS[name](suite)
    for failure in suite.failures:
        print("FAIL", failure)
    print(f"test_fix {hook}: groups={','.join(names)} failures={len(suite.failures)}")
    return 1 if suite.failures else 0


if __name__ == "__main__":
    sys.exit(main())
