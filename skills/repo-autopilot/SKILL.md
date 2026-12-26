---
name: repo-autopilot
description: >
  Sets up repository automation on GitHub: AI pull request review, AI issue
  triage, stale cleanup, comment commands, a mention bot, a stale branch
  report, CODEOWNERS and branch protection. Pins every action to a commit SHA
  and validates each workflow with actionlint.
license: MIT
metadata:
  author: KilimcininKorOglu
  version: "1.0.0"
  category: devops
argument-hint: "[automation description]"
disable-model-invocation: true
---

# Repository autopilot

Creates workflow files in `.github/workflows/` for work that happens around the code: reviews, issues, comments and branches. The argument is a short description of the automation. Ready-made templates are in [references/automation-templates.md](references/automation-templates.md). Read that file before you write a workflow of a kind that it covers.

This skill does not cover build, test, deploy and release pipelines. Write those as ordinary workflows with the same rules as below.

## Process

1. Choose the automation.
2. Ask one question when the request is ambiguous.
3. Resolve a pin for every action.
4. Write the files under the rules below.
5. Validate the files.
6. Report.

## 1. Choose the automation

| Need                                                         | Template                                      |
|--------------------------------------------------------------|-----------------------------------------------|
| Comment on pull requests with an AI review                   | AI pull request review                        |
| Label new issues and ask for a reproduction                  | AI issue triage                               |
| Close inactive issues and pull requests                      | Stale issues and pull requests                |
| Let a maintainer update a pull request branch from a comment | Comment command: update a pull request branch |
| Answer questions in comments                                 | Mention bot                                   |
| Find abandoned branches                                      | Stale branch report                           |
| Assign reviewers by path                                     | CODEOWNERS                                    |
| Require reviews and checks before merge                      | Branch protection                             |

Check `.github/workflows/` first. Do not add a second workflow that does the same job.

## 2. Ask one question when the request is ambiguous

Use `AskUserQuestion`. Ask one question, and skip it when the intent is clear. Typical gaps:

- "Automate issues": triage with AI, close stale ones, or both?
- "Add a bot": which commands, and who may run them?
- Triage: which labels may the model choose? The labels must already exist.

## 3. Resolve a pin for every action

Pin each third-party action to the full commit SHA of its latest release. Write the release tag as a trailing comment:

```yaml
- uses: actions/checkout@<40-character SHA> # <release tag>
```

A tag can move or be deleted. Do not copy a pin from a template, an old workflow or memory, because both go stale. Resolve each action when you generate the file:

```bash
repo=actions/checkout
tag=$(gh api "repos/$repo/releases/latest" --jq .tag_name)
gh api "repos/$repo/commits/$tag" --jq .sha
```

`commits/<tag>` returns the commit for a lightweight and for an annotated tag. The latest release tag must look like `vN.N.N`. When it does not, list `repos/<repo>/tags` and take the highest `vN.N.N`.

A `with:` key that the pinned action does not declare has no effect. Compare every key with the `inputs` of the action's `action.yml` at the pinned SHA.

If `gh` is not available or not signed in, tell the user that the pins could not be resolved. Do not write a pin that you did not resolve.

## 4. Rules for every workflow

### Triggers

| Trigger               | Code that runs                       | Secrets and token                                                | Use it for                                                               |
|-----------------------|--------------------------------------|------------------------------------------------------------------|--------------------------------------------------------------------------|
| `pull_request`        | The merge commit of the pull request | A pull request from a fork gets no secrets and a read-only token | Checks and reviews of same-repository branches                           |
| `pull_request_target` | The default branch                   | Secrets and a write token, also for forks                        | Labels and comments only. Never check out or run pull request code here. |
| `issue_comment`       | The default branch                   | Secrets and the token of the workflow                            | Comment commands and bots. Gate it on `author_association`.              |
| `issues`              | The default branch                   | Secrets and the token of the workflow                            | Triage                                                                   |

A workflow that uses `GITHUB_TOKEN` does not start new workflow runs through its own events. A command that pushes or merges therefore does not re-run the required checks. When the repository needs that, use a GitHub App token and tell the user.

### Untrusted text

Issue and pull request titles and bodies, comments, branch names, file names and diffs come from other people.

1. Never put a `${{ }}` expression inside a `run:` or `script:` body. Pass the value through `env` and read the environment variable.
2. Never write untrusted text to `GITHUB_OUTPUT` or `GITHUB_ENV`. A fixed delimiter lets the text forge other outputs. Write the text to a file in `$RUNNER_TEMP` and read the file.
3. Send untrusted text to a model as data, and say so in the system prompt. Let the model act only through a narrow output: a comment, or a label from a fixed list that the workflow checks.
4. Do not check out pull request code in a job that has secrets. Fetch the diff through the API with `gh pr diff`.

### Permissions and cost

- Set `permissions: contents: read` at the top. Raise a permission on the one job that needs it.
- Set `timeout-minutes` on every job and `persist-credentials: false` on every checkout that never pushes.
- Gate every trigger that spends money. A comment bot runs for an owner, a member or a collaborator only. A review job skips pull requests from forks.
- Add `concurrency` so that a new push cancels the review of the old one.

### AI calls

- Use the official SDK for the language of the job: `@anthropic-ai/sdk` in a `github-script` step. Install it outside the workspace with `npm install --prefix "$RUNNER_TEMP/ai" --ignore-scripts`, so that a `package.json` from a pull request cannot run code next to the API key.
- Read the model identifier from the repository variable `CLAUDE_MODEL`. Fail with a clear message when it is empty. Do not write a model identifier in the workflow.
- The thinking tokens of a model count against `max_tokens`. Set `max_tokens` high enough, and fail on the stop reasons `refusal` and `max_tokens`.
- Select the text blocks of the response by type. Fail on an empty answer.
- Cut the input to a fixed size and tell the model when the input was cut.

## 5. Validate the files

Run `actionlint` on each new file. It checks the syntax, the expressions and the context availability, and it checks the shell scripts when `shellcheck` is installed:

```bash
actionlint .github/workflows/<name>.yml
```

`actionlint` does not check two things that matter here. Check them yourself:

- No `${{` inside a `run:` or `script:` body, except for a value that cannot carry text from another person.
- The JavaScript of each `github-script` step. Write the body into a file inside `(async () => { ... })();` and run `node --check` on it.

Fix every finding. If `actionlint` is not installed, say that the file was not validated. Do not start a real workflow run to test the file, because a run uses the Actions quota of the account. Do not call the model API to test a workflow, because every call costs money.

## 6. Settings that change the repository

CODEOWNERS is a file, so write it like any other file. The last matching pattern wins, so put the general patterns first.

Branch protection changes the settings of the repository. The endpoint needs admin permission, and the `GITHUB_TOKEN` of a workflow has no administration scope, so never put it in a workflow. Show the call from the templates file, ask the user with `AskUserQuestion` before you run it, and run it only with the login of an admin.

## 7. Report

After the files are written, report:

1. What each workflow does, in one sentence.
2. The secrets and variables to create under Settings, Secrets and variables: `ANTHROPIC_API_KEY`, `CLAUDE_MODEL`, and `TRIAGE_LABELS` when the triage workflow is used.
3. The limits that follow from the rules: pull requests from forks are not reviewed, and an update made by a command does not start checks again.
4. The result of `actionlint` and of the two extra checks, and a note that no workflow ran and no model call was made.
