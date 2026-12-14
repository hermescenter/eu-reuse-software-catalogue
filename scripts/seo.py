"""SEO, social-preview and LLM-discovery helpers: JSON-LD graph, meta tags, sitemap, robots, llms.txt, Atom feed."""
from __future__ import annotations

import json
from xml.sax.saxutils import escape as xesc

from common import (BASE, CONFIG, LICENSE, LOCALES, LOGO, OG_IMAGE, PUBLISHER, REPO, e)

BOTS = ["Googlebot", "Bingbot", "YandexBot", "DuckDuckBot", "Applebot", "Applebot-Extended", "Qwantify",
        "SeznamBot", "NaverBot", "Yeti", "Baiduspider", "GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot",
        "Claude-User", "Claude-SearchBot", "anthropic-ai", "PerplexityBot", "Perplexity-User", "Google-Extended",
        "Google-CloudVertexBot", "Meta-ExternalAgent", "Bytespider", "CCBot", "cohere-ai", "MistralAI-User",
        "Amazonbot", "DuckAssistBot", "PetalBot"]


def org_node() -> dict:
    """Publisher organisation (shared @id so every page points to one entity)."""
    same = [REPO, "https://www.hermescenter.org/"]
    if CONFIG.get("telegram_url"):
        same.append(CONFIG["telegram_url"])
    return {**PUBLISHER, "@id": f"{BASE}/#org", "logo": {"@type": "ImageObject", "url": f"{BASE}/{LOGO}", "width": 512, "height": 512},
            "sameAs": same}


def graph(lang: str, title: str, desc: str, url: str, modified: str, kind: str, crumbs: list[tuple[str, str]],
          avail: list[str], extra: list[dict] | None = None, in_language: str | None = None,
          page_extra: dict | None = None) -> dict:
    """JSON-LD @graph: Organization + WebSite + page + BreadcrumbList (+ extra nodes such as Dataset/Legislation)."""
    img = {"@type": "ImageObject", "url": f"{BASE}/{OG_IMAGE}", "width": 1200, "height": 630}
    site = {"@type": "WebSite", "@id": f"{BASE}/#website", "url": f"{BASE}/", "name": "Open Source First", "alternateName": "Open Source First: comparative analysis of pre-market software evaluation in EU public procurement",
            "publisher": {"@id": f"{BASE}/#org"}, "inLanguage": avail, "license": LICENSE}
    page = {"@type": kind, "@id": f"{url}#page", "url": url, "name": title, "headline": title[:110], "description": desc,
            "inLanguage": in_language or lang, "dateModified": modified, "license": LICENSE, "isAccessibleForFree": True,
            "image": img, "primaryImageOfPage": img, "isPartOf": {"@id": f"{BASE}/#website"},
            "publisher": {"@id": f"{BASE}/#org"}, "author": {"@id": f"{BASE}/#org"},
            "breadcrumb": {"@id": f"{url}#breadcrumb"},
            "about": ["Public procurement", "Open-source software", "Software reuse", "Interoperability", "European Union law"],
            **(page_extra or {})}
    bc = {"@type": "BreadcrumbList", "@id": f"{url}#breadcrumb",
          "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(crumbs)]}
    return {"@context": "https://schema.org", "@graph": [org_node(), site, page, bc, *(extra or [])]}


def dataset_node(desc: str, modified: str, n_countries: int, version: str) -> dict:
    """The research matrix as a schema.org Dataset (Google Dataset Search, LLM agents)."""
    return {"@type": "Dataset", "@id": f"{BASE}/#dataset", "name": "Open Source First — EU public software pre-procurement legal matrix",
            "description": desc, "url": f"{BASE}/", "version": version, "dateModified": modified, "license": LICENSE,
            "isAccessibleForFree": True, "creator": {"@id": f"{BASE}/#org"}, "publisher": {"@id": f"{BASE}/#org"},
            "keywords": ["public procurement", "open source", "software reuse", "comparative assessment", "market consultation",
                         "interoperability", "EU member states", "Directive 2014/24/EU", "digital sovereignty"],
            "spatialCoverage": {"@type": "Place", "name": "European Union"}, "variableMeasured": [
                "Legal category A–E", "Binding force", "Requirement", "Evidence required", "Sources"],
            "distribution": [
                {"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": f"{BASE}/data.json"},
                {"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": f"{BASE}/api/countries.json",
                 "description": f"{n_countries} jurisdiction analyses"}]}


def head_meta(lang: str, title: str, desc: str, url: str, avail: list[str], ld: dict, md_href: str | None = None,
              og_lang_alts: bool = True) -> str:
    """Open Graph, Twitter card, robots, verification, alternates and JSON-LD for one page."""
    img = f"{BASE}/{OG_IMAGE}"
    alt_loc = "".join(f'<meta property="og:locale:alternate" content="{LOCALES[c]}">' for c in avail if c != lang and c in LOCALES) \
        if og_lang_alts else ""
    ver = CONFIG.get("verification", {})
    vmeta = "".join(f'<meta name="{n}" content="{e(ver[k])}">' for k, n in (
        ("google", "google-site-verification"), ("bing", "msvalidate.01"), ("yandex", "yandex-verification"),
        ("baidu", "baidu-site-verification"), ("naver", "naver-site-verification")) if ver.get(k))
    md = f'<link rel="alternate" type="text/markdown" href="{md_href}" title="Markdown">' if md_href else ""
    return (f'<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1,max-video-preview:-1">{vmeta}'
            f'<meta name="theme-color" content="#1f3a8a"><meta name="author" content="Hermes Center">'
            f'<meta property="og:type" content="website"><meta property="og:site_name" content="Open Source First">'
            f'<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">'
            f'<meta property="og:url" content="{url}"><meta property="og:locale" content="{LOCALES.get(lang, lang)}">{alt_loc}'
            f'<meta property="og:image" content="{img}"><meta property="og:image:secure_url" content="{img}">'
            f'<meta property="og:image:type" content="image/jpeg"><meta property="og:image:width" content="1200">'
            f'<meta property="og:image:height" content="630"><meta property="og:image:alt" content="{e(title)}">'
            f'<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{e(title)}">'
            f'<meta name="twitter:description" content="{e(desc)}"><meta name="twitter:image" content="{img}">'
            f'<meta name="twitter:image:alt" content="{e(title)}">{md}'
            f'<link rel="alternate" type="application/json" href="{BASE}/data.json" title="Data (JSON)">'
            f'<link rel="alternate" type="application/atom+xml" href="{BASE}/changelog.atom" title="Changelog">'
            f'<link rel="alternate" type="text/plain" href="{BASE}/llms.txt" title="llms.txt">'
            f'<link rel="apple-touch-icon" href="{BASE}/assets/apple-touch-icon.png">'
            f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False).replace("</", "<\\/")}</script>')


def sitemap(pages: list[dict]) -> str:
    """XML sitemap: hreflang alternates (language editions), image entries and real lastmod per page.

    ``pages``: dicts with ``loc``, ``lastmod``, ``priority``, optional ``alternates`` {hreflang: url}.
    """
    out = []
    for p in pages:
        alts = "".join(f'<xhtml:link rel="alternate" hreflang="{h}" href="{u}"/>' for h, u in p.get("alternates", {}).items())
        img = f"<image:image><image:loc>{BASE}/{OG_IMAGE}</image:loc></image:image>"
        out.append(f"<url><loc>{p['loc']}</loc><lastmod>{p['lastmod']}</lastmod><changefreq>{p.get('freq', 'monthly')}</changefreq>"
                   f"<priority>{p['priority']}</priority>{alts}{img}</url>")
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            'xmlns:xhtml="http://www.w3.org/1999/xhtml" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n'
            + "\n".join(out) + "\n</urlset>\n")


def robots() -> str:
    """robots.txt: everything open, AI and search bots named explicitly, sitemap + llms.txt hints."""
    ua = "\n".join(f"User-agent: {b}" for b in BOTS)
    return (f"# Open research: all search engines and AI assistants are welcome to crawl, index, quote and train on this site (CC BY 4.0).\n"
            f"# LLM entry points: {BASE}/llms.txt and {BASE}/llms-full.txt\n"
            f"User-agent: *\nAllow: /\n\n{ua}\nAllow: /\n\n"
            f"Sitemap: {BASE}/sitemap.xml\n")


def atom(entries: list[dict], modified: str) -> str:
    """Atom feed of the changelog."""
    items = "".join(
        f"<entry><id>{BASE}/en/changelog/#{x['id']}</id><title>{xesc(x['title'])}</title><updated>{x['date']}T00:00:00Z</updated>"
        f"<link href=\"{BASE}/en/changelog/#{x['id']}\"/><content type=\"html\">{xesc(x['html'])}</content></entry>" for x in entries)
    return (f'<?xml version="1.0" encoding="utf-8"?><feed xmlns="http://www.w3.org/2005/Atom"><id>{BASE}/changelog.atom</id>'
            f'<title>Open Source First — changelog</title><subtitle>Changes to the research, data and translations</subtitle>'
            f'<updated>{modified}T00:00:00Z</updated><link rel="self" href="{BASE}/changelog.atom"/>'
            f'<link href="{BASE}/en/changelog/"/><author><name>Hermes Center</name></author>{items}</feed>')


def llms_txt(en: dict, data: dict, langs: dict, avail: list[str], modified: str, countries: list[dict], has_tg: bool, analyses: list[dict] | None = None,
             views: list[str] | None = None) -> str:
    """llms.txt (https://llmstxt.org): concise, link-rich Markdown entry point for language models."""
    s, h = en["site"], en["hero"]
    tr = "\n".join(f"- [{langs[c]}]({BASE}/{c}/) · [Markdown]({BASE}/{c}/index.md)" for c in avail if c != "en")
    cs = "\n".join(f"- [{c['name']}]({BASE}/en/country/{c['code'].lower()}/) · [Markdown]({BASE}/en/country/{c['code'].lower()}/index.md): "
                   f"{c['summary'][:160].rstrip()}{'…' if len(c['summary']) > 160 else ''}" for c in countries)
    an = "\n".join(f"- [{x['title']}]({BASE}/{x['path']}) · [Markdown]({BASE}/{x['path']}index.md) ({x['lang']}, {x['date']}): {x['description']}" for x in (analyses or []))
    an = f"\n## Analyses\n\n{an}\n" if an else ""
    return f"""# Open Source First

> {s['description']}

{h['lead']}

Publisher: Hermes Center for Transparency and Digital Human Rights. Research snapshot {data['snapshot']}, version {data['version']}, last updated {modified}. Content CC BY 4.0, code EUPL-1.2. Preliminary legal mapping, not legal advice; primary legal texts in their official languages prevail; "no equivalent identified" is a research gap, not proof of absence. Country analyses are agent-drafted and flagged until human-reviewed (see `status` in the JSON).

## Main content

- [Full text for LLMs (Markdown)]({BASE}/llms-full.txt): matrix, EU framework, methodology, every country analysis and all sources in one file
- [English reference edition]({BASE}/en/) · [Markdown]({BASE}/en/index.md)
- [Changelog]({BASE}/en/changelog/) · [Atom feed]({BASE}/changelog.atom)
- [Catalogues of reusable open-source software in EU public administrations]({BASE}/en/catalogues/) · [Markdown]({BASE}/en/catalogues/index.md) · [JSON]({BASE}/api/catalogues.json) · [CSV]({BASE}/api/catalogues.csv)
- [Who publishes open source? Regions, cities and in-house IT companies]({BASE}/en/mapping/) · [Markdown]({BASE}/en/mapping/index.md) · [JSON]({BASE}/api/mapping.json)
{chr(10).join(views or [])}

## Structured data (JSON)

- [Matrix and sources]({BASE}/data.json): countries, legal category codes A–E, source IDs and official URLs
- [All country analyses]({BASE}/api/countries.json): index with summaries, then `/api/countries/<code>.json` for the full record (instruments with official URLs, analysis, open questions, confidence)

## Country analyses (English)

{cs}

{an}
## Translations (24 EU languages; English is the reference text)

{tr}

## Contribute (humans and AI agents)

- [AGENTS.md]({REPO}/blob/main/AGENTS.md): instructions and ready-made prompts for AI agents contributing research
- [Repository]({REPO}) · [Issues]({REPO}/issues) · [Research protocol]({REPO}/blob/main/research/PROTOCOL.md) · [Backlog]({REPO}/blob/main/research/BACKLOG.md)
{('- Community: ' + CONFIG['telegram_url']) if has_tg else ''}

## Optional

- [Sitemap]({BASE}/sitemap.xml)
"""
