---
name: initialize
description: >
  Analyzes the codebase and creates or updates an AGENTS.md file for AI coding
  agents. Scans project files, build configs, and existing AI rules to generate
  comprehensive guidance for all AI agents (Cursor, Codex, Gemini CLI, Copilot).
license: MIT
metadata:
  author: KilimcininKorOglu
  version: "1.0.0"
  category: documentation
argument-hint: ""
disable-model-invocation: true
---

# Initialize - Create AGENTS.md

## Action

Scan the codebase using the files listed below and create or update AGENTS.md.

## Target Files

AGENTS.md holds every project rule. CLAUDE.md holds only its title line and the line `@AGENTS.md`, because Claude Code does not read AGENTS.md without this import. Create CLAUDE.md in this form if it is missing.

## Required Header

```
# AGENTS.md
This file provides guidance to AI coding agents (Claude Code, Cursor, Codex, Gemini CLI, GitHub Copilot, Devin, Windsurf, Amp, Jules, Aider, VS Code, Zed, goose, RooCode, etc.) when working with code in this repository.
```

## Files to Scan

| Priority | Files                                                                | Purpose                    |
|----------|----------------------------------------------------------------------|----------------------------|
| High     | `README.md`, `PROJECT.md`, `CONTRIBUTING.md`                         | Project overview           |
| High     | `package.json`, `Makefile`, `Cargo.toml`, `go.mod`, `pyproject.toml` | Build commands             |
| High     | `CLAUDE.md`, `GEMINI.md`                                             | Existing AI rules to merge |
| High     | `.cursor/rules/`, `.cursorrules`                                     | Cursor AI rules            |
| High     | `.github/copilot-instructions.md`                                    | Copilot instructions       |
| High     | `.github/workflows/`                                                 | CI/CD build/test commands  |
| Medium   | `docker-compose.yml`, `Dockerfile`                                   | Container setup            |
| Medium   | `.env.example`, `config/`                                            | Configuration              |
| Medium   | `src/`, `lib/`, `app/` structure                                     | Architecture               |
| Medium   | `.gemini/settings.json`                                              | Gemini CLI config          |
| Low      | Linter/formatter configs                                             | Code style                 |
| Low      | `.aider.conf.yml`                                                    | Aider config               |

## What to Include

- Build/Run Commands (install, build, run, test)
- Single Test Execution (how to run individual tests)
- Architecture Overview (high-level structure)
- Key Patterns (codebase-specific conventions)
- Environment setup requirements (if present)
- Database/migration commands (if present)
- Monorepo workspace structure (if present)
- Security considerations (if present)
- PR/commit message guidelines (if present)
- Deployment steps (if present)

## What to Exclude

- Generic development practices
- Obvious instructions
- Complete file/directory listings
- Information easily found in config files
- Made-up sections like "Tips for Development" or "Support and Documentation"

## Behavior

- If AGENTS.md does not exist: create it directly
- If AGENTS.md already exists: analyze current content and update it directly
- If CLAUDE.md holds rules, move them into AGENTS.md without loss, then reduce CLAUDE.md to the title and `@AGENTS.md`
- If other AI config files exist, incorporate their important parts into AGENTS.md
- If a monorepo is detected, suggest creating nested AGENTS.md files for each subproject

## Output Guidelines

- Keep under 500 lines
- Focused, actionable, scoped rules
- Write like clear internal documentation
- Use tables for command references
- No fabricated information
- Commands verified against project structure
- Write in English, regardless of conversation language
