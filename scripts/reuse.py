"""Reuse evidence page /en/reuse/ (#21): open-source software, publishers and reusers found by the automated URL review."""
from __future__ import annotations

import collections
import json

from common import BASE, OUT, ROOT, SITE_NAME, e, html_to_text
from pages import shell
from seo import graph

D = ROOT / "mapping" / "data"
ROLE = {"user": "uses", "co-developer": "co-develops", "maintainer": "maintains", "funder": "funds", "member_of_community": "community member"}


def _jsonl(name):
    p = D / name
    return [json.loads(l) for l in p.read_text("utf-8").splitlines() if l.strip()] if p.exists() else []


COUNTRIES = {"AT": "Austria", "BE": "Belgium", "BG": "Bulgaria", "CY": "Cyprus", "CZ": "Czechia", "DE": "Germany", "DK": "Denmark", "EE": "Estonia",
             "ES": "Spain", "FI": "Finland", "FR": "France", "GR": "Greece", "EL": "Greece", "HR": "Croatia", "HU": "Hungary", "IE": "Ireland",
             "IT": "Italy", "LT": "Lithuania", "LU": "Luxembourg", "LV": "Latvia", "MT": "Malta", "NL": "Netherlands", "PL": "Poland",
             "PT": "Portugal", "RO": "Romania", "SE": "Sweden", "SI": "Slovenia", "SK": "Slovakia", "EU": "EU institutions"}


def _country_names() -> dict:
    return COUNTRIES


def _link(u, label=None):
    return f'<a href="{e(u)}" rel="noopener nofollow">{e(label or u.split("//")[-1][:50])}</a>' if u else ""


def reuse_view(en: dict, avail: list[str], modified: str) -> dict | None:
    sw, cats = _jsonl("url-review-software.jsonl"), _jsonl("url-review-catalogues.jsonl")
    sp = D / "url-review-summary.json"
    if not sw or not sp.exists():
        return None
    s = json.loads(sp.read_text("utf-8"))
    url = f"{BASE}/en/reuse/"
    by_cc = collections.defaultdict(list)
    for x in sw:
        by_cc[x["country"]].append(x)
    nre = sum(1 for x in sw if x["reusers"])
    head = (f'<div class="stats"><div><b>{s.get("reviewed", 0):,}</b>URLs read</div>'
            f'<div><b>{len(sw):,}</b>open-source software with evidence</div>'
            f'<div><b>{nre:,}</b>with named reusers</div>'
            f'<div><b>{s.get("reuse_links", 0):,}</b>reuse links</div>'
            f'<div><b>{len(cats):,}</b>catalogues to harvest</div></div>')
    names = _country_names()
    sections, more = [], []
    for cc, items in sorted(by_cc.items()):
        rows = []
        for x in items:
            reu = "".join(f'<li>{e(r["organisation"])} ({e(r["country"])}) {e(ROLE.get(r["role"], r["role"]))}: '
                          f'<q>{e(r["evidence_quote"])}</q> {_link(r.get("evidence_url"), "source")}</li>' for r in x["reusers"])
            rows.append(f'<tr><td><b>{e(x["name"])}</b><br><span class="small">{e(x["what_it_does"])}</span></td>'
                        f'<td>{e(x.get("publisher") or "")}</td>'
                        f'<td>{_link(x.get("repo_url"))} {e(x.get("licence") or "")}</td>'
                        f'<td>{("<ul>" + reu + "</ul>") if reu else "—"}</td>'
                        f'<td><details><summary>evidence</summary><q>{e(x["evidence_quote"])}</q><br>{_link(x["evidence_url"])}'
                        + (f'<br>Open source: <q>{e(x["open_source_evidence"])}</q>' if x.get("open_source_evidence") else "")
                        + '</details></td></tr>')
        # one page per country (#33): the full table, unchanged
        cname = names.get(cc, cc)
        nr = sum(1 for x in items if x["reusers"])
        curl = f"{url}{cc.lower()}/"
        ctitle = f"Reuse evidence: {cname} | {SITE_NAME}"
        cdesc = f"{len(items)} open-source software items published or reused by public administrations in {cname}, {nr} with named reusers, each with its evidence quote."
        cbody = ('<nav class="crumbs" aria-label="Breadcrumb"><a href="../../../">EU Reuse Software Catalogue</a> › <a href="../">Reuse evidence</a> › '
                 f'{e(cname)}</nav><h1>Reuse evidence: {e(cname)}</h1><p class="lead">{len(items):,} software items, {nr:,} with named reusers. '
                 'Every item was kept only because its quote appears in the page we fetched; open <em>evidence</em> to see it. '
                 '<a href="../">All countries and the method</a>.</p>'
                 '<div class="tw"><table><thead><tr><th>Software</th><th>Publisher</th>'
                 f'<th>Code</th><th>Reused by</th><th>Evidence</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>'
                 f'<p class="small">Data: <a href="{BASE}/api/reuse.json">JSON</a> (all countries).</p>')
        cld = graph("en", ctitle, cdesc, curl, modified, "WebPage", [(SITE_NAME, f"{BASE}/"), ("Reuse evidence", url), (cname, curl)], avail)
        chtml = shell(ctitle, cdesc, curl, 3, cbody, en, avail, cld)
        cd = OUT / "en" / "reuse" / cc.lower()
        cd.mkdir(parents=True, exist_ok=True)
        (cd / "index.html").write_text(chtml, "utf-8")
        (cd / "index.md").write_text(f"# Reuse evidence: {cname}\n\nURL: {curl}\n\n{html_to_text(chtml)}\n", "utf-8")
        more.append({"page": {"loc": curl, "lastmod": s.get("date") or modified, "priority": "0.5", "freq": "weekly"}, "llms": ""})
        top = ", ".join(e(x["name"]) for x in sorted(items, key=lambda x: -len(x["reusers"]))[:4])
        sections.append(f'<tr id="c-{e(cc)}"><th scope=row><a href="{cc.lower()}/">{e(cname)}</a></th><td data-v="{len(items)}">{len(items):,}</td>'
                        f'<td data-v="{nr}">{nr:,}</td><td data-v="{sum(len(x["reusers"]) for x in items)}">{sum(len(x["reusers"]) for x in items):,}</td>'
                        f'<td class="small">{top}</td></tr>')
    cat_rows = "".join(f'<tr><td>{e(c["country"])}</td><td>{_link(c["url"])}</td><td>{e(c.get("operator") or "")}</td>'
                       f'<td>{e(str(c.get("approx_items") or ""))}</td><td>{e(c.get("machine_readable") or "")}</td></tr>' for c in cats)
    body = ('<nav class="crumbs" aria-label="Breadcrumb"><a href="../../">EU Reuse Software Catalogue</a> › Reuse evidence</nav>'
            '<h1>Reuse evidence</h1><p class="lead">Open-source software published or reused by public administrations, found by reading '
            'every URL that our multi-LLM sweep proposed. A scraper fetched each page (robots.txt, ≥5 s per site, forge APIs) and a language model '
            'said what is there; the code then kept only items whose quote appears in the fetched page and whose repository link is in the page or '
            'confirmed by the forge. No manual review: check the evidence next to each item and '
            '<a href="https://github.com/hermescenter/eu-reuse-software-catalogue/issues/new/choose" rel="noopener">report</a> what is wrong.</p>'
            + head
            + '<section id="countries"><h2>By country</h2><p class="small">Each country has its own page with every item, its reusers and the evidence quote.</p>'
            '<div class="tw"><table class="sortable"><thead><tr><th scope=col>Country</th><th scope=col>Software</th><th scope=col>With named reusers</th>'
            f'<th scope=col>Reuse links</th><th scope=col>Most reused</th></tr></thead><tbody>{"".join(sections)}</tbody></table></div></section>'
            + (f'<section id="catalogues"><h2>Catalogues and forges to harvest</h2><div class="tw"><table><thead><tr><th>Country</th><th>URL</th>'
               f'<th>Run by</th><th>Items (approx.)</th><th>Access</th></tr></thead><tbody>{cat_rows}</tbody></table></div></section>' if cats else "")
            + f'<p class="small">Reviewed up to {e(s.get("date", ""))} with {e(sw[0]["model"])}. Data: <a href="{BASE}/api/reuse.json">JSON</a>; '
            'method: <a href="https://github.com/hermescenter/eu-reuse-software-catalogue/tree/main/mapping/url-review" rel="noopener">mapping/url-review</a>.</p>')
    desc = "Open-source software published or reused by European public administrations, with the evidence quote for each reuse."
    ld = graph("en", f"Reuse evidence | {SITE_NAME}", desc, url, modified, "Dataset", [(SITE_NAME, f"{BASE}/"), ("Reuse evidence", url)], avail)
    html = shell(f"Reuse evidence | {SITE_NAME}", desc, url, 2, body, en, avail, ld).replace("</body>", '<script src="../../assets/views.js" defer></script></body>')
    out = OUT / "en" / "reuse"
    out.mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(html, "utf-8")
    (out / "index.md").write_text(f"# Reuse evidence\n\nURL: {url}\n\n{html_to_text(html)}\n", "utf-8")
    (OUT / "api").mkdir(exist_ok=True)
    (OUT / "api" / "reuse.json").write_text(json.dumps({"summary": s, "software": sw, "catalogues": cats}, ensure_ascii=False), "utf-8")
    return [{"page": {"loc": url, "lastmod": s.get("date") or modified, "priority": "0.8", "freq": "weekly"},
            "llms": f"- [Reuse evidence]({url}) · [JSON]({BASE}/api/reuse.json): open-source software and its public reusers, with evidence quotes"}] + more
