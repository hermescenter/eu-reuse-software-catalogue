#!/usr/bin/env python3
"""Social preview cards, one per site language (#23): assets/og/<lang>.jpg, 1200x630, < 300 KB.

House style of the identity kit (navy, teal, Titillium Web; DejaVu Sans for Greek and Cyrillic). Real data:
the headline numbers of the built site (_site/api/numbers.json) and a hex map of the Member States shaded by
the number of software records per country (mapping/software/software.jsonl); the countries where the
language is spoken are outlined. Every text comes from i18n/<lang>.json.

    python3 scripts/build.py && python3 brand/og.py [--only it,el] [--keep-html]
Needs google-chrome and ImageMagick `convert` (or Pillow). Runs in the Pages workflow after the build, so the cards
always carry the numbers of the deployed site (numbers/current.json, _site/api/numbers.json).
"""
from __future__ import annotations

import argparse, collections, html, json, math, shutil, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
from generate import FONTFACE, MINT, NAVY, NAVY_DARK, PAPER, TEAL, symbol  # noqa: E402

OUT = ROOT / "assets" / "og"
CHROME = shutil.which("google-chrome") or "chromium"
GRID = {"SE": (4, 0), "FI": (5, 0), "IE": (0, 1), "DK": (3, 1), "EE": (5, 1), "NL": (2, 2), "DE": (3, 2), "PL": (4, 2),
        "LV": (5, 2), "BE": (1, 3), "LU": (2, 3), "CZ": (3, 3), "SK": (4, 3), "LT": (5, 3), "FR": (1, 4), "AT": (3, 4),
        "HU": (4, 4), "RO": (5, 4), "PT": (0, 5), "ES": (1, 5), "IT": (2, 5), "SI": (3, 5), "HR": (4, 5), "BG": (5, 5),
        "MT": (2, 6), "GR": (5, 6), "CY": (6, 6)}
HOME = {"bg": ["BG"], "cs": ["CZ"], "da": ["DK"], "de": ["DE", "AT", "LU"], "el": ["GR", "CY"], "en": [], "es": ["ES"],
        "et": ["EE"], "fi": ["FI"], "fr": ["FR", "BE", "LU"], "ga": ["IE"], "hr": ["HR"], "hu": ["HU"], "it": ["IT"],
        "lt": ["LT"], "lv": ["LV"], "mt": ["MT"], "nl": ["NL", "BE"], "pl": ["PL"], "pt": ["PT"], "ro": ["RO"], "sk": ["SK"],
        "sl": ["SI"], "sv": ["SE", "FI"]}
FONT = "'Titillium Web','DejaVu Sans',sans-serif"
SHADES = ["#E7ECF5", "#BFEADF", "#7FD3C2", "#3DB8A0", TEAL, "#0B7B6A"]     # 0, 1-9, 10-99, 100-999, 1k-9.9k, 10k+
e = html.escape


def per_country() -> dict:
    c = collections.Counter()
    for line in (ROOT / "mapping" / "software" / "software.jsonl").open(encoding="utf-8"):
        for cc in json.loads(line).get("countries", []):
            c[cc] += 1
    return c


def shade(n: int) -> str:
    return SHADES[0] if n <= 0 else SHADES[min(5, int(math.log10(n)) + 1)]


def hexmap(counts: dict, home: list[str], r: float = 35.0) -> str:
    w3 = math.sqrt(3) * r
    pts = lambda x, y, rr: " ".join(f"{x + rr * math.sin(k * math.pi / 3):.1f},{y - rr * math.cos(k * math.pi / 3):.1f}" for k in range(6))
    tiles, rings = [], []
    for cc, (col, row) in GRID.items():
        x = col * w3 + (row % 2) * w3 / 2 + w3 / 2 + 8
        y = row * 1.5 * r + r + 8
        n = counts.get(cc, 0)
        fill = shade(n)
        ink = PAPER if n >= 100 else NAVY
        tiles.append(f'<polygon points="{pts(x, y, r * .95)}" fill="{fill}" stroke="{NAVY}" stroke-opacity=".25" stroke-width="1.5"/>'
                     f'<text x="{x:.1f}" y="{y + 6:.1f}" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="17" fill="{ink}">{cc}</text>')
        if cc in home:
            rings.append(f'<polygon points="{pts(x, y, r * .95)}" fill="none" stroke="{NAVY_DARK}" stroke-width="5"/>')
    w, h = 7 * w3 + w3 / 2 + 16, 6 * 1.5 * r + 2 * r + 16
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.0f} {h:.0f}" width="{w:.0f}" height="{h:.0f}">{"".join(tiles)}{"".join(rings)}</svg>'


def card(t: dict, lang: str, nums: dict, counts: dict, domain: str) -> str:
    o, s = t["home"]["og"], t["site"]
    line = o["line"].format(**{k: (v or "") for k, v in nums.items()})
    big = nums.get("software") or ""
    rest = line.split(big, 1)[1].strip() if big and big in line else line
    logo = (f'<svg viewBox="0 0 64 64" width="64" height="64"><rect width="64" height="64" rx="14" fill="{PAPER}"/>{symbol()}</svg>')
    legend = "".join(f'<i style="background:{c}"></i>' for c in SHADES[1:])
    return f"""<!doctype html><html lang="{lang}"><meta charset="utf-8"><style>{FONTFACE}
html,body{{margin:0;width:1200px;height:630px;overflow:hidden}}
body{{background:{NAVY};color:{PAPER};font-family:{FONT};position:relative}}
.l{{position:absolute;left:60px;top:52px;width:560px}}
.brand{{display:flex;align-items:center;gap:18px;font-weight:700;font-size:30px;letter-spacing:.2px}}
.k{{margin-top:40px;color:{MINT};font-size:19px;font-weight:600;text-transform:uppercase;letter-spacing:1.4px}}
.big{{font-size:116px;font-weight:700;line-height:1;margin-top:10px;color:{PAPER}}}
.rest{{font-size:31px;line-height:1.2;font-weight:600;margin-top:10px;color:{PAPER}}}
.cta{{position:absolute;left:60px;bottom:56px;font-size:24px;font-weight:600;color:{NAVY_DARK};background:{TEAL};padding:10px 22px;border-radius:10px;max-width:530px}}
.map{{position:absolute;right:44px;top:56px;background:{PAPER};border-radius:24px;padding:14px 10px 6px}}
.leg{{display:flex;gap:4px;justify-content:flex-end;padding:4px 12px 6px;align-items:center;font-size:14px;color:{NAVY}}}
.leg i{{display:inline-block;width:22px;height:10px;border-radius:2px}}
.dom{{position:absolute;right:48px;bottom:30px;font-size:24px;font-weight:700;color:{MINT}}}
</style><body>
<div class="l"><div class="brand">{logo}<span>{e(s["title"])}</span></div>
<div class="k">{e(o["kicker"])}</div><div class="big">{e(big)}</div><div class="rest">{e(rest)}</div></div>
<div class="cta">{e(o["cta"])}</div>
<div class="map">{hexmap(counts, HOME.get(lang, []))}<div class="leg">1{legend}10k+</div></div>
<div class="dom">{e(domain)}</div>
</body></html>"""


def main() -> int:
    ap = argparse.ArgumentParser(); ap.add_argument("--only"); ap.add_argument("--keep-html", action="store_true")
    a = ap.parse_args()
    nums = json.loads((ROOT / "_site" / "api" / "numbers.json").read_text("utf-8"))
    sys.path.insert(0, str(ROOT / "scripts"))
    from build import localize  # noqa: E402
    site = json.loads((ROOT / "site.json").read_text("utf-8"))
    domain = site.get("domain") or site["base_url"].split("//")[1]
    counts = per_country()
    OUT.mkdir(parents=True, exist_ok=True)
    langs = ["en"] + sorted(p.stem for p in (ROOT / "i18n").glob("*.json") if p.stem != "en")
    with tempfile.TemporaryDirectory() as tmp:
        for lang in langs:
            if a.only and lang not in a.only.split(","): continue
            t = json.loads((ROOT / "i18n" / f"{lang}.json").read_text("utf-8"))
            page = Path(tmp) / f"{lang}.html"
            page.write_text(card(t, lang, localize(nums, lang), counts, domain), "utf-8")
            png = Path(tmp) / f"{lang}.png"
            subprocess.run([CHROME, "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
                            "--window-size=1200,630", f"--screenshot={png}", page.as_uri()], check=True, capture_output=True)
            if shutil.which("convert"):
                subprocess.run(["convert", str(png), "-strip", "-quality", "86", "-sampling-factor", "4:2:0", str(OUT / f"{lang}.jpg")], check=True)
            else:   # CI runners without ImageMagick
                from PIL import Image
                Image.open(png).convert("RGB").save(OUT / f"{lang}.jpg", "JPEG", quality=86, optimize=True, subsampling=2)
            if a.keep_html: shutil.copy(page, OUT / f"{lang}.html")
            print(lang, (OUT / f"{lang}.jpg").stat().st_size // 1024, "KB")
            built = ROOT / "_site" / "assets" / "og"
            if built.parent.exists():
                built.mkdir(exist_ok=True); shutil.copy(OUT / f"{lang}.jpg", built / f"{lang}.jpg")
    return 0


if __name__ == "__main__":
    sys.exit(main())
