#!/usr/bin/env python3
"""Draw the blog thumbnails in the brand style and export them as WebP.

Needs Google Chrome (or set CHROME to another Chromium browser) and ffmpeg.
Run from the project root:  python scripts/make_thumbnails.py

These are illustrations that match each post's thumbnail_alt text. Replace any of
them with a real photo whenever one is available.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "static" / "blog-thumbnails"
CHROME = os.environ.get("CHROME", r"C:\Program Files\Google\Chrome\Application\chrome.exe")

RED, DEEP, HOT, INK, DARK, WHITE, PAPER, GREY = (
    "#cc0e4e", "#6d0529", "#ff4a82", "#070708", "#17171b", "#ffffff", "#ececee", "#b9b9c2")


def rect(x, y, w, h, fill, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" {extra}/>'


def cut(x, y, w, h, c, fill, extra=""):
    """Rectangle with the logo's cut corner."""
    return f'<path d="M{x} {y}h{w}v{h - c}l{-c} {c}H{x}z" fill="{fill}" {extra}/>'


def bars(x, y, widths, fill, h=10, gap=24, opacity=1):
    return "".join(rect(x, y + i * gap, w, h, fill, f'opacity="{opacity}"') for i, w in enumerate(widths))


def shadow(inner):
    return f'<g filter="url(#shadow)">{inner}</g>'


def page(x, y, w, h, accent=RED):
    """A simple website layout."""
    s = rect(x, y, w, h, WHITE)
    s += rect(x + w * .06, y + h * .07, w * .16, h * .045, accent)
    s += bars(x + w * .62, y + h * .085, [w * .08], GREY)
    s += bars(x + w * .74, y + h * .085, [w * .08], GREY)
    s += bars(x + w * .86, y + h * .085, [w * .08], GREY)
    s += rect(x + w * .06, y + h * .2, w * .5, h * .09, INK)
    s += rect(x + w * .06, y + h * .32, w * .38, h * .09, INK)
    s += rect(x + w * .06, y + h * .47, w * .17, h * .09, accent)
    s += cut(x + w * .62, y + h * .2, w * .32, h * .38, h * .12, accent)
    for i in range(3):
        s += rect(x + w * (.06 + i * .305), y + h * .66, w * .27, h * .26, PAPER)
    return s


def laptop(x, y, w, h, screen):
    s = rect(x, y, w, h, "#2c2c33", 'rx="12"')
    s += screen(x + 14, y + 14, w - 28, h - 28)
    s += f'<path d="M{x - 40} {y + h}h{w + 80}l-14 20H{x - 26}z" fill="#3b3b44"/>'
    return shadow(s)


def phone(x, y, w, h, content):
    s = rect(x, y, w, h, "#2c2c33", 'rx="34"')
    s += rect(x + 11, y + 11, w - 22, h - 22, WHITE, 'rx="25"')
    s += content(x + 11, y + 11, w - 22, h - 22)
    s += rect(x + w / 2 - 36, y + 20, 72, 16, "#2c2c33", 'rx="8"')
    return shadow(s)


def cost():
    s = rect(0, 470, 1200, 160, "#101014")
    s += laptop(560, 130, 540, 345, page)
    doc = cut(120, 110, 300, 410, 56, PAPER)
    doc += rect(150, 148, 110, 22, RED) + bars(150, 200, [220, 190, 235, 160, 210], "#9a9aa4")
    doc += rect(150, 338, 240, 2, INK) + bars(150, 362, [90, 120, 70], "#9a9aa4", gap=30)
    doc += bars(320, 362, [70, 70, 70], INK, gap=30) + rect(150, 458, 120, 20, INK) + rect(300, 458, 90, 20, RED)
    s += f'<g transform="rotate(-7 270 315)">{shadow(doc)}</g>'
    calc = cut(405, 285, 190, 260, 34, RED) + rect(425, 307, 150, 56, INK)
    calc += bars(505, 330, [55], HOT)
    for row in range(3):
        for col in range(3):
            calc += rect(425 + col * 53, 383 + row * 46, 44, 36, INK if (row, col) == (2, 2) else WHITE)
    s += f'<g transform="rotate(8 500 415)">{shadow(calc)}</g>'
    return s


def stores():
    def grid(cols, rows, accent):
        def draw(x, y, w, h):
            s = rect(x, y, w, h, WHITE) + rect(x + 14, y + 16, w * .3, 12, accent)
            cw, ch = (w - 28 - (cols - 1) * 10) / cols, (h - 62 - (rows - 1) * 10) / rows
            for r in range(rows):
                for c in range(cols):
                    cx, cy = x + 14 + c * (cw + 10), y + 48 + r * (ch + 10)
                    s += rect(cx, cy, cw, ch * .68, accent if (r + c) % 3 == 0 else PAPER)
                    s += rect(cx, cy + ch * .75, cw * .75, 7, "#9a9aa4") + rect(cx, cy + ch * .88, cw * .4, 7, INK)
            return s
        return draw

    s = rect(0, 500, 1200, 130, "#101014")
    s += laptop(330, 100, 540, 370, grid(4, 2, RED))
    tablet = rect(70, 190, 240, 330, "#2c2c33", 'rx="18"') + grid(2, 3, INK)(82, 202, 216, 306)
    s += shadow(tablet)
    s += phone(905, 180, 200, 360, lambda x, y, w, h: grid(1, 3, DEEP)(x, y + 18, w, h - 30))
    return s


def booking():
    sky = rect(0, 0, 1200, 630, "url(#sunset)")
    sky += f'<circle cx="880" cy="250" r="105" fill="{HOT}"/>'
    sky += f'<path d="M0 360C180 290 330 330 470 355S760 300 960 335s190 20 240 5v290H0z" fill="#3a0a22"/>'
    sky += rect(0, 440, 1200, 190, "#14060d")
    sky += "".join(rect(700 + i * 12, 460 + i * 26, 360 - i * 48, 5, HOT, 'opacity=".45"') for i in range(6))
    house = f'<path d="M760 345l110-75 110 75v100H760z" fill="{INK}"/><path d="M965 380l70-48 75 48v65H965z" fill="{INK}"/>'
    house += "".join(rect(795 + i * 58, 375, 32, 42, "#ffd2a8") for i in range(3))
    palm = f'<path d="M1105 470c-8-90-2-150 24-215" stroke="{INK}" stroke-width="16" fill="none"/>'
    palm += f'<g fill="{INK}"><path d="M1129 255c-60-50-120-30-135 10 50-20 90-15 135-10z"/><path d="M1129 255c20-75 80-85 122-60-55 0-90 25-122 60z"/><path d="M1129 255c-15-70-65-90-105-80 45 15 75 40 105 80z"/><path d="M1129 255c55-25 90 0 100 40-35-30-65-35-100-40z"/></g>'

    def calendar(x, y, w, h):
        s = rect(x + 22, y + 56, w - 44, 15, INK) + rect(x + 22, y + 82, 100, 10, "#9a9aa4")
        cell = (w - 44 - 6 * 6) / 7
        for r in range(5):
            for c in range(7):
                n = r * 7 + c
                fill = RED if 16 <= n <= 19 else ("#d3d3d9" if n in (4, 5, 11, 26, 27) else PAPER)
                s += rect(x + 22 + c * (cell + 6), y + 122 + r * (cell + 6), cell, cell, fill)
        top = y + 122 + 5 * (cell + 6) + 24
        s += bars(x + 22, top, [140, 95], "#9a9aa4") + cut(x + 22, top + 58, w - 44, 48, 14, RED)
        return s

    return sky + house + palm + phone(250, 55, 300, 540, calendar)


def checklist():
    def todo(x, y, w, h):
        s = rect(x, y, w, h, DARK) + rect(x + 28, y + 30, w * .35, 16, RED)
        s += bars(x + 28, y + 80, [w * .7, w * .55, w * .62, w * .4], "#55555f", gap=34)
        return s + cut(x + 28, y + h - 80, w * .32, 44, 14, RED)

    s = rect(0, 480, 1200, 150, "#101014")
    s += laptop(620, 150, 500, 320, todo)
    sheet = cut(190, 70, 390, 500, 62, PAPER) + rect(230, 112, 180, 24, INK)
    for i in range(6):
        y = 175 + i * 60
        s_box = rect(230, y, 34, 34, WHITE, f'stroke="{INK}" stroke-width="3"')
        if i < 4:
            s_box = rect(230, y, 34, 34, RED) + f'<path d="M238 {y + 18}l7 8 13-16" stroke="#fff" stroke-width="5" fill="none"/>'
        sheet += s_box + rect(286, y + 5, 230 - (i % 3) * 45, 10, "#7d7d87") + rect(286, y + 23, 130, 7, "#c2c2ca")
    s += f'<g transform="rotate(-5 385 320)">{shadow(sheet)}</g>'
    hand = f'<path d="M255 392L425 505" stroke="{INK}" stroke-width="24" stroke-linecap="round"/><path d="M255 392l-14-23 27 6z" fill="{HOT}"/>'
    hand += '<g fill="#c98d6b"><path d="M360 455c25-28 62-32 92-12l95 70c25 22 22 55-2 75l-45 45h-120l25-65c-30-8-62-35-66-58-3-20 12-34 32-24l30 18z"/></g>'
    hand += f'<path d="M495 590l75-75 120 115H525z" fill="{RED}"/>'
    return s + shadow(hand)


def domain():
    win = rect(110, 115, 980, 420, "#24242a", 'rx="14"')
    win += "".join(f'<circle cx="{150 + i * 30}" cy="150" r="8" fill="{c}"/>' for i, c in enumerate([RED, "#5c5c66", "#5c5c66"]))
    win += rect(130, 185, 940, 330, "#0d0d10")
    win += rect(165, 235, 870, 124, WHITE)
    win += f'<path d="M205 292v-12a15 15 0 0 1 30 0v12" stroke="{INK}" stroke-width="7" fill="none"/>' + rect(197, 290, 46, 34, INK)
    win += f'<text x="272" y="321" font-size="70" font-weight="650" letter-spacing="-2" fill="{INK}">yourbusiness<tspan fill="{RED}">.in</tspan></text>'
    win += rect(868, 262, 6, 72, RED)
    for i, (name, on) in enumerate([(".in", True), (".com", False), (".co.in", False)]):
        win += cut(165 + i * 190, 400, 165, 70, 18, RED if on else "#24242a")
        win += f'<text x="{247 + i * 190}" y="447" font-size="32" font-weight="600" fill="{WHITE}" text-anchor="middle">{name}</text>'
    return shadow(win)


def social():
    def profile(x, y, w, h):
        s = f'<circle cx="{x + 52}" cy="{y + 88}" r="31" fill="none" stroke="{RED}" stroke-width="5"/><circle cx="{x + 52}" cy="{y + 88}" r="23" fill="{INK}"/>'
        for i in range(3):
            s += rect(x + 108 + i * 46, y + 72, 30, 13, INK) + rect(x + 108 + i * 46, y + 93, 30, 7, "#9a9aa4")
        s += bars(x + 21, y + 137, [150, 110], "#9a9aa4", gap=20)
        s += rect(x + 21, y + 186, (w - 52) / 2, 30, RED) + rect(x + 31 + (w - 52) / 2, y + 186, (w - 52) / 2, 30, PAPER)
        cell = (w - 8) / 3
        fills = [DEEP, PAPER, RED, "#2c2c33", HOT, "#d3d3d9", RED, DEEP, PAPER]
        for i, fill in enumerate(fills):
            s += rect(x + (i % 3) * (cell + 4), y + 238 + (i // 3) * (cell + 4), cell, cell, fill)
        return s

    s = rect(0, 490, 1200, 140, "#101014")
    s += laptop(480, 120, 610, 370, page)
    return s + phone(130, 60, 280, 515, profile)


SCENES = {
    "website-cost-kerala": cost,
    "shopify-woocommerce-or-custom-store": stores,
    "hotel-homestay-booking-website": booking,
    "website-launch-checklist": checklist,
    "choosing-a-domain-name": domain,
    "website-or-instagram-page": social,
}


def document(scene) -> str:
    font = (ROOT / "static" / "fonts" / "geist" / "Geist-Variable.woff2").as_uri()
    grid = "".join(f'<path d="M{x} 0V630" stroke="#fff" opacity=".05"/>' for x in range(0, 1201, 75))
    grid += "".join(f'<path d="M0 {y}H1200" stroke="#fff" opacity=".05"/>' for y in range(0, 631, 75))
    return f"""<!doctype html><meta charset="utf-8">
<style>@font-face{{font-family:G;src:url("{font}");font-weight:100 900}}html,body{{margin:0;width:1200px;height:630px;overflow:hidden}}svg{{display:block;font-family:G,sans-serif}}</style>
<svg width="1200" height="630" viewBox="0 0 1200 630">
<defs>
<radialGradient id="glow" cx=".82" cy=".08" r=".85"><stop offset="0" stop-color="{RED}" stop-opacity=".75"/><stop offset="1" stop-color="{RED}" stop-opacity="0"/></radialGradient>
<linearGradient id="sunset" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#14060d"/><stop offset=".65" stop-color="{RED}"/></linearGradient>
<filter id="shadow" x="-30%" y="-30%" width="160%" height="170%"><feDropShadow dx="0" dy="22" stdDeviation="22" flood-color="#000" flood-opacity=".55"/></filter>
</defs>
{rect(0, 0, 1200, 630, INK)}{rect(0, 0, 1200, 630, "url(#glow)")}{grid}{scene()}
{rect(46, 46, 22, 22, RED)}
</svg>"""


def main() -> None:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg or not Path(CHROME).exists():
        raise SystemExit("This script needs ffmpeg on PATH and a Chromium browser (set CHROME).")
    OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        for slug, scene in SCENES.items():
            source, shot = Path(tmp) / f"{slug}.html", Path(tmp) / f"{slug}.png"
            source.write_text(document(scene), encoding="utf-8")
            subprocess.run(
                [CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
                 "--allow-file-access-from-files", f"--user-data-dir={tmp}/profile", "--window-size=1200,630",
                 "--virtual-time-budget=2000", f"--screenshot={shot}", source.as_uri()],
                check=True, capture_output=True, timeout=90)
            for name, scale in ((f"{slug}.webp", "1200:630"), (f"{slug}-640.webp", "640:336")):
                subprocess.run(
                    [ffmpeg, "-y", "-loglevel", "error", "-i", str(shot), "-vf", f"scale={scale}:flags=lanczos",
                     "-c:v", "libwebp", "-quality", "84", str(OUT / name)], check=True)
            print(f"made {slug}")


if __name__ == "__main__":
    main()
