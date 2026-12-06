# Technical SEO for AI

Audit the technical foundations that affect AI crawler access and content extraction. Page speed, crawlability, canonical, sitemap and mobile checks belong to the `classic` subcommand (`classic.md`), so this subcommand does not repeat them.

## Command

```bash
/seo-audit-fix technical <url|path>
```

## Critical Insight: SSR and AI Crawlers

**Server-Side Rendering is CRITICAL for GEO.** AI crawlers (GPTBot, ClaudeBot, PerplexityBot) have limited or no JavaScript rendering capability. If your content is rendered client-side only (React SPA, Vue SPA without SSR), AI crawlers see an empty page.

| Crawler         | JS Rendering        | Implication                        |
|-----------------|---------------------|------------------------------------|
| GPTBot          | Limited             | May miss client-rendered content   |
| ClaudeBot       | None                | Sees only server-rendered HTML     |
| PerplexityBot   | Limited             | Relies primarily on HTML response  |
| Google-Extended | Yes (via Googlebot) | Can render JS, but slower indexing |

## Scoring

Score = points earned ÷ points available × 100, rounded. The four categories below add up to 60 available points. A category that Local mode cannot assess is excluded, so the available points drop by that category's maximum and the score is computed over the rest. Never score an excluded category 0.

## Local Mode

When the argument is a local path (see SKILL.md Input Modes), this audit shifts from HTTP inspection to source inspection. Per-category mapping:

| Category              | Local source                                                                                               | Note                                                                    |
|-----------------------|------------------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------|
| AI Crawler Access     | `robots.txt` in root / `public/` / `static/`                                                               | Full check (see crawlers.md)                                            |
| Server-Side Rendering | `package.json` deps + framework config (`next.config.*`, `nuxt.config.*`, `astro.config.*`) + build output | Infer SSR/SSG/SPA from the framework and config, not from response HTML |
| Security Headers      | host/CDN config if committed (`vercel.json`, `netlify.toml`, `_headers`, nginx conf)                       | Otherwise **live-only**, so exclude it from the score                   |
| IndexNow              | key file in root / `public/`                                                                               | Assessable                                                              |

For any check that depends on the HTTP response and has no committed config (chiefly Security Headers), mark it "Not assessable locally — run against the live URL" and exclude it from the score. Treat the SSR result as a lower bound.

## Analysis Categories

### 1. AI Crawler Accessibility (25 points)

Check robots.txt for AI crawler rules (see `crawlers.md` for detail). Quick assessment:
- All Tier 1 crawlers allowed → 25
- Some Tier 1 blocked → 15
- All Tier 1 blocked → 0

### 2. Server-Side Rendering (20 points)

Fetch the page with WebFetch and check:
- Does the HTML response contain the full content? → 20
- Partial content (hydration model — some content server-rendered) → 12
- Empty root div (`<div id="root"></div>`, `<div id="app"></div>`, `<div id="__next"></div>` with no content) → 0

**Detection signals:**
- Meta tags present in initial HTML (title, description) → likely SSR
- `__NEXT_DATA__` script tag → Next.js SSR
- `window.__NUXT__` → Nuxt SSR
- Empty `<div id="root">` with large JS bundles → likely client-only SPA

### 3. Security Headers (10 points)

Check response headers (from WebFetch or `Bash(curl -sI <url>)`):
- HTTPS → +4 (HTTP = 0 for entire category)
- HSTS header → +2
- Content-Security-Policy → +2
- X-Content-Type-Options → +1
- Referrer-Policy → +1

### 4. IndexNow Support (5 points)

IndexNow pushes content updates to the search engines that support the protocol, such as Bing.
- IndexNow key file exists: `Bash(curl -s -o /dev/null -w "%{http_code}" <domain>/[key].txt)` → +5
- Or check for IndexNow integration signals in HTML/meta

## Output Format

```markdown
# Technical SEO Report: [URL]

## Score: [XX]/100 (Grade [A-F])

## Category Breakdown

| Category              | Score | Max | Key Finding |
|-----------------------|-------|-----|-------------|
| AI Crawler Access     | XX    | 25  | [one-line]  |
| Server-Side Rendering | XX    | 20  | [one-line]  |
| Security Headers      | XX    | 10  | [one-line]  |
| IndexNow              | XX    | 5   | [one-line]  |

Excluded categories (Local mode): [name and reason, or "None"]

## Critical Issues
[Issues that directly block AI visibility — SSR failures, crawler blocks]

## Findings

### AI Crawler Access
[robots.txt summary for AI crawlers]

### Server-Side Rendering
[SSR detection result with evidence]

### Security
[Header analysis]

## Recommendations
| # | Priority | Action   | Finding it closes |
|---|----------|----------|-------------------|
| 1 | Critical | [action] | [finding]         |
| 2 | High     | ...      | ...               |
```

## Important Notes

- SSR issues are the #1 technical blocker for AI visibility. Flag prominently.
- This is a static analysis from the HTML response, not a Lighthouse audit. It assesses what AI crawlers see, not browser performance.
- Page speed, sitemap, canonical and mobile findings come from `classic.md`. Do not report them twice.
- Google-Extended blocking does NOT affect Google Search ranking. Only affects Gemini and AI Overviews.
