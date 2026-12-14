#!/usr/bin/env python3
"""Generate the EU Reuse Software Catalogue identity kit (#2).

Writes SVG sources into brand/ and PNGs into brand/png/, then copies favicon, logo, apple-touch icon and the
Open Graph preview into assets/. PNGs are rendered with headless Chrome and the local Titillium Web font
(brand/fonts, SIL OFL 1.1); ImageMagick `convert` only resizes.

The symbol: a reuse loop (an open ring with an arrowhead) around three catalogue entries, the middle one
highlighted: the same software found in several catalogues and matched into one record.
No EU emblem or flag elements: the project is independent of the EU institutions.

Usage:  python3 brand/generate.py
"""
from __future__ import annotations

import math
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PNG = HERE / "png"
ASSETS = ROOT / "assets"
FONTS = HERE / "fonts"

NAVY, NAVY_DARK, TEAL, MINT, PAPER = "#16306B", "#0E1F47", "#0FA38C", "#DDF4EF", "#FFFFFF"
GREY = "#B8C4DC"
FONT = "Titillium Web, DejaVu Sans, sans-serif"
NAME, SHORT = "EU Reuse Software Catalogue", "EU Reuse"
TAGLINE = "Reusable public-sector software across European catalogues"
import json as _json
# Address shown on covers and previews: from site.json (base_url, or the custom domain once set), so a domain change
# only needs site.json + `python3 brand/generate.py` + `python3 tools/publish_identity.py`.
_site = _json.loads((ROOT / "site.json").read_text("utf-8"))
URL = (_site.get("domain") or _site["base_url"]).removeprefix("https://").removeprefix("http://").rstrip("/")
CHROME = shutil.which("google-chrome") or shutil.which("chromium") or "chromium"
COVERS = (("cover-x-mastodon", 1500, 500), ("cover-linkedin", 1584, 396), ("cover-facebook", 1640, 624),
          ("cover-youtube", 2560, 1440), ("preview-github", 1280, 640), ("preview-social", 1200, 630),
          ("telegram-bot-description", 640, 360))
FONTFACE = "".join(
    f"@font-face{{font-family:'Titillium Web';font-weight:{w};src:url('{(FONTS / f'titillium-web-v10-latin-ext_latin-{n}.ttf').as_uri()}')}}"
    for w, n in ((400, "regular"), (600, "600"), (700, "700")))


def symbol(ring=TEAL, entry=NAVY, hi=TEAL, hi_text=PAPER) -> str:
    """The symbol in a 64x64 box, no background."""
    cx = cy = 32
    r = 26
    a0, a1 = math.radians(-50), math.radians(250)  # open ring, gap at the top right
    x0, y0 = cx + r * math.cos(a0), cy + r * math.sin(a0)
    x1, y1 = cx + r * math.cos(a1), cy + r * math.sin(a1)
    ring_path = f'<path d="M{x0:.2f} {y0:.2f} A{r} {r} 0 1 1 {x1:.2f} {y1:.2f}" fill="none" stroke="{ring}" stroke-width="5.5" stroke-linecap="round"/>'
    # arrowhead at the end of the ring (pointing clockwise, i.e. continuing the loop)
    t = a1 + math.pi / 2
    tip = (x1 + 7 * math.cos(t), y1 + 7 * math.sin(t))
    n = (math.cos(a1), math.sin(a1))
    b1 = (x1 + 6 * n[0], y1 + 6 * n[1])
    b2 = (x1 - 6 * n[0], y1 - 6 * n[1])
    arrow = f'<path d="M{tip[0]:.2f} {tip[1]:.2f} L{b1[0]:.2f} {b1[1]:.2f} L{b2[0]:.2f} {b2[1]:.2f} Z" fill="{ring}"/>'
    rows = ""
    for i, y in enumerate((20, 29, 38)):
        if i == 1:
            rows += (f'<rect x="17" y="{y}" width="30" height="7" rx="2.2" fill="{hi}"/>'
                     f'<path d="M20.2 {y + 3.6} l2.1 2 l3.8 -4.2" fill="none" stroke="{hi_text}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>'
                     f'<rect x="28.5" y="{y + 2.7}" width="15" height="1.6" rx=".8" fill="{hi_text}"/>')
        else:
            rows += (f'<rect x="19" y="{y}" width="26" height="7" rx="2.2" fill="none" stroke="{entry}" stroke-width="1.8"/>'
                     f'<rect x="22.5" y="{y + 2.7}" width="12" height="1.6" rx=".8" fill="{entry}"/>')
    return ring_path + arrow + rows


def svg(w: int, h: int, body: str, label: str = NAME) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" '
            f'aria-label="{label}"><title>{label}</title>{body}</svg>\n')


def place(x: float, y: float, size: float, **kw) -> str:
    return f'<g transform="translate({x} {y}) scale({size / 64})">{symbol(**kw)}</g>'


def text(x, y, s, size, color, weight=700, anchor="start") -> str:
    return (f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" fill="{color}" '
            f'text-anchor="{anchor}">{s}</text>')


def logotype(neg: bool = False) -> str:
    fg, sub = (PAPER, MINT) if neg else (NAVY, "#3C5A8F")
    kw = dict(entry=PAPER, ring=TEAL) if neg else {}
    bg = f'<rect width="1520" height="280" fill="{NAVY}"/>' if neg else ""
    return svg(1520, 280, bg + place(20, 20, 240, **kw) + text(300, 150, SHORT, 124, fg) +
               text(304, 226, "Software Catalogue", 64, sub, 600))


def square_logo(bg=NAVY) -> str:
    """App icon / favicon: symbol on a rounded square."""
    return svg(64, 64, f'<rect width="64" height="64" rx="14" fill="{bg}"/>' + place(4, 4, 56, entry=PAPER, hi=TEAL, hi_text=PAPER), SHORT)


def avatar(bot: bool = False) -> str:
    """Telegram channel / bot avatar (circle-safe: content inside the inscribed circle)."""
    bg = NAVY_DARK if bot else NAVY
    extra = text(320, 560, "BOT", 64, MINT, 700, "middle") if bot else ""
    return svg(640, 640, f'<rect width="640" height="640" fill="{bg}"/>' + place(150, 130 if bot else 150, 340, entry=PAPER) + extra, SHORT)


def cover(w: int, h: int) -> str:
    """Wide covers and previews: symbol, name, tagline, URL."""
    s = min(h * 0.62, w * 0.28)
    x0 = w * 0.06
    y0 = (h - s) / 2
    tx = x0 + s + w * 0.035
    avail = w - tx - w * 0.04
    big = min(h * 0.19, avail / (len(SHORT) * 0.56))
    sub = min(big * 0.6, avail / (len("Software Catalogue") * 0.5))
    tag = min(big * 0.3, avail / (len(TAGLINE) * 0.47))
    top = h / 2 - (big + sub + tag * 2.6) / 2 + big * 0.8
    body = (f'<rect width="{w}" height="{h}" fill="{NAVY}"/>'
            f'<rect y="{h - h * 0.035:.1f}" width="{w}" height="{h * 0.035:.1f}" fill="{TEAL}"/>'
            + place(x0, y0, s, entry=PAPER)
            + text(tx, top, SHORT, big, PAPER)
            + text(tx, top + sub * 1.15, "Software Catalogue", sub, MINT, 600)
            + text(tx, top + sub * 1.15 + tag * 1.9, TAGLINE, tag, PAPER, 400)
            + text(tx, top + sub * 1.15 + tag * 3.4, URL, tag * 0.85, GREY, 400))
    return svg(w, h, body)


def badge(left: str, right: str, color: str = TEAL) -> str:
    """Flat badge (shields-like) with the symbol, embeddable from the site without third parties."""
    cw = 6.6
    lw = int(22 + len(left) * cw + 8)
    rw = int(len(right) * cw + 16)
    w = lw + rw
    body = (f'<rect width="{w}" height="20" rx="3" fill="{NAVY}"/><rect x="{lw}" width="{rw}" height="20" rx="3" fill="{color}"/>'
            f'<rect x="{lw}" width="4" height="20" fill="{color}"/>' + place(3, 2, 16, entry=PAPER)
            + f'<g font-family="DejaVu Sans,Verdana,sans-serif" font-size="11" fill="#fff">'
              f'<text x="22" y="14">{left}</text><text x="{lw + 8}" y="14">{right}</text></g>')
    return svg(w, 20, body, f"{left}: {right}")


BADGES = {"badge-listed": ("EU Reuse", "listed"), "badge-supporter": ("EU Reuse", "supporter"),
          "badge-contributor": ("EU Reuse", "contributor"), "badge-catalogue": ("EU Reuse", "catalogue indexed")}


def write(name: str, content: str) -> None:
    (HERE / f"{name}.svg").write_text(content, "utf-8")


def main() -> None:
    write("symbol", svg(64, 64, symbol(), SHORT))
    write("symbol-white", svg(64, 64, symbol(entry=PAPER), SHORT))
    write("logo", square_logo())
    write("logo-dark", square_logo(NAVY_DARK))
    write("logotype", logotype())
    write("logotype-negative", logotype(True))
    write("avatar-channel", avatar())
    write("avatar-bot", avatar(True))
    for n, w, h in COVERS:
        write(n, cover(w, h))
    for n, (l, r) in BADGES.items():
        write(n, badge(l, r))
    PNG.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)

        def chrome(src: str, out: str, w: int, h: int, transparent: bool = False) -> None:
            s = (HERE / src).read_text("utf-8")
            s = re.sub(r'width="[^"]+" height="[^"]+" viewBox', f'width="{w}" height="{h}" viewBox', s, count=1)
            page = tmp / (out + ".html")
            page.write_text("<!doctype html><meta charset=utf-8><style>" + FONTFACE +
                            "html,body{margin:0;background:transparent;overflow:hidden}svg{display:block}</style>" + s, "utf-8")
            cmd = [CHROME, "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                   "--force-device-scale-factor=1", f"--window-size={w},{h}", f"--screenshot={PNG / out}"]
            if transparent:
                cmd.append("--default-background-color=00000000")
            subprocess.run(cmd + [page.as_uri()], check=True, capture_output=True)

        def convert(*a) -> None:
            subprocess.run(["convert", *map(str, a)], check=True, cwd=PNG)

        chrome("logo.svg", "logo-1024.png", 1024, 1024, True)
        for s in (16, 32, 48, 180, 192, 512):
            convert("logo-1024.png", "-resize", f"{s}x{s}", f"logo-{s}.png")
        convert("logo-16.png", "logo-32.png", "logo-48.png", "favicon.ico")
        for f in ("avatar-channel", "avatar-bot"):
            chrome(f"{f}.svg", f"{f}-640.png", 640, 640)
            convert(f"{f}-640.png", "-resize", "512x512", f"{f}-512.png")
        chrome("symbol.svg", "symbol-512.png", 512, 512, True)
        for f in ("logotype", "logotype-negative"):
            chrome(f"{f}.svg", f"{f}.png", 1520, 280, f == "logotype")
        for f, w, h in COVERS:
            chrome(f"{f}.svg", f"{f}.png", w, h)
        convert("preview-social.png", "-quality", "88", "og-image.jpg")

    shutil.copy(HERE / "logo.svg", ASSETS / "favicon.svg")
    shutil.copy(HERE / "symbol.svg", ASSETS / "symbol.svg")
    shutil.copy(HERE / "logotype.svg", ASSETS / "logotype.svg")
    shutil.copy(PNG / "logo-180.png", ASSETS / "apple-touch-icon.png")
    shutil.copy(PNG / "logo-512.png", ASSETS / "logo-512.png")
    shutil.copy(PNG / "og-image.jpg", ASSETS / "og-image.jpg")
    shutil.copy(PNG / "favicon.ico", ASSETS / "favicon.ico")
    (ASSETS / "badges").mkdir(exist_ok=True)
    for n in BADGES:
        shutil.copy(HERE / f"{n}.svg", ASSETS / "badges" / f"{n.removeprefix('badge-')}.svg")
    print("identity kit written to", HERE)


if __name__ == "__main__":
    main()
