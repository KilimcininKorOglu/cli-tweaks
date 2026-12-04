---
name: seo-audit-fix
description: >
  Audits and fixes the technical and on-page search engine optimization of a
  live URL or a local web project: crawl rules, canonical and sitemap setup,
  titles, descriptions, headings, images, links, structured data, mobile
  behavior, hreflang and Core Web Vitals. It reports every finding with the
  evidence behind it, and the `fix` mode edits project files only after it lists
  the edits.
license: MIT
metadata:
  author: KilimcininKorOglu
  version: "1.0.0"
  category: web
argument-hint: "[scan | fix] <url | path>"
disable-model-invocation: true
---

# SEO audit and fix

Checks how well a site can be crawled, indexed and shown in classic web search, and reports what to change. Search through AI assistants is a separate topic and belongs to the `ai-seo` skill.

Rules for this skill:

- Report only what you measured on the target. Every finding names the command, the file and line, or the response header that shows it.
- Google publishes no weights for its ranking signals. Never write that a change gives a percentage gain or a ranking boost. Write what the change fixes, such as "the page can be indexed" or "the title is no longer cut off".
- `scan` is the default mode and changes nothing. `fix` applies edits to project files of a local path. It never changes a live site and never changes server or DNS settings.

## Phase 1 — Identify the target

| Argument | Target | Evidence comes from |
|----------|--------|---------------------|
| `https://...` | live URL | HTTP requests to the site |
| a directory path | local project | source files, plus a running dev server when one exists |

For a local project, find the framework and where it renders head tags, headings and routes before you read anything else. For a live URL, test the home page and at least one inner page of each template (article, product, listing), not the home page alone.

## Phase 2 — Collect evidence

Run these against a live URL. Replace `$URL` with the page address. `rg` reads the piped response.

```bash
# Status chain, final URL and response headers
curl -sIL -o /dev/null -w '%{http_code} %{url_effective}\n' "$URL"
curl -sI "$URL" | rg -i '^(HTTP|content-type|x-robots-tag|link|cache-control)'

# The head of the page
curl -sL "$URL" | rg -io '<title[^>]*>[^<]*</title>|<meta[^>]+name="(robots|description|viewport)"[^>]*>|<link[^>]+rel="(canonical|alternate)"[^>]*>|<html[^>]*lang="[^"]*"'

# Robots rules and sitemap: read the status and content type first, then the body
curl -sL -o /dev/null -w 'robots.txt  %{http_code} %{content_type}\n' "${URL%/}/robots.txt"
curl -sL -o /dev/null -w 'sitemap.xml %{http_code} %{content_type}\n' "${URL%/}/sitemap.xml"
curl -sL "${URL%/}/robots.txt"
```

Rules for reading the output:

- A `robots.txt` or sitemap request that returns anything but `200`, or returns `text/html`, has no rules or no sitemap. Many sites answer a missing file with an HTML page, so never read that body as rules.
- A `noindex` can arrive as a meta tag or as an `X-Robots-Tag` header. Check both.
- Follow redirects with `-L` and judge the final URL. A redirect chain of more than one hop is a finding.
- A page that needs JavaScript to produce its title, headings or links must be checked in rendered form. Compare the raw HTML with the rendered DOM in a browser before you report a missing tag.
- For a local project, read the templates, the head component and the route list, then confirm with a built or running copy when one exists.

## Phase 3 — Check by area

### Crawling and indexing

- `robots.txt` exists, returns `200`, and does not block pages that must be indexed or the CSS and JavaScript files needed to render them.
- `Disallow` is not a way to keep a page out of search results. A disallowed URL can still be indexed from links, without a snippet. A page that must not appear carries `noindex` in a meta tag or an `X-Robots-Tag` header, and the page must stay crawlable so the crawler can read that rule. A page that is both disallowed and `noindex` keeps its `noindex` unread.
- No important page carries `noindex`, and no `noindex` page is listed in the sitemap.
- Every indexable page has one canonical URL: `<link rel="canonical" href="https://example.com/page">`. The canonical points at the final, absolute, HTTPS URL, and a page that is the preferred version points at itself. Paginated pages canonicalize to themselves, because `rel="prev"` and `rel="next"` are not used by Google.
- All HTTP URLs redirect to HTTPS in one hop, and one host form (with or without `www`) is the preferred one.

### Sitemap

```xml
<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url>
    <loc>https://example.com/</loc>
    <lastmod>2026-01-15</lastmod>
  </url>
  <url>
    <loc>https://example.com/products</loc>
    <lastmod>2026-01-14</lastmod>
  </url>
</urlset>
```

- List only canonical, indexable, `200` URLs. A redirect, a `404` or a `noindex` page in the sitemap is a finding.
- One sitemap file holds at most 50,000 URLs and 50 MB uncompressed. Larger sites use a sitemap index file.
- `lastmod` changes only when the content of the page changes. Google ignores `changefreq` and `priority`, so remove them rather than tune them.
- The sitemap address appears in `robots.txt` as `Sitemap: https://example.com/sitemap.xml` and is submitted in Search Console.

### Titles and descriptions

```html
<title>Blue widgets for sale | Example Store</title>
<meta name="description" content="Blue widgets with free shipping and 30-day returns. Compare sizes and finishes.">
```

- Every page has one `<title>` and it is unique. A missing, empty or generic title ("Home", "Page") is a finding.
- Google sets no length limit. The title link is cut to fit the device width, so put the words that identify the page first and the brand last. Do not enforce a character count.
- Google may replace a title or description that does not match the page, for example one that is stuffed with keywords or repeated on many pages.
- The description summarizes the page in plain words and is unique per page. It is cut to fit the device width the same way. Never copy the same description to many pages.

### Headings

- Each page has an `<h1>` that names its main topic. One `<h1>` is the convention. Google does not require exactly one, so report a second `<h1>` as a note, not as a defect.
- Headings follow the structure of the content. Do not choose a level for its size, because CSS sets the size.
- Headings describe the section that follows. Remove headings that are only decoration.

### Images

```html
<img src="/img/blue-widget-side.webp"
     alt="Blue widget with a chrome finish, side view showing the control panel"
     width="800" height="600" loading="lazy">
```

- Every content image has `alt` text that describes what it shows. A decorative image has an empty `alt=""`.
- `width` and `height` are set so the layout does not jump while the image loads.
- Images below the first screen use `loading="lazy"`. The main image of the first screen does not, because lazy loading delays it.
- Use a descriptive file name and a compressed modern format with a fallback.

### Links

```html
<!-- Weak -->  <a href="/products">Click here</a>
<!-- Better --> <a href="/products/blue-widgets">Browse the blue widget collection</a>
```

- Links that matter are real `<a href>` elements that a crawler can follow. A link that works only through a click handler is a finding.
- Anchor text describes the target. "Click here" and "read more" do not.
- Internal links return `200` without a redirect. Report every broken link with its source page.
- Mark paid or user-submitted links with `rel="sponsored"` or `rel="ugc"`.

### URLs

- Use lowercase, hyphens between words, and readable segments (`/products/blue-widget`). Avoid session ids and needless parameters.
- Keep one URL per piece of content. Parameters that only sort or filter point their canonical at the clean URL.

### Structured data

Use JSON-LD in a `<script type="application/ld+json">` block. The values must match what the visitor sees on the page. Markup that describes content the page does not show is a violation of Google's guidelines.

```html
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "Article",
  "headline": "How to choose the right widget",
  "image": "https://example.com/img/widget-guide.jpg",
  "author": { "@type": "Person", "name": "Jane Smith", "url": "https://example.com/authors/jane-smith" },
  "datePublished": "2026-01-15T08:00:00+00:00",
  "dateModified": "2026-01-20T09:30:00+00:00"
}
</script>
```

```html
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "Product",
  "name": "Blue Widget Pro",
  "image": "https://example.com/img/blue-widget.jpg",
  "description": "A blue widget with a chrome finish.",
  "offers": {
    "@type": "Offer",
    "price": "49.99",
    "priceCurrency": "USD",
    "availability": "https://schema.org/InStock",
    "url": "https://example.com/products/blue-widget"
  }
}
</script>
```

```html
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "BreadcrumbList",
  "itemListElement": [
    { "@type": "ListItem", "position": 1, "name": "Home", "item": "https://example.com/" },
    { "@type": "ListItem", "position": 2, "name": "Products", "item": "https://example.com/products" },
    { "@type": "ListItem", "position": 3, "name": "Blue widgets" }
  ]
}
</script>
```

- Add `aggregateRating` to a product only when the page shows the real reviews it is computed from.
- Add `Organization` markup (`name`, `url`, `logo`, `sameAs`) once, on the home page.
- Google no longer shows the FAQ rich result in search. It limited it to well-known government and health sites in 2023 and stopped showing it in 2026. Existing `FAQPage` markup does no harm, but do not add it for a search benefit.
- Check every page type with the Rich Results Test and the Schema Markup Validator. A markup block that is not valid JSON, or a required property that is missing, is a finding.

### Mobile and performance

- The viewport tag is `<meta name="viewport" content="width=device-width, initial-scale=1">`. A fixed width is a finding.
- Text is readable without zoom, and links and buttons are large enough and far enough apart to tap. Measure this with Lighthouse and report its result.
- Core Web Vitals are judged at the 75th percentile of real visits: Largest Contentful Paint at 2.5 seconds or less, Interaction to Next Paint at 200 milliseconds or less, and Cumulative Layout Shift at 0.1 or less. Use field data from Search Console or PageSpeed Insights. A lab score alone does not decide this.

### International sites

```html
<link rel="alternate" hreflang="en" href="https://example.com/page">
<link rel="alternate" hreflang="es" href="https://example.com/es/page">
<link rel="alternate" hreflang="x-default" href="https://example.com/page">
```

- Every language version lists all versions, itself included, and every listed page links back. A one-way pair is ignored.
- Language codes follow ISO 639-1 and region codes ISO 3166-1 (`es-MX`). The `lang` attribute of `<html>` matches the page language.

## Phase 4 — Report

Print findings grouped by severity, each with its evidence:

| Severity | Meaning |
|----------|---------|
| Blocks indexing | the page cannot be crawled or is kept out of results: `noindex`, a robots block, a broken canonical, a failing status |
| Hurts display | the page is indexed but shown badly: missing or duplicate titles, no description, invalid structured data |
| Improvement | a quality gain with no failure today: alt text, link text, image size |

For each finding give: the URL or file and line, what was measured, what it should be, and the change. End with the list of areas you did not check and why, for example "Core Web Vitals field data: the site has no Search Console access".

## Fix mode

1. Run the `scan` first and keep its findings.
2. List every edit as file, line and the new text. Wait for no confirmation when the user already named `fix`; apply the whole list in one pass.
3. Change only what a finding names. Do not rewrite copy, change layout or rename URLs. A URL rename needs redirects and belongs to the user.
4. After the edits, build or serve the project, run the Phase 2 checks again on the changed pages, and show that each fixed finding is gone.
5. List the findings you did not fix and the reason, such as "needs a redirect rule on the server".
