---
name: handoff
description: >
  Writes a clean handoff text that lets a fresh session continue the current
  work without this conversation. It measures the repository and runtime state
  in the same run, names the next open item from the project's tracking file,
  and records the decisions and limits that exist only in this session. Use it
  whenever the user asks for a handoff, a devir metni, a summary for a new
  session, or a text to continue the remaining work later ("handoff ver",
  "kalan işler için devir metni", "yeni oturuma geçiş metni").
license: MIT
metadata:
  author: KilimcininKorOglu
  version: "1.0.0"
  category: planning
argument-hint: "[optional focus for the next session]"
---

# Handoff

Write one markdown block that a new session can read cold and continue from. The new session has no access to this conversation, so the block must hold every fact it needs that no file holds, and nothing it loads by itself.

This skill is read-only. Do not edit, stage, commit, push, delete or restart anything while you run it. If the tree has uncommitted work, report it; the user decides what happens to it.

## 1. Measure the state in this run

Every state line in the handoff comes from a command you run now. A fact from earlier in the conversation is a claim, not a measurement: things move (a container restarts, a commit lands, a background job ends). Run the independent checks in parallel:

- `git status -sb` (branch, ahead/behind, dirty and untracked paths), `git log --oneline -10`, `git remote -v`, `git stash list`.
- Running services the work uses: `docker compose ps` when a compose file exists. When you claim a container runs a given commit, compare the image creation time (`docker image inspect -f '{{.Created}}' <image>`) with the commit time (`git show -s --format=%cI <sha>`); if you cannot compare them, leave that claim out.
- Background jobs and task lists of this session: their status, and the output of any job still running.
- Temporary files this session created (`/tmp/...`, `live_tmp*`, scratch tests) that still exist: list them so the next session can delete them. List only files you can tie to this session (you created them in this conversation, or they sit inside the project); other files in shared directories such as `/tmp` are not part of the handoff, so do not list or judge them.

Drop a line you could not measure. If a missing fact matters to the next session, state it once with the reason it cannot be measured (for example "private and deleted lists cannot be told apart: only one account exists").

## 2. Find the next step

- Read the project's tracking file (`plan.md`, `TODO.md`, `BUG-REPORT.md`, `.claude/*.md` trackers, or the session task list). Quote the first open item with `file:line`, then the following open items in order, one line each.
- Count the open items (`rg -n '^- TODO' plan.md | wc -l` or the file's own marker) and state the count.
- Name stale artifacts that could mislead the next session: an old plan file under `~/.claude/plans/` for finished work, a tracking line marked open that the log shows as done, a memory note contradicted by the code.
- If the argument names a focus, put that first and say where it sits in the tracking file.

## 3. Collect what only this session knows

- Decisions the user made in this session, each with the chosen option and what it fixed (for example "unknown list id: 404, raw stays 200").
- Findings measured in this session that the files do not yet record. If they are already in the tracking file or a memory note, point there instead of repeating them.
- Limits that could not be passed, with the reason.
- Orders the user gave in this session that no instruction file or memory note holds yet.

## 4. Leave out what the next session already loads

The next session reads the global `~/.claude/CLAUDE.md` and its imports, the project's `CLAUDE.md`/`AGENTS.md`, and the memory notes. Copying their rules into the handoff only makes it long and lets the copy drift from the source. Point to the file instead ("project rules: `AGENTS.md`"). Include a rule only when it was stated in this session and no file or note holds it yet.

Also leave out:
- the history of mistakes and fixes (the commit log holds it);
- secrets, cookie or token values, API keys, email addresses and other personal data;
- sections with nothing in them.

## 5. Write the block

Write the handoff in the language the instruction files ask for, headings included, keeping technical terms in their original form. The English headings below only show the layout; translate them. Put the handoff in one fenced markdown block so it can be copied whole. Use this layout and drop any section that would be empty:

```markdown
# Handoff: <project>, <one-line goal>

## State (measured)
- Branch, ahead/behind, working tree, last commit.
- Services and jobs that run, with what they run.
- Uncommitted or temporary files left behind.

## Next step
- <file:line>: the first open item.
- Following items, one line each; open item count.
- Stale artifacts to ignore.

## Decisions in this session
- <topic>: <chosen option>, <what it fixed>.

## Facts not yet in any file
- <measured fact and where it belongs>.

## Limits
- <what cannot be measured or done, and why>.

## Where the rules are
- `AGENTS.md` (project), `~/.claude/CLAUDE.md` (global), memory notes.
```

Before you print it, check every line: it was measured in this run, comes from the conversation as a decision or limit, or points to a file that exists (`ls` it). Remove any line that fails.
