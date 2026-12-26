---
name: actions-workflow-writer
description: >
  Generates GitHub Actions workflows for CI, deployment, releases, scheduled
  jobs, Docker builds and security scans. Pins every action to a current commit
  SHA, applies least-privilege and script-injection rules, and validates each
  file with actionlint.
license: MIT
metadata:
  author: KilimcininKorOglu
  version: "1.0.0"
  category: devops
argument-hint: "[workflow description]"
disable-model-invocation: true
---

# Actions workflow writer

Creates a production-ready workflow file in `.github/workflows/`. The argument is a short description of the workflow. Ready-made templates are in [references/workflow-templates.md](references/workflow-templates.md). Read that file before you write a workflow of a kind that it covers.

## Process

1. Analyze the project.
2. Ask one question when the request is ambiguous.
3. Resolve a pin for every action.
4. Resolve the runtime versions.
5. Write the workflow file.
6. Validate the file.
7. Report.

## 1. Analyze the project

Read the project before you write any YAML.

| File                                                                          | What it tells you                                                   |
|-------------------------------------------------------------------------------|---------------------------------------------------------------------|
| `package.json`, `.nvmrc`                                                      | Node.js, and the framework in the dependencies                      |
| `requirements.txt`, `pyproject.toml`, `.python-version`                       | Python                                                              |
| `go.mod`                                                                      | Go                                                                  |
| `Cargo.toml`                                                                  | Rust                                                                |
| `pom.xml`, `build.gradle`                                                     | Java or Kotlin                                                      |
| `Gemfile`                                                                     | Ruby                                                                |
| `composer.json`                                                               | PHP                                                                 |
| `pubspec.yaml`                                                                | Dart or Flutter                                                     |
| `Package.swift`                                                               | Swift                                                               |
| `*.csproj`, `*.sln`                                                           | .NET                                                                |
| `.github/workflows/`                                                          | Existing workflows. Avoid a second workflow that does the same job. |
| `Dockerfile`, `docker-compose.yml`                                            | Container builds                                                    |
| `vercel.json`, `netlify.toml`, `wrangler.*`                                   | Deployment target                                                   |
| `terraform/`, `pulumi/`                                                       | Infrastructure as code                                              |
| `Makefile`, `jest.config*`, `vitest.config*`, `pytest.ini`, `eslint.config.*` | Existing commands. Call them from the workflow.                     |
| `.env.example`                                                                | Environment variables that the workflow may need                    |

## 2. Ask one question when the request is ambiguous

Use `AskUserQuestion`. Ask one question, and skip it when the intent is clear. Typical gaps:

- "Create a CI pipeline": run tests only, or lint and type-check too?
- "Add deployment": which target (Vercel, AWS, Cloudflare, Docker registry)?
- "Set up tests": on pull requests only, or on pushes to the main branch too?

## 3. Resolve a pin for every action

Pin each third-party action to the full commit SHA of its latest release. Write the release tag as a trailing comment:

```yaml
- uses: actions/checkout@<40-character SHA> # <release tag>
```

GitHub documents the full SHA as the way to get an immutable reference. A tag can move or be deleted. Do not write `@v4` style references, and do not copy a pin from a template, an old workflow or memory: both go stale. Resolve each action when you generate the file:

```bash
repo=actions/checkout
tag=$(gh api "repos/$repo/releases/latest" --jq .tag_name)
gh api "repos/$repo/commits/$tag" --jq .sha
```

`commits/<tag>` returns the commit for a lightweight and for an annotated tag. Some repositories break the simple rule. Check the tag before you use it:

- The latest release tag must look like `vN.N.N`. `github/codeql-action` publishes bundle releases such as `codeql-bundle-vN.N.N`. For such a repository, list `repos/<repo>/tags` and take the highest `vN.N.N`.
- `dtolnay/rust-toolchain` has only a `v1` tag. Pin that commit and pass the toolchain with `toolchain: stable`.
- `aquasecurity/trivy-action` has no major tag. Pin the SHA of the latest release.
- A `with:` key that the pinned action does not declare has no effect. Compare every key with the `inputs` of the action's `action.yml` at the pinned SHA.

If `gh` is not available or not signed in, tell the user that the pins could not be resolved. Do not write a pin that you did not resolve.

Pins do not update themselves. Add `.github/dependabot.yml` with the `github-actions` ecosystem so that Dependabot proposes new pins. The last template in the templates file is that file.

Commonly used actions, by name only (resolve each one as above):

| Action                                                                                                                                | Purpose                           |
|---------------------------------------------------------------------------------------------------------------------------------------|-----------------------------------|
| `actions/checkout`                                                                                                                    | Clone the repository              |
| `actions/setup-node`, `actions/setup-python`, `actions/setup-go`, `actions/setup-java`, `actions/setup-dotnet`, `ruby/setup-ruby`     | Language runtimes with caching    |
| `dtolnay/rust-toolchain`                                                                                                              | Rust toolchain                    |
| `actions/cache`                                                                                                                       | Generic cache                     |
| `actions/upload-artifact`, `actions/download-artifact`                                                                                | Pass files between jobs           |
| `docker/setup-buildx-action`, `docker/setup-qemu-action`, `docker/login-action`, `docker/metadata-action`, `docker/build-push-action` | Docker builds                     |
| `aws-actions/configure-aws-credentials`, `google-github-actions/auth`, `azure/login`                                                  | Cloud authentication              |
| `github/codeql-action/init`, `github/codeql-action/analyze`, `github/codeql-action/upload-sarif`                                      | Code scanning                     |
| `aquasecurity/trivy-action`                                                                                                           | Vulnerability scan                |
| `actions/dependency-review-action`                                                                                                    | Dependency check on pull requests |
| `codecov/codecov-action`                                                                                                              | Coverage upload                   |
| `softprops/action-gh-release`                                                                                                         | GitHub Releases                   |
| `slackapi/slack-github-action`                                                                                                        | Slack messages                    |
| `peter-evans/create-pull-request`                                                                                                     | Automated pull requests           |

## 4. Resolve the runtime versions

- Prefer the version file of the project: `node-version-file`, `python-version-file`, `go-version-file: go.mod`. The workflow then follows the project and cannot drift.
- For a Node matrix, use `lts/-1` and `lts/*`. For a Go matrix, use `oldstable` and `stable`.
- A Python matrix needs explicit lines. Read the support table and take the lines whose end-of-life date is in the future:

```bash
curl -s https://endoflife.date/api/python.json
```

The `cycle` field is the line and `eol` is the end-of-life date. Never copy a runtime line from a template or from an older workflow without this check.

## 5. Write the workflow file

Create `.github/workflows/<name>.yml`.

- Name the file in kebab-case: `ci.yml`, `deploy.yml`, `deploy-<target>.yml`, `release.yml`, `scheduled-<task>.yml`.
- Always set `name`. Use the most specific triggers, with explicit branches. Add `paths-ignore` for documentation-only changes when it helps.
- Set `permissions` to `contents: read` at the top. Raise a permission on the one job that needs it.
- Add `concurrency` so that a new run cancels a duplicate run of a pull request. For a deploy or a publish workflow, set `cancel-in-progress: false`, so that a release is never cut half way.
- Set `runs-on: ubuntu-latest` unless the project needs another runner. Set `timeout-minutes` on every job.
- Set `persist-credentials: false` on every checkout that never pushes.
- Keep a workflow focused. Prefer one workflow per concern. For a request such as "set up CI/CD", use one workflow with several jobs that need each other: lint and test run in parallel, build needs both, deploy needs build and runs only on the main branch.

### Security rules

1. Never put an `${{ }}` expression of untrusted data inside a `run:` or `script:` block. Untrusted data includes issue and pull request titles and bodies, branch names, commit messages and any `github.event.*` text field. Pass the value through `env` and read the environment variable:

```yaml
# WRONG: script injection
- run: echo "${{ github.event.issue.title }}"

# CORRECT
- run: echo "$ISSUE_TITLE"
  env:
    ISSUE_TITLE: ${{ github.event.issue.title }}
```

2. Pass secrets through `env` or `with`, never through an expression inside `run:`.
3. Never check out or run pull request code in a workflow that has the `pull_request_target` trigger, because that workflow has the secrets and a write token of the base repository. GitHub documents this as the main risk of that trigger. Use `pull_request` for CI.
4. Prefer OIDC (`id-token: write` with a role) over stored cloud keys. Prefer the built-in `GITHUB_TOKEN` over a personal access token.
5. For production deployments, use a GitHub Environment with protection rules.
6. Never print a secret. Masking does not cover a value that the script transformed.
7. Validate the inputs of a `workflow_dispatch` trigger before you use them.
8. A job that publishes a package or an image gets the write permission, and no other job does. Do not give `packages: write` to a job that a pull request triggers.
9. `hashFiles` works only in step-level conditions and in step fields, not in a job-level `if`.

## Patterns by use case

| Use case            | Trigger                                      | Jobs                                                 | Template                                       |
|---------------------|----------------------------------------------|------------------------------------------------------|------------------------------------------------|
| CI                  | `pull_request` and `push` to main            | lint and test in parallel, matrix for versions       | Node.js, Python, Go and Rust CI                |
| Deployment          | `push` to main or a release tag              | test, build, deploy with `needs`                     | Vercel, AWS ECS, Cloudflare Workers, Terraform |
| Release and publish | `push` of a `v*` tag, or `workflow_dispatch` | test, build, publish, create the GitHub Release      | npm, PyPI, Release Please                      |
| Scheduled task      | `schedule`, plus `workflow_dispatch`         | one job                                              | Dependency review and audit                    |
| Security scanning   | `pull_request` and a weekly `schedule`       | dependency review, code scanning, image or file scan | Security scanning                              |
| Docker              | `push` to main and tags                      | build on pull requests, push on main and tags        | Docker build and push                          |
| End-to-end tests    | `pull_request`, `push`, daily `schedule`     | build, run, upload the report on failure             | Playwright                                     |
| Monorepo            | `pull_request` and `push`                    | a change-detection job, then one job per package     | Monorepo CI with path filters                  |

## Caching

Use the cache of the setup action when it has one: `cache: npm` (or `yarn`, `pnpm`) in `actions/setup-node`, `cache: pip` (or `poetry`, `pipenv`) in `actions/setup-python`, and the default cache of `actions/setup-go`. For Rust, use `actions/cache` with a key built from `hashFiles('**/Cargo.lock')`. For Docker, use `cache-from: type=gha` and `cache-to: type=gha,mode=max`.

## Matrix patterns

```yaml
# Several operating systems
strategy:
  fail-fast: false
  matrix:
    os: [ubuntu-latest, macos-latest, windows-latest]
runs-on: ${{ matrix.os }}

# Exclude one combination
strategy:
  matrix:
    os: [ubuntu-latest, windows-latest]
    node-version: [lts/-1, lts/*]
    exclude:
      - os: windows-latest
        node-version: lts/-1
```

## Cron reference

The time zone is UTC.

| Schedule               | Cron          |
|------------------------|---------------|
| Every hour             | `0 * * * *`   |
| Every day at midnight  | `0 0 * * *`   |
| Weekdays at 09:00      | `0 9 * * 1-5` |
| Every Sunday           | `0 0 * * 0`   |
| First day of the month | `0 0 1 * *`   |

A scheduled workflow also needs `workflow_dispatch`, so that someone can start it by hand.

## 6. Validate the file

Run `actionlint` on the new file. It checks the syntax, the expressions, the context availability and the script-injection rule, and it checks the shell scripts when `shellcheck` is installed:

```bash
actionlint .github/workflows/<name>.yml
```

Fix every finding. If `actionlint` is not installed, say that the file was not validated. Do not start a real workflow run to test the file, because a run uses the Actions quota of the account. State plainly that the workflow was validated statically and was not executed.

## 7. Report

After the file is written, report:

1. What the workflow does, in one paragraph.
2. The secrets and variables to create under Settings, Secrets and variables, with each name.
3. The repository permissions or settings that the workflow needs, such as an environment, a trusted publisher or a branch protection rule.
4. How to trigger the workflow: a push, a pull request or a manual dispatch.
5. The result of `actionlint`, and a note that the workflow did not run.
