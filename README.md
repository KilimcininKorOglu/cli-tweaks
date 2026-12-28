# cli-tweaks

[Türkçe](README.tr.md)

43 skills for Claude Code, OpenAI Codex, OpenCode and Google Antigravity: planning, code checks, performance, web, mobile, CI and more.

## Claude Code

Run these commands in Claude Code:

```
/plugin marketplace add KilimcininKorOglu/cli-tweaks
/plugin install cli-tweaks@cli-tweaks
```

Then call a skill with the plugin prefix, for example `/cli-tweaks:bug-report`.

### Cloud sessions

Cloud sessions load the plugins of your claude.ai account. Open [claude.ai/customize/plugins](https://claude.ai/customize/plugins), select **Add > Add marketplace**, enter `KilimcininKorOglu/cli-tweaks` and add the `cli-tweaks` plugin. Claude Code on your machine also loads it when you use the same account.

### Updates

Auto-update is off when you add the marketplace in Claude Code, and on when you add it on claude.ai. To turn it on, run `/plugin`, open **Marketplaces**, select `cli-tweaks` and turn on auto-update.

To update by hand, run these commands in a terminal, then `/reload-plugins` in Claude Code:

```bash
claude plugin marketplace update cli-tweaks
claude plugin update cli-tweaks@cli-tweaks
```

### Single skills

To use only some skills, copy them instead of installing the plugin. A copied skill has no prefix: `/bug-report`.

```bash
git clone https://github.com/KilimcininKorOglu/cli-tweaks.git
mkdir -p ~/.claude/skills
cp -r cli-tweaks/skills/bug-report ~/.claude/skills/
```

Do not combine both methods, because each copied skill then loads twice.

## Codex

Run these commands in a terminal:

```bash
codex plugin marketplace add KilimcininKorOglu/cli-tweaks
codex plugin add cli-tweaks@cli-tweaks
```

Start a new session, then call a skill with `$` and the plugin prefix, for example `$cli-tweaks:bug-report`.

To update, run `codex plugin marketplace upgrade cli-tweaks`. To remove the plugin, run `codex plugin remove cli-tweaks@cli-tweaks`.

## OpenCode

Run this command in a terminal:

```bash
opencode plugin add 'github:KilimcininKorOglu/cli-tweaks#opencode'
```

Then mention a skill with `@` and the plugin prefix, for example `@cli-tweaks:bug-report`.

OpenCode updates the plugin by itself at startup and every 24 hours. To update at once, run `opencode plugin update`. To remove the plugin, run `opencode plugin remove 'github:KilimcininKorOglu/cli-tweaks#opencode'`.

## Antigravity

Run this command in a terminal:

```bash
agy plugin install https://github.com/KilimcininKorOglu/cli-tweaks
```

The Antigravity CLI and the desktop app share the plugin folder, so one installation serves both. Start a new conversation, then call a skill with the plugin prefix, for example `/cli-tweaks:bug-report`.

To update, run the same command again. It replaces the installed copy. To remove the plugin, run `agy plugin uninstall cli-tweaks`.

## Other agents

| Agent | Install                                                                                                                           | Update                                      |
|-------|-----------------------------------------------------------------------------------------------------------------------------------|---------------------------------------------|
| Devin | `devin plugins install KilimcininKorOglu/cli-tweaks`                                                                              | `devin plugins update cli-tweaks`           |
| Droid | `droid plugin marketplace add https://github.com/KilimcininKorOglu/cli-tweaks`, then `droid plugin install cli-tweaks@cli-tweaks` | `droid plugin update cli-tweaks@cli-tweaks` |
| Grok  | `grok plugin install KilimcininKorOglu/cli-tweaks`                                                                                | `grok plugin update`                        |
| Pi    | `pi install git:github.com/KilimcininKorOglu/cli-tweaks`                                                                          | `pi update`                                 |

## Skills

### Planning

| Skill        | What it does                                                  |
|--------------|---------------------------------------------------------------|
| `task-plan`  | Splits a PRD into features and implements them step by step   |
| `goal-prep`  | Turns a free-form request into a verifiable `/goal` condition |
| `handoff`    | Writes a handoff text so a new session can continue the work  |
| `initialize` | Scans the codebase and writes `AGENTS.md`                     |

### Code checks

| Skill          | What it does                                                      |
|----------------|-------------------------------------------------------------------|
| `bug-report`   | Finds bugs and security issues and writes them to `BUG-REPORT.md` |
| `check-golang` | Go: govulncheck, gosec, golangci-lint, modernize                  |
| `check-js`     | JavaScript and TypeScript: package audit, Semgrep, ESLint, knip   |
| `check-kotlin` | Kotlin: dependency-check, Semgrep, detekt, ktlint                 |
| `check-php`    | PHP: composer audit, Progpilot, Semgrep, PHPStan, Rector, PHPMD   |
| `check-python` | Python: pip-audit, bandit, Semgrep, ruff, mypy when configured    |
| `check-rust`   | Rust: cargo-audit, cargo-deny, clippy, edition check              |
| `check-swift`  | Swift: dependency-check, Semgrep, SwiftLint, swift-format         |

Each `check-*` skill merges the results into one ranked report.

### Performance and data

| Skill                | What it does                                                       |
|----------------------|--------------------------------------------------------------------|
| `go-time-int64`      | Replaces `time.Time` with `int64` in hot Go structs to save memory |
| `rust-mem-layout`    | Reduces the memory and allocations of Rust structs held in bulk    |
| `rust-port-kit`      | Ports a legacy program to Rust and proves that the output matches  |
| `pg-fair-queue`      | Designs a Postgres task queue that is fair to every tenant         |
| `pg-insert-perf`     | Speeds up Postgres inserts with batches or COPY                    |
| `pg-payload-offload` | Moves large, cold Postgres payloads to object storage              |

### Web and mobile

| Skill             | What it does                                                  |
|-------------------|---------------------------------------------------------------|
| `frontend-design` | Builds web interfaces, with a catalog of 28 design systems    |
| `retro-web-2000`  | Builds web interfaces in the style of early 2000s portals     |
| `threejs-studio`  | Builds three.js scenes, videos and games, checks real frames  |
| `seo-audit-fix`   | Audits and fixes a site for web search and AI answers         |
| `locale-ready`    | Finds missing translations and hardcoded text, and fixes them |
| `http-cache`      | Adds ETag and Cache-Control caching                           |
| `analytics-kit`   | Manages Google Analytics 4 settings and builds reports        |
| `add-log`         | Adds central request, audit and application logs              |
| `audit-replay`    | Tracks user actions and adds rrweb session replay             |
| `ios-uikit`       | Develops programmatic UIKit interfaces                        |
| `ios-simulator`   | Drives the iOS simulator with scripts                         |

### Git, CI and servers

| Skill                          | What it does                                                      |
|--------------------------------|-------------------------------------------------------------------|
| `actions-workflow-writer`      | Writes GitHub Actions workflows with pinned actions               |
| `repo-autopilot`               | Sets up AI review, triage, stale cleanup and branch protection    |
| `redate-commits`               | Rewrites commit dates across a range                              |
| `version-update-skill-creator` | Creates a version update skill for your project                   |
| `container-craft`              | Audits and fixes Dockerfiles and Compose files with a real build  |
| `shell-script-craft`           | Writes and reviews bash scripts for Linux servers, with templates |

### Writing and research

| Skill                  | What it does                                                 |
|------------------------|--------------------------------------------------------------|
| `release-notes-writer` | Turns a git range into a changelog for users                 |
| `mermaid-author`       | Writes Mermaid diagrams and checks that they parse           |
| `draft-to-article`     | Formats a draft for X Articles, LinkedIn, Medium or Substack |
| `x-post-optimizer`     | Writes and improves X posts for reach                        |
| `fxtwitter-reader`     | Reads public X posts and profiles without a login            |
| `ask-gemini`           | Asks Gemini, lets it hear or see a file, or has it draw      |

### Claude Code plugins

| Skill                | What it does                                                |
|----------------------|-------------------------------------------------------------|
| `mcp-plugin-wiring`  | Connects an MCP server to a plugin and validates the config |
| `plugin-hook-wiring` | Adds hooks to a plugin and tests them                       |

## bug-report subcommands

Without a subcommand, `bug-report` runs a general bug analysis. Add a subcommand for a focused check, for example `/cli-tweaks:bug-report sqli`.

The general analysis and `security-sweep` skip the scans whose subject the project does not have, such as `graphql` in a project without GraphQL. They list each skipped scan with its reason in `BUG-REPORT.md`. Add `--all` to run every scan.

| Purpose                 | Subcommands                                                                                                                                                                    |
|-------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Fix reported bugs       | `fix`                                                                                                                                                                          |
| Reliability and quality | `api-audit`, `cache-audit`, `disaster-recovery`, `error-review`, `feature-flags-audit`, `observability-audit`, `queue-audit`, `tech-debt`, `tenant-isolation`, `ai-code-audit` |
| Security audits         | `integration-security`, `serialization-audit`, `session-audit`, `upload-security`, `business-logic`                                                                            |
| All security scans      | `security-sweep`                                                                                                                                                               |
| Injection               | `sqli`, `nosqli`, `xss`, `rce`, `ssrf`, `ssti`, `ldap`, `graphql`, `header-injection`, `path-traversal`                                                                        |
| Access and data         | `access-control`, `privilege-escalation`, `mass-assignment`, `race-condition`, `rate-limiting`, `hardcoded-secrets`, `data-exposure`, `crypto`                                 |
| Browser and clients     | `cors`, `clickjacking`, `open-redirect`, `websocket`, `local-ipc`                                                                                                              |
| Infrastructure          | `sec-recon`, `dependency-audit`, `ci-cd`, `docker`, `iac`                                                                                                                      |

## License

MIT
