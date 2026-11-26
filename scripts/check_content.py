#!/usr/bin/env python3
"""Content checks for the Deckbyte site.

Run from the project root:
    python scripts/check_content.py

Exits with code 1 when any error is found. Warnings never fail the run.

Checks:
  * no em dash, en dash or similar characters in any text file
  * no spaced double hyphen used as a dash
  * valid YAML front matter on every Markdown file in content/
  * SEO title and description lengths, and uniqueness
  * required front matter for blog posts, services and legal pages
  * banned words and phrases in content/ and data/
  * internal links point to a page that will exist
  * related service slugs exist
  * TODO markers in published content (warning)
"""

from __future__ import annotations

import re
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.exit("PyYAML is required. Install it with: pip install pyyaml")

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
DATA = ROOT / "data"

TEXT_SUFFIXES = {".md", ".yaml", ".yml", ".toml", ".py", ".html", ".css", ".js", ".txt", ".json", ".sh"}
SKIP_DIRS = {".git", "dist", ".venv", "venv", "__pycache__", "node_modules"}

# Built from code points so this file itself stays free of the characters.
FORBIDDEN_CHARS = {
    chr(0x2014): "em dash",
    chr(0x2013): "en dash",
    chr(0x2015): "horizontal bar",
    chr(0x2012): "figure dash",
    chr(0x2E3A): "two em dash",
    chr(0x2E3B): "three em dash",
}

BANNED = [
    "seamless", "elevate", "unlock", "leverage", "cutting-edge", "cutting edge",
    "state-of-the-art", "state of the art", "tailored", "robust", "game-changer",
    "game changer", "game changing", "game-changing", "delve", "in today's",
    "digital landscape", "landscape of", "empower", "synergy", "holistic",
    "world-class", "world class", "best-in-class", "innovative", "revolutionize",
    "revolutionise", "next level", "next-level", "one-stop", "end-to-end",
    "dive into", "ever-evolving", "testament", "vibrant", "bespoke", "passionate",
    "unleash", "supercharge", "turnkey",
]

SEO_TITLE_MAX = 60
SEO_DESC_MIN, SEO_DESC_MAX = 70, 155

errors: list[str] = []
warnings: list[str] = []


def rel(path: Path) -> str:
    return str(path.relative_to(ROOT))


def err(path: Path, msg: str) -> None:
    errors.append(f"{rel(path)}: {msg}")


def warn(path: Path, msg: str) -> None:
    warnings.append(f"{rel(path)}: {msg}")


def iter_text_files():
    for path in ROOT.rglob("*"):
        if not path.is_file():
            continue
        if any(part in SKIP_DIRS for part in path.relative_to(ROOT).parts):
            continue
        if path.suffix in TEXT_SUFFIXES or path.name in {".gitignore"}:
            yield path


def split_front_matter(raw: str):
    """Return (meta dict, body str, error str or None)."""
    if not raw.startswith("---"):
        return {}, raw, None
    parts = raw.split("---", 2)
    if len(parts) < 3:
        return {}, raw, "front matter is not closed with ---"
    try:
        meta = yaml.safe_load(parts[1]) or {}
    except yaml.YAMLError as exc:
        return {}, parts[2], f"invalid YAML front matter: {str(exc).splitlines()[0]}"
    if not isinstance(meta, dict):
        return {}, parts[2], "front matter must be a mapping"
    return meta, parts[2], None


def strip_code(body: str) -> str:
    return re.sub(r"```.*?```", "", body, flags=re.DOTALL)


# 1. Forbidden characters and dash like patterns ---------------------------

def check_dashes() -> None:
    for path in iter_text_files():
        text = path.read_text(encoding="utf-8", errors="replace")
        for lineno, line in enumerate(text.splitlines(), 1):
            for ch, name in FORBIDDEN_CHARS.items():
                if ch in line:
                    err(path, f"line {lineno}: contains {name}")
            if " -- " in line and path.suffix in {".md", ".yaml", ".yml"}:
                err(path, f"line {lineno}: spaced double hyphen used as a dash")
            if path.suffix == ".md" and path.is_relative_to(CONTENT):
                stripped = line.lstrip()
                if not stripped.startswith(("- ", "* ", "---", "|", "#")) and re.search(r"\w \- \w", line):
                    warn(path, f"line {lineno}: spaced hyphen looks like a dash, use a comma or full stop")


# 2. Load all content --------------------------------------------------------

pages: dict[Path, dict] = {}
bodies: dict[Path, str] = {}


def load_content() -> None:
    for path in sorted(CONTENT.rglob("*.md")):
        raw = path.read_text(encoding="utf-8")
        meta, body, problem = split_front_matter(raw)
        if problem:
            err(path, problem)
        if not raw.startswith("---"):
            err(path, "missing front matter")
        pages[path] = meta
        bodies[path] = body


def is_section(path: Path) -> bool:
    return "sections" in path.relative_to(CONTENT).parts


def is_hidden(path: Path) -> bool:
    return path.name.startswith("_")


# 3. SEO fields ----------------------------------------------------------------

def check_seo() -> None:
    seen_titles: dict[str, Path] = {}
    seen_descs: dict[str, Path] = {}
    for path, meta in pages.items():
        if is_section(path) or is_hidden(path):
            continue
        if meta.get("published") is False or meta.get("draft") is True:
            continue
        title = meta.get("seo_title")
        desc = meta.get("seo_description")
        is_blog_post = path.parent.name == "blog" and path.name != "index.md"
        if not title and not is_blog_post:
            err(path, "missing seo_title")
        if not desc:
            err(path, "missing seo_description")
        if title:
            title = str(title)
            if len(title) > SEO_TITLE_MAX:
                err(path, f"seo_title is {len(title)} characters, maximum is {SEO_TITLE_MAX}")
            if title in seen_titles:
                err(path, f"seo_title duplicates {rel(seen_titles[title])}")
            seen_titles[title] = path
        if desc:
            desc = str(desc)
            if len(desc) > SEO_DESC_MAX:
                err(path, f"seo_description is {len(desc)} characters, maximum is {SEO_DESC_MAX}")
            elif len(desc) < SEO_DESC_MIN:
                err(path, f"seo_description is {len(desc)} characters, minimum is {SEO_DESC_MIN}")
            if desc in seen_descs:
                err(path, f"seo_description duplicates {rel(seen_descs[desc])}")
            seen_descs[desc] = path
        if not meta.get("updated"):
            err(path, "missing updated date")


# 4. Required keys per type ------------------------------------------------------

BLOG_KEYS = ["title", "description", "date", "updated", "author", "category", "tags", "thumbnail", "thumbnail_alt"]
SERVICE_KEYS = ["title", "short", "order", "icon", "includes", "related", "faq"]
LEGAL_KEYS = ["title", "review_needed"]
WORK_KEYS = ["title", "client", "sector", "services", "summary", "date", "thumbnail"]


def check_required_keys() -> None:
    for path, meta in pages.items():
        if is_hidden(path) or is_section(path):
            continue
        folder = path.relative_to(CONTENT).parts[0]
        if path.name == "index.md":
            continue
        required = {"blog": BLOG_KEYS, "services": SERVICE_KEYS, "legal": LEGAL_KEYS, "work": WORK_KEYS}.get(folder)
        if not required:
            continue
        for key in required:
            if key not in meta or meta[key] in (None, "", []):
                err(path, f"missing required key '{key}'")
        if folder == "blog" and meta.get("date"):
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(meta["date"])):
                err(path, "date must be YYYY-MM-DD")
            words = len(bodies[path].split())
            if words < 500:
                warn(path, f"only {words} words, aim for 700 or more")
        if folder == "blog":
            thumb = ROOT / str(meta.get("thumbnail", "")).lstrip("/")
            if meta.get("thumbnail") and not thumb.exists():
                warn(path, f"thumbnail not found yet: {meta['thumbnail']}")


# 5. Banned words --------------------------------------------------------------------

def check_banned() -> None:
    targets = list(CONTENT.rglob("*.md")) + list(DATA.rglob("*.yaml"))
    for path in targets:
        text = path.read_text(encoding="utf-8")
        _, body, _ = split_front_matter(text) if path.suffix == ".md" else ({}, text, None)
        haystack = (text if path.suffix == ".md" else body).lower()
        for lineno, line in enumerate(haystack.splitlines(), 1):
            for word in BANNED:
                if re.search(r"(?<![a-z])" + re.escape(word) + r"(?![a-z])", line):
                    err(path, f"line {lineno}: banned phrase '{word}'")


# 6. Links -------------------------------------------------------------------------------

def known_urls() -> set[str]:
    urls = {"/", "/about/", "/services/", "/contact/", "/blog/", "/work/", "/contact/thanks/", "/404.html"}
    for path, meta in pages.items():
        if is_section(path) or is_hidden(path) or path.name == "index.md":
            continue
        folder = path.relative_to(CONTENT).parts[0]
        slug = path.stem
        if folder == "services":
            urls.add(f"/services/{slug}/")
        elif folder == "blog":
            urls.add(f"/blog/{slug}/")
        elif folder == "work":
            urls.add(f"/work/{slug}/")
        elif folder == "legal":
            urls.add(f"/{slug}/")
    return urls


LINK_RE = re.compile(r"(?:\]\(|href:\s*[\"']?)(/[^)\s\"'#]*)")


def check_links() -> None:
    urls = known_urls()
    files = list(CONTENT.rglob("*.md")) + list(DATA.rglob("*.yaml"))
    for path in files:
        text = path.read_text(encoding="utf-8")
        for match in LINK_RE.finditer(text):
            target = match.group(1)
            if target.startswith(("/static/", "//")):
                continue
            if target not in urls:
                err(path, f"internal link does not match any page: {target}")


def check_related() -> None:
    slugs = {p.stem for p in (CONTENT / "services").glob("*.md") if p.name != "index.md" and not is_hidden(p)}
    for path, meta in pages.items():
        if path.parent.name == "services" and path.name != "index.md":
            for slug in meta.get("related", []) or []:
                if slug not in slugs:
                    err(path, f"related service '{slug}' does not exist")


# 7. TODO markers --------------------------------------------------------------------------

def check_todo() -> None:
    for path, meta in pages.items():
        if is_hidden(path) or meta.get("published") is False:
            continue
        if re.search(r"\bTODO\b", bodies[path]) or re.search(r"\bTODO\b", str(meta)):
            warn(path, "contains TODO")


def main() -> int:
    check_dashes()
    load_content()
    check_seo()
    check_required_keys()
    check_banned()
    check_links()
    check_related()
    check_todo()

    for line in warnings:
        print(f"WARN   {line}")
    for line in errors:
        print(f"ERROR  {line}")

    print(f"\n{len(pages)} content files checked, {len(errors)} errors, {len(warnings)} warnings.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
