"""Page chrome (header, nav, footer, call to action) and the catalogue/mapping pages.

The two page builders after the marker are taken verbatim from opensource1st's scripts/pages.py at import time
(migration/post_import.py), then rebranded.
"""
from __future__ import annotations

import json
import re

from common import BASE, CONFIG, LEGAL_SITE, LICENSE, REPO, ROOT, SITE_NAME, e, md_inline, paras, table
from seo import graph, head_meta

NAV = [("Explore", "en/software/"), ("Stakeholders", "en/stakeholders/"), ("Catalogues", "en/catalogues/"),
       ("Mapping", "en/mapping/"), ("Health", "en/health/"), ("Catalogue health", "en/catalogue-health/"),
       ("EU OSS", "en/eu-oss/")]


def cta(t: dict, up: str = "") -> str:
    """Call-to-action block: contribute on GitHub, with your AI agent, join Telegram, legal research."""
    c = t["cta"]
    tg = (f'<a class="btn tg" href="{e(CONFIG["telegram_url"])}" rel="noopener me">✈ {e(c["telegram"])}</a>'
          if CONFIG.get("telegram_url") else "")
    needs = f'<h3>{e(c["needs_h"])}</h3><ul class="needs">' + "".join(f"<li>{e(x)}</li>" for x in c["needs"]) + "</ul>"
    return (f'<section id="contribute" class="cta"><h2>{e(c["h"])}</h2><p>{e(c["p"])}</p>{needs}<div class="btns">'
            f'<a class="btn pri" href="{REPO}" rel="noopener">{e(c["github"])}</a>'
            f'<a class="btn" href="{REPO}/blob/main/AGENTS.md" rel="noopener">{e(c["agents"])}</a>{tg}'
            f'<a class="btn" href="{LEGAL_SITE}/" rel="noopener">{e(c["changelog"])}</a></div></section>')


def shell(title: str, desc: str, url: str, depth: int, body: str, t: dict, avail: list[str], ld: dict, md_href: str = "index.md") -> str:
    """English page chrome (header, main, footer) shared by every page of the catalogue."""
    up = "../" * depth
    head = head_meta("en", title, desc, url, avail, ld, md_href, og_lang_alts=False)
    nav = "".join(f'<a href="{up}{h}">{e(n)}</a>' for n, h in NAV)
    return f"""<!doctype html>
<html lang="en" dir="ltr">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">{head}
<link rel="icon" href="{up}assets/favicon.svg"><link rel="stylesheet" href="{up}assets/style.css">
</head>
<body>
<a class="skip" href="#main">{e(t['site']['skip'])}</a>
<header class="top"><div class="wrap row">
<a class="brand" href="{up or './'}"><span class="logo">EU<sup>reuse</sup></span><span>{e(t['site']['title'])}</span></a>
<nav class="topnav">{nav}<a href="{LEGAL_SITE}/" rel="noopener">Legal rules ↗</a><a href="{up}#contribute">Contribute</a></nav>
</div></header>
<main id="main" class="wrap">
{body}
{cta(t, up)}
</main>
<footer class="foot"><div class="wrap">{e(t['site']['footer'])} · <a href="{REPO}">GitHub</a> · <a href="{LEGAL_SITE}/" rel="noopener">Open Source First (legal research)</a></div></footer>
</body></html>"""


# --- imported from opensource1st scripts/pages.py ---
