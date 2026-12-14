"""Public activity log /en/log/ (#5): daily and weekly entries written by tools/registro/registro.py into registro/."""
from __future__ import annotations

import json

from common import BASE, CONFIG, OUT, ROOT, SITE_NAME, e, html_to_text
from pages import shell
from seo import graph

TYPES = {"pubblicazione": "Publication", "dati": "Data", "analisi": "Analysis", "sviluppo": "Development", "bugfix": "Fix",
         "metodo": "Method", "infrastruttura": "Infrastructure", "documentazione": "Documentation"}


def _load(d):
    return [json.loads(p.read_text("utf-8")) for p in sorted((ROOT / "registro" / d).glob("*.json"), reverse=True)]


def log_view(en: dict, avail: list[str], modified: str) -> dict:
    days, weeks = _load("giorni"), _load("settimane")
    url = f"{BASE}/en/log/"
    tg = CONFIG.get("telegram_url")
    parts = []
    for w in weeks[:8]:
        parts.append(f'<section id="s-{e(w["settimana"])}" class="card"><h3>Week {e(w["dal"])} – {e(w["al"])}: {e(w["titolo"]["en"])}</h3>'
                     f'<p>{e(w["sintesi"]["en"])}</p></section>')
    for d in days:
        items = []
        for v in d["voci"]:
            links = " · ".join(f'<a href="{e(u)}" rel="noopener">{e(u.split("//")[-1][:60])}</a>' for u in v.get("link", [])[:3])
            links += "".join(f' · <a href="https://github.com/{e(i.split("#")[0])}/issues/{e(i.split("#")[1])}" rel="noopener">#{e(i.split("#")[1])}</a>' for i in v.get("issue", [])[:3])
            items.append(f'<li id="{e(v["id"])}"><b>{e(v["titolo"]["en"])}</b> <span class="pill">{e(TYPES.get(v["tipo"], v["tipo"]))}</span><br>'
                         f'{e(v["sintesi"]["en"])}' + (f'<br><span class="small">{links.lstrip(" ·")}</span>' if links else "") + "</li>")
        if items:
            parts.append(f'<section id="g-{e(d["data"])}"><h2>{e(d["data"])}</h2><ul>{"".join(items)}</ul></section>')
    body = ('<nav class="crumbs" aria-label="Breadcrumb"><a href="../../">EU Reuse Software Catalogue</a> › Activity log</nav>'
            '<h1>Activity log</h1><p class="lead">What changed in the catalogue, day by day, summarised from the commits of the repository. '
            'Links and numbers come from the commits; summaries are drafted by a language model and published as they are.'
            + (f' The same updates are posted in the <a href="{e(tg)}" rel="noopener">Telegram group</a>: live for relevant news, a daily summary at 8:30 (CET) and a weekly one on Mondays.' if tg else "")
            + '</p>' + ("".join(parts) or '<p>No entries yet: the first daily summary is published the morning after the first day of activity.</p>')
            + f'<p class="small">Data: <a href="{BASE}/api/log.json">JSON</a>.</p>')
    ld = graph("en", f"Activity log | {SITE_NAME}", "Daily and weekly progress of the EU Reuse Software Catalogue.", url, modified,
               "WebPage", [(SITE_NAME, f"{BASE}/"), ("Activity log", url)], avail)
    html = shell(f"Activity log | {SITE_NAME}", "Daily and weekly progress of the EU Reuse Software Catalogue.", url, 2, body, en, avail, ld)
    out = OUT / "en" / "log"
    out.mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(html, "utf-8")
    (out / "index.md").write_text(f"# Activity log\n\nURL: {url}\n\n{html_to_text(html)}\n", "utf-8")
    (OUT / "api").mkdir(exist_ok=True)
    (OUT / "api" / "log.json").write_text(json.dumps({"days": days, "weeks": weeks}, ensure_ascii=False), "utf-8")
    return {"page": {"loc": url, "lastmod": days[0]["data"] if days else modified, "priority": "0.5", "freq": "daily"},
            "llms": f"- [Activity log]({url}) · [JSON]({BASE}/api/log.json): daily and weekly progress"}
