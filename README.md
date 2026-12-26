# cli-tweaks

[Türkçe](README.tr.md)

A collection of hooks and skills for Factory Droid and Claude Code that add planning automation, persistent memory, smart commits, and more. Drop them into your home directory and they work out of the box. The two platforms share the same behavior, mirrored under `factory/` and `claude/`, diverging only where a platform contract requires it.

## What's Included

### Hooks

| Hook             | Event                         | Description                                                                                                                                                                                                                                                                                                                                                                          |
|------------------|-------------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `git-protect.py` | PreToolUse (Bash, Write/Edit) | Keeps a path listed in the global gitignore out of git: `git add` even with `--force`, an operand it cannot prove safe (`.`, `-A`, a glob, a directory, a variable), `git update-index --add`, `git -c core.excludesfile=`, `git commit`/`git mv` on a protected path, a Bash, Write or Edit change to `~/.gitignore_global`, and a Bash write of a `!` negation into a `.gitignore` |

### Skills

| Skill                          | Command                         | Description                                                                                                                                                      |
|--------------------------------|---------------------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `commit`                       | `/commit`                       | Conventional commits with repo style mimicry, smart staging, git safety protocol                                                                                 |
| `task-plan`                    | `/task-plan`                    | PRD breakdown into features with autonomous execution and checkpointing                                                                                          |
| `bug-report`                   | `/bug-report`                   | General bug analysis plus focused audit subcommands writing to BUG-REPORT.md                                                                                     |
| `initialize` / `init-claude`   | `/initialize`, `/init-claude`   | Scans the codebase and writes AGENTS.md (Claude Code, `initialize`) or CLAUDE.md (Factory, `init-claude`)                                                        |
| `redate-commits`               | `/redate-commits`               | Rewrites commit dates across a selected range with safe workflow warnings                                                                                        |
| `frontend-design`              | `/frontend-design`              | Frontend code generation with 28-site design system catalog                                                                                                      |
| `version-update-skill-creator` | `/version-update-skill-creator` | Scans project and creates a tailored version-update skill                                                                                                        |
| `draft-to-article`             | `/draft-to-article`             | Format drafts for X Articles, LinkedIn, or Medium/Substack                                                                                                       |
| `ios-uikit`                    | `/ios-uikit`                    | Programmatic UIKit development with 20 reference documents                                                                                                       |
| `ios-simulator`                | `/ios-simulator`                | iOS simulator automation with 22 Node.js scripts for semantic navigation                                                                                         |
| `audit-replay`                 | `/audit-replay`                 | User action tracking, audit event logging, and rrweb session replay                                                                                              |
| `http-cache`                   | `/http-cache`                   | HTTP caching with ETag and Cache-Control header implementation                                                                                                   |
| `add-log`                      | `/add-log`                      | Adds centralized request, audit, and application logging                                                                                                         |
| `goal-prep`                    | `/goal-prep`                    | Converts free-form work into a verifiable `/goal` completion condition                                                                                           |
| `handoff`                      | `/handoff`                      | Writes a measured handoff text so a new session can continue the work without this conversation                                                                  |
| `check-golang`                 | `/check-golang`                 | Runs four Go scans (govulncheck, gosec, golangci-lint, modernize) into a ranked report                                                                           |
| `check-swift`                  | `/check-swift`                  | Runs four Swift scans (dependency-check, semgrep, SwiftLint, swift-format) into a ranked report                                                                  |
| `check-rust`                   | `/check-rust`                   | Runs four Rust scans (cargo-audit, cargo-deny, clippy, edition check) into a ranked report                                                                       |
| `check-js`                     | `/check-js`                     | Runs four JS/TS scans (package audit, semgrep, ESLint, knip) into a ranked report                                                                                |
| `check-php`                    | `/check-php`                    | Runs five PHP scans (composer audit, Progpilot taint, Semgrep, PHPStan, Rector) plus the PHPMD complexity gate into a ranked report                              |
| `check-python`                 | `/check-python`                 | Runs four Python scans (pip-audit, bandit, Semgrep, ruff) plus the ruff pyupgrade tier, the `C901` complexity gate and mypy when configured into a ranked report |
| `check-kotlin`                 | `/check-kotlin`                 | Runs four Kotlin scans (dependency-check, semgrep, detekt, ktlint) plus the detekt complexity gate and an optional Android Lint deep scan into a ranked report   |
| `go-time-int64`                | `/go-time-int64`                | Replaces Go `time.Time` fields in hot structs with `int64` to cut memory and GC pressure                                                                         |
| `pg-fair-queue`                | `/pg-fair-queue`                | Designs a fair multi-tenant Postgres task queue with write-time block-ID round-robin                                                                             |
| `pg-insert-perf`               | `/pg-insert-perf`               | Speeds up Postgres inserts with buffered batches or COPY and a right-sized pool                                                                                  |
| `pg-payload-offload`           | `/pg-payload-offload`           | Offloads cold Postgres payloads to object storage by partition write-and-swap                                                                                    |
| `rust-mem-layout`              | `/rust-mem-layout`              | Shrinks bulk-instantiated Rust structs' footprint and allocation count                                                                                           |
| `release-notes-writer`         | `/release-notes-writer`         | Turns a git range into a user-facing changelog: classifies commits, drops internal noise, rewrites entries                                                       |
| `mermaid-author`               | `/mermaid-author`               | Writes Mermaid diagrams for markdown docs and checks that each block parses: flowchart, sequence, ER, class, state, C4, Gantt, journey                           |
| `seo-audit-fix`                | `/seo-audit-fix`                | Audits and fixes classic and AI search optimization: crawling, sitemap, titles, structured data, hreflang, Core Web Vitals, AI crawler access                    |
| `locale-ready`                 | `/locale-ready`                 | Audits and fixes internationalization: locale file parity, hardcoded UI text, plurals, formatting, right-to-left layout                                          |
| `shell-script-craft`           | `/shell-script-craft`           | Writes, reviews and hardens bash scripts for Linux administration, with 26 tested templates for backups, monitoring, logs, users and services                    |
| `container-craft`              | `/container-craft`              | Audits and fixes Dockerfiles, Compose files and .dockerignore, verified by a real build and a real start                                                         |
| `actions-workflow-writer`      | `/actions-workflow-writer`      | Generates GitHub Actions workflows with SHA-pinned actions, least-privilege permissions and actionlint validation                                                |
| `repo-autopilot`               | `/repo-autopilot`               | Sets up GitHub repository automation: AI review and triage, stale cleanup, comment commands, branch reports and protection                                       |
| `analytics-kit`                | `/analytics-kit`                | Works with Google Analytics 4 in two modes: `admin` changes account and property settings with the Admin API, `report` builds reports with the Data API          |
| `mcp-plugin-wiring`            | `/mcp-plugin-wiring`            | Connects an MCP server to a Claude Code plugin: picks the transport and credential path, writes the config, validates the plugin, checks the tool names          |
| `plugin-hook-wiring`           | `/plugin-hook-wiring`           | Adds hooks to a Claude Code plugin: picks the event and handler type, writes the config and script, validates the plugin, proves a blocking hook live            |
| `rust-port-kit`                | `/rust-port-kit`                | Ports a legacy program to a safe Rust crate: baseline, blueprint, parity proof against the legacy binary, optional PGO test, measured-only report                |
| `project-architect`            | `/project-architect`            | Documentation-first planning: SPECIFICATION, IMPLEMENTATION, TASKS, BRANDING and a single-shot PROMPT                                                            |
| `x-post-optimizer`             | `/x-post-optimizer`             | Writes, reviews and improves X posts for reach, plans posting and finds why an X account does not grow                                                           |
| `fxtwitter-reader`             | `/fxtwitter-reader`             | Reads public X posts, threads, X Articles and profiles through the FxTwitter API, with no login or API key                                                       |

#### `bug-report` audit subcommands

**Workflow**

| Subcommand | Command           | Description                                                       |
|------------|-------------------|-------------------------------------------------------------------|
| `fix`      | `/bug-report fix` | Disciplined single-bug fix workflow with commit and report update |

**General audits**

| Subcommand            | Command                           | Description                                                     |
|-----------------------|-----------------------------------|-----------------------------------------------------------------|
| `api-audit`           | `/bug-report api-audit`           | API performance, resilience, contract, and lifecycle audit      |
| `cache-audit`         | `/bug-report cache-audit`         | Caching strategy, consistency, and Redis/security audit         |
| `disaster-recovery`   | `/bug-report disaster-recovery`   | Disaster recovery and business continuity readiness audit       |
| `error-review`        | `/bug-report error-review`        | Error message quality, disclosure, and fallback-state audit     |
| `feature-flags-audit` | `/bug-report feature-flags-audit` | Feature flag hygiene, rollout safety, and experimentation audit |
| `observability-audit` | `/bug-report observability-audit` | Logging, metrics, tracing, and debugging-readiness audit        |
| `queue-audit`         | `/bug-report queue-audit`         | Queue, worker, retry, and DLQ resilience audit                  |
| `tech-debt`           | `/bug-report tech-debt`           | Technical debt, dead code detection, and test quality audit     |
| `tenant-isolation`    | `/bug-report tenant-isolation`    | Multi-tenant isolation and cross-tenant leakage audit           |
| `ai-code-audit`       | `/bug-report ai-code-audit`       | AI-generated code detection, security, and quality audit        |

**Security audits (checklist-based)**

| Subcommand             | Command                            | Description                                                                        |
|------------------------|------------------------------------|------------------------------------------------------------------------------------|
| `integration-security` | `/bug-report integration-security` | Third-party integration, webhook, OAuth, and SSRF audit                            |
| `serialization-audit`  | `/bug-report serialization-audit`  | Serialization, parsing, XXE, and data transformation security audit                |
| `session-audit`        | `/bug-report session-audit`        | Session lifecycle, JWT vulnerability detection, cookies, and CSRF audit            |
| `upload-security`      | `/bug-report upload-security`      | File upload validation, storage, media processing, and download security audit     |
| `business-logic`       | `/bug-report business-logic`       | Business logic flaws, workflow bypass, race conditions, and payment security audit |

**Security scans (three-phase: recon, batched verify, merge)**

| Subcommand             | Command                            | Description                                                      |
|------------------------|------------------------------------|------------------------------------------------------------------|
| `security-sweep`       | `/bug-report security-sweep`       | Run all 28 security scans with a rolling 2-worker pool           |
| `sec-recon`            | `/bug-report sec-recon`            | Codebase architecture and security posture reconnaissance        |
| `access-control`       | `/bug-report access-control`       | IDOR and missing authentication/authorization detection          |
| `sqli`                 | `/bug-report sqli`                 | SQL injection detection                                          |
| `xss`                  | `/bug-report xss`                  | Cross-site scripting detection                                   |
| `rce`                  | `/bug-report rce`                  | Remote code execution and command injection detection            |
| `ssrf`                 | `/bug-report ssrf`                 | Server-side request forgery detection                            |
| `ssti`                 | `/bug-report ssti`                 | Server-side template injection detection                         |
| `path-traversal`       | `/bug-report path-traversal`       | Path traversal and directory traversal detection                 |
| `graphql`              | `/bug-report graphql`              | GraphQL injection and abuse detection                            |
| `hardcoded-secrets`    | `/bug-report hardcoded-secrets`    | Hardcoded API key, token, and password detection                 |
| `cors`                 | `/bug-report cors`                 | CORS misconfiguration and cross-origin attack detection          |
| `open-redirect`        | `/bug-report open-redirect`        | Open redirect and URL manipulation detection                     |
| `nosqli`               | `/bug-report nosqli`               | NoSQL injection (MongoDB, Redis, Elasticsearch) detection        |
| `dependency-audit`     | `/bug-report dependency-audit`     | Supply chain security, CVE, and typosquatting audit              |
| `data-exposure`        | `/bug-report data-exposure`        | Sensitive data exposure in logs, errors, and APIs                |
| `crypto`               | `/bug-report crypto`               | Cryptography weakness detection (weak algorithms, keys)          |
| `ci-cd`                | `/bug-report ci-cd`                | CI/CD pipeline security (GitHub Actions, GitLab CI)              |
| `docker`               | `/bug-report docker`               | Container security (Dockerfile, docker-compose)                  |
| `rate-limiting`        | `/bug-report rate-limiting`        | Rate limiting and brute force protection audit                   |
| `websocket`            | `/bug-report websocket`            | WebSocket security (origin, auth, message injection)             |
| `header-injection`     | `/bug-report header-injection`     | HTTP header injection and CRLF detection                         |
| `clickjacking`         | `/bug-report clickjacking`         | Clickjacking protection (X-Frame-Options, CSP)                   |
| `mass-assignment`      | `/bug-report mass-assignment`      | Mass assignment and parameter pollution detection                |
| `ldap`                 | `/bug-report ldap`                 | LDAP injection in search filters and DN construction             |
| `privilege-escalation` | `/bug-report privilege-escalation` | Role elevation, forged role claims, unguarded admin routes       |
| `race-condition`       | `/bug-report race-condition`       | Race condition and TOCTOU detection on shared state              |
| `iac`                  | `/bug-report iac`                  | Terraform, Kubernetes, Helm, and cloud template misconfiguration |
| `local-ipc`            | `/bug-report local-ipc`            | Desktop and mobile IPC, webview bridge, and deep link security   |

## Directory Structure

```
cli-tweaks/
  factory/           <-- Factory Droid (copy to ~/.factory/)
    hooks/
    skills/
    settings.json.example
  claude/            <-- Claude Code (copy to ~/.claude/)
    hooks/
    skills/
    settings.json.example
  tests/git-protect/        <-- Behavior suites for git-protect.py
  Makefile                  <-- make test, make lint
```

## Installation

### Quick Install (degit)

No need to clone the entire repo. [degit](https://github.com/Rich-Harris/degit) copies only the files you need.

**Fresh install** (no existing config):

```bash
# Factory Droid
npx degit KilimcininKorOglu/cli-tweaks/factory ~/.factory

# Claude Code
npx degit KilimcininKorOglu/cli-tweaks/claude ~/.claude
```

**Merge with existing setup**:

```bash
# Factory Droid
npx degit KilimcininKorOglu/cli-tweaks/factory/hooks /tmp/cli-tweaks-hooks
npx degit KilimcininKorOglu/cli-tweaks/factory/skills /tmp/cli-tweaks-skills
cp -r /tmp/cli-tweaks-hooks/* ~/.factory/hooks/
cp -r /tmp/cli-tweaks-skills/* ~/.factory/skills/
rm -rf /tmp/cli-tweaks-hooks /tmp/cli-tweaks-skills

# Claude Code
npx degit KilimcininKorOglu/cli-tweaks/claude/hooks /tmp/cli-tweaks-hooks
npx degit KilimcininKorOglu/cli-tweaks/claude/skills /tmp/cli-tweaks-skills
cp -r /tmp/cli-tweaks-hooks/* ~/.claude/hooks/
cp -r /tmp/cli-tweaks-skills/* ~/.claude/skills/
rm -rf /tmp/cli-tweaks-hooks /tmp/cli-tweaks-skills
```

### Alternative: git clone

```bash
git clone https://github.com/KilimcininKorOglu/cli-tweaks.git
cd cli-tweaks

# Factory Droid
cp -r factory/hooks/* ~/.factory/hooks/
cp -r factory/skills/* ~/.factory/skills/

# Claude Code
cp -r claude/hooks/* ~/.claude/hooks/
cp -r claude/skills/* ~/.claude/skills/
```

### Hook Registration

After copying the files, register hooks by merging the hook definitions into your `settings.json`:

| Platform      | Source                          | Target                     |
|---------------|---------------------------------|----------------------------|
| Factory Droid | `factory/settings.json.example` | `~/.factory/settings.json` |
| Claude Code   | `claude/settings.json.example`  | `~/.claude/settings.json`  |

Copy the `hooks` section from the example file into your existing settings, or use the example as a starting point.

### Selective Install

Pick only what you need. Examples below use `factory/`; replace with `claude/` for Claude Code.

```bash
# Just the gitignore guard
cp factory/hooks/git-protect.py ~/.factory/hooks/

# Just the commit skill
cp -r factory/skills/commit ~/.factory/skills/
```

Then add the corresponding hook entries to your `settings.json`.

## How It Works

### Commit Skill

The `/commit` skill gathers full git context before committing (status, diff, branch, recent log), matches your repository's existing commit style, enforces a git safety protocol, and supports flags like `--amend`, `--wip`, `--push`, and `--all`.

### Turning Off the Gitignore Guard

`git-protect.py` is on by default. Set `hookProtectGitignore` to `false` in your `settings.json` to turn it off:

```json
{
  "hookProtectGitignore": false
}
```

A missing key leaves the hook on. Any value other than JSON `true` or `false` also leaves it on and is reported on stderr.

## Requirements

- Python 3.9+ (Factory Droid and Claude Code hooks)
- [lizard](https://github.com/terryyin/lizard), only for `make test` and `make lint`

## Development

`make test` checks the complexity limit, compiles every hook and runs the `git-protect.py` behavior suites against both the Claude and the Factory copy. Each suite runs in a throwaway home directory with its own global gitignore and git config, so your own settings never affect the result.

| Command                                                                     | What it does                                                  |
|-----------------------------------------------------------------------------|---------------------------------------------------------------|
| `make test`                                                                 | Runs `make lint`, then compiles the hooks and runs all suites |
| `make lint`                                                                 | Fails when a function has a cyclomatic complexity above 10    |
| `python3 -I tests/git-protect/test_fix.py claude/hooks/git-protect.py`      | Runs one suite against one hook copy                          |
| `python3 -I tests/git-protect/test_fix.py claude/hooks/git-protect.py case` | Runs one group of `test_fix.py`                               |

The suites are `read_probe.py`, `test_fix.py` (groups `case`, `dironly`, `negation`, `symlink` and `timeout`) and `test_anchor.py`.

## Platform Differences

| Feature                 | Factory Droid    | Claude Code       |
|-------------------------|------------------|-------------------|
| Global config dir       | `~/.factory/`    | `~/.claude/`      |
| Shared data dir         | `~/.cli-tweaks/` | `~/.cli-tweaks/`  |
| Hook config file        | `settings.json`  | `settings.json`   |
| Hook runtime            | Python shell     | Python shell      |
| Plan mode exit event    | `ExitSpecMode`   | `ExitPlanMode`    |
| User question tool      | `AskUser`        | `AskUserQuestion` |
| Re-injection target     | `AGENTS.md`      | `CLAUDE.md`       |
| Skill invocation prefix | `/`              | `/`               |

## License

MIT

The `project-architect` skill is third-party work by ersin ([ersinkoc/project-architect](https://github.com/ersinkoc/project-architect)), distributed under its own MIT license. The full notice ships with the skill as `project-architect/LICENSE.txt`.
