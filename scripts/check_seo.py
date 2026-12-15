#!/usr/bin/env python3
"""SEO/social checks on the built site (#23). Exit 1 on any problem.

Every HTML page in _site (except redirects and the 404): title, description, canonical, og:title/description/url/image,
og:locale matching <html lang>, og:image in the page's language (assets/og/<lang>.jpg) and present on disk with
size < 300 KB, twitter:card summary_large_image, valid JSON-LD; home pages: hreflang for every language + x-default;
sitemap lists every indexable page.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "_site"
sys.path.insert(0, str(ROOT / "scripts"))
from common import BASE, LOCALES  # noqa: E402


def meta(h, prop):
    m = re.search(r'<meta (?:property|name)="%s" content="([^"]*)"' % re.escape(prop), h)
    return m.group(1) if m else None


def main():
    problems, n = [], 0
    sitemap = (SITE / "sitemap.xml").read_text("utf-8")
    langs = sorted(p.parent.name for p in SITE.glob("*/index.html") if p.parent.name in LOCALES and p.parent.name != "en")
    for f in sorted(SITE.rglob("*.html")):
        h = f.read_text("utf-8", "ignore")
        if 'http-equiv="refresh"' in h or f.name == "404.html" or "<head>" not in h:
            continue
        n += 1
        rel = f.relative_to(SITE).as_posix()
        lang = re.search(r'<html lang="([^"]+)"', h).group(1)
        P = lambda msg: problems.append(f"{rel}: {msg}")
        for tag in ("og:title", "og:description", "og:url", "og:image", "og:image:alt", "twitter:card", "twitter:image"):
            if not meta(h, tag): P(f"missing {tag}")
        if not re.search(r"<title>[^<]{10,}</title>", h): P("title missing or short")
        if not re.search(r'<link rel="canonical" href="https://', h): P("canonical missing")
        if meta(h, "og:locale") != LOCALES.get(lang): P(f"og:locale {meta(h, 'og:locale')} != {LOCALES.get(lang)}")
        img = meta(h, "og:image") or ""
        if not img.endswith(f"/assets/og/{lang}.jpg"): P(f"og:image not in page language {lang}: {img}")
        local = SITE / img.replace(BASE + "/", "")
        if not local.exists(): P(f"og:image file missing: {local.relative_to(SITE)}")
        elif local.stat().st_size > 300_000: P(f"og:image over 300 KB")
        if meta(h, "twitter:card") != "summary_large_image": P("twitter:card is not summary_large_image")
        for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', h, re.S):
            try: json.loads(m.group(1).replace("<\\/", "</"))
            except ValueError: P("invalid JSON-LD")
        canon = re.search(r'<link rel="canonical" href="([^"]+)"', h)
        if canon and f"<loc>{canon.group(1)}</loc>" not in sitemap: P("not in sitemap")
        if rel == "index.html" or (rel.count("/") == 1 and rel.split("/")[0] in langs):
            for l in ["en", "x-default"] + langs:
                if f'hreflang="{l}"' not in h: P(f"home without hreflang {l}")
    print(f"check_seo: {n} pages, {len(problems)} problems")
    for p in problems[:60]: print("  -", p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
