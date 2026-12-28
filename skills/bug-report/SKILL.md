---
name: bug-report
description: >
  Audits a codebase for bugs, security flaws and technical debt through focused
  subcommands and writes the findings to BUG-REPORT.md. It runs a full audit,
  one subcommand, or the security-only sweep, and its `fix` mode repairs
  reported bugs one at a time.
license: MIT
metadata:
  author: KilimcininKorOglu
  version: "1.0.0"
  category: code-quality
argument-hint: "[<subcommand> | [security-sweep] [--all] | fix [BUG-<id> | <description>]]"
disable-model-invocation: true
---

# Bug Analysis & Audit

## What To Do Right Now

Parse the user's command and follow exactly ONE of these three paths:

### Path A: Subcommand provided (`/bug-report <name>`)

If the user provided an argument that matches a subcommand from the reference
table at the bottom of this file:

1. Read the full content of `subcommands/<name>.md` using the Read tool.
2. Execute the instructions in that file as your complete workflow.
3. STOP. Do not continue reading this file. The subcommand file is your workflow.

Exceptions: `security-sweep` is Path B below, and `--all` alone is Path C. Neither is a subcommand file. A
subcommand that the user names always runs, whatever its `applies_when` field says.

### Path B: Security sweep (`/bug-report security-sweep [--all]`)

If the argument is `security-sweep`, jump to the **Security Sweep Orchestration** section below.

### Path C: Full audit (`/bug-report [--all]` with no subcommand)

Run every audit subcommand that applies to the project, using a rolling worker pool with at most 2 concurrent workers.
This is the comprehensive mode: it covers the general audits and the security scans, and the **Scan Selection** section
leaves out the scans whose subject the project does not have. Start up to two workers initially, then launch the next
pending worker immediately whenever one finishes. `fix` is NOT an audit (it remediates already-reported bugs), so it is
never part of this run.

Jump to the **Full Audit Orchestration** section below.

---

## Scan Selection

The full audit and the security sweep run this step after `sec-recon` and before the first worker. Do it yourself, not
in a worker.

With `--all`, select every scan, delete an existing `## Skipped Scans` section from `BUG-REPORT.md`, and go on to the
workers. Without it:

1. Read the `applies_when` line of every subcommand in the worker tables of this run with one search, for example
   `grep -n '^applies_when:' <skill directory>/subcommands/*.md`. The path is relative to the directory that holds this
   file, and the command needs the absolute path. The field names the subject that the scan needs.
2. A scan whose field starts with "any source code" applies to every project. Select it.
3. For each other scan, read its row in the `### Scan Subjects` table that `sec-recon` wrote. Select the scan when the
   status is `present` or `unclear`, or when the rest of the architecture section names the subject.
4. An `absent` row is a claim, not a proof. Check each `absent` scan and each scan without a row in the repository with
   your own search, and add words that the row does not list. Scans can share one command.
   - For a subject that is a file, list the matching file names, hidden files and folders included.
   - For any other subject, search the dependency manifests, the configuration files and the code, without case, for the
     library names, functions and keywords of the subject in the languages of this project.
   - Leave out `BUG-REPORT.md`, `.git`, installed dependencies and build output. Do not limit the number of results.
5. Skip a scan only when both `sec-recon` and your search show that the subject is absent. Open a hit before you dismiss
   it: only a word with another meaning, such as `channel` in a text about television, is no hit. A call that the
   subject names is a hit also when its arguments are constant or look safe, because the scan judges that, not you.
6. Select the scan in every other case: a real hit, an unclear hit, a failed search, a missing `applies_when` field, or
   any doubt. A needless scan costs tokens, a wrong skip hides a vulnerability.

`sqli`, `xss`, `access-control`, `rce`, `crypto` and the other scans with a broad subject follow the same rule. Skip one
only when the whole subject is absent, for example `sqli` in a project without any database, never because the code
looks safe.

Write the skipped scans to a `## Skipped Scans` section between `## System Architecture` and `## Findings`. Replace an
existing section. A skipped scan is no finding, so it gets no BUG ID and no completion marker. When nothing was skipped,
delete the section.

```markdown
## Skipped Scans

_Selected [N] of [M] scans on YYYY-MM-DD. Run `/bug-report --all` to run every scan, or `/bug-report <subcommand>` for one._

| Scan   | Reason                                        | Searched for                |
|--------|-----------------------------------------------|-----------------------------|
| `ldap` | No LDAP library, filter or URL in the project | `ldap`, `DirContext`, `(&(` |
```

Tell the user in one line how many scans run and which ones are skipped, then start the workers without a question.

---

## Full Audit Orchestration

This runs when `/bug-report` is called with no subcommand. Launches the selected
subcommands through a rolling 2-worker pool for comprehensive repository analysis.

**Resume support:** Before launching each worker, read `BUG-REPORT.md` and
check for its completion marker (`<!-- scan:SUBCOMMAND completed -->`). Skip
that worker if the marker exists.

**Execution order:**

1. Run `sec-recon` first (inline, not as a worker) to establish codebase context.
   This writes the architecture summary to the `## System Architecture` section
   of `BUG-REPORT.md` (not a numbered BUG entry).

2. Do the **Scan Selection** step above for the workers of both tables below.

3. Launch the selected subcommands through a rolling worker pool with at most 2 concurrent workers. Start up to 2 workers initially, preserve the original worker order, and launch the next pending worker immediately whenever one finishes. Skip any worker whose completion marker already exists in `BUG-REPORT.md`:

   **Backfill first.** When a worker finishes, launch the next pending worker
   before you verify the finished worker's findings or write to `BUG-REPORT.md`,
   so the pool stays at 2 while you do that work. A worker whose result you hold
   has freed its slot. If two workers finish together, fill both slots first. Do
   not end a turn with a free slot while pending workers remain.

   **General audit workers:**

   | Worker    | Subcommand file                       | Completion marker                              |
   |-----------|---------------------------------------|------------------------------------------------|
   | Worker 1  | `subcommands/api-audit.md`            | `<!-- scan:api-audit completed -->`            |
   | Worker 2  | `subcommands/cache-audit.md`          | `<!-- scan:cache-audit completed -->`          |
   | Worker 3  | `subcommands/disaster-recovery.md`    | `<!-- scan:disaster-recovery completed -->`    |
   | Worker 4  | `subcommands/error-review.md`         | `<!-- scan:error-review completed -->`         |
   | Worker 5  | `subcommands/feature-flags-audit.md`  | `<!-- scan:feature-flags-audit completed -->`  |
   | Worker 6  | `subcommands/integration-security.md` | `<!-- scan:integration-security completed -->` |
   | Worker 7  | `subcommands/observability-audit.md`  | `<!-- scan:observability-audit completed -->`  |
   | Worker 8  | `subcommands/queue-audit.md`          | `<!-- scan:queue-audit completed -->`          |
   | Worker 9  | `subcommands/serialization-audit.md`  | `<!-- scan:serialization-audit completed -->`  |
   | Worker 10 | `subcommands/session-audit.md`        | `<!-- scan:session-audit completed -->`        |
   | Worker 11 | `subcommands/tech-debt.md`            | `<!-- scan:tech-debt completed -->`            |
   | Worker 12 | `subcommands/tenant-isolation.md`     | `<!-- scan:tenant-isolation completed -->`     |
   | Worker 13 | `subcommands/upload-security.md`      | `<!-- scan:upload-security completed -->`      |
   | Worker 14 | `subcommands/ai-code-audit.md`        | `<!-- scan:ai-code-audit completed -->`        |

   **Security scan workers:**

   | Worker    | Subcommand file                       | Completion marker                              |
   |-----------|---------------------------------------|------------------------------------------------|
   | Worker 15 | `subcommands/access-control.md`       | `<!-- scan:access-control completed -->`       |
   | Worker 16 | `subcommands/sqli.md`                 | `<!-- scan:sqli completed -->`                 |
   | Worker 17 | `subcommands/xss.md`                  | `<!-- scan:xss completed -->`                  |
   | Worker 18 | `subcommands/rce.md`                  | `<!-- scan:rce completed -->`                  |
   | Worker 19 | `subcommands/ssrf.md`                 | `<!-- scan:ssrf completed -->`                 |
   | Worker 20 | `subcommands/path-traversal.md`       | `<!-- scan:path-traversal completed -->`       |
   | Worker 21 | `subcommands/ssti.md`                 | `<!-- scan:ssti completed -->`                 |
   | Worker 22 | `subcommands/graphql.md`              | `<!-- scan:graphql completed -->`              |
   | Worker 23 | `subcommands/business-logic.md`       | `<!-- scan:business-logic completed -->`       |
   | Worker 24 | `subcommands/hardcoded-secrets.md`    | `<!-- scan:hardcoded-secrets completed -->`    |
   | Worker 25 | `subcommands/cors.md`                 | `<!-- scan:cors completed -->`                 |
   | Worker 26 | `subcommands/open-redirect.md`        | `<!-- scan:open-redirect completed -->`        |
   | Worker 27 | `subcommands/nosqli.md`               | `<!-- scan:nosqli completed -->`               |
   | Worker 28 | `subcommands/data-exposure.md`        | `<!-- scan:data-exposure completed -->`        |
   | Worker 29 | `subcommands/crypto.md`               | `<!-- scan:crypto completed -->`               |
   | Worker 30 | `subcommands/header-injection.md`     | `<!-- scan:header-injection completed -->`     |
   | Worker 31 | `subcommands/websocket.md`            | `<!-- scan:websocket completed -->`            |
   | Worker 32 | `subcommands/mass-assignment.md`      | `<!-- scan:mass-assignment completed -->`      |
   | Worker 33 | `subcommands/rate-limiting.md`        | `<!-- scan:rate-limiting completed -->`        |
   | Worker 34 | `subcommands/ci-cd.md`                | `<!-- scan:ci-cd completed -->`                |
   | Worker 35 | `subcommands/docker.md`               | `<!-- scan:docker completed -->`               |
   | Worker 36 | `subcommands/clickjacking.md`         | `<!-- scan:clickjacking completed -->`         |
   | Worker 37 | `subcommands/dependency-audit.md`     | `<!-- scan:dependency-audit completed -->`     |
   | Worker 38 | `subcommands/ldap.md`                 | `<!-- scan:ldap completed -->`                 |
   | Worker 39 | `subcommands/privilege-escalation.md` | `<!-- scan:privilege-escalation completed -->` |
   | Worker 40 | `subcommands/race-condition.md`       | `<!-- scan:race-condition completed -->`       |
   | Worker 41 | `subcommands/iac.md`                  | `<!-- scan:iac completed -->`                  |
   | Worker 42 | `subcommands/local-ipc.md`            | `<!-- scan:local-ipc completed -->`            |

4. Each worker prompt must include:
   - The full content of its subcommand file as instructions
   - The repository path to scan
   - The sec-recon architecture summary (from the `## System Architecture`
     section, without its `### Scan Subjects` table) so the worker has codebase
     context instead of re-scanning blind
   - Instruction to write all confirmed findings to `BUG-REPORT.md` using the
     shared format below, continuing the existing ID sequence

5. After all workers complete, read `BUG-REPORT.md` and re-sort all findings by severity (CRITICAL -> HIGH -> MEDIUM -> LOW),
   deduplicating overlapping findings.

6. After re-sorting and deduplication, remove ALL `<!-- scan:SUBCOMMAND completed -->`
   markers from `BUG-REPORT.md` so the user can re-run the full audit at will without
   manually deleting markers first.

**Worker prompt template:**

> You are an auditor. Execute the following audit on the repository at `[repo_path]`.
> Read the full content of the subcommand file below and follow its instructions.
>
> Codebase architecture context from the sec-recon pass (already written to the
> `## System Architecture` section of `BUG-REPORT.md`) -- use it to focus the
> audit instead of re-deriving the stack blind:
> [paste the sec-recon architecture summary here]
>
> Write all confirmed findings to `BUG-REPORT.md` in the repository root.
>
> Finding format:
> ```
> ### BUG-[ID]: [title]
> Severity: CRITICAL | HIGH | MEDIUM | LOW
> Status: NEW
> File: path/to/file:line
> Component: [module]
> Suggested Commit: `[fix: ...]`
>
> Problem: [what's wrong]
>
> Expected: [what should happen]
>
> Root Cause: [why]
>
> Impact: [impact]
>
> Verification: [how confirmed]
>
> ---
> ```
>
> Read existing `BUG-REPORT.md` to continue the ID sequence.
>
> Subcommand instructions:
> [full content of subcommand file]
>
> As your FINAL action, append this exact line on its own at the end of
> `BUG-REPORT.md` so a resumed run can skip this completed scan:
> `[this worker's completion marker from the table above, e.g. <!-- scan:sqli completed -->]`

---

## Security Sweep Orchestration

This section runs for `/bug-report security-sweep`. It runs ONLY the security scan subcommands (not general audits).

**Resume support:** Same as Full Audit: check completion markers before launching.

**Execution order:**

1. Run `sec-recon` first (inline) to establish codebase context.

2. Do the **Scan Selection** step above for the workers of the table below.

3. Launch the selected security scan workers through a rolling worker pool with at most 2 concurrent workers. Start up to 2 workers initially, preserve the original worker order, and launch the next pending worker immediately whenever one finishes:

   Apply the "Backfill first" rule of the Full Audit Orchestration section.

   | Worker    | Subcommand file                       | Completion marker                              |
   |-----------|---------------------------------------|------------------------------------------------|
   | Worker 1  | `subcommands/sqli.md`                 | `<!-- scan:sqli completed -->`                 |
   | Worker 2  | `subcommands/xss.md`                  | `<!-- scan:xss completed -->`                  |
   | Worker 3  | `subcommands/rce.md`                  | `<!-- scan:rce completed -->`                  |
   | Worker 4  | `subcommands/ssrf.md`                 | `<!-- scan:ssrf completed -->`                 |
   | Worker 5  | `subcommands/access-control.md`       | `<!-- scan:access-control completed -->`       |
   | Worker 6  | `subcommands/path-traversal.md`       | `<!-- scan:path-traversal completed -->`       |
   | Worker 7  | `subcommands/ssti.md`                 | `<!-- scan:ssti completed -->`                 |
   | Worker 8  | `subcommands/graphql.md`              | `<!-- scan:graphql completed -->`              |
   | Worker 9  | `subcommands/business-logic.md`       | `<!-- scan:business-logic completed -->`       |
   | Worker 10 | `subcommands/hardcoded-secrets.md`    | `<!-- scan:hardcoded-secrets completed -->`    |
   | Worker 11 | `subcommands/cors.md`                 | `<!-- scan:cors completed -->`                 |
   | Worker 12 | `subcommands/open-redirect.md`        | `<!-- scan:open-redirect completed -->`        |
   | Worker 13 | `subcommands/nosqli.md`               | `<!-- scan:nosqli completed -->`               |
   | Worker 14 | `subcommands/data-exposure.md`        | `<!-- scan:data-exposure completed -->`        |
   | Worker 15 | `subcommands/crypto.md`               | `<!-- scan:crypto completed -->`               |
   | Worker 16 | `subcommands/header-injection.md`     | `<!-- scan:header-injection completed -->`     |
   | Worker 17 | `subcommands/websocket.md`            | `<!-- scan:websocket completed -->`            |
   | Worker 18 | `subcommands/mass-assignment.md`      | `<!-- scan:mass-assignment completed -->`      |
   | Worker 19 | `subcommands/rate-limiting.md`        | `<!-- scan:rate-limiting completed -->`        |
   | Worker 20 | `subcommands/ci-cd.md`                | `<!-- scan:ci-cd completed -->`                |
   | Worker 21 | `subcommands/docker.md`               | `<!-- scan:docker completed -->`               |
   | Worker 22 | `subcommands/clickjacking.md`         | `<!-- scan:clickjacking completed -->`         |
   | Worker 23 | `subcommands/dependency-audit.md`     | `<!-- scan:dependency-audit completed -->`     |
   | Worker 24 | `subcommands/ldap.md`                 | `<!-- scan:ldap completed -->`                 |
   | Worker 25 | `subcommands/privilege-escalation.md` | `<!-- scan:privilege-escalation completed -->` |
   | Worker 26 | `subcommands/race-condition.md`       | `<!-- scan:race-condition completed -->`       |
   | Worker 27 | `subcommands/iac.md`                  | `<!-- scan:iac completed -->`                  |
   | Worker 28 | `subcommands/local-ipc.md`            | `<!-- scan:local-ipc completed -->`            |

4. Use the same worker prompt template from Full Audit above.

5. After all workers complete, re-sort and deduplicate `BUG-REPORT.md`.

6. After re-sorting and deduplication, remove ALL `<!-- scan:SUBCOMMAND completed -->`
   markers from `BUG-REPORT.md` so the user can re-run the security sweep at will
   without manually deleting markers first.

---

## Report Format

Save to `BUG-REPORT.md` in repository root:

```markdown
# Bug Analysis Report - [Repository Name]

Generated: [Current Date]
Last Bug ID: BUG-[XXX]

## Summary

| Severity  | Count |
|-----------|-------|
| Critical  | X     |
| High      | X     |
| Medium    | X     |
| Low       | X     |
| **Total** | **X** |

## System Architecture

[sec-recon output (only if sec-recon was run)]

## Skipped Scans

[Scan Selection output (only if a full audit or security sweep skipped a scan)]

## Findings

[All findings sorted by severity: CRITICAL first, LOW last]
```

## Report Rules

- Zero false positives > completeness: only report verified findings
- ALL findings under single `## Findings` section: no custom grouping headers
- Sorted by severity: CRITICAL, HIGH, MEDIUM, LOW
- Each finding: `### BUG-[ID]` heading, `---` separator between entries
- Suggested Commit BEFORE Problem, wrapped in backticks
- Header fields (Severity, Status, File, Component, Suggested Commit) on consecutive lines: no blank lines between them
- One blank line between Suggested Commit and Problem
- Blank line between each body field (Problem, Expected, Root Cause, Impact, Verification)
- Bug IDs never reset: increment from highest existing ID
- If `bugs.md` or `bug.md` exists, merge and delete old file
- Suggested Commit messages NEVER include bug IDs
- Always write report in English only

---

## Subcommand Reference

| Subcommand             | Description                                                          |
|------------------------|----------------------------------------------------------------------|
| `api-audit`            | API performance, resilience, contract, and lifecycle audit           |
| `cache-audit`          | Caching strategy, consistency, and Redis/security audit              |
| `disaster-recovery`    | Disaster recovery and business continuity readiness audit            |
| `error-review`         | Error message quality, disclosure, and fallback-state audit          |
| `feature-flags-audit`  | Feature flag hygiene, rollout safety, and experimentation audit      |
| `integration-security` | Third-party integration, webhook, and OAuth security audit           |
| `observability-audit`  | Logging, metrics, tracing, and debugging-readiness audit             |
| `queue-audit`          | Queue, worker, retry, and DLQ resilience audit                       |
| `serialization-audit`  | Serialization, parsing, XXE, and data transformation security audit  |
| `session-audit`        | Session lifecycle, JWT vulnerability, cookies, CSRF audit            |
| `tech-debt`            | Technical debt, dead code, and test quality audit                    |
| `tenant-isolation`     | Multi-tenant isolation and cross-tenant leakage audit                |
| `access-control`       | IDOR and missing authentication/authorization detection              |
| `upload-security`      | File upload and media processing security audit                      |
| `ai-code-audit`        | AI-generated code detection, security, and quality audit             |
| `sec-recon`            | Codebase architecture and security posture reconnaissance            |
| `sqli`                 | SQL injection three-phase detection                                  |
| `xss`                  | Cross-site scripting three-phase detection                           |
| `rce`                  | Remote code execution and command injection detection                |
| `ssrf`                 | Server-side request forgery detection                                |
| `path-traversal`       | Path traversal and directory traversal detection                     |
| `ssti`                 | Server-side template injection detection                             |
| `graphql`              | GraphQL injection and abuse detection                                |
| `business-logic`       | Business logic flaw and workflow bypass detection                    |
| `hardcoded-secrets`    | Hardcoded API key, token, and password detection                     |
| `cors`                 | CORS misconfiguration and cross-origin attack detection              |
| `open-redirect`        | Open redirect and URL manipulation detection                         |
| `nosqli`               | NoSQL injection (MongoDB, Redis, Elasticsearch) detection            |
| `dependency-audit`     | Supply chain security, CVE detection, typosquatting audit            |
| `data-exposure`        | Sensitive data exposure in logs, errors, and API responses           |
| `crypto`               | Cryptography weakness detection (weak algorithms, hardcoded keys)    |
| `ci-cd`                | CI/CD pipeline security (GitHub Actions, GitLab CI)                  |
| `docker`               | Container security (Dockerfile, docker-compose)                      |
| `rate-limiting`        | Rate limiting and brute force protection audit                       |
| `websocket`            | WebSocket security (origin validation, auth, message injection)      |
| `header-injection`     | HTTP header injection and CRLF detection                             |
| `clickjacking`         | Clickjacking protection (X-Frame-Options, CSP frame-ancestors)       |
| `mass-assignment`      | Mass assignment and parameter pollution detection                    |
| `fix`                  | Iterative fix across all open bugs: verify, commit each              |
| `ldap`                 | LDAP injection in search filters and DN construction                 |
| `privilege-escalation` | Role elevation, forged role claims, and unguarded admin routes       |
| `race-condition`       | Race condition and TOCTOU detection on shared state                  |
| `iac`                  | Terraform, Kubernetes, Helm, and cloud template misconfiguration     |
| `local-ipc`            | Desktop and mobile local IPC, webview bridge, and deep link security |
