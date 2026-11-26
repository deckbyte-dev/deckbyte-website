# Architecture

A small Python static site generator, in the same spirit as the owner's personal site (noufal.me), but built for a multi page company site that keeps growing. Content is Markdown and YAML in Git. The build outputs plain HTML.

## Why not a single page

One page can only target one or two search phrases. Each service needs its own URL to rank for its own searches ("e-commerce website development Kerala", "hotel booking website", "logo design Thrissur"). The blog brings in people who are still researching. Both need a proper multi page structure.

## Folder layout

```
deckbyte-web/
├── build/
│   ├── build.py              Entry point: runs the pipeline below
│   ├── content.py            Loaders for pages, collections and data files
│   ├── render.py             Jinja2 environment, filters, markdown rendering
│   ├── seo.py                Meta tags, JSON-LD, sitemap, robots, RSS builders
│   └── checks.py             Build time validation (fails the build)
├── templates/
│   ├── base.html             The only place that contains <head> and the page shell
│   ├── page.html             Generic page made of sections
│   ├── service.html          One service
│   ├── services_index.html
│   ├── work_index.html / work_detail.html
│   ├── blog_index.html / blog_post.html / blog_tag.html
│   ├── contact.html
│   ├── legal.html
│   ├── 404.html
│   ├── sections/             One partial per section type (hero.html, faq.html, ...)
│   └── partials/             header, footer, breadcrumbs, seo_head, cta_band, pagination
├── content/                  See CONTENT_MODEL.md
├── data/                     nav.yaml, process.yaml, clients.yaml, team.yaml
├── static/
│   ├── css/                  tokens.css, base.css, components.css, pages.css
│   ├── js/                   nav.js, form.js (each small, no dependencies)
│   ├── images/               brand/ (logo, favicons, manifest), icons/, og/, social/, team/, work/
│   ├── fonts/geist/          Geist and Geist Mono, variable WOFF2 and TTF (self hosted)
│   └── blog-thumbnails/      <post-slug>.webp, 1200 x 630
├── scripts/check_content.py
└── dist/                     Build output (not committed)
```

## Build pipeline

1. Load `site.toml` and all files in `data/`.
2. Walk `content/`. Parse every Markdown file with `python-frontmatter`. Collect:
   * `pages`: `home`, `about`, `contact`, `404` (each a folder with `index.md` and optional `sections/`)
   * `services`, `work`, `blog` collections
   * `legal` pages
3. Validate (see "Build time checks"). Stop on any error.
4. Render body Markdown. Before Markdown runs, replace `{{ site.xxx }}` tokens in the body with values from `site.toml`. Use the `markdown` package with `fenced_code`, `tables`, `toc`, `attr_list`, `codehilite` (Pygments, class based). Add `id` anchors and a small link icon to `h2` and `h3` in blog posts. Add `loading="lazy"`, `width` and `height` to body images where the file exists.
5. Render templates into `dist/`.
6. Copy `static/` to `dist/static/`. Fingerprint CSS and JS filenames or add a content hash query string so Cloudflare caching is safe.
7. Generate `sitemap.xml`, `robots.txt`, `blog/feed.xml`, `_headers`, `_redirects`. Copy `static/images/brand/favicon.ico`, `apple-touch-icon.png` and `site.webmanifest` to the root of `dist/` as well, because browsers and crawlers ask for them at `/favicon.ico`, `/apple-touch-icon.png` and `/site.webmanifest`.
8. Print a summary: pages built, posts built, posts hidden (future dated or draft), warnings.

## URL map

| Source | URL |
|---|---|
| `content/home/` | `/` |
| `content/about/` | `/about/` |
| `content/services/index.md` | `/services/` |
| `content/services/<slug>.md` | `/services/<slug>/` |
| `content/work/index.md` | `/work/` (only built when at least one published case study exists) |
| `content/work/<slug>.md` | `/work/<slug>/` |
| `content/blog/index.md` | `/blog/` and `/blog/page/2/`, `/blog/page/3/` ... |
| `content/blog/<slug>.md` | `/blog/<slug>/` |
| tags and categories | `/blog/tag/<tag>/`, `/blog/category/<category>/` |
| `content/contact/` | `/contact/` |
| `content/legal/privacy-policy.md` | `/privacy-policy/` |
| `content/legal/terms.md` | `/terms/` |
| `content/404/` | `/404.html` |

Rules: lowercase, hyphens, trailing slash, no file extensions. One canonical URL per page.

## Section driven pages

`home`, `about` and `contact` are made of section files in `sections/`, sorted by filename (`01-hero.md`, `02-intro.md`, ...). Each file declares a `type`. The template includes `templates/sections/<type>.html`. Sections with `show: false` are skipped. To add a section: add a file and, if it is a new type, add one partial. No Python changes.

Section types in use: `hero`, `text`, `services_grid`, `steps`, `features`, `faq`, `cta`, `team`, `logos`, `work_preview`, `contact_form`, `contact_details`.

## Navigation

`data/nav.yaml` defines the header and footer. Rules:

* The Services menu lists every published service, ordered by its `order` field. Do not hard code service names in templates.
* An item with `requires: work` is only shown when at least one published case study exists.
* The header has one highlighted call to action (Get a quote).
* A WhatsApp button floats on mobile, bottom right, and must not cover form fields or the cookie notice if one is ever added.

## Structured data

See `SEO_REQUIREMENTS.md`. All JSON-LD is generated in `build/seo.py` from front matter and `site.toml`. Never hand write JSON-LD in templates.

## Forms

The site is static, so the contact form posts to a form provider. Version one: Web3Forms or Formspree (set in `site.toml`). Requirements: honeypot field, optional Cloudflare Turnstile, inline success and error messages without a page reload, works without JavaScript through a normal POST and a thank you page at `/contact/thanks/` (set `noindex`). Later upgrade path: a Cloudflare Pages Function that validates and forwards to email.

## Deployment

* Cloudflare Pages connected to the Git repository, production branch `main`
* Build command: `python3 build/build.py` (Cloudflare runs `pip install .` first, so dependencies come from `pyproject.toml`)
* Output directory: `dist`
* Custom domain `deckbyte.in`, with `www.deckbyte.in` redirecting to the apex through `_redirects` or a Cloudflare rule
* Scheduled posts: because future dated posts are hidden at build time, add a Cloudflare Pages deploy hook and trigger it daily from a cron or GitHub Action so scheduled posts go live on their date

## Build time checks (fail the build)

* Required front matter present for the content type
* `seo_title` 60 characters or fewer, `seo_description` between 70 and 155 characters
* Unique `seo_title` and `seo_description` across the site
* Unique slugs inside each collection
* Every internal link in Markdown and front matter resolves to a built URL
* Every `related` service slug exists
* Every blog thumbnail file exists
* No U+2014 or U+2013 characters anywhere in content or output
* No `TODO` text in published content

Warnings (do not fail): blog post under 500 words, image missing alt text, page without internal links.

## Performance and caching

`_headers` file for Cloudflare Pages:

* `/static/*`: `Cache-Control: public, max-age=31536000, immutable`
* HTML: `Cache-Control: public, max-age=0, must-revalidate`
* Security headers: `X-Content-Type-Options: nosniff`, `Referrer-Policy: strict-origin-when-cross-origin`, `X-Frame-Options: SAMEORIGIN`, a reasonable `Permissions-Policy`

## Growth path

When content volume grows, the same layout supports: location pages (`content/locations/`), a resources section, a Malayalam version under `/ml/` with `hreflang`, and a course platform on a subdomain. None of these need a rewrite, only a new collection folder and a template.
