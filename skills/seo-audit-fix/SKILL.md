---
name: seo-audit-fix
description: >
  Audits how a live URL or a local web project performs in web search (crawl
  rules, sitemap, metadata, links, structured data, hreflang, Core Web Vitals)
  and in AI answers (AI crawler access, llms.txt, citability, brand mentions,
  content quality). The `fix` mode edits project files after the user approves
  each group of changes.
license: MIT
metadata:
  author: KilimcininKorOglu
  version: "1.0.0"
  category: web
argument-hint: "[scan | classic | ai | citability | crawlers | llmstxt | brands | schema | technical | content] <url | path> | fix <path>"
---

# SEO audit and fix

Checks how well a site can be crawled, indexed and shown in classic web search, and how well AI search products (ChatGPT, Claude, Perplexity, Gemini, Google AI Overviews) can reach, understand and cite it.

## Usage

```bash
/seo-audit-fix <url|path>             # Full sweep: classic checks, then the seven AI analyses, one report
/seo-audit-fix scan <url|path>        # Full sweep, same as above
/seo-audit-fix classic <url|path>     # Classic checks only
/seo-audit-fix ai <url|path>          # AI sweep only (the seven AI analyses, then the composite score)
/seo-audit-fix citability <url|path>  # AI citation readiness scoring
/seo-audit-fix crawlers <url|path>    # AI crawler access check (robots.txt)
/seo-audit-fix llmstxt <url|path>     # llms.txt analysis or generation
/seo-audit-fix brands <url|path>      # Brand mentions across AI-cited platforms
/seo-audit-fix schema <url|path>      # Structured data and entity recognition
/seo-audit-fix technical <url|path>   # Technical foundations for AI crawlers
/seo-audit-fix content <url|path>     # Content quality and E-E-A-T
/seo-audit-fix fix <path>             # Full sweep first, then apply fixes after confirmation
```

The argument is a live URL (`https://example.com`) or a local project path (`.`, `./src`, `/path/to/project`).

## Rules

- Report only what you measured on the target. Every finding names the command, the file and line, or the response header that shows it.
- Google publishes no weights for its ranking signals, and no AI product publishes how it picks sources. Never write that a change gives a percentage gain, a ranking boost or more AI traffic. Write what the change fixes, such as "the page can be indexed" or "the AI crawler can read the page". The 0-100 scores in this skill are review rubrics for ranking findings, not predictions.
- Every subcommand is read-only except `fix`. `fix` edits project files of a local path. It never changes a live site and never changes server or DNS settings.
- Never launch subagents. Every mode runs its steps yourself, in this one context, one after another.

## Routing

The first token after `/seo-audit-fix` selects the mode:

- A known keyword (`scan`, `classic`, `ai`, `citability`, `crawlers`, `llmstxt`, `brands`, `schema`, `technical`, `content`, `fix`) runs that subcommand. Read its file in `subcommands/` first: `classic.md`, `citability.md`, `crawlers.md`, `llmstxt.md`, `brand-mentions.md` (for `brands`), `schema.md`, `technical.md`, `content.md`, `fix.md`. The `scan` and `ai` keywords need no file of their own: `scan` runs the full sweep below, and `ai` runs its AI steps.
- Anything else is the target. Run the full sweep below.
- No argument, or `scan` with no target: run the full sweep against `.` in Local mode.

A keyword always wins: `/seo-audit-fix content` runs the content subcommand, not a sweep of a directory named `content`. To sweep such a path, name it explicitly: `/seo-audit-fix ./content`.

## Full sweep (default mode and `scan`)

Run these steps yourself, one after another, in this order. Do not launch subagents, and do not drop a step because an earlier one looked healthy.

| # | Step         | File                | Why it sits here                                                             |
|---|--------------|---------------------|------------------------------------------------------------------------------|
| 0 | `classic`    | `classic.md`        | Indexing and crawl blocks decide what every later step can see               |
| 1 | `crawlers`   | `crawlers.md`       | AI access gates everything else, so a total block reframes every later score |
| 2 | `llmstxt`    | `llmstxt.md`        | Second control file, read from the same place as robots.txt                  |
| 3 | `technical`  | `technical.md`      | Rendering decides what later steps can even see                              |
| 4 | `schema`     | `schema.md`         | Markup inventory, needed before judging passage quality                      |
| 5 | `citability` | `citability.md`     | Passage-level scoring on the pages the earlier steps identified              |
| 6 | `content`    | `content.md`        | E-E-A-T judgement, reuses the same page set                                  |
| 7 | `brands`     | `brand-mentions.md` | Off-site and slowest, so it never delays the on-site findings                |

The `scan` keyword runs every step, 0 to 7. The `classic` keyword runs step 0 only. The `ai` keyword runs steps 1 to 7 only.

Sweep rules:

- Read each subcommand file before running its step. Never work from memory of what a subcommand does.
- Before step 1, run the Discovery section of [subcommands/composite.md](subcommands/composite.md) once. Steps 1 to 7 reuse its page set, so each step can use what the earlier steps found.
- Print each step's score and top findings as that step finishes. A later failure must not lose earlier work.
- If a step fails, record `Unable to assess - <reason>` for that area and continue. Never abort the sweep.
- After step 7, produce the AI composite with the Synthesis rules in [subcommands/composite.md](subcommands/composite.md): the same 6 categories, the same weights, the same business-type shift and the same Local-mode exclude-and-renormalize ordering.
- Report the classic findings from step 0 by severity as `classic.md` defines them, and the AI categories by score. One report holds both.
- The sweep is read-only. Use `fix` to change anything.

## AI composite score

| Category                     | Weight | Subcommand         |
|------------------------------|--------|--------------------|
| AI Citability and Visibility | 25%    | citability         |
| Brand Authority Signals      | 20%    | brands             |
| Content Quality and E-E-A-T  | 20%    | content            |
| Technical Foundations        | 15%    | technical          |
| Schema and Structured Data   | 10%    | schema             |
| Platform Optimization        | 10%    | crawlers + llmstxt |

In Local mode, any category whose source is not in the repo (CMS-driven content, web-only brand reputation) is excluded from the composite and the remaining weights are renormalized to total 100. A category is never scored 0 for being absent. See **Input modes** below.

| Range  | Grade | Meaning                                       |
|--------|-------|-----------------------------------------------|
| 80-100 | A     | AI-optimized: strong visibility in AI search  |
| 60-79  | B     | Good foundation: targeted improvements needed |
| 40-59  | C     | Significant gaps: AI crawlers may struggle    |
| 20-39  | D     | Major issues: minimal AI search presence      |
| 0-19   | F     | Not optimized: invisible to AI search         |

## Business type detection

The AI composite shifts its weights by site type (the shifts are in `composite.md`). Detect the type from these signals:

| Type       | Signals                               | Adjusted focus                       |
|------------|---------------------------------------|--------------------------------------|
| SaaS       | /pricing, /docs, /api, app subdomain  | Documentation citability, API schema |
| Local      | Address, map embed, NAP data, reviews | LocalBusiness schema                 |
| E-commerce | /products, cart, price elements       | Product schema, review markup        |
| Publisher  | /blog, /articles, bylines, dates      | Article schema, E-E-A-T, citability  |
| Agency     | /services, /portfolio, /case-studies  | Organization schema, brand authority |

## Input modes

Detect the mode from the argument before doing anything else:

| Argument looks like                                                               | Mode  | How the site is read             |
|-----------------------------------------------------------------------------------|-------|----------------------------------|
| `http://...` or `https://...`                                                     | Web   | Fetch the live site              |
| A bare domain (`example.com`) with no matching local path                         | Web   | Treat as `https://...` and fetch |
| `.`, `./src`, `../site`, `/abs/path`, `~/proj`, or any existing file or directory | Local | Read project files from disk     |

If the argument is ambiguous, check whether it exists as a local path. If it does, use Local mode. Otherwise treat it as a URL.

For a live URL, test the home page and at least one inner page of each template (article, product, listing), not the home page alone. For a local project, find the framework and where it renders head tags, headings and routes before you read anything else.

| Need                                          | Web mode                  | Local mode                                                                           |
|-----------------------------------------------|---------------------------|--------------------------------------------------------------------------------------|
| Page and HTML content                         | WebFetch                  | Read, Glob and a search of the source files                                          |
| Raw files (robots.txt, llms.txt, sitemap.xml) | `curl -s <domain>/<file>` | Read from the project root, then `public/`, `static/`, `dist/`, `build/`             |
| Brand mention discovery                       | WebSearch                 | WebSearch: Local mode changes where the site is read, not whether the web is allowed |

Do not use Python scripts or external dependencies. The analysis is your own reading of the evidence.

Where to look in Local mode (framework-dependent, so Glob to find the real location):

- Control files: `robots.txt`, `llms.txt`, `llms-full.txt`, `sitemap.xml` in the repo root or `public/`, `static/`, `dist/`, `build/`.
- Content and templates: `*.html`, `*.md`, `*.mdx`, `*.vue`, `*.svelte`, `*.astro`, `*.jsx`, `*.tsx` in `content/`, `src/`, `pages/`, `app/`, `templates/`.
- Structured data: search the source for `application/ld+json`.
- Framework signals: `package.json` dependencies and `next.config.*`, `nuxt.config.*`, `astro.config.*`, `gatsby-config.*`, `svelte.config.*`, `vite.config.*`.

Two rules keep local results honest:

1. Not in the repo means exclude, never zero. If a category's source is not present locally (content is CMS- or API-driven, only empty templates exist, brand reputation needs the web), mark it "Not assessable locally - run against the live URL" and drop it from the composite, then renormalize the remaining weights to total 100.
2. Static analysis is a lower bound. Markup injected at runtime (Next.js `<Head>` JSON-LD, CMS-injected schema, client-rendered content) is invisible to a static file scan. Local schema, citability, content and rendering results are a floor, not authoritative. Say so in the report and recommend checking the live URL.

## Output

Every subcommand returns structured markdown in the response. Only `fix` writes to project files, and only after the user confirms each group of changes. `llmstxt generate` also needs an explicit request before it writes. Each analysis includes:

- A score with a grade (AI analyses) or a severity (classic findings)
- Findings with the file and line, or the URL and header, that shows each
- Recommendations ordered Critical, High, Medium, Low
- The list of areas not checked, with the reason
