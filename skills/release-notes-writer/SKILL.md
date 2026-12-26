---
name: release-notes-writer
description: >
  Turns the commits of a git range into release notes that users of the product
  understand: drops internal noise, rewrites each entry and prints it in Keep a
  Changelog layout. Writes to CHANGELOG.md only with the `write` argument.
license: MIT
metadata:
  author: KilimcininKorOglu
  version: "1.0.0"
  category: documentation
argument-hint: "[<from>..<to> | since <date> | unreleased] [write]"
---

# Release notes writer

Reads a git range and produces release notes for the people who use the product, not for the people who build it. The default output goes to the conversation. The `write` argument adds the entry to `CHANGELOG.md`.

## Phase 1: Resolve the range

Take the range from the argument. When it is missing, use the commits since the newest tag.

| Argument              | Range                                                    | Command to list it                     |
|-----------------------|----------------------------------------------------------|----------------------------------------|
| `<from>..<to>`        | exactly as given                                         | `git log --no-merges <from>..<to>`     |
| `since <date>`        | commits after the date                                   | `git log --no-merges --since="<date>"` |
| `unreleased` or empty | newest tag to `HEAD`, or the whole history without a tag | the snippet below                      |

```bash
if base=$(git describe --tags --abbrev=0 2>/dev/null); then range="$base..HEAD"; else range="HEAD"; fi
git log --no-merges "$range"
```

Rules for this phase:

- Do not put an empty `git describe` result in front of `..HEAD`. An empty base turns the range into `HEAD..HEAD`, which lists nothing and hides the error. The snippet above falls back to the whole history, and you say so in one line.
- Check that every ref in the range resolves with `git rev-parse --verify <ref>^{commit}`. Stop on a missing ref and name it. Do not guess a nearby ref.
- Print the resolved range and the commit count before you continue, for example `<previous-tag>..HEAD, 41 commits`. The count is the base for the check in Phase 6.
- When the project squash-merges pull requests, add `--first-parent` so each pull request counts once.

## Phase 2: Collect the commits

Read the subject, the body and the file list of each commit. A subject alone is often wrong about user impact.

```bash
git log --no-merges --format='%h%x09%an%x09%s' <range>
git show --stat --format='%h %s%n%n%b' <hash>
```

Read the diff of a commit when its subject is vague ("update", "fix stuff", "wip") or when the subject and the file list disagree.

## Phase 3: Classify

Assign exactly one category to each commit. Use the conventional commit prefix when there is one. Otherwise decide from the diff.

| Category    | Typical signals                                                                                                     | Section                          |
|-------------|---------------------------------------------------------------------------------------------------------------------|----------------------------------|
| Breaking    | `!` after the type, a `BREAKING CHANGE:` footer, a removed flag, a changed config key, a changed API response field | Changed, listed first and marked |
| Security    | `security:` prefix, a CVE or advisory id, an authentication or injection fix                                        | Security                         |
| New         | `feat:` prefix, a new command, a new screen, a new endpoint                                                         | Added                            |
| Improvement | `perf:` prefix, a changed default, a clearer message, a faster path                                                 | Changed                          |
| Fix         | `fix:` prefix, a crash, a wrong result, a broken layout                                                             | Fixed                            |
| Deprecation | `deprecate:` prefix, a warning added for an old option                                                              | Deprecated                       |
| Removal     | a feature or option deleted                                                                                         | Removed                          |
| Internal    | `chore`, `ci`, `test`, `build`, `style`, a refactor with no behavior change, a docs-only change to developer docs   | dropped                          |

A revert and the commit it reverts cancel out. Drop both when they sit in the same range. Keep the revert alone when the original commit shipped in an earlier release.

## Phase 4: Filter the noise

Drop a commit when a reader of the product cannot see its effect. Typical drops:

- dependency bumps, unless the bump fixes a vulnerability or changes a supported version of a runtime
- formatting, lint and type-only changes
- test, fixture and CI changes
- renames of internal functions and files
- merge commits and release bookkeeping such as "bump version"

Never drop a commit only because its subject is short. Read the diff first.

## Phase 5: Rewrite for the reader

Write one entry per user-visible change. Merge commits that belong to one feature into one entry.

Rules:

1. Start with what the reader can now do, or with what stopped going wrong. Do not start with the code that changed.
2. Use the words of the product, not the words of the code. Name a screen or a command, not a function.
3. Keep one entry to one sentence, two when the second names a limit or a required action.
4. Leave out commit hashes, author names, ticket numbers and file paths. Keep a link to the issue or pull request only when the project's existing changelog does the same.
5. Put the action first in a breaking entry: what the reader must change, then why.
6. Do not invent a benefit. A claim such as "twice as fast" needs a measurement in the commit or in the diff. Without one, write what changed and stop.

| Commit subject                               | Entry                                                                              |
|----------------------------------------------|------------------------------------------------------------------------------------|
| `fix(sync): guard nil pointer in retry loop` | Fixed a crash that could stop sync after a failed retry                            |
| `feat(export): add csv writer`               | Added CSV export for reports                                                       |
| `perf(search): index file bodies`            | Search now looks inside file contents, not only titles                             |
| `feat!: rename --out to --output`            | **Breaking:** rename `--out` to `--output` in your scripts. The short form is gone |

## Phase 6: Format and verify

Use the Keep a Changelog layout. Sections appear in this order and an empty section is left out: Added, Changed, Deprecated, Removed, Fixed, Security.

```markdown
## [X.Y.Z] - YYYY-MM-DD

### Added

- Added CSV export for reports

### Changed

- **Breaking:** rename `--out` to `--output` in your scripts. The short form is gone
- Search now looks inside file contents, not only titles

### Fixed

- Fixed a crash that could stop sync after a failed retry
```

Format rules:

- Dates use ISO 8601 (`YYYY-MM-DD`). Use today's date for an unreleased entry that is being published now, and the heading `## [Unreleased]` for work that has no release yet.
- The newest entry sits at the top, below the file title.
- Breaking changes lead the Changed section and carry the `**Breaking:**` marker.
- Keep the version number out of the entry text. It appears only in the heading and in the comparison links at the bottom of the file.

Verify before you print:

1. Every commit from Phase 1 is in exactly one of two places: an entry, or the dropped list. Print the numbers, for example `41 commits: 17 in entries (12 entries), 24 dropped`.
2. No entry contains a hash, an author name or a file path.
3. Every breaking commit found in Phase 3 appears as a breaking entry.

If a count does not add up, find the missing commit before you print the changelog.

## Writing to CHANGELOG.md

Write only when the argument contains `write`.

- Read the existing file first and keep its style: heading levels, bullet marker, link style.
- Insert the new entry directly below the title and above the previous entry. Replace an existing `## [Unreleased]` block with the new entry when the release is being cut.
- If the file does not exist, create it with the title `# Changelog` and the entry.
- Show the final diff of the file after writing.

## Rules

- The skill reads history and never changes commits, tags or branches.
- Print the changelog in the language of the existing `CHANGELOG.md`. Without one, use the language of the conversation.
- Say what you excluded and why in one line below the changelog. Do not pad the list to look complete.
