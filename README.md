# cli-tweaks

[Türkçe](README.tr.md)

cli-tweaks is a plugin with 43 skills for AI coding agents. The skills find bugs and security issues, check code in seven languages, tune databases, build web and mobile interfaces, set up CI, and write documentation.

The plugin runs in Claude Code, OpenAI Codex, OpenCode, Google Antigravity, Devin, Droid, Grok, Pi and WrongStack.

- [Installation](#installation)
- [Usage](#usage)
- [Skills](#skills)
- [bug-report subcommands](#bug-report-subcommands)
- [Requirements and data](#requirements-and-data)
- [Support](#support)
- [License](#license)

## Installation

### Claude Code

Run these commands in Claude Code:

```
/plugin marketplace add KilimcininKorOglu/cli-tweaks
/plugin install cli-tweaks@cli-tweaks
```

**Update:** Auto-update is off by default. To turn it on, run `/plugin`, open **Marketplaces**, select `cli-tweaks` and turn on auto-update. To update by hand, run these commands in a terminal, then `/reload-plugins` in Claude Code:

```bash
claude plugin marketplace update cli-tweaks
claude plugin update cli-tweaks@cli-tweaks
```

**Cloud sessions:** Cloud sessions load the plugins of your claude.ai account. Open [claude.ai/customize/plugins](https://claude.ai/customize/plugins), select **Add > Add marketplace**, enter `KilimcininKorOglu/cli-tweaks` and add the `cli-tweaks` plugin. Auto-update is on there. Claude Code on your machine also loads the plugin when you use the same account.

### Codex

Run these commands in a terminal, then start a new session:

```bash
codex plugin marketplace add KilimcininKorOglu/cli-tweaks
codex plugin add cli-tweaks@cli-tweaks
```

**Update:** `codex plugin marketplace upgrade cli-tweaks`

**Remove:** `codex plugin remove cli-tweaks@cli-tweaks`

### OpenCode

Run this command in a terminal. The `#opencode` part is required.

```bash
opencode plugin add 'github:KilimcininKorOglu/cli-tweaks#opencode'
```

**Update:** OpenCode updates the plugin at startup and every 24 hours. To update at once, run `opencode plugin update`.

**Remove:** `opencode plugin remove 'github:KilimcininKorOglu/cli-tweaks#opencode'`

### Antigravity

Run this command in a terminal, then start a new conversation. One installation serves both the CLI and the desktop app.

```bash
agy plugin install https://github.com/KilimcininKorOglu/cli-tweaks
```

**Update:** Run the same command again. It replaces the installed copy.

**Remove:** `agy plugin uninstall cli-tweaks`

### Other agents

Run the WrongStack commands inside a WrongStack session, and the others in a terminal.

| Agent      | Install                                                                                                                           | Update                                                                                         |
|------------|-----------------------------------------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------------------------|
| Devin      | `devin plugins install KilimcininKorOglu/cli-tweaks`                                                                              | `devin plugins update cli-tweaks`                                                              |
| Droid      | `droid plugin marketplace add https://github.com/KilimcininKorOglu/cli-tweaks`, then `droid plugin install cli-tweaks@cli-tweaks` | `droid plugin marketplace update cli-tweaks`, then `droid plugin update cli-tweaks@cli-tweaks` |
| Grok       | `grok plugin install KilimcininKorOglu/cli-tweaks`                                                                                | `grok plugin update cli-tweaks`                                                                |
| Pi         | `pi install git:github.com/KilimcininKorOglu/cli-tweaks`                                                                          | `pi update git:github.com/KilimcininKorOglu/cli-tweaks`                                        |
| WrongStack | `/skill-install KilimcininKorOglu/cli-tweaks --global`                                                                            | `/skill-update --global`                                                                       |

### Single skills

To use only some skills in Claude Code, copy them instead of installing the plugin. Do not combine both methods, because each copied skill then loads twice.

```bash
git clone https://github.com/KilimcininKorOglu/cli-tweaks.git
mkdir -p ~/.claude/skills
cp -r cli-tweaks/skills/bug-report ~/.claude/skills/
```

## Usage

Call a skill by its name with the plugin prefix:

| Agent                    | Example                  |
|--------------------------|--------------------------|
| Claude Code, Antigravity | `/cli-tweaks:bug-report` |
| Codex                    | `$cli-tweaks:bug-report` |
| OpenCode                 | `@cli-tweaks:bug-report` |
| Copied single skill      | `/bug-report`            |

Write the arguments after the name:

```
/cli-tweaks:check-golang fix
/cli-tweaks:bug-report security-sweep
/cli-tweaks:mermaid-author sequence the login flow of this project
```

**Scan and fix:** Many skills have a `scan` mode and a `fix` mode. `scan` only reports, and `fix` changes your files. The `check-*` skills scan by default and ask for confirmation before they apply a fix.

**Automatic start:** Most skills run only when you call them, because they install tools, write many files or change a remote service. The agent can also start these 17 skills when your request needs them: `ask-gemini`, `container-craft`, `fxtwitter-reader`, `go-time-int64`, `handoff`, `http-cache`, `locale-ready`, `mermaid-author`, `pg-fair-queue`, `pg-insert-perf`, `pg-payload-offload`, `release-notes-writer`, `rust-mem-layout`, `seo-audit-fix`, `shell-script-craft`, `threejs-studio` and `x-post-optimizer`.

## Skills

### Planning

| Skill        | What it does                                                                         |
|--------------|--------------------------------------------------------------------------------------|
| `task-plan`  | Splits a PRD or specification into features and tasks, and runs them in order        |
| `goal-prep`  | Turns a free-form request into a verifiable Claude Code `/goal` condition            |
| `handoff`    | Writes a handoff text so that a new session can continue the work                    |
| `initialize` | Scans the codebase and writes `AGENTS.md`, the shared instruction file for AI agents |

### Code checks

| Skill          | What it does                                                                         |
|----------------|--------------------------------------------------------------------------------------|
| `bug-report`   | Finds bugs, security issues and technical debt, and writes them to `BUG-REPORT.md`   |
| `check-golang` | Go: govulncheck, gosec, golangci-lint, modernize, gocyclo                            |
| `check-js`     | JavaScript and TypeScript: package audit, Semgrep, ESLint, knip                      |
| `check-kotlin` | Kotlin with Gradle: dependency-check, Semgrep, detekt, ktlint, optional Android Lint |
| `check-php`    | PHP: composer audit, Progpilot, Semgrep, PHPStan, Rector, PHPMD                      |
| `check-python` | Python: pip-audit, bandit, Semgrep, ruff, and mypy when the project configures it    |
| `check-rust`   | Rust: cargo-audit, cargo-deny, clippy, edition check, lizard                         |
| `check-swift`  | Swift: dependency-check, Semgrep, SwiftLint, swift-format                            |

Each `check-*` skill installs the missing tools, then merges all results into one ranked report with fix guidance.

### Performance and data

| Skill                | What it does                                                                         |
|----------------------|--------------------------------------------------------------------------------------|
| `go-time-int64`      | Finds Go `time.Time` fields that waste memory, and converts them to `int64`          |
| `rust-mem-layout`    | Reduces the memory of Rust data structures that a program holds in bulk              |
| `rust-port-kit`      | Ports a legacy program to Rust and proves that the output matches the original       |
| `pg-fair-queue`      | Finds slow or unfair Postgres task queues, and applies a design fair to every tenant |
| `pg-insert-perf`     | Finds slow Postgres write paths, and speeds them up with batch inserts or COPY       |
| `pg-payload-offload` | Finds large, rarely read Postgres payloads, and moves them to S3                     |

### Web and mobile

| Skill             | What it does                                                                              |
|-------------------|-------------------------------------------------------------------------------------------|
| `frontend-design` | Builds web interfaces from a catalog of 28 design systems, a URL or your codebase         |
| `retro-web-2000`  | Builds web interfaces in the style of early 2000s portals, with a light and a dark theme  |
| `threejs-studio`  | Builds three.js scenes, videos and browser games, and checks them on real frames          |
| `seo-audit-fix`   | Audits and fixes a site for web search and AI answers                                     |
| `locale-ready`    | Finds missing translations and hardcoded text, and fixes them                             |
| `http-cache`      | Audits HTTP caching, and adds ETag, Cache-Control and 304 responses                       |
| `analytics-kit`   | Manages Google Analytics 4 settings and builds reports                                    |
| `add-log`         | Adds central request, audit and application logs                                          |
| `audit-replay`    | Tracks user actions in an audit log and adds rrweb session replay                         |
| `ios-uikit`       | Builds and reviews programmatic UIKit interfaces                                          |
| `ios-simulator`   | Drives the iOS simulator with scripts: navigation, builds, tests and accessibility audits |

### Git, CI and servers

| Skill                          | What it does                                                                     |
|--------------------------------|----------------------------------------------------------------------------------|
| `actions-workflow-writer`      | Writes GitHub Actions workflows with pinned actions, and validates them          |
| `repo-autopilot`               | Sets up AI review, issue triage, stale cleanup and branch protection on GitHub   |
| `redate-commits`               | Rewrites the commit dates of a git history across a date range                   |
| `version-update-skill-creator` | Creates a version update skill for your project                                  |
| `container-craft`              | Audits and fixes Dockerfiles and Compose files, and proves each fix with a build |
| `shell-script-craft`           | Writes and reviews bash scripts for Linux servers, with tested templates         |

### Writing and research

| Skill                  | What it does                                                       |
|------------------------|--------------------------------------------------------------------|
| `release-notes-writer` | Turns the commits of a git range into release notes for users      |
| `mermaid-author`       | Writes Mermaid diagrams and checks that they parse                 |
| `draft-to-article`     | Turns a draft into an article for X, LinkedIn, Medium or Substack  |
| `x-post-optimizer`     | Writes and improves X posts for reach                              |
| `fxtwitter-reader`     | Reads public X posts, threads and profiles without a login         |
| `ask-gemini`           | Asks Gemini a question, lets it hear or see a file, or has it draw |

### Claude Code plugins

| Skill                | What it does                                                       |
|----------------------|--------------------------------------------------------------------|
| `mcp-plugin-wiring`  | Connects an MCP server to a plugin and validates the configuration |
| `plugin-hook-wiring` | Adds hooks to a plugin and proves them in a real session           |

## bug-report subcommands

Choose how much `bug-report` scans:

| Command                                 | What it runs                                  |
|-----------------------------------------|-----------------------------------------------|
| `/cli-tweaks:bug-report`                | The full audit                                |
| `/cli-tweaks:bug-report security-sweep` | The security scans only                       |
| `/cli-tweaks:bug-report sqli`           | One subcommand from the table below           |
| `/cli-tweaks:bug-report fix`            | Fixes the bugs in the report, one commit each |

The full audit and `security-sweep` skip the scans whose subject the project does not have, such as `graphql` in a project without GraphQL. `BUG-REPORT.md` lists each skipped scan with its reason. Add `--all` to run every scan.

`fix` applies most fixes directly. It asks you to approve a plan only when a fix deletes data, changes the architecture or needs a design decision, and it leaves those bugs for the end.

| Purpose                 | Subcommands                                                                                                                                                                    |
|-------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Reliability and quality | `api-audit`, `cache-audit`, `disaster-recovery`, `error-review`, `feature-flags-audit`, `observability-audit`, `queue-audit`, `tech-debt`, `tenant-isolation`, `ai-code-audit` |
| Security audits         | `integration-security`, `serialization-audit`, `session-audit`, `upload-security`, `business-logic`                                                                            |
| Injection               | `sqli`, `nosqli`, `xss`, `rce`, `ssrf`, `ssti`, `ldap`, `graphql`, `header-injection`, `path-traversal`                                                                        |
| Access and data         | `access-control`, `privilege-escalation`, `mass-assignment`, `race-condition`, `rate-limiting`, `hardcoded-secrets`, `data-exposure`, `crypto`                                 |
| Browser and clients     | `cors`, `clickjacking`, `open-redirect`, `websocket`, `local-ipc`                                                                                                              |
| Infrastructure          | `sec-recon`, `dependency-audit`, `ci-cd`, `docker`, `iac`                                                                                                                      |

## Requirements and data

The plugin itself needs only one of the agents above. Some skills need more:

- `check-js`, `check-kotlin` and `check-swift` use Homebrew to install missing tools.
- `ios-simulator` needs macOS with Xcode.
- `threejs-studio` needs Node.js and Chrome or Edge. It asks before each download.
- `ask-gemini` needs the Antigravity CLI. It sends your question and the file to Google.
- `fxtwitter-reader` reads posts through the public FxTwitter API.
- `analytics-kit` needs access to your Google Analytics 4 property.

## Support

Report a problem or suggest a skill in [GitHub Issues](https://github.com/KilimcininKorOglu/cli-tweaks/issues).

## License

[MIT](LICENSE). `threejs-studio` is based on another MIT project and carries its own [license text](skills/threejs-studio/LICENSE.txt).
