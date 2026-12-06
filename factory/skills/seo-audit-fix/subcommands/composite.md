# AI composite score

The discovery pass and the composite GEO Score (0-100) across 6 categories that the AI steps of a sweep (`scan`, `ai` and `fix`) share. This file is not a keyword of its own. SKILL.md sends the sweep here twice: run Discovery once before step 1, and Synthesis once after step 7. Every step runs in this one context, one after another; never hand a step to a subagent.

## Discovery

**Local mode** (argument is a local path — see SKILL.md Input Modes): replace every fetch below with its local equivalent — homepage → the main index/template file via Read + Glob; robots.txt / llms.txt / sitemap.xml → Read from repo root or `public/`/`static/`; page discovery → Glob content/template files instead of crawling the sitemap. Brand mention search still uses WebSearch.

1. **Fetch homepage** using WebFetch. Extract:
   - Title, meta description, H1-H6 structure
   - Business type signals (see SKILL.md Business Type Detection)
   - Existing structured data (JSON-LD, Microdata, RDFa)
   - Technology stack signals (framework, CMS, SSR indicators)

2. **Check robots.txt** using `Bash(curl -s <domain>/robots.txt)`. Note AI crawler rules.

3. **Check llms.txt** using `Bash(curl -s <domain>/llms.txt)`. Note existence and quality.

4. **Discover pages** via sitemap or internal links (max 50 pages):
   - Try `Bash(curl -s <domain>/sitemap.xml)` first
   - If no sitemap, extract internal links from homepage
   - Select representative pages: homepage + top content + key landing pages
   - The `citability` step scores the top 5-10 of these pages passage by passage

Steps 1 to 7 reuse this page set and the fetched files instead of fetching them again. Each step returns a category score (0-100) and top findings. In Local mode, each step reads local files per its subcommand's Local Mode section instead of fetching, and returns "Not assessable locally" for any category whose source is not in the repo.

## Synthesis

The 7 steps map onto **6 composite categories**: `crawlers` (step 1) and `llmstxt` (step 2) both feed the single Platform category, so the step count never changes the composite formula.

1. Collect the results of steps 1 to 7
2. Calculate composite GEO Score:
   ```
   GEO = (Citability * 0.25) + (Brand * 0.20) + (Content * 0.20) +
         (Technical * 0.15) + (Schema * 0.10) + (Platform * 0.10)
   ```
   Platform score = average of the crawler-access score (`crawlers.md`, step 1) and the llms.txt score (`llmstxt.md`, step 2). The composite always has exactly these 6 categories.

3. Apply business-type weight adjustments BEFORE the weighted sum — shift the category weights from step 2 by these percentage points (each row nets to zero, so the weights still total 100), then recompute the GEO score with the adjusted weights:
   - SaaS: citability +5, brand -5
   - Local: schema +5, citability -5
   - E-commerce: schema +5, content -5
   - Publisher: citability +5, content +5, schema -10

   **Local mode ordering:** apply the business-type shift to the full six-category weight set FIRST (the invariant above holds — total stays 100). THEN drop any category flagged "Not assessable locally", renormalize the remaining adjusted weights to total 100 (divide each by their sum), and take the weighted sum over kept categories only — never substitute 0. List each excluded category with its reason and label the composite "partial". This ordering matters: excluding a category before the shift would leave an adjustment (e.g. E-commerce's `content -5`) with nothing to subtract, pushing the total off 100.

4. Classify all findings by severity:
   - **Critical**: Blocks AI visibility entirely (all Tier 1 crawlers blocked, no SSR, no structured data)
   - **High**: Significantly reduces AI citation potential (poor citability, missing sameAs, broken schema)
   - **Medium**: Missed optimization opportunity (no llms.txt, weak E-E-A-T signals)
   - **Low**: Polish items (suboptimal passage length, missing alt tags, thin content pages)

## Output Format

```markdown
# GEO Audit Report: [Domain or local project path]

## Composite Score: [XX]/100 (Grade [A-F])
*(Local mode: append "— partial; [excluded categories] not assessable locally" when any category was dropped, and flag static-derived scores as a lower bound.)*

| Category          | Score  | Grade | Key Issue          |
|-------------------|--------|-------|--------------------|
| AI Citability     | XX/100 | X     | [one-line summary] |
| Brand Authority   | XX/100 | X     | [one-line summary] |
| Content & E-E-A-T | XX/100 | X     | [one-line summary] |
| Technical SEO     | XX/100 | X     | [one-line summary] |
| Structured Data   | XX/100 | X     | [one-line summary] |
| Platform Access   | XX/100 | X     | [one-line summary] |

## Business Type: [Detected Type]

## Quick Wins (Do This Week)
1. [Highest-impact, lowest-effort action]
2. [...]
3. [...]

## Critical Issues
[Findings that block AI visibility]

## Detailed Findings

### AI Citability
[Top findings from citability analysis]

### Brand Authority
[Top findings from brand analysis]

### Content & E-E-A-T
[Top findings from content analysis]

### Technical SEO
[Top findings from technical analysis]

### Structured Data
[Top findings from schema analysis]

## Recommendations (Prioritized)

| # | Priority | Action   | Category   | Finding it resolves    |
|---|----------|----------|------------|------------------------|
| 1 | Critical | [action] | [category] | [finding it resolves]  |
| 2 | High     | ...      | ...        | ...                    |
```

## Quality Gates

- Respect robots.txt — do not fetch disallowed paths
- Max 50 pages analyzed per audit
- Skip any page that does not return promptly rather than blocking the whole audit
- If a category analysis fails, report "Unable to assess" with reason — do not guess
- In Local mode: read files from disk (no fetching), exclude categories whose source is not in the repo and renormalize instead of scoring 0, and treat static scores as a lower bound (see SKILL.md Input Modes)
