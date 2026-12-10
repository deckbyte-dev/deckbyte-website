"""Meta data, JSON-LD, sitemap, robots, RSS and Cloudflare files."""

from __future__ import annotations

import json
from datetime import datetime, time
from email.utils import format_datetime
from xml.sax.saxutils import escape

from markupsafe import Markup

from content import IST
from render import md_inline


def absolute(site: dict, url: str) -> str:
    return url if url.startswith("http") else site["url"] + url


def organization(site: dict) -> dict:
    data = {
        "@type": "Organization",
        "@id": site["url"] + "/#organization",
        "name": site["name"],
        "legalName": site["legal_name"],
        "url": site["url"] + "/",
        "logo": absolute(site, "/static/images/brand/icon-512.png"),
        "contactPoint": {
            "@type": "ContactPoint",
            "contactType": "sales",
            "telephone": site["phone_e164"],
            "email": site["email"],
            "areaServed": ["GB", "QA", "AE", "IN"],
        },
    }
    same_as = [v for v in site["social"].values() if v]
    if same_as:
        data["sameAs"] = same_as
    return data


def website(site: dict) -> dict:
    return {
        "@type": "WebSite",
        "@id": site["url"] + "/#website",
        "name": site["name"],
        "url": site["url"] + "/",
        "inLanguage": site["language"],
        "publisher": {"@id": site["url"] + "/#organization"},
    }


def local_business(site: dict) -> dict:
    address = site["address"]
    postal = {
        "@type": "PostalAddress",
        "addressLocality": address["locality"],
        "addressRegion": address["region"],
        "postalCode": address["postal_code"],
        "addressCountry": address["country"],
    }
    if address.get("show_full_address") and address.get("street"):
        postal["streetAddress"] = address["street"]
    data = {
        "@type": "ProfessionalService",
        "@id": site["url"] + "/#business",
        "name": site["name"],
        "url": site["url"] + "/",
        "image": absolute(site, site["build"]["default_og_image"]),
        "address": postal,
        "telephone": site["phone_e164"],
        "email": site["email"],
        "areaServed": areas(),
    }
    same_as = [v for v in site["social"].values() if v]
    if same_as:
        data["sameAs"] = same_as
    if site.get("hours"):
        data["openingHours"] = site["hours"]
    if address.get("map_url"):
        data["hasMap"] = address["map_url"]
    return data


def areas() -> list:
    return [{"@type": "Country", "name": n} for n in ("United Kingdom", "Qatar", "United Arab Emirates", "India")]


def breadcrumb(site: dict, crumbs: list) -> dict:
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i, "name": name, "item": absolute(site, url)}
            for i, (name, url) in enumerate(crumbs, 1)
        ],
    }


def faq(items: list) -> dict:
    return {
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": item["q"],
                "acceptedAnswer": {"@type": "Answer", "text": str(md_inline(item["a"]))},
            }
            for item in items
        ],
    }


def web_page(site: dict, kind: str, title: str, description: str, url: str) -> dict:
    return {
        "@type": kind,
        "name": title,
        "description": description,
        "url": absolute(site, url),
        "isPartOf": {"@id": site["url"] + "/#website"},
    }


def service(site: dict, doc) -> dict:
    return {
        "@type": "Service",
        "name": doc.meta["title"],
        "serviceType": doc.meta["title"],
        "description": doc.meta["seo_description"],
        "url": absolute(site, doc.url),
        "provider": organization(site),
        "areaServed": areas(),
    }


def blog_posting(site: dict, doc, image: str, is_person: bool) -> dict:
    def stamp(value):
        return datetime.combine(value, time(0, 0), IST).isoformat()

    return {
        "@type": "BlogPosting",
        "headline": doc.meta["title"],
        "description": doc.meta["seo_description"],
        "image": absolute(site, image),
        "datePublished": stamp(doc.meta["date"]),
        "dateModified": stamp(doc.meta["updated"]),
        "author": {"@type": "Person" if is_person else "Organization", "name": doc.meta["author"]},
        "publisher": organization(site),
        "mainEntityOfPage": absolute(site, doc.url),
    }


def json_ld(graph: list) -> Markup:
    if not graph:
        return Markup("")
    text = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(",", ":"))
    text = text.replace("<", "\\u003c")
    return Markup(f'<script type="application/ld+json">{text}</script>')


def sitemap(site: dict, entries: list) -> str:
    rows = [
        f"  <url><loc>{escape(absolute(site, url))}</loc><lastmod>{lastmod}</lastmod></url>"
        for url, lastmod in sorted(entries)
    ]
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(rows) + "\n</urlset>\n"
    )


def robots(site: dict) -> str:
    return f"User-agent: *\nAllow: /\nDisallow: /contact/thanks/\n\nSitemap: {site['url']}/sitemap.xml\n"


def rss(site: dict, index, posts: list) -> str:
    items = []
    for doc in posts[:30]:
        link = escape(absolute(site, doc.url))
        published = format_datetime(datetime.combine(doc.meta["date"], time(0, 0), IST))
        items.append(
            "  <item>"
            f"<title>{escape(doc.meta['title'])}</title><link>{link}</link><guid>{link}</guid>"
            f"<pubDate>{published}</pubDate><description>{escape(doc.meta['description'])}</description>"
            "</item>"
        )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel>\n'
        f"  <title>{escape(site['name'])} Blog</title>\n"
        f"  <link>{site['url']}/blog/</link>\n"
        f"  <description>{escape(index.meta['intro'])}</description>\n"
        f"  <language>{site['language']}</language>\n" + "\n".join(items) + "\n</channel></rss>\n"
    )


HEADERS = """/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  X-Frame-Options: SAMEORIGIN
  Permissions-Policy: camera=(), microphone=(), geolocation=(), payment=()
  Cache-Control: public, max-age=0, must-revalidate

/static/*
  ! Cache-Control
  Cache-Control: public, max-age=31536000, immutable
"""


def redirects(site: dict) -> str:
    host = site["url"].split("//", 1)[1]
    return (
        "# Cloudflare Pages may need a Bulk Redirect rule for the www host. See docs/ARCHITECTURE.md.\n"
        f"https://www.{host}/* {site['url']}/:splat 301\n"
    )
