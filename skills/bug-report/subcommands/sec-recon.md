---
name: sec-recon
description: "Map the codebase architecture and security posture before deeper scans: stack,
  entry points, authentication model, data stores, and trust boundaries. Writes
  the System Architecture section of BUG-REPORT.md."
---

# Security Reconnaissance

This subcommand maps the codebase architecture and security posture, writing findings directly to `BUG-REPORT.md`. Run this before deeper vulnerability scans for best results.

## Command

```bash
/bug-report sec-recon
```

You are performing the first phase of a security assessment. Your goal is to understand the codebase deeply. You are NOT looking for specific vulnerabilities yet; this is pure reconnaissance.

## How to Explore

Work through these steps in order. Read files, not only search results, and never limit the number of results of a listing or a search.

1. **List every file.** Use `git ls-files --cached --others --exclude-standard`, or `find` outside a git repository. Include hidden files. Leave out installed dependencies, build output and `BUG-REPORT.md`. In a large repository, count the files by folder and by extension first, then look into every folder that holds code or configuration.
2. **Find the parts.** Search for dependency manifests at every depth, not only in the root. Each application, service, package, mobile client and deployment folder is one part. Do the next steps for every part.
3. **Identify every direct dependency.** Write down what each one does. For a name you do not know, read its code or description in the installed copy, or read how the project calls it. When its purpose stays unknown, list it as unidentified. Look also for libraries copied into the repository and for scripts loaded from a CDN.
4. **Read the entry points and the configuration** of each part: start file, routes, middleware, web server and proxy files, environment templates, deployment files and database schema. A setting can exist only there, for example a CORS header in an nginx file.
5. **Search the code** for the topics below, with the names that the languages and libraries of this project use.
6. **Decide the scan subjects** as described in the Scan Subjects section.

## What to Explore

**Technology stack**
- Languages, frameworks, template engines, ORMs, task queues
- Package manager manifests (package.json, requirements.txt, go.mod, Gemfile, pom.xml, etc.)
- Infrastructure hints: Dockerfiles, docker-compose, Kubernetes manifests, CI/CD configs

**Databases and storage**
- SQL, NoSQL, cache layers, message brokers
- Connection strings, ORM models, migration files

**Authentication and authorization**
- Auth libraries and middleware
- Session configs, OAuth/OIDC providers, JWT usage, API key patterns
- Role/permission system, admin panel

**Entry points**
- HTTP routes, GraphQL schemas, gRPC definitions
- CLI commands, WebSocket handlers, scheduled jobs, message consumers

**Data flow and trust boundaries**
- How user input enters the system, gets processed, stored, and returned
- Where the system transitions between trusted and untrusted contexts
- PII, credentials, tokens, financial data: where stored and how accessed

**High-risk areas**
- File upload handling
- External API calls and webhook receivers
- Deserialization points
- Dynamic query/command construction

## Scan Subjects

The full audit and the security sweep use this result to choose their scans. Read the `applies_when` line of every other file in the folder of this file with one search. Each line names the subject that one scan needs. Leave out the lines that start with "any source code", because those scans always run.

Give every other scan one status:

| Status    | Meaning                                                                                                                   |
|-----------|---------------------------------------------------------------------------------------------------------------------------|
| `present` | You saw the subject. The evidence is one `file:line`, a file name or a dependency name                                    |
| `absent`  | You searched the manifests, the configuration and the code of every part without a hit. The evidence is what you searched |
| `unclear` | Anything else: an ambiguous hit, a part you could not read, or an unidentified dependency that can supply the subject     |

- Do not judge whether the code is safe. A call that the subject names is `present`, also with constant arguments.
- Never write `absent` from memory or from the type of the project. Without a search the status is `unclear`.

## Output

Write the reconnaissance findings to `BUG-REPORT.md` under a dedicated section, **NOT as a numbered BUG entry**. Reconnaissance is architectural documentation, not a vulnerability finding.

### Format

If `BUG-REPORT.md` does not exist, create it with this header structure. If it exists, insert/replace a `## System Architecture` section between `## Summary` and `## Findings`:

```markdown
# Bug Report

## Summary

(existing summary, or empty)

## System Architecture

_Last updated: YYYY-MM-DD via /bug-report sec-recon_

### Technology Stack
- Parts of the repository, each with its folder and purpose
- Languages, frameworks, ORMs, template engines
- Package manifests scanned, and unidentified dependencies
- Infrastructure (Docker, Kubernetes, CI/CD)

### Authentication & Authorization
- Auth libraries and middleware
- Session/JWT/OAuth configuration
- Role and permission system

### Data Storage
- Databases, caches, message brokers
- Sensitive data locations (PII, credentials, tokens, financial)

### Entry Points
- HTTP/GraphQL/gRPC routes
- CLI, WebSocket, scheduled jobs, consumers

### Trust Boundaries
- Where untrusted input enters
- Where trust transitions occur

### High-Risk Patterns Observed
- Notable observations relevant to subsequent scans (e.g., no auth middleware on admin routes, dynamic query construction, deserialization libraries in use)

### Scan Subjects

| Scan      | Status  | Evidence                      |
|-----------|---------|-------------------------------|
| `sqli`    | present | src/db.php:6                  |
| `graphql` | absent  | `graphql`, `gql`, `*.graphql` |

## Findings

(existing BUG entries; sec-recon does NOT add a numbered entry here)
```

### Rules

- **Do not assign a BUG-XXX ID to reconnaissance.**
- **Do not use the standard finding format (Severity/Status/File/Component/Suggested Commit/Problem/Expected/Root Cause/Impact/Verification).**
- **Do not increment the BUG ID counter.**
- If a `## System Architecture` section already exists, replace it in place (do not duplicate).
- Leave a `## Skipped Scans` section as it is. The full audit and the security sweep own it.
- If subsequent scan subcommands need to reference architectural context, they read this section directly.

## Shared Audit Rules

For BUG entries written by other subcommands, use the shared verification, ID management, output format, and report-writing rules from `../SKILL.md`. The architectural section produced by this subcommand is exempt from those rules.
