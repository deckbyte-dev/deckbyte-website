# Deckbyte website

Source for the Deckbyte marketing website (deckbyte.in). Deckbyte is a web development and design company in Kodungallur, Thrissur, Kerala.

The content, the static site generator, the templates and the design are in this repository. `CLAUDE.md` plus the files in `docs/` explain the rules the build follows.

## Run it on Windows

```powershell
.\dev.ps1
```

Then open http://localhost:3000. The generator, templates, styles and design are in place, see `docs/DESIGN.md`.

## How to use this with Claude Code

1. Unzip, then `cd deckbyte-web`.
2. `git init && git add -A && git commit -m "chore: initial content and brief"`.
3. Run `claude` in this folder. It reads `CLAUDE.md` automatically.
4. Paste the prompt from `docs/STARTER_PROMPT.md`.
5. Before publishing, work through `docs/FACTS_TO_CONFIRM.md` and `docs/ASSETS_NEEDED.md`.

## What is in here

```
deckbyte-web/
├── CLAUDE.md                 Instructions for Claude Code (read first)
├── README.md
├── site.toml                 Site wide settings: name, contact, social, build options
├── pyproject.toml            Python dependencies (managed with uv)
├── content/                  All copy, one folder per page or collection
│   ├── home/                 index.md + sections/
│   ├── about/                index.md + sections/
│   ├── services/             index.md + one file per service
│   ├── work/                 index.md + case study template (hidden until real projects exist)
│   ├── blog/                 index.md + one markdown file per post
│   ├── contact/              index.md + sections/ (form settings live here)
│   ├── legal/                privacy-policy.md, terms.md
│   └── 404/
├── data/                     Shared data: nav.yaml, process.yaml, clients.yaml, team.yaml
├── docs/                     Architecture, content model, SEO rules, tasks, open questions
├── scripts/check_content.py  Content checks (no dashes, SEO lengths, banned words, links)
├── build/                    Static site generator goes here (to be written)
├── templates/                Jinja2 templates go here (to be written)
└── static/
    ├── images/brand/         Logo (SVG and PNG), icon, favicon set, web manifest
    ├── images/icons/         Service, interface and social icons (SVG)
    ├── images/og/            Default social sharing image
    ├── fonts/geist/          Geist and Geist Mono (variable)
    ├── css/, js/             Empty, Claude Code fills these
    └── blog-thumbnails/      Empty, one image per post is needed
```

Design is deliberately not decided here. The structure, the copy and the brand files are ready, and the visual design is described to Claude Code in the conversation.

## Content checks

```bash
python scripts/check_content.py
```

Run it before every commit. It fails if it finds an em dash or en dash, an SEO title or description that is too long, a broken internal link, a missing blog field, or a phrase from the banned word list.

## Adding things later

* **New service:** add `content/services/<slug>.md`. Nothing else.
* **New blog post:** add `content/blog/<slug>.md` and a thumbnail in `static/blog-thumbnails/`.
* **New case study:** copy `content/work/_template.md` to `content/work/<slug>.md`.
* **New page:** add `content/<page>/index.md`.
