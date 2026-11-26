# Build plan

Work through the phases in order. Tick items as they are done. Commit after each phase.

## Phase 0: Setup

- [ ] `uv sync`, confirm Python 3.12 (built with Python 3.14 and pip, uv was not installed)
- [x] Run `python scripts/check_content.py` and confirm it passes on the untouched content
- [x] Create `.python-version`, keep `dev.sh` working

## Phase 1: Generator core

- [x] `build/content.py`: load `site.toml`, `data/*.yaml`, all content collections, sections sorted by filename
- [x] `build/render.py`: Jinja2 environment with autoescape, Markdown pipeline, `{{ site.* }}` token replacement, heading anchors, reading time
- [x] `build/checks.py`: all build time checks listed in `ARCHITECTURE.md`
- [x] `build/build.py`: clean `dist/`, run the pipeline, print a summary
- [x] Future dated and draft posts hidden, work section hidden when empty

## Phase 2: Templates and structure (design comes from the owner)

- [x] `templates/base.html` with the full SEO head, skip link, header, footer, floating WhatsApp button
- [x] Section partials for every section type in `CONTENT_MODEL.md`, matching `PAGE_MAP.md`
- [x] Page templates: page, service, services index, blog index, blog post, tag page, work pages, contact, legal, 404
- [x] Wire up the brand assets that already exist: favicon set and manifest in the head, `favicon.ico`, `apple-touch-icon.png` and `site.webmanifest` copied to the root of `dist/`, Geist `@font-face` rules with preload, logo in header and footer, service icons from `static/images/icons/`
- [x] `static/css/tokens.css` with neutral placeholder values for colour, type scale, spacing and radius
- [x] Minimal neutral CSS so every page is readable and usable
- [x] Design described by the owner and built, see `DESIGN.md`

## Phase 3: SEO layer

- [x] `build/seo.py`: head tags, JSON-LD for every page type, sitemap, robots, RSS
- [x] Breadcrumbs with `BreadcrumbList`
- [x] Canonical, Open Graph, Twitter tags on every page
- [x] Paginated blog with `rel` links, tag and category pages
- [x] `_headers` and `_redirects` for Cloudflare Pages

## Phase 4: Behaviour

- [x] Mobile menu (`nav.js`), accessible, closes on link click and Escape
- [x] Contact form (`form.js`): validation, honeypot, inline success and error, works without JS
- [x] WhatsApp links use the pre filled message from `site.toml`
- [x] Blog: table of contents, copy link on headings, related posts (the optional search was not built)

## Phase 5: Quality gate

- [x] `scripts/check_content.py` passes
- [ ] Lighthouse mobile 95 or more on home, a service page, a blog post
- [ ] Rich Results Test passes for Organization, Service, FAQPage, BlogPosting
- [ ] Check at 360, 768 and 1280 px, keyboard only, and with a screen reader quick pass
- [x] Link check on `dist/`
- [x] No em dash or en dash anywhere in `dist/` (the check script scans text files, extend it to cover `dist/` for this check)

## Phase 6: Launch

- [ ] Resolve everything in `FACTS_TO_CONFIRM.md` and `ASSETS_NEEDED.md`
- [ ] Connect Cloudflare Pages, set domain, redirect `www`
- [ ] Add Search Console and Bing Webmaster Tools, submit sitemap
- [ ] Create Google Business Profile
- [ ] Turn on Cloudflare Web Analytics
- [ ] Set a daily deploy hook so scheduled blog posts publish on time

## Phase 7: After launch

- [ ] Publish the first real case study and turn on the Work section
- [ ] Add client logos only after written permission
- [ ] One blog post every two weeks, written against `CONTENT_VOICE.md`
- [ ] Review Search Console monthly
