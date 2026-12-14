"""Legal section (#3): per-country summary of the Open Source First research, from legal/countries.json.

The analyses are authored in hermescenter/opensource1st; this page summarises them, links each country to its
canonical analysis and to the catalogues where a buyer can check reuse first. Guidance, not legal advice.
"""
from __future__ import annotations

import json
import shutil

from common import BASE, LEGAL_SITE, LICENSE, OUT, ROOT, e, html_to_text
from pages import shell
from seo import graph

LEVEL = {"high": "high", "medium": "medium", "low": "low"}
CHECK = {"confirmed": "confirmed by a second check", "corrected": "corrected after a second check",
         "uncertain": "second check uncertain", None: "not double-checked yet"}


def legal_view(en: dict, avail: list[str], modified: str) -> dict | None:
    f = ROOT / "legal" / "countries.json"
    if not f.exists():
        return None
    d = json.loads(f.read_text("utf-8"))
    cats = d["categories"]
    cat = json.loads((ROOT / "catalogues" / "catalogues.json").read_text("utf-8"))["catalogues"]
    by_cc: dict[str, list] = {}
    for c in cat:
        by_cc.setdefault(c["country"], []).append(c)
    url = f"{BASE}/en/legal/"
    title = "How to buy software in each EU country: the rules before procurement | EU Reuse Software Catalogue"
    rows = d["countries"]
    desc = (f"What public buyers must do before procuring software in {len(rows) - 1} EU member states and the EU institutions "
            "(reuse first, comparative assessment, open-source priority, ICT approval): per-country summary of the Open Source First research, "
            "with the official instruments and the catalogues to check for reusable software. Guidance, not legal advice.")
    legend = "".join(f'<li><span class="tag t{k}">{k}</span> {e(v)}</li>' for k, v in cats.items())
    def tags(c):
        return "".join(f'<span class="tag t{x}" title="{e(cats.get(x, x))}">{x}</span>' for x in c["categories"])
    toc = " · ".join(f'<a href="#{c["code"].lower()}">{e(c["name"])}</a>' for c in rows)
    cards = []
    for c in rows:
        cc = c["code"]
        ins = "".join(f'<li><a href="{e(i["url"])}" rel="noopener">{e(i["title"])}</a> <span class="small">({e(i["binding"] or "")}'
                      f'{", " + e(i["status"]) if i.get("status") != "in-force" else ""})</span></li>' for i in c["instruments"] if i.get("url"))
        cl = by_cc.get(cc, []) + ([] if cc == "EU" else [])
        cl_html = ("; ".join(f'<a href="../catalogues/#{e(x["id"])}">{e(x["name"])}</a>' for x in cl)
                   if cl else 'no national catalogue verified yet (a research gap); start from the EU-level catalogues')
        cards.append(
            f'<section id="{cc.lower()}" class="card"><h3>{e(c["name"])} <span class="cc">{cc}</span> {tags(c)}</h3>'
            f'<p>{e(c["summary"])}</p>'
            f'<dl class="facts"><div><dt>Where to check reuse first</dt><dd>{cl_html} · <a href="../software/#country={cc}">software listed for {cc}</a></dd></div>'
            f'<div><dt>Research status</dt><dd>{e(c["status"])}, confidence {e(LEVEL.get(c["confidence"], c["confidence"]))}, {e(CHECK.get(c["check"], c["check"]))}; '
            f'last verified {e(c["last_verified"])}; {c["open_questions"]} open question(s)</dd></div></dl>'
            + (f'<details><summary>Instruments in force ({len(c["instruments"])})</summary><ul>{ins}</ul></details>' if ins else "")
            + f'<p><a class="btn" href="{e(c["url"])}" rel="noopener">Full analysis on Open Source First ↗</a></p></section>')
    body = ('<nav class="crumbs" aria-label="Breadcrumb"><a href="../../">EU Reuse Software Catalogue</a> › Legal rules</nav>'
            '<h1>How to buy software: the rules before procurement</h1>'
            '<p class="lead">Before buying software, many public administrations must check whether a reusable or open-source solution already exists, '
            'compare alternatives or get an ICT approval. This page summarises, country by country, the legal research of '
            f'<a href="{LEGAL_SITE}/" rel="noopener">Open Source First</a> and points to the catalogues where the reuse check starts.</p>'
            '<p class="note"><strong>Guidance, not legal advice.</strong> The summaries are agent-drafted and flagged until reviewed by a national expert; '
            'primary legal texts in their official languages prevail. "No equivalent identified" is a research gap, not proof of absence. '
            f'Imported from Open Source First v{e(d["version"])} (research snapshot {e(d["snapshot"])}) on {e(d["fetched"])}; '
            f'corrections go to the <a href="{e(d["source_project"])}/issues" rel="noopener">Open Source First issues</a>. '
            'Step-by-step national procedures will appear here once published there and reviewed by an expert.</p>'
            f'<h2>Categories</h2><ul class="legend">{legend}</ul>'
            '<div class="tw"><table><thead><tr><th>Jurisdiction</th><th>Categories</th><th>Status</th><th>Last verified</th></tr></thead><tbody>'
            + "".join(f'<tr><th scope=row><a href="#{c["code"].lower()}">{e(c["name"])}</a> <span class="cc">{c["code"]}</span></th>'
                      f'<td>{tags(c)}</td><td>{e(c["status"])}</td><td>{e(c["last_verified"])}</td></tr>' for c in rows)
            + f'</tbody></table></div><p class="small">{toc}</p><h2>Countries</h2>' + "".join(cards)
            + f'<p class="small">Data: <a href="{BASE}/api/legal.json">JSON</a> (CC BY 4.0, Open Source First / Hermes Center).</p>')
    ld = graph("en", title, desc, url, modified, "CollectionPage",
               [("EU Reuse Software Catalogue", f"{BASE}/"), ("Legal rules", url)], avail,
               extra=[{"@type": "Dataset", "@id": f"{url}#dataset", "name": "Pre-procurement software rules in the EU (summary)",
                       "description": desc, "url": url, "license": LICENSE, "isAccessibleForFree": True,
                       "isBasedOn": d["source"], "creator": {"@id": f"{BASE}/#org"},
                       "distribution": [{"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": f"{BASE}/api/legal.json"}]}])
    html = shell(title, desc, url, 2, body, en, avail, ld)
    out = OUT / "en" / "legal"
    out.mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(html, "utf-8")
    (out / "index.md").write_text(f"# {title}\n\nURL: {url} · Language: en · Source: {d['source']}\n\n{html_to_text(html)}\n", "utf-8")
    (OUT / "api").mkdir(exist_ok=True)
    shutil.copy(f, OUT / "api" / "legal.json")
    return {"page": {"loc": url, "lastmod": d["fetched"], "priority": "0.8", "freq": "weekly"},
            "llms": f"- [How to buy software in each EU country]({url}) · [Markdown]({url}index.md) · [JSON]({BASE}/api/legal.json): {desc}"}
