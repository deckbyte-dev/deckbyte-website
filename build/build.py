"""Build the Deckbyte site into dist/.

    python build/build.py
"""

from __future__ import annotations

import hashlib
import math
import re
import shutil
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import checks  # noqa: E402
import seo  # noqa: E402
from content import ROOT, STATIC, BuildError, Content, load_all, today  # noqa: E402
from render import environment, exists, markdown, minify_css, minify_html, minify_js, reading_time, slugify  # noqa: E402

DIST = ROOT / "dist"
CSS_ORDER = ["tokens.css", "base.css", "components.css", "pages.css"]


class Site:
    def __init__(self, data: Content):
        self.data = data
        self.site = data.site
        self.env = environment()
        self.meta: list = []
        self.sitemap: list = []
        self.count = 0
        self.warnings: list = []
        self.assets: dict = {}
        self.hidden_urls = {doc.url for doc, _ in data.hidden_posts}

    # Assets ---------------------------------------------------------------

    def copy_static(self) -> None:
        shutil.copytree(STATIC, DIST / "static", ignore=shutil.ignore_patterns(".gitkeep", "source", "*.ttf", "css", "js"))
        css = "".join((STATIC / "css" / name).read_text(encoding="utf-8") for name in CSS_ORDER)
        self.write_asset("css/site.css", minify_css(css))
        for path in sorted((STATIC / "js").glob("*.js")):
            self.write_asset(f"js/{path.name}", minify_js(path.read_text(encoding="utf-8")))
        for name in ("favicon.ico", "apple-touch-icon.png", "site.webmanifest"):
            shutil.copy(STATIC / "images" / "brand" / name, DIST / name)

    def write_asset(self, rel: str, text: str) -> None:
        target = DIST / "static" / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8", newline="\n")
        digest = hashlib.sha256(text.encode()).hexdigest()[:10]
        self.assets[Path(rel).stem] = f"/static/{rel}?v={digest}"

    # Shared context -------------------------------------------------------

    def navigation(self) -> dict:
        nav = self.data.nav

        def allowed(item):
            return not (item.get("requires") == "work" and not self.data.work)

        def children(item):
            if item.get("children_from") == "services":
                return [{"label": d.meta["title"], "href": d.url, "icon": d.meta["icon"], "short": d.meta["short"]} for d in self.data.services]
            return [link for link in item.get("links", []) if allowed(link)]

        header = [dict(item, children=children(item)) for item in nav["header"] if allowed(item)]
        footer = [dict(column, items=children(column)) for column in nav["footer"]["columns"]]
        return {
            "header": header,
            "cta": nav["header_cta"],
            "footer": footer,
            "blurb": nav["footer"]["blurb"],
            "copyright": nav["footer"]["copyright"],
        }

    # Writing pages --------------------------------------------------------

    def unlink_scheduled(self, html: str, url: str) -> str:
        """Links to posts that are not live yet become plain text until they are."""
        for hidden in self.hidden_urls:
            pattern = re.compile(r'<a href="' + re.escape(hidden) + r'(?:#[^"]*)?"[^>]*>(.*?)</a>', re.DOTALL)
            html, found = pattern.subn(r"\1", html)
            if found:
                self.warnings.append(f"{url}: link to {hidden} shown as text until that post is published")
        return html

    def write(self, template: str, url: str, *, title: str, description: str, graph=None, crumbs=None,
              lastmod=None, noindex=False, og_image=None, og_type="website", scripts=(), **context) -> None:
        site = self.site
        graph = list(graph or [])
        if crumbs:
            graph.append(seo.breadcrumb(site, crumbs))
        image = og_image or site["build"]["default_og_image"]
        if not exists(image):
            raise BuildError(f"{url}: og_image not found: {image}")
        page = {
            "url": url,
            "canonical": site["url"] + url,
            "title": title,
            "description": description,
            "noindex": noindex,
            "og_image": seo.absolute(site, image),
            "og_size": self.env.globals["image_size"](image) or (1200, 630),
            "og_type": og_type,
            "json_ld": seo.json_ld(graph),
            "crumbs": crumbs or [],
            "scripts": ["nav", "motion", *scripts],
        }
        html = self.env.get_template(template).render(
            site=site, page=page, nav=self.nav, assets=self.assets, data=self.data, year=today().year, **context
        )
        html = self.unlink_scheduled(html, url)
        if site["build"].get("minify_html"):
            html = minify_html(html)
        target = DIST / url.lstrip("/")
        if url.endswith("/"):
            target = target / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(html, encoding="utf-8", newline="\n")
        self.count += 1
        if not noindex:
            self.meta.append({"url": url, "title": title, "description": description})
            if lastmod:
                self.sitemap.append((url, str(lastmod)))

    # Page types -----------------------------------------------------------

    def default_cta(self):
        for section in self.data.pages["home"].sections:
            if section.get("type") == "cta" and section.get("show", True):
                return section
        return None

    def visible_sections(self, page) -> list:
        visible = []
        for section in page.sections:
            kind = section.get("type")
            show = section.get("show", True)
            # These two sections switch themselves on when real data exists.
            if kind == "work_preview":
                show = bool(self.data.work)
            elif kind == "logos":
                show = bool(self.data.clients)
            elif kind == "team":
                show = show and bool(self.data.team)
            if not show:
                continue
            html = markdown(section.body)[0]
            visible.append({"type": kind, "key": section.slug, "meta": section.meta, "html": html})
        return visible

    def build_pages(self) -> None:
        site = self.site
        for name, page in self.data.pages.items():
            meta = page.meta
            sections = self.visible_sections(page)
            graph = []
            wanted = meta.get("schema", [])
            if name == "home":
                graph = [seo.organization(site), seo.local_business(site), seo.website(site)]
            else:
                graph = [seo.organization(site)] if name != "404" else []
                for kind in wanted:
                    if kind in ("AboutPage", "ContactPage"):
                        graph.append(seo.web_page(site, kind, meta["seo_title"], meta["seo_description"], page.url))
            for section in sections:
                if section["type"] == "faq":
                    graph.append(seo.faq(section["meta"]["items"]))

            hero = next((s for s in sections if s["type"] == "hero"), None)
            label = name.replace("-", " ").title()
            crumbs = None if name in ("home", "404") else [("Home", "/"), (label, page.url)]
            template = {"home": "home.html", "contact": "contact.html", "404": "404.html"}.get(name, "page.html")
            extra = {"home": ["hero"], "contact": ["form"]}.get(name, [])
            self.write(
                template, page.url, title=meta["seo_title"], description=meta["seo_description"], graph=graph,
                crumbs=crumbs, lastmod=meta["updated"], noindex=meta.get("noindex", False) or name == "404",
                og_image=meta.get("og_image"), scripts=extra, doc=page, sections=sections,
                has_hero=bool(hero), html=markdown(page.body)[0], cta=self.default_cta(),
            )

    def build_thanks(self) -> None:
        form = next(s for s in self.data.pages["contact"].sections if s.get("type") == "contact_form")
        self.write(
            "thanks.html", "/contact/thanks/", title=f"Message received | {self.site['name']}",
            description=form.meta["success_message"], noindex=True, form=form.meta,
            crumbs=[("Home", "/"), ("Contact", "/contact/"), ("Thank you", "/contact/thanks/")],
        )

    def build_services(self) -> None:
        site, index = self.site, self.data.indexes["services"]
        crumbs = [("Home", "/"), ("Services", "/services/")]
        self.write(
            "services_index.html", "/services/", title=index.meta["seo_title"], description=index.meta["seo_description"],
            graph=[seo.organization(site)], crumbs=crumbs, lastmod=index.meta["updated"], doc=index,
            html=markdown(index.body)[0], cta=self.default_cta(),
        )
        by_slug = {d.slug: d for d in self.data.services}
        total = len(self.data.services)
        for position, doc in enumerate(self.data.services):
            html, toc = markdown(doc.body)
            graph = [seo.service(site, doc)]
            if doc.get("faq"):
                graph.append(seo.faq(doc.meta["faq"]))
            self.write(
                "service.html", doc.url, title=doc.meta["seo_title"], description=doc.meta["seo_description"],
                graph=graph, crumbs=crumbs + [(doc.meta["title"], doc.url)], lastmod=doc.meta["updated"],
                og_image=doc.get("og_image"), doc=doc, html=html, toc=toc,
                related=[by_slug[s] for s in doc.get("related", [])],
                next_service=self.data.services[(position + 1) % total], cta=self.default_cta(),
            )

    def build_work(self) -> None:
        if not self.data.work:
            return
        index = self.data.indexes["work"]
        crumbs = [("Home", "/"), ("Work", "/work/")]
        self.write(
            "work_index.html", "/work/", title=index.meta["seo_title"], description=index.meta["seo_description"],
            crumbs=crumbs, lastmod=index.meta["updated"], doc=index, html=markdown(index.body)[0], cta=self.default_cta(),
        )
        by_slug = {d.slug: d for d in self.data.services}
        for doc in self.data.work:
            unknown = [s for s in doc.get("services", []) if s not in by_slug]
            if unknown:
                raise BuildError(f"{doc.rel}: unknown service slug(s) {', '.join(unknown)}")
            self.write(
                "work_detail.html", doc.url, title=doc.meta["seo_title"], description=doc.meta["seo_description"],
                crumbs=crumbs + [(doc.meta["title"], doc.url)], lastmod=doc.meta["updated"],
                og_image=doc.get("og_image"), doc=doc, html=markdown(doc.body)[0],
                related=[by_slug[s] for s in doc.get("services", [])], cta=self.default_cta(),
            )

    def card(self, doc) -> dict:
        thumb = doc.meta["thumbnail"]
        small = re.sub(r"\.(\w+)$", r"-640.\1", thumb)
        return {
            "doc": doc,
            "minutes": reading_time(doc.body),
            "srcset": f"{small} 640w, {thumb} 1200w" if exists(small) else "",
        }

    def build_blog(self) -> None:
        site, index, posts = self.site, self.data.indexes["blog"], self.data.posts
        per_page = site["build"]["posts_per_page"]
        pages = max(1, math.ceil(len(posts) / per_page))
        categories = sorted({d.meta["category"] for d in posts})
        crumbs = [("Home", "/"), ("Blog", "/blog/")]

        def page_url(number):
            return "/blog/" if number == 1 else f"/blog/page/{number}/"

        for number in range(1, pages + 1):
            chunk = posts[(number - 1) * per_page: number * per_page]
            suffix = "" if number == 1 else f" Page {number}."
            title = index.meta["seo_title"] if number == 1 else f"Blog, page {number} | {site['name']}"
            description = index.meta["seo_description"]
            if number > 1:
                description = description[: 155 - len(suffix)].rstrip(" .,") + "." + suffix
            graph = [seo.web_page(site, "Blog", title, description, page_url(number))]
            self.write(
                "blog_index.html", page_url(number), title=title, description=description, graph=graph,
                crumbs=crumbs if number == 1 else crumbs + [(f"Page {number}", page_url(number))],
                lastmod=max([d.meta["updated"] for d in chunk], default=index.meta["updated"]),
                doc=index, cards=[self.card(d) for d in chunk], categories=categories,
                number=number, pages=pages, page_url=page_url, cta=self.default_cta(),
            )

        people = {p["name"] for p in self.data.team}
        by_service = {d.url: d for d in self.data.services}
        for doc in posts:
            html, toc = markdown(doc.body, anchors=True)
            title = doc.get("seo_title")
            if not title:
                title = f"{doc.meta['title']} | {site['name']}"
                if len(title) > 60:
                    title = doc.meta["title"]
            related = sorted(
                (d for d in posts if d is not doc and (
                    d.meta["category"] == doc.meta["category"] or set(d.meta["tags"]) & set(doc.meta["tags"]))),
                key=lambda d: d.meta["date"], reverse=True,
            )[:3]
            image = doc.meta["thumbnail"]
            og = doc.get("og_image") or image
            graph = [seo.blog_posting(site, doc, og, doc.meta["author"] in people)]
            if doc.get("faq"):
                graph.append(seo.faq(doc.meta["faq"]))
            headings = [t for t in toc if t["level"] == 2]
            self.write(
                "blog_post.html", doc.url, title=title, description=doc.meta["seo_description"], graph=graph,
                crumbs=crumbs + [(doc.meta["title"], doc.url)], lastmod=doc.meta["updated"], og_image=og,
                og_type="article", doc=doc, card=self.card(doc), html=html,
                toc=headings if len(headings) >= 4 else [],
                related=[self.card(d) for d in related], cta=self.default_cta(),
                services=[by_service[u] for u in by_service if f'href="{u}"' in html],
            )

        for kind, label in (("category", "Posts in"), ("tag", "Posts tagged")):
            groups = defaultdict(list)
            names = {}
            for doc in posts:
                values = [doc.meta["category"]] if kind == "category" else doc.meta["tags"]
                for value in values:
                    groups[slugify(value)].append(doc)
                    names[slugify(value)] = str(value)
            for slug, docs in sorted(groups.items()):
                url = f"/blog/{kind}/{slug}/"
                name = names[slug]
                title = f"{label} {name} | {site['name']} Blog"
                if len(title) > 60:
                    title = f"{name} | {site['name']}"
                description = f"{label} {name}: practical notes from {site['name']} for business owners in Kerala and across India."
                if len(description) > 155:
                    description = f"{label} {name} on the {site['name']} blog, written for business owners in Kerala and India."[:155]
                if kind == "category":
                    description = description.replace("practical notes", "articles and notes")
                listed = len(docs) >= 2
                self.write(
                    "blog_tag.html", url, title=title[:60], description=description,
                    crumbs=crumbs + [(name, url)], noindex=not listed,
                    lastmod=max(d.meta["updated"] for d in docs), heading=f"{label} {name}",
                    cards=[self.card(d) for d in docs], cta=self.default_cta(),
                )

    def build_legal(self) -> None:
        for doc in self.data.legal:
            html, toc = markdown(doc.body)
            self.write(
                "legal.html", doc.url, title=doc.meta["seo_title"], description=doc.meta["seo_description"],
                crumbs=[("Home", "/"), (doc.meta["title"], doc.url)], lastmod=doc.meta["updated"],
                doc=doc, html=html,
            )

    def build_files(self) -> None:
        def put(rel, text):
            target = DIST / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding="utf-8", newline="\n")

        put("sitemap.xml", seo.sitemap(self.site, self.sitemap))
        put("robots.txt", seo.robots(self.site))
        put("blog/feed.xml", seo.rss(self.site, self.data.indexes["blog"], self.data.posts))
        put("_headers", seo.HEADERS)
        put("_redirects", seo.redirects(self.site))

    def run(self) -> None:
        self.nav = self.navigation()
        self.copy_static()
        self.build_pages()
        self.build_thanks()
        self.build_services()
        self.build_work()
        self.build_blog()
        self.build_legal()
        self.build_files()


def clean() -> None:
    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir()


def report(title: str, lines: list) -> None:
    for line in dict.fromkeys(lines):
        print(f"{title:6} {line}")


def main() -> int:
    errors: list = []
    warnings: list = []
    try:
        data = load_all()
        checks.check_sources(data, errors, warnings)
        if errors:
            report("ERROR", errors)
            print(f"\nBuild stopped: {len(errors)} error(s).")
            return 1
        clean()
        builder = Site(data)
        builder.run()
        warnings += builder.warnings
        checks.check_meta(builder.meta, errors)
        checks.check_output(DIST, errors, warnings)
        size = checks.budget(DIST, warnings)
    except (BuildError, FileNotFoundError) as exc:
        print(f"ERROR  {exc}")
        return 1

    form = data.site["form"]
    if not form.get("endpoint") and not form.get("access_key"):
        warnings.append("site.toml [form] is empty: the contact form hands the message to WhatsApp until it is set")

    report("WARN", warnings)
    report("ERROR", errors)
    print(f"\nPages built:  {builder.count}")
    print(f"Services:     {len(data.services)}")
    print(f"Case studies: {len(data.work)}")
    print(f"Posts built:  {len(data.posts)}")
    for doc, reason in data.hidden_posts:
        print(f"Post hidden:  {doc.slug} ({reason})")
    print(f"Home page:    {size}")
    print(f"Warnings:     {len(set(warnings))}")
    if errors:
        print(f"\nBuild failed: {len(errors)} error(s).")
        return 1
    print("Build complete: dist/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
