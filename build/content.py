"""Loaders for site settings, data files, pages and collections."""

from __future__ import annotations

import re
import tomllib
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import quote

import frontmatter
import yaml

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
DATA = ROOT / "data"
STATIC = ROOT / "static"

IST = timezone(timedelta(hours=5, minutes=30))

TOKEN_RE = re.compile(r"\{\{\s*(?:site\.(\w+)|(year))\s*\}\}")


class BuildError(Exception):
    """A problem that must stop the build."""


@dataclass
class Doc:
    path: Path
    meta: dict
    body: str
    slug: str
    url: str = ""
    sections: list = field(default_factory=list)

    @property
    def rel(self) -> str:
        return self.path.relative_to(ROOT).as_posix()

    def get(self, key, default=None):
        value = self.meta.get(key)
        return default if value is None else value


def today() -> date:
    return datetime.now(IST).date()


def as_date(value, doc_name: str) -> date:
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    try:
        return date.fromisoformat(str(value))
    except ValueError:
        raise BuildError(f"{doc_name}: '{value}' is not a YYYY-MM-DD date") from None


def load_site() -> dict:
    """Read site.toml and flatten the parts templates use most."""
    with open(ROOT / "site.toml", "rb") as handle:
        raw = tomllib.load(handle)
    site = dict(raw["site"])
    site["url"] = site["url"].rstrip("/")
    site.update(raw["contact"])
    site["whatsapp_base"] = site["whatsapp_url"]
    if site.get("whatsapp_message"):
        site["whatsapp_url"] = f"{site['whatsapp_base']}?text={quote(site['whatsapp_message'])}"
    for key in ("brand", "address", "social", "analytics", "form", "build"):
        site[key] = raw.get(key, {})
    return site


class Tokens:
    """Replace {{ site.xxx }} and {{ year }} inside any content string."""

    def __init__(self, site: dict):
        self.site = site

    def text(self, value: str, where: str) -> str:
        def swap(match):
            if match.group(2):
                return str(today().year)
            key = match.group(1)
            if key not in self.site or isinstance(self.site[key], dict):
                raise BuildError(f"{where}: unknown token site.{key}")
            return str(self.site[key])

        return TOKEN_RE.sub(swap, value)

    def deep(self, value, where: str):
        if isinstance(value, str):
            return self.text(value, where)
        if isinstance(value, list):
            return [self.deep(item, where) for item in value]
        if isinstance(value, dict):
            return {key: self.deep(item, where) for key, item in value.items()}
        return value


def load_doc(path: Path, tokens: Tokens) -> Doc:
    try:
        post = frontmatter.load(path, encoding="utf-8")
    except yaml.YAMLError as exc:
        raise BuildError(f"{path.relative_to(ROOT).as_posix()}: invalid front matter: {exc}") from None
    where = path.relative_to(ROOT).as_posix()
    return Doc(path, tokens.deep(dict(post.metadata), where), tokens.text(post.content, where), path.stem)


def load_page(name: str, tokens: Tokens) -> Doc:
    folder = CONTENT / name
    page = load_doc(folder / "index.md", tokens)
    page.slug = name
    for path in sorted((folder / "sections").glob("*.md")):
        section = load_doc(path, tokens)
        # "01-hero" becomes the key "hero"
        section.slug = re.sub(r"^\d+-", "", path.stem)
        page.sections.append(section)
    return page


def load_collection(name: str, tokens: Tokens) -> list[Doc]:
    docs = []
    for path in sorted((CONTENT / name).glob("*.md")):
        if path.name == "index.md" or path.name.startswith("_"):
            continue
        docs.append(load_doc(path, tokens))
    return docs


def load_data(name: str, tokens: Tokens) -> dict:
    path = DATA / f"{name}.yaml"
    raw = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    return tokens.deep(raw, f"data/{name}.yaml")


@dataclass
class Content:
    site: dict
    pages: dict
    services: list
    work: list
    posts: list
    hidden_posts: list
    legal: list
    indexes: dict
    nav: dict
    steps: list
    team: list
    clients: list


def load_all() -> Content:
    site = load_site()
    tokens = Tokens(site)
    pages = {name: load_page(name, tokens) for name in ("home", "about", "contact", "404")}

    # Any other folder with index.md and sections/ is a generic page.
    reserved = {"home", "about", "contact", "404", "services", "work", "blog", "legal"}
    for folder in sorted(CONTENT.iterdir()):
        if folder.is_dir() and folder.name not in reserved and (folder / "index.md").exists():
            pages[folder.name] = load_page(folder.name, tokens)

    for name, page in pages.items():
        page.url = {"home": "/", "404": "/404.html"}.get(name, f"/{name}/")

    indexes = {name: load_doc(CONTENT / name / "index.md", tokens) for name in ("services", "work", "blog")}

    services = [d for d in load_collection("services", tokens) if d.get("published", True)]
    services.sort(key=lambda d: (d.get("order", 999), d.slug))
    for doc in services:
        doc.url = f"/services/{doc.slug}/"

    work = [d for d in load_collection("work", tokens) if d.get("published", True)]
    work.sort(key=lambda d: str(d.get("date", "")), reverse=True)
    for doc in work:
        doc.url = f"/work/{doc.slug}/"

    posts, hidden = [], []
    show_future = site["build"].get("publish_future_posts", False)
    for doc in load_collection("blog", tokens):
        doc.url = f"/blog/{doc.slug}/"
        if "date" not in doc.meta:
            raise BuildError(f"{doc.rel}: missing required key 'date'")
        doc.meta["date"] = as_date(doc.meta["date"], doc.rel)
        doc.meta["updated"] = as_date(doc.get("updated", doc.meta["date"]), doc.rel)
        if doc.get("draft") or not doc.get("published", True):
            hidden.append((doc, "draft"))
        elif doc.meta["date"] > today() and not show_future:
            hidden.append((doc, f"scheduled for {doc.meta['date']}"))
        else:
            posts.append(doc)
    posts.sort(key=lambda d: (d.meta["date"], d.slug), reverse=True)

    legal = [d for d in load_collection("legal", tokens) if d.get("published", True)]
    for doc in legal:
        doc.url = f"/{doc.slug}/"

    return Content(
        site=site,
        pages=pages,
        services=services,
        work=work,
        posts=posts,
        hidden_posts=hidden,
        legal=legal,
        indexes=indexes,
        nav=load_data("nav", tokens),
        steps=load_data("process", tokens).get("steps", []),
        team=[p for p in load_data("team", tokens).get("team", []) if p.get("show")],
        clients=[c for c in load_data("clients", tokens).get("clients", []) if c.get("show")],
    )
