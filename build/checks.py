"""Build time validation. Errors stop the build, warnings are printed."""

from __future__ import annotations

import gzip
import re
from html.parser import HTMLParser
from pathlib import Path

from content import CONTENT, ROOT, Content
from render import exists

# Built from code points so this file stays free of the characters.
DASHES = (chr(0x2014), chr(0x2013))

REQUIRED = {
    "services": ["title", "short", "order", "icon", "includes", "related", "faq", "seo_title", "seo_description", "updated"],
    "blog": ["title", "description", "date", "updated", "author", "category", "tags", "thumbnail", "thumbnail_alt", "seo_description"],
    "work": ["title", "client", "sector", "services", "summary", "date", "thumbnail", "seo_title", "seo_description", "updated"],
    "legal": ["title", "review_needed", "seo_title", "seo_description", "updated"],
    "page": ["seo_title", "seo_description", "updated"],
}

SECTION_TYPES = {
    "hero", "text", "services_grid", "steps", "features", "faq", "cta", "team",
    "logos", "work_preview", "contact_form", "contact_details",
}


def check_sources(data: Content, errors: list, warnings: list) -> None:
    groups = [
        ("services", data.services),
        ("blog", data.posts + [d for d, _ in data.hidden_posts]),
        ("work", data.work),
        ("legal", data.legal),
        ("page", list(data.pages.values()) + list(data.indexes.values())),
    ]
    for kind, docs in groups:
        slugs = set()
        for doc in docs:
            for key in REQUIRED[kind]:
                if doc.meta.get(key) in (None, "", []):
                    errors.append(f"{doc.rel}: missing required key '{key}'")
            if doc.slug in slugs and kind != "page":
                errors.append(f"{doc.rel}: duplicate slug '{doc.slug}'")
            slugs.add(doc.slug)

    service_slugs = {d.slug for d in data.services}
    for doc in data.services:
        for slug in doc.get("related", []):
            if slug not in service_slugs:
                errors.append(f"{doc.rel}: related service '{slug}' does not exist")

    for doc in data.posts:
        if not exists(doc.get("thumbnail", "")):
            errors.append(f"{doc.rel}: thumbnail file not found: {doc.get('thumbnail')}")
        if len(doc.body.split()) < 500:
            warnings.append(f"{doc.rel}: blog post is under 500 words")
    for doc, _ in data.hidden_posts:
        if not exists(doc.get("thumbnail", "")):
            warnings.append(f"{doc.rel}: thumbnail not found yet: {doc.get('thumbnail')}")

    for page in data.pages.values():
        for section in page.sections:
            if section.get("type") not in SECTION_TYPES and not (ROOT / "templates" / "sections" / f"{section.get('type')}.html").is_file():
                errors.append(f"{section.rel}: unknown section type '{section.get('type')}'")

    for doc in data.legal:
        if doc.get("review_needed"):
            warnings.append(f"{doc.rel}: legal text still needs review (review_needed is true)")

    for path in list(CONTENT.rglob("*.md")) + list((ROOT / "data").rglob("*.yaml")):
        text = path.read_text(encoding="utf-8")
        rel = path.relative_to(ROOT).as_posix()
        if any(ch in text for ch in DASHES):
            errors.append(f"{rel}: contains an em dash or en dash")
        if not path.name.startswith("_") and re.search(r"\bTODO\b", text):
            errors.append(f"{rel}: contains TODO")


def check_meta(pages: list, errors: list) -> None:
    """pages: list of dicts with url, title, description."""
    titles, descriptions = {}, {}
    for page in pages:
        url, title, desc = page["url"], page["title"], page["description"]
        if len(title) > 60:
            errors.append(f"{url}: SEO title is {len(title)} characters, maximum is 60")
        if len(desc) > 155:
            errors.append(f"{url}: SEO description is {len(desc)} characters, maximum is 155")
        if len(desc) < 70:
            errors.append(f"{url}: SEO description is {len(desc)} characters, minimum is 70")
        if title in titles:
            errors.append(f"{url}: SEO title duplicates {titles[title]}")
        if desc in descriptions:
            errors.append(f"{url}: SEO description duplicates {descriptions[desc]}")
        titles[title], descriptions[desc] = url, url


class _Scan(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links, self.h1, self.no_alt = [], 0, 0

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "h1":
            self.h1 += 1
        if tag == "img" and "alt" not in attrs:
            self.no_alt += 1
        for key in ("href", "src", "action"):
            value = attrs.get(key)
            if value and value.startswith("/") and not value.startswith("//"):
                self.links.append(value)
        if attrs.get("srcset"):
            self.links += [part.split()[0] for part in attrs["srcset"].split(",") if part.strip().startswith("/")]


def check_output(dist: Path, errors: list, warnings: list) -> None:
    for path in dist.rglob("*"):
        if not path.is_file() or path.suffix not in {".html", ".xml", ".txt", ".css", ".js", ".webmanifest", ".json"}:
            continue
        rel = "/" + path.relative_to(dist).as_posix()
        text = path.read_text(encoding="utf-8")
        if any(ch in text for ch in DASHES):
            errors.append(f"dist{rel}: contains an em dash or en dash")
        if path.suffix != ".html":
            continue
        if "lorem ipsum" in text.lower() or re.search(r"\bTODO\b", text):
            errors.append(f"dist{rel}: contains placeholder text")
        scan = _Scan()
        scan.feed(text)
        if scan.h1 != 1:
            errors.append(f"dist{rel}: has {scan.h1} h1 headings, expected exactly 1")
        if scan.no_alt:
            warnings.append(f"dist{rel}: {scan.no_alt} image(s) missing alt text")
        for link in scan.links:
            target = link.split("#")[0].split("?")[0]
            if not target:
                continue
            file = dist / target.lstrip("/")
            if target.endswith("/"):
                file = file / "index.html"
            if not file.is_file():
                errors.append(f"dist{rel}: broken internal link {link}")


def budget(dist: Path, warnings: list) -> str:
    """Compressed size of the home page HTML, CSS and JavaScript."""
    home = (dist / "index.html").read_text(encoding="utf-8")
    assets = set(re.findall(r'(?:href|src)="(/static/(?:css|js)/[^"?]+)', home))
    sizes = {"html": len(gzip.compress(home.encode()))}
    for asset in assets:
        kind = asset.rsplit(".", 1)[1]
        sizes[kind] = sizes.get(kind, 0) + len(gzip.compress((dist / asset.lstrip("/")).read_bytes()))
    total = sum(sizes.values())
    if total > 100 * 1024:
        warnings.append(f"home page is {total / 1024:.1f} KB compressed, budget is 100 KB")
    if sizes.get("js", 0) > 10 * 1024:
        warnings.append(f"home page JavaScript is {sizes['js'] / 1024:.1f} KB compressed, budget is 10 KB")
    parts = ", ".join(f"{k} {v / 1024:.1f} KB" for k, v in sorted(sizes.items()))
    return f"{total / 1024:.1f} KB compressed ({parts})"
