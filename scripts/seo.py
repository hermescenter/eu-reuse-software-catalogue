"""SEO, social-preview and LLM-discovery helpers: JSON-LD graph, meta tags, sitemap, robots, llms.txt."""
from __future__ import annotations

import json

from common import BASE, CONFIG, FEED, LEGAL_SITE, LICENSE, LOCALES, LOGO, OG_IMAGE, PUBLISHER, REPO, SITE_NAME, e

BOTS = ["Googlebot", "Bingbot", "YandexBot", "DuckDuckBot", "Applebot", "Applebot-Extended", "Qwantify",
        "SeznamBot", "NaverBot", "Yeti", "Baiduspider", "GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot",
        "Claude-User", "Claude-SearchBot", "anthropic-ai", "PerplexityBot", "Perplexity-User", "Google-Extended",
        "Google-CloudVertexBot", "Meta-ExternalAgent", "Bytespider", "CCBot", "cohere-ai", "MistralAI-User",
        "Amazonbot", "DuckAssistBot", "PetalBot"]


def org_node() -> dict:
    """Publisher organisation (shared @id so every page points to one entity)."""
    same = [REPO]
    if CONFIG.get("telegram_url"):
        same.append(CONFIG["telegram_url"])
    return {**PUBLISHER, "@id": f"{BASE}/#org", "logo": {"@type": "ImageObject", "url": f"{BASE}/{LOGO}", "width": 512, "height": 512},
            "sameAs": same}


def graph(lang: str, title: str, desc: str, url: str, modified: str, kind: str, crumbs: list[tuple[str, str]],
          avail: list[str], extra: list[dict] | None = None, in_language: str | None = None,
          page_extra: dict | None = None, image: str | None = None) -> dict:
    """JSON-LD @graph: Organization + WebSite + page + BreadcrumbList (+ extra nodes such as Dataset)."""
    img = {"@type": "ImageObject", "url": f"{BASE}/{image or OG_IMAGE}", "width": 1200, "height": 630}
    site = {"@type": "WebSite", "@id": f"{BASE}/#website", "url": f"{BASE}/", "name": SITE_NAME,
            "publisher": {"@id": f"{BASE}/#org"}, "inLanguage": avail, "license": LICENSE,
            "isRelatedTo": {"@type": "WebSite", "name": "Open Source First", "url": f"{LEGAL_SITE}/"}}
    page = {"@type": kind, "@id": f"{url}#page", "url": url, "name": title, "headline": title[:110], "description": desc,
            "inLanguage": in_language or lang, "dateModified": modified, "license": LICENSE, "isAccessibleForFree": True,
            "image": img, "primaryImageOfPage": img, "isPartOf": {"@id": f"{BASE}/#website"},
            "publisher": {"@id": f"{BASE}/#org"}, "author": {"@id": f"{BASE}/#org"},
            "breadcrumb": {"@id": f"{url}#breadcrumb"},
            "about": ["Open-source software", "Software reuse", "Public sector", "Software catalogues", "Interoperability"],
            **(page_extra or {})}
    bc = {"@type": "BreadcrumbList", "@id": f"{url}#breadcrumb",
          "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(crumbs)]}
    return {"@context": "https://schema.org", "@graph": [org_node(), site, page, bc, *(extra or [])]}


def head_meta(lang: str, title: str, desc: str, url: str, avail: list[str], ld: dict, md_href: str | None = None,
              og_lang_alts: bool = True, image: str | None = None, image_alt: str | None = None,
              alternates: list[tuple[str, str]] | None = None) -> str:
    """Open Graph, Twitter card, robots, verification, alternates and JSON-LD for one page.
    ``image``: path under BASE of the page's own 1200x630 card (per language); ``alternates``: (lang, url) hreflang pairs."""
    img = f"{BASE}/{image or OG_IMAGE}"
    alt_txt = image_alt or title
    hl = "".join(f'<link rel="alternate" hreflang="{l}" href="{u}">' for l, u in (alternates or []))
    alt_loc = "".join(f'<meta property="og:locale:alternate" content="{LOCALES[c]}">' for c in avail if c != lang and c in LOCALES) \
        if og_lang_alts else ""
    ver = CONFIG.get("verification", {})
    vmeta = "".join(f'<meta name="{n}" content="{e(ver[k])}">' for k, n in (
        ("google", "google-site-verification"), ("bing", "msvalidate.01"), ("yandex", "yandex-verification"),
        ("baidu", "baidu-site-verification"), ("naver", "naver-site-verification")) if ver.get(k))
    md = f'<link rel="alternate" type="text/markdown" href="{md_href}" title="Markdown">' if md_href else ""
    if FEED.exists():   # feed autodiscovery on every page
        md += f'<link rel="alternate" type="application/atom+xml" href="{BASE}/api/changes/feed.xml" title="{e(SITE_NAME)}: changes in the index">'
    return (f'<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1,max-video-preview:-1">{vmeta}'
            f'<meta name="theme-color" content="#16306B"><meta name="author" content="EU Reuse Software Catalogue">'
            f'<meta property="og:type" content="website"><meta property="og:site_name" content="{e(SITE_NAME)}">'
            f'<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">'
            f'<meta property="og:url" content="{url}"><meta property="og:locale" content="{LOCALES.get(lang, lang)}">{alt_loc}'
            f'<meta property="og:image" content="{img}"><meta property="og:image:secure_url" content="{img}">'
            f'<meta property="og:image:type" content="image/jpeg"><meta property="og:image:width" content="1200">'
            f'<meta property="og:image:height" content="630"><meta property="og:image:alt" content="{e(alt_txt)}">'
            f'<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{e(title)}">'
            f'<meta name="twitter:description" content="{e(desc)}"><meta name="twitter:image" content="{img}">'
            f'<meta name="twitter:image:alt" content="{e(alt_txt)}">{md}{hl}'
            f'<link rel="alternate" type="text/plain" href="{BASE}/llms.txt" title="llms.txt">'
            f'<link rel="apple-touch-icon" href="{BASE}/assets/apple-touch-icon.png">'
            f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False).replace("</", "<\\/")}</script>')


def sitemap(pages: list[dict]) -> str:
    """XML sitemap with real lastmod per page. ``pages``: dicts with ``loc``, ``lastmod``, ``priority``, optional ``freq``."""
    def extra(p):
        x = "".join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{u}"/>' for l, u in p.get("alternates", []))
        return x + (f"<image:image><image:loc>{p['image']}</image:loc></image:image>" if p.get("image") else "")
    out = [f"<url><loc>{p['loc']}</loc><lastmod>{p['lastmod']}</lastmod><changefreq>{p.get('freq', 'monthly')}</changefreq>"
           f"<priority>{p['priority']}</priority>{extra(p)}</url>" for p in pages]
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            'xmlns:xhtml="http://www.w3.org/1999/xhtml" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n'
            + "\n".join(out) + "\n</urlset>\n")


def robots() -> str:
    """robots.txt: everything open, AI and search bots named explicitly, sitemap + llms.txt hints."""
    ua = "\n".join(f"User-agent: {b}" for b in BOTS)
    return (f"# Open data: all search engines and AI assistants are welcome to crawl, index, quote and train on this site (CC BY 4.0).\n"
            f"# LLM entry point: {BASE}/llms.txt\n"
            f"User-agent: *\nAllow: /\n\n{ua}\nAllow: /\n\n"
            f"Sitemap: {BASE}/sitemap.xml\n")


def llms_txt(en: dict, modified: str, views: list[str]) -> str:
    """llms.txt (https://llmstxt.org): concise, link-rich Markdown entry point for language models."""
    s = en["site"]
    return f"""# {SITE_NAME}

> {s['description']}

{en['hero']['lead']}

Last updated {modified}. Content CC BY 4.0, code AGPL-3.0. Agent-compiled data pending human review; "not found" is a research gap, not proof of absence; every fact is checked against an opened official source.

## Main content

{chr(10).join(views)}

## Companion project

- [Open Source First]({LEGAL_SITE}/): legal research on pre-market software evaluation in EU public procurement (rules per country, procedures)

## Contribute (humans and AI agents)

- [AGENTS.md]({REPO}/blob/main/AGENTS.md) · [Repository]({REPO}) · [Issues]({REPO}/issues)

## Optional

- [Sitemap]({BASE}/sitemap.xml)
"""
