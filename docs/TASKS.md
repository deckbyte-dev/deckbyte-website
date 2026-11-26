# Build plan

Work through the phases in order. Tick items as they are done. Commit after each phase.

## Phase 0: Setup

- [ ] `uv sync`, confirm Python 3.12
- [ ] Run `python scripts/check_content.py` and confirm it passes on the untouched content
- [ ] Create `.python-version`, keep `dev.sh` working

## Phase 1: Generator core

- [ ] `build/content.py`: load `site.toml`, `data/*.yaml`, all content collections, sections sorted by filename
- [ ] `build/render.py`: Jinja2 environment with autoescape, Markdown pipeline, `{{ site.* }}` token replacement, heading anchors, reading time
- [ ] `build/checks.py`: all build time checks listed in `ARCHITECTURE.md`
- [ ] `build/build.py`: clean `dist/`, run the pipeline, print a summary
- [ ] Future dated and draft posts hidden, work section hidden when empty

## Phase 2: Templates and structure (design comes from the owner)

- [ ] `templates/base.html` with the full SEO head, skip link, header, footer, floating WhatsApp button
- [ ] Section partials for every section type in `CONTENT_MODEL.md`, matching `PAGE_MAP.md`
- [ ] Page templates: page, service, services index, blog index, blog post, tag page, work pages, contact, legal, 404
- [ ] Wire up the brand assets that already exist: favicon set and manifest in the head, `favicon.ico`, `apple-touch-icon.png` and `site.webmanifest` copied to the root of `dist/`, Geist `@font-face` rules with preload, logo in header and footer, service icons from `static/images/icons/`
- [ ] `static/css/tokens.css` with neutral placeholder values for colour, type scale, spacing and radius
- [ ] Minimal neutral CSS so every page is readable and usable
- [ ] Stop and wait. The owner will describe the design in the conversation. Do not choose a visual style before that.

## Phase 3: SEO layer

- [ ] `build/seo.py`: head tags, JSON-LD for every page type, sitemap, robots, RSS
- [ ] Breadcrumbs with `BreadcrumbList`
- [ ] Canonical, Open Graph, Twitter tags on every page
- [ ] Paginated blog with `rel` links, tag and category pages
- [ ] `_headers` and `_redirects` for Cloudflare Pages

## Phase 4: Behaviour

- [ ] Mobile menu (`nav.js`), accessible, closes on link click and Escape
- [ ] Contact form (`form.js`): validation, honeypot, inline success and error, works without JS
- [ ] WhatsApp links use the pre filled message from `site.toml`
- [ ] Blog: table of contents, copy link on headings, related posts, optional client side search over a small JSON index

## Phase 5: Quality gate

- [ ] `scripts/check_content.py` passes
- [ ] Lighthouse mobile 95 or more on home, a service page, a blog post
- [ ] Rich Results Test passes for Organization, Service, FAQPage, BlogPosting
- [ ] Check at 360, 768 and 1280 px, keyboard only, and with a screen reader quick pass
- [ ] Link check on `dist/`
- [ ] No em dash or en dash anywhere in `dist/` (the check script scans text files, extend it to cover `dist/` for this check)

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
