---
name: agent-md-refactor
description: >
  Splits a bloated AGENTS.md into a short root file plus topic files that the
  agent reads on demand. It numbers every instruction before it moves anything
  so none is lost, resolves contradictions with the user, flags dead weight for
  deletion, and checks every link of the result. The `fix` mode changes files
  only after the user answered.
license: MIT
version: "1.0.0"
metadata:
  author: KilimcininKorOglu
  category: documentation
argument-hint: "[scan | fix] [path]"
disable-model-invocation: true
---

# Agent MD refactor

Refactors the agent instruction files of one project so that the root `AGENTS.md` holds only what every task needs, and everything else sits in linked topic files that the agent opens when a task needs them.

Modes:

- `scan` reads the instruction files and reports the plan. It changes nothing. It is the default.
- `fix` runs `scan`, asks the user about every open decision, then applies the plan and verifies it.

`path` is the project directory. The default is the current directory.

## Rules

- Droid loads `AGENTS.md` at startup, and it loads a nested `AGENTS.md` when it reads, edits, lists or searches files in that directory. Shell commands do not trigger that discovery. The Droid documentation tells you to keep only durable, high-signal rules in `AGENTS.md`, to link to long reference docs, and to move reusable procedures into skills, so the extra context loads only when it is needed.
- Link topic files with plain markdown links. Do not rely on an import syntax.
- A link works only when the root entry says when to read the file. Write each entry as an instruction ("Read `testing.md` before you write or change a test"), not as a title.
- Keep the root short. This skill flags a file of 200 lines or more, the target that Claude Code documents, so the file stays portable between both tools.
- Number every instruction before you move anything. Each number ends in exactly one place: the root, a named topic file, or the deletion table. Count the numbers before and after, and stop when the counts differ.
- Never flag a security or safety prohibition for deletion (secrets, destructive commands, production access, force pushes), even when it looks obvious.
- Keep the wording of an instruction when you move it. Change wording only to merge two duplicates, and say so.
- A `CLAUDE.md` in the project is a source of instructions: put its rules into the inventory. Do not edit or delete it.
- In `fix`, apply deletions and contradiction choices only after the user answered them.

## Detect

Run these from the project directory:

```bash
git rev-parse --show-toplevel
find . -maxdepth 4 \( -name AGENTS.md -o -name CLAUDE.md -o -name CLAUDE.local.md -o -name GEMINI.md -o -name .cursorrules -o -name copilot-instructions.md \) -not -path '*/node_modules/*' -not -path './.git/*'
git ls-files -- '*AGENTS.md' '*CLAUDE.md'
git check-ignore -v -- AGENTS.md docs/agent-instructions/x.md
```

- `git ls-files` prints the tracked files. An instruction file missing from its output is untracked, so no diff will show what the refactor removed: back it up first (see `fix`).
- `git check-ignore` prints the rule that ignores a path. When it lists the root file, the project keeps that file private. When it lists the topic directory, the linked files would never be committed.
- Every file the `find` lists is a source, nested files included. Compare the `find` list with the `git ls-files` list: a nested file missing from the second list is untracked and needs the backup too.
- A nested `AGENTS.md` in a subdirectory is the place for rules that belong to one subtree.

## Mode: scan

1. **Inventory.** Number every instruction `I1`, `I2` and so on. One bullet, one table row or one imperative sentence is one instruction. Print the numbered list.
2. **Contradictions.** List each pair that conflicts, with both quotes and their numbers. Two instructions that cannot both hold, such as "use semicolons" and "no semicolons", are a pair, and so are two commands for the same task.
3. **Essentials.** Pick the instructions that apply to almost every task or that break something when missed: the one-sentence project description, a package manager that is not the default, build, test and lint commands that differ from the defaults, and hard prohibitions. These stay in the root.
4. **Topic files.** Group the rest by topic. Name each file `<topic>.md`, make it self-contained, and give it one root entry that says when to read it. A rule that belongs to one subdirectory goes into a nested `AGENTS.md` there instead.
5. **Deletion candidates.** List an instruction with its reason when it is one of these:
   - something the agent derives from the code or the config: a directory listing, a dependency list, an architecture overview
   - vague, so no one can act on it ("write clean code")
   - a default behavior ("use descriptive names")
   - outdated: it names a file, a command or an API that the project no longer has. Check that claim in the project and cite the evidence.
   - a duplicate of another numbered instruction
6. **Destination table.** One row per number: `I7 | root`, `I8 | testing.md`, `I9 | deleted: vague`. Confirm that the number of rows equals the number of instructions.
7. **Report** the findings, then list what you did not check.

## Mode: fix

1. Run `scan` and keep its tables.
2. Ask the user with `AskUser`, one question per decision: each contradiction, then the deletion table, then the location of the topic files when `git check-ignore` showed that the root file is ignored. Do not guess an answer.
3. Back up every instruction file that `git ls-files` did not list. Copy it to a temporary directory outside the project.
4. Write the topic files and the new root `AGENTS.md`.
5. Run the checks in Verify. A failing check blocks the report: fix the files and run the checks again.
6. Report the destination table, the deletions, the answers the user gave, and the backup path.

### Locations

The default directory for topic files is `docs/agent-instructions/`. Use another directory when the project already keeps its docs elsewhere. Do not put topic files under a directory that `git check-ignore` lists, because they would never be committed. When the root file is ignored or untracked and the topic directory would be committed, ask the user: committed topic files can expose rules that the root keeps private.

### Root file

```markdown
# <Project name>

<One sentence: what the project is.>

## Commands

- Build: `<command>`
- Test: `<command>`

## Rules

- <Universal rule, one line.>

## Topic files

- Read [testing](docs/agent-instructions/testing.md) before you write or change a test.
- Read [architecture](docs/agent-instructions/architecture.md) before you add a module or change a dependency.
```

### Topic file

```markdown
# <Topic>

When this applies: <one sentence naming the tasks>.

## Rules

- <Specific, actionable instruction.>

## Examples

Good:

    <correct example>

Avoid:

    <wrong example>
```

## Verify

Run all of these after `fix`. Each one prints nothing when it passes.

```bash
wc -l AGENTS.md | awk '$2 != "total" && $1 >= 200 {print "TOO LONG: " $2}'
rg -n '^@' AGENTS.md
rg -o '\]\(([^)]+)\)' -r '$1' AGENTS.md | while read -r target; do case "$target" in *://*|mailto:*|"#"*) continue;; esac; [ -f "${target%%#*}" ] || echo "BROKEN LINK: $target"; done
git check-ignore -v -- docs/agent-instructions
```

- The first command prints a `TOO LONG` line for a file of 200 lines or more.
- The second command prints every line that starts with `@`. Any line it prints is an import-style reference, which this skill does not use.
- The link loop prints a `BROKEN LINK` line for each link whose file does not exist. It ignores URLs, `mailto:` links and in-page `#` links, and it checks the file part of a link that has an anchor. Targets resolve from the project root, so run the loop from there. Run the same loop for each nested `AGENTS.md`.
- `git check-ignore` prints a line when the topic directory is ignored. Then the user must have answered where the files go.
- The inventory count after the refactor equals the count before. Recount from the destination table.
- Every topic file stands alone: it makes sense without the root.

## Anti-patterns

| Avoid | Why | Instead |
|-------|-----|---------|
| A link with only a title | The agent cannot tell when the file matters | Say which task needs the file |
| Many tiny topic files | The agent must open several files for one task | Merge files that serve the same task |
| Deleting a rule because it looks obvious | A prohibition is cheap to keep and costly to lose | Keep every security and safety rule |
| Rewriting instructions while moving them | The meaning can drift | Move the text, and merge only true duplicates |
| Refactoring an untracked file without a backup | No diff can restore it | Copy it out of the project first |
