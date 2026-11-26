"""Jinja2 environment, template filters and the Markdown pipeline."""

from __future__ import annotations

import math
import re
import struct
from functools import lru_cache
from pathlib import Path

import markdown as md_lib
from jinja2 import Environment, FileSystemLoader, StrictUndefined
from markupsafe import Markup, escape

from content import ROOT, STATIC

TEMPLATES = ROOT / "templates"

EXTENSIONS = ["fenced_code", "tables", "toc", "attr_list", "codehilite", "sane_lists"]


def image_size(src: str):
    """Width and height of a local PNG, WebP or SVG file, or None."""
    path = ROOT / src.lstrip("/")
    if not src.startswith("/") or not path.is_file():
        return None
    head = path.read_bytes()[:4096]
    if head[:8] == b"\x89PNG\r\n\x1a\n":
        return struct.unpack(">II", head[16:24])
    if head[:4] == b"RIFF" and head[8:12] == b"WEBP":
        kind = head[12:16]
        if kind == b"VP8 ":
            w, h = struct.unpack("<HH", head[26:30])
            return w & 0x3FFF, h & 0x3FFF
        if kind == b"VP8L":
            bits = int.from_bytes(head[21:25], "little")
            return (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1
        if kind == b"VP8X":
            return int.from_bytes(head[24:27], "little") + 1, int.from_bytes(head[27:30], "little") + 1
    box = re.search(rb'viewBox="[\d.]+ [\d.]+ ([\d.]+) ([\d.]+)"', head)
    if box:
        return round(float(box.group(1))), round(float(box.group(2)))
    return None


def _image_attrs(match):
    tag = match.group(0)
    src = re.search(r'src="([^"]+)"', tag)
    extra = ' loading="lazy" decoding="async"'
    size = image_size(src.group(1)) if src else None
    if size and "width=" not in tag:
        extra += f' width="{size[0]}" height="{size[1]}"'
    return tag[:4] + extra + tag[4:]


def markdown(text: str, anchors: bool = False):
    """Return (html, toc_tokens)."""
    config = {"codehilite": {"guess_lang": False, "css_class": "code"}}
    if anchors:
        config["toc"] = {
            "permalink": "#",
            "permalink_class": "anchor",
            "permalink_title": "Link to this section",
            "toc_depth": "2-3",
        }
    engine = md_lib.Markdown(extensions=EXTENSIONS, extension_configs=config)
    html = engine.convert(text or "")
    html = re.sub(r"<img [^>]+>", _image_attrs, html)
    html = html.replace("<table>", '<div class="table-wrap" tabindex="0"><table>').replace("</table>", "</table></div>")
    if anchors:
        html = html.replace('title="Link to this section">#</a>', f'title="Link to this section">{icon("link")}</a>')
    return html, engine.toc_tokens


def md(text) -> Markup:
    return Markup(markdown(str(text or ""))[0])


def md_inline(text) -> Markup:
    html = markdown(str(text or ""))[0]
    if html.startswith("<p>") and html.endswith("</p>") and html.count("<p>") == 1:
        html = html[3:-4]
    return Markup(html)


@lru_cache(maxsize=None)
def _icon_source(name: str) -> str:
    path = STATIC / "images" / "icons" / f"{name}.svg"
    if not path.is_file():
        raise FileNotFoundError(f"icon '{name}' is missing from static/images/icons/")
    svg = re.sub(r"<!--.*?-->", "", path.read_text(encoding="utf-8"), flags=re.DOTALL)
    svg = svg[svg.index("<svg"):]
    opening = svg[: svg.index(">") + 1]
    cleaned = re.sub(r'\s(width|height|class|role|aria-[\w-]+)="[^"]*"', "", opening)
    return (cleaned + svg[len(opening):]).strip()


def icon(name: str, css: str = "") -> Markup:
    classes = f"icon {css}".strip()
    svg = _icon_source(name)
    return Markup(svg.replace("<svg", f'<svg class="{classes}" aria-hidden="true" focusable="false"', 1))


@lru_cache(maxsize=None)
def logo_parts() -> dict:
    """Paths of the brand logo, split into mark and wordmark letters."""
    svg = (STATIC / "images" / "brand" / "logo-white.svg").read_text(encoding="utf-8")
    paths = re.findall(r'<path fill="(#[0-9A-Fa-f]{6})" d="([^"]+)"', svg)
    return {
        "mark": [d for fill, d in paths if fill.upper() == "#CC0E4E"],
        "letters": [d for fill, d in paths if fill.upper() != "#CC0E4E"],
    }


def words(text, start: int = 0) -> Markup:
    """Wrap each word so CSS can reveal them one by one."""
    out = []
    for index, word in enumerate(str(text).split()):
        out.append(f'<span class="w"><span style="--i:{start + index}">{escape(word)}</span></span>')
    return Markup(" ".join(out))


def lit(html) -> Markup:
    """Wrap words of paragraph text for the scroll highlight effect."""
    def paragraph(match):
        parts = re.split(r"(<[^>]+>)", match.group(1))
        for i, part in enumerate(parts):
            if not part.startswith("<"):
                parts[i] = re.sub(r"\S+", lambda m: f'<span class="lw">{m.group(0)}</span>', part)
        return "<p>" + "".join(parts) + "</p>"

    return Markup(re.sub(r"<p>(.*?)</p>", paragraph, str(html), flags=re.DOTALL))


def reading_time(text: str) -> int:
    return max(1, math.ceil(len(text.split()) / 200))


def nice_date(value) -> str:
    return f"{value.day} {value.strftime('%B %Y')}"


def slugify(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", str(value).lower()).strip("-")


def minify_html(html: str) -> str:
    keep = []

    def stash(match):
        keep.append(match.group(0))
        return f"\x00{len(keep) - 1}\x00"

    html = re.sub(r"<(pre|textarea|script|style)\b.*?</\1>", stash, html, flags=re.DOTALL)
    html = re.sub(r"<!--.*?-->", "", html, flags=re.DOTALL)
    html = re.sub(r"\s*\n\s*", "\n", html)
    html = re.sub(r"[ \t]{2,}", " ", html)
    return re.sub(r"\x00(\d+)\x00", lambda m: keep[int(m.group(1))], html).strip() + "\n"


def minify_css(css: str) -> str:
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.DOTALL)
    css = re.sub(r"\s+", " ", css)
    css = re.sub(r"\s*([{};,])\s*", r"\1", css)
    css = re.sub(r":\s+", ":", css)
    return css.replace(";}", "}").strip() + "\n"


def minify_js(js: str) -> str:
    js = re.sub(r"^\s*/\*.*?\*/\s*$", "", js, flags=re.DOTALL | re.MULTILINE)
    lines = (line.strip() for line in js.splitlines())
    return "\n".join(line for line in lines if line and not line.startswith("//")) + "\n"


def environment() -> Environment:
    env = Environment(
        loader=FileSystemLoader(TEMPLATES),
        autoescape=True,
        undefined=StrictUndefined,
        trim_blocks=True,
        lstrip_blocks=True,
    )
    env.filters.update(md=md, md_inline=md_inline, words=words, lit=lit, nice_date=nice_date, slugify=slugify)
    env.globals.update(icon=icon, logo=logo_parts(), image_size=image_size)
    return env


def exists(src: str) -> bool:
    return bool(src) and (Path(ROOT) / src.lstrip("/")).is_file()
