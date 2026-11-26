# CLAUDE.md

## What this project is

The marketing website for **Deckbyte**, a web development and design company in Kodungallur, Thrissur district, Kerala, India. The site has one job: rank for service searches (local and national) and turn visitors into enquiries by contact form, WhatsApp or phone.

The copy is already written and lives in `content/` and `data/`. Your job is to build everything around it: the static site generator, templates, CSS, minimal JavaScript and the deploy setup.

## Read these first, in order

1. `docs/ARCHITECTURE.md` for folders, URLs, build pipeline and templates
2. `docs/CONTENT_MODEL.md` for the front matter of every content type
3. `docs/SEO_REQUIREMENTS.md` for the technical SEO that must ship
4. `docs/CONTENT_VOICE.md` for the writing rules (needed whenever you touch copy)
5. `docs/PAGE_MAP.md` for every page, its sections and their order
6. `docs/BRAND.md` for the logo files, brand colour and fonts
7. `docs/TASKS.md` for the phased checklist
8. `docs/FACTS_TO_CONFIRM.md` and `docs/ASSETS_NEEDED.md` for what is still open

## Stack

* Python 3.12 with `uv`
* Jinja2 for templates, `markdown` for body text, `python-frontmatter` and `PyYAML` for content, Pygments for code blocks
* Plain HTML and CSS. Vanilla JavaScript only where needed (menu toggle, form submit). No frontend framework, no Tailwind, no CSS preprocessor
* Output goes to `dist/`. Hosting is Cloudflare Pages: build command `uv run build/build.py` (or `python3 build/build.py` after `pip install .`), output directory `dist`

## Hard rules

1. **Never write an em dash or an en dash.** Not in copy, not in code comments, not in commit messages, not in templates. Use a comma, a period, a colon or brackets. For ranges write "2 to 4 weeks". `scripts/check_content.py` enforces this and must pass before every commit.
2. **Do not rewrite the copy.** The files in `content/` are the source of truth. If you believe a sentence should change, say so and let the owner decide. If you must edit, follow `docs/CONTENT_VOICE.md`.
3. **Do not invent facts.** No made up clients, testimonials, case studies, statistics, awards, prices or team members. If something is missing, leave the section hidden (`show: false`) and list it in `docs/FACTS_TO_CONFIRM.md`.
4. **The engine must be generic.** Adding a Markdown file to `content/services/`, `content/blog/` or `content/work/` must create the page, the navigation entry, the sitemap entry, the structured data and the related links with no code change.
5. **Fail the build loudly.** Missing required front matter, a duplicate slug, a broken internal link, an SEO title over 60 characters or a description over 155 must stop the build with a clear message.
6. **Mobile first.** Most visitors arrive on a phone over mobile data. Design and test at 360px width first.
7. **Performance budget.** Home page under 100 KB of HTML, CSS and JS combined (compressed), no render blocking third party requests, fonts self-hosted, every image has width and height, below the fold images are lazy loaded. Lighthouse target: 95 or more in all four categories on mobile.
8. **Accessibility.** Semantic landmarks, one `h1` per page, visible focus states, colour contrast AA, labels on every form field, skip link, `prefers-reduced-motion` respected.

## Design

Do not make visual design decisions on your own. The owner will describe the design (layout, use of colour, style, motion) in the conversation. Until then, build the generator, the templates and the HTML structure with minimal, neutral styling.

Brand assets are already in the repo:

* `static/images/brand/` has the logo in several versions, the icon, the favicon set and the web manifest
* `static/images/icons/` has service, interface and social icons (SVG, `currentColor`)
* `static/images/og/default.png` is the fallback social sharing image
* `static/fonts/geist/` has Geist and Geist Mono (variable, WOFF2 and TTF). Use Geist for text and Geist Mono for code
* `docs/BRAND.md` lists the brand colour values and which file to use where

When design instructions arrive, put the values in `static/css/tokens.css` and style from there.

## Commands

```bash
uv sync                              # install dependencies
uv run build/build.py                # build to dist/
./dev.sh                             # build and serve on http://localhost:3000
uv run scripts/check_content.py      # content checks (run before every commit)
```

## Git

Small commits in conventional style (`feat:`, `fix:`, `content:`, `chore:`). Do not commit `dist/` or `.venv/`.

## Definition of done for any task

* `scripts/check_content.py` passes
* `build/build.py` completes with no warnings you cannot explain
* Pages checked at 360px and 1280px widths
* Nothing in the output contains an em dash, an en dash, a lorem ipsum or a `TODO`

When something is unclear, ask the owner instead of guessing.
