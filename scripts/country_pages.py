"""Pages per country, per publishing body and for the in-house IT companies (#45):

    /en/countries/ (comparison) and /en/countries/<cc>/ (sources, publishers, in-house bodies, gaps)
    /en/in-house/                in-house IT companies and cost-sharing bodies by country, with forge and main software (#43)
    /en/publishers/<slug>/       one page per identified body with at least MIN_SW software records
    /api/publishers.json, /api/countries.json

Input: mapping/software/{publishers,software-publishers,software}.jsonl, the registries and the catalogue audit.
Only organisations in our registry or identified by ROR or Wikidata get a page: forge accounts we cannot name are only counted.
"Not found" is always written as our own gap, never as absence.
"""
from __future__ import annotations

import collections
import datetime
import urllib.parse

from common import BASE, OUT, REPO, SITE_NAME, e, html_to_text
from extra_pages import stream
from pages import shell
from seo import graph
from views import MAP, dump, load, slug, tiles

SW = MAP / "software"
MIN_SW = 5          # fewer records: no page of its own (thin content)
MIN_RANK = 30       # fewer records: listed, not ranked
TOP = 25
NAMES = {"AT": "Austria", "BE": "Belgium", "BG": "Bulgaria", "HR": "Croatia", "CY": "Cyprus", "CZ": "Czechia", "DK": "Denmark", "EE": "Estonia",
         "FI": "Finland", "FR": "France", "DE": "Germany", "GR": "Greece", "HU": "Hungary", "IE": "Ireland", "IT": "Italy", "LV": "Latvia",
         "LT": "Lithuania", "LU": "Luxembourg", "MT": "Malta", "NL": "Netherlands", "PL": "Poland", "PT": "Portugal", "RO": "Romania",
         "SK": "Slovakia", "SI": "Slovenia", "ES": "Spain", "SE": "Sweden", "EU": "EU institutions"}
THE = {"NL": "the Netherlands", "EU": "the EU institutions"}


def pct(a: int, b: int) -> int | None: return round(100 * a / b) if b else None
def show(v) -> str: return "–" if v is None else f"{v}%"
def link(u: str, t: str | None = None) -> str: return f'<a href="{e(u)}" rel="noopener">{e(t or u.split("//")[-1].rstrip("/"))}</a>'


def report(name: str, url: str) -> str:
    q = urllib.parse.urlencode({"title": f"Correction: {name}", "body": f"Page: {url}\n\nWhat is wrong or missing:\n\nSource (public link):\n"})
    return f'<p class="note">Something wrong or missing? <a href="{REPO}/issues/new?{e(q)}" rel="noopener">Report an error or a missing forge</a>. Every correction with a public source is checked and published.</p>'


def grid(head: list[str], rows: list[list]) -> str:
    """Sortable table; a cell is HTML text or a (sort value, HTML) pair."""
    def td(i, c):
        v, t = c if isinstance(c, tuple) else (None, c)
        a = f' data-v="{e(v)}"' if v is not None else ""
        return f"<th scope=row{a}>{t}</th>" if i == 0 else f"<td{a}>{t}</td>"
    return ('<div class="tw"><table class="sortable"><thead><tr>' + "".join(f"<th scope=col>{e(h)}</th>" for h in head) + "</tr></thead><tbody>"
            + "".join("<tr>" + "".join(td(i, c) for i, c in enumerate(r)) + "</tr>" for r in rows) + "</tbody></table></div>")


def p_cell(v): return (-1 if v is None else v, show(v))


def page(path: str, title: str, desc: str, crumbs: list[tuple[str, str]], body: str, en, avail, modified, prio: str, llms: str = "", dataset: str | None = None) -> dict:
    url = f"{BASE}/en/{path}/"; depth = path.count("/") + 2; up = "../" * depth
    nav = '<nav class="crumbs" aria-label="Breadcrumb">' + " › ".join(
        [f'<a href="{up}">{e(SITE_NAME)}</a>'] + [f'<a href="{up}en/{h}/">{e(n)}</a>' for n, h in crumbs[:-1]] + [e(crumbs[-1][0])]) + "</nav>"
    extra = [{"@type": "Dataset", "@id": f"{url}#dataset", "name": title.split(" | ")[0], "description": desc, "url": url, "dateModified": modified,
              "license": "https://creativecommons.org/licenses/by/4.0/", "isAccessibleForFree": True, "creator": {"@id": f"{BASE}/#org"}, "publisher": {"@id": f"{BASE}/#org"},
              "distribution": [{"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": f"{BASE}/{dataset}"}]}] if dataset else None
    ld = graph("en", title, desc, url, modified, "CollectionPage", [(SITE_NAME, f"{BASE}/")] + [(n, f"{BASE}/en/{h}/") for n, h in crumbs], avail, extra=extra)
    html = shell(title, desc, url, depth, nav + body, en, avail, ld).replace("</body>", f'<script src="{up}assets/views.js" defer></script></body>')
    d = OUT / "en" / path; d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(html, "utf-8")
    (d / "index.md").write_text(f"# {title}\n\nURL: {url} · Language: en\n\n{html_to_text(html)}\n", "utf-8")
    return {"page": {"loc": url, "lastmod": modified, "priority": prio, "freq": "weekly"}, "llms": llms}


def stats(rows: list[dict]) -> dict:
    n = len(rows)
    return {"software": n, "licence": sum(r["ok"] and r["lic"] is True for r in rows), "checked": sum(r["ok"] for r in rows), "active": sum(r["act"] for r in rows),
            "metadata": sum(r["ok"] and r["meta"] is True for r in rows),
            "listed": sum(r["cat"] for r in rows), "archived": sum(r["status"] == "archived" for r in rows)}


def sw_table(rows: list[dict], up: str) -> str:
    rows = sorted(rows, key=lambda r: (-r["n_cat"], -(r["act"]), r["name"].lower()))[:TOP]
    return grid(["Software", "Licence", "Last activity", "Sources listing it"],
                [[(r["name"].lower(), link(r["url"], r["name"]) if r["url"] else e(r["name"])), e(r["licence"]), e(r["last"] or "–"), r["n_cat"]] for r in rows])


def country_views(en: dict, avail: list[str], modified: str) -> list[dict]:
    if not (SW / "publishers.jsonl").exists():
        return []
    today = datetime.date.fromisoformat(modified); since = today.replace(year=today.year - 2, day=min(today.day, 28)).isoformat()
    # top-level files read at the forge (root_files.py): True = found, False = checked and not found, None = not checked
    root = {x["key"].lower(): x for x in stream(SW / "root-files.jsonl")}
    second = {x["key"].lower(): x for x in stream(SW / "licence-check.jsonl")}   # README, manifests, usual folders (licence_check.py)
    pc = {l["listing_id"] for f in SW.glob("listings-it-developers-italia-*.jsonl") for l in stream(f)} | {l["listing_id"] for f in SW.glob("listings-eu-oss-catalogue-*.jsonl") for l in stream(f)}
    self_read = {"url-review", "url-review-orgs", "in-house-gitlab", "discovered-gitlab"}   # read by us at the forge, not listed by a catalogue
    S = {}
    for r in stream(SW / "software.jsonl"):
        last = (r.get("last_activity") or "")[:10]; cats = [c for c in r["catalogues"] if c not in self_read]
        k = (r.get("upstream_repo") or "").split("//")[-1].rstrip("/").lower().removesuffix(".git"); x = root.get(k) or {}; y = second.get(k) or {}
        lic = True if r.get("licence_spdx") or x.get("licence_file") or x.get("licence_key") or y.get("result") == "found" else False if y.get("result") == "none" else None
        ok = x.get("status") == "ok" and lic is not None   # a repository counts as checked only when the licence question is settled
        meta = True if x.get("metadata") or any(i in pc for i in r["listing_ids"]) else False if x.get("status") == "ok" else None
        S[r["sw_id"]] = {"name": r["canonical_name"] or r["sw_id"], "url": r.get("upstream_repo") or r.get("homepage"), "licence": ", ".join(r.get("licence_spdx") or [])[:60] or x.get("licence_key") or y.get("licence") or ("licence file present" if lic else "none found in the repository" if lic is False else "not checked yet"),
                         "lic": lic, "ok": ok, "last": last, "act": last >= since and r.get("status") != "archived", "status": r.get("status"),
                         "meta": meta, "cat": bool(cats), "n_cat": len(r["catalogues"]), "cc": r.get("countries") or []}
    P = {p["id"]: p for p in stream(SW / "publishers.jsonl")}
    of, level = collections.defaultdict(list), {}
    for x in stream(SW / "software-publishers.jsonl"):
        for p in x["publishers"]: of[p["id"]].append(x["sw_id"])
        level[x["sw_id"]] = any(P[p["id"]]["body_id"] or P[p["id"]].get("ror") or P[p["id"]].get("wikidata") for p in x["publishers"])
    csb = list(stream(MAP / "data" / "cost-sharing-bodies.jsonl"))
    aud = (load(MAP / "catalogue-audit" / "audit.json", {}) or {}).get("catalogues") or []
    law = {c["code"]: c for c in (load(MAP.parent / "legal" / "countries.json", {}) or {}).get("countries", [])}

    # publishers with a page
    named = [p for p in P.values() if (p["body_id"] or ((p.get("ror") or p.get("wikidata")) and "company" not in (p.get("types") or []))) and p["country"] in NAMES]
    used, href = set(), {}
    for p in sorted(named, key=lambda p: (-p["software"], p["id"])):
        if p["software"] < MIN_SW: continue
        s = f'{p["country"].lower()}-{slug(p["name"]) or slug(p["id"])}'
        while s in used: s += "-2"
        used.add(s); href[p["id"]] = s
    out = []
    by_c = collections.defaultdict(list)
    for p in named: by_c[p["country"]].append(p)
    sw_c = collections.defaultdict(list)
    for i, r in S.items():
        for c in r["cc"]: sw_c[c].append(i)

    # ---- one page per body
    for p in named:
        if p["id"] not in href: continue
        rows = [S[i] for i in of[p["id"]] if i in S]; st = stats(rows); n = st["software"]; cc = p["country"]; path = f'publishers/{href[p["id"]]}'
        url = f"{BASE}/en/{path}/"
        good, todo = [], []
        nolic = st["checked"] - st["licence"]; nometa = st["checked"] - st["metadata"]; lp = pct(st["licence"], st["checked"]); mp = pct(st["metadata"], st["checked"]); quiet = sum(1 for r in rows if not r["act"] and r["status"] != "archived"); unlisted = n - st["listed"]
        if (lp or 0) >= 80: good.append(f'{show(lp)} of the repositories we checked have a licence')
        if pct(st["active"], n) >= 50: good.append(f'{show(pct(st["active"], n))} was updated in the last two years')
        if st["metadata"]: good.append(f'{st["metadata"]:,} software {"record has" if st["metadata"] == 1 else "records have"} a <code>publiccode.yml</code> or equivalent description file')
        if st["listed"]: good.append(f'{st["listed"]:,} of {n:,} can already be found through a public catalogue or forge directory')
        if nolic: todo.append(f'<b>Check the licence of {nolic:,} {"repository" if nolic == 1 else "repositories"}.</b> We found none in the top level, README or package files. Without a licence, others cannot legally reuse the code.')
        if nometa: todo.append(f'<b>Add a <code>publiccode.yml</code></b> to the software meant for reuse ({nometa:,} of the repositories we checked have none), so that every catalogue can describe it in the same way.')
        if unlisted: todo.append(f'<b>List {unlisted:,} software records in a catalogue.</b> We found them only by reading the forge directly.')
        if quiet: todo.append(f'<b>State whether {quiet:,} repositories are still maintained.</b> They show no activity in the last two years and are not marked as archived.')
        seen = f' We checked {st["checked"]:,} repositories at the source.' if st["checked"] else " We have not read its repositories yet, so licences and description files are not assessed."
        head = (f'<h1>{e(p["name"])}: published software</h1><p class="lead">{e(p["name"])} ({e(NAMES[cc])}) publishes <b>{n:,}</b> software records that we could find. '
                f'Read from {len(p["catalogues"])} source{"s" if len(p["catalogues"]) != 1 else ""}, updated {e(modified)}.{seen}</p>')
        forges = "".join(f"<li>{link('https://' + o)}</li>" for o in p["owners"][:12])
        body = (head + tiles([("software records", n), ("with a licence, of those checked", show(lp)), ("updated in two years", show(pct(st["active"], n))),
                              ("with a description file, of those checked", show(mp))])
                + ("<h2>What works</h2><ul>" + "".join(f"<li>{g}</li>" for g in good) + "</ul>" if good else "")
                + ("<h2>Three useful next steps</h2><ol>" if len(todo) >= 3 else "<h2>Useful next steps</h2><ol>" if todo else "") + "".join(f"<li>{t}</li>" for t in todo[:3]) + ("</ol>" if todo else "")
                + f'<h2>Software{f" (first {TOP} of {n:,})" if n > TOP else ""}</h2>' + sw_table(rows, "")
                + f'<h2>Where it is published</h2><ul>{forges}</ul>' + (f'<p>Organisation identifier: {link(p.get("ror") or p["wikidata"])}.</p>' if p.get("ror") or p.get("wikidata") else "")
                + f'<p>More from <a href="../../countries/{cc.lower()}/">{e(NAMES[cc])}</a>.</p>' + report(p["name"], url))
        out.append(page(path, f'{p["name"]}: published software ({cc}) | {SITE_NAME}', f'{p["name"]}, {NAMES[cc]}: {n:,} public software records, {show(lp)} of those checked with a licence, '
                        f'{show(pct(st["active"], n))} updated in two years, and what to improve next.', [("Countries", "countries"), (NAMES[cc], f"countries/{cc.lower()}"), (p["name"], path)], body, en, avail, modified, "0.4"))

    # ---- in-house bodies
    def forge_cell(b):
        f = b.get("forges") or P.get(b["id"], {}).get("owners") or []
        return " ".join(link(u if "//" in u else "https://" + u) for u in f[:3]) or '<span class="small">not found by us</span>'
    def main_sw(b):
        r = sorted((S[i] for i in of.get(b["id"], []) if i in S), key=lambda r: (-r["n_cat"], -r["act"], r["name"].lower()))[:3]
        return ", ".join(link(x["url"], x["name"]) if x["url"] else e(x["name"]) for x in r) or "–"
    def ih_table(bs, up):
        return grid(["Body", "Forge", "Software records", "Main software"], [[(b["name"].lower(), (f'<a href="{up}publishers/{href[b["id"]]}/">{e(b["name"])}</a>' if b["id"] in href else e(b["name"]))
                    + f'<br><span class="small" style="font-weight:400">{link(b["website"])}</span>'), forge_cell(b), P.get(b["id"], {}).get("software", 0), main_sw(b)]
                    for b in sorted(bs, key=lambda b: (-P.get(b["id"], {}).get("software", 0), not b.get("forges"), b["name"].lower()))])
    ih = collections.defaultdict(list)
    for b in csb: ih[b["country"]].append(b)
    has = lambda b: bool(b.get("forges") or P.get(b["id"], {}).get("owners"))

    # ---- one page per country
    C = []
    for cc in NAMES:
        ids = sw_c.get(cc, []); st = stats([S[i] for i in ids]); n = st["software"]
        known = sum(level.get(i, False) for i in ids); src = [a for a in aud if a["country"] == cc]
        q = [pct(st["licence"], st["checked"]), pct(st["active"], n), pct(st["metadata"], st["checked"])]
        C.append({"code": cc, "name": NAMES[cc], "slug": cc.lower(), **st, "licence_pct": q[0], "active_pct": q[1], "metadata_pct": q[2],
                  "checked_pct": pct(st["checked"], n), "score": round(sum(q) / 3) if st["checked"] >= max(MIN_RANK, n / 2) and None not in q else None, "publisher_known_pct": pct(known, n), "sources": len(src),
                  "source_score_median": sorted(a["score"] for a in src if a["score"] is not None)[len([a for a in src if a["score"] is not None]) // 2] if any(a["score"] is not None for a in src) else None,
                  "bodies": len(by_c[cc]), "in_house": len(ih[cc]), "in_house_with_forge": sum(map(has, ih[cc]))})
    order = sorted((c for c in C if c["score"] is not None and c["code"] != "EU"), key=lambda c: -c["score"])
    for c in C:
        cc = c["code"]; nm = c["name"]; the = THE.get(cc, nm); n = c["software"]; path = f'countries/{c["slug"]}'
        src = sorted((a for a in aud if a["country"] == cc), key=lambda a: -a["metrics"]["listings"])
        rank = next((i for i, x in enumerate(order, 1) if x is c), None)
        todo = []
        if c["checked"] > c["licence"]: todo.append(f'<b>Licences.</b> We found no licence in {c["checked"] - c["licence"]:,} of the {c["checked"]:,} repositories checked (top level, README, package files and usual folders). Without a licence, others cannot legally reuse the code.')
        if (c["metadata_pct"] if c["metadata_pct"] is not None else 100) < 50: todo.append(f'<b>Description files.</b> Only {show(c["metadata_pct"])} of the repositories checked have a <code>publiccode.yml</code> or equivalent.')
        if c["in_house"] - c["in_house_with_forge"]: todo.append(f'<b>In-house companies.</b> For {c["in_house"] - c["in_house_with_forge"]} of {c["in_house"]} we have not found a public forge: tell us if there is one.')
        if n and c["publisher_known_pct"] < 80: todo.append(f'<b>Publishers.</b> We can name the responsible body for {show(c["publisher_known_pct"])} of the records; the rest need identifying.')
        if not src: todo.append("<b>Sources.</b> We harvest no national or local catalogue here yet. If one exists, send us the link.")
        pubs = sorted(by_c[cc], key=lambda p: -p["software"])
        body = (f'<h1>Public software in {e(the)}</h1><p class="lead">We found <b>{n:,}</b> public software records linked to {e(the)}, from {c["bodies"]} identified publishers. '
                f'This page shows who publishes them, how reusable they are and what is still missing.</p>'
                + tiles([("software records", n), ("with a licence, of those checked", show(c["licence_pct"])), ("updated in two years", show(c["active_pct"])), ("with a description file, of those checked", show(c["metadata_pct"])),
                         ("publisher identified", show(c["publisher_known_pct"])), ("catalogues and forges read", c["sources"])])
                + (f'<p>Position in the <a href="../">country comparison</a>: <b>{rank}</b> of {len(order)}.</p>' if rank else "")
                + (f'<h2>What would help most</h2><ol>{"".join(f"<li>{t}</li>" for t in todo[:3])}</ol>' if todo else "")
                + (f'<h2>Who publishes{f" (first {TOP} of {len(pubs)})" if len(pubs) > TOP else ""}</h2>' + grid(["Publisher", "Software records", "Archived"],
                    [[(p["name"].lower(), f'<a href="../../publishers/{href[p["id"]]}/">{e(p["name"])}</a>' if p["id"] in href else e(p["name"])), p["software"], p["archived"]] for p in pubs[:TOP]]) if pubs else "")
                + (f'<h2 id="in-house">In-house IT companies and shared IT bodies</h2><p>{c["in_house"]} bodies known to us, {c["in_house_with_forge"]} with a public forge.</p>' + ih_table(ih[cc], "../../") if ih[cc] else "")
                + ("<h2>Catalogues and forges</h2>" + grid(["Source", "Listings", "Machine-reuse score"], [[(a["name"].lower(), f'<a href="../../catalogue-health/{e(a["id"])}/">{e(a["name"])}</a>'), (a["metrics"]["listings"], f'{a["metrics"]["listings"]:,}'), "–" if a["score"] is None else a["score"]] for a in src]) if src else "")
                + (f'<h2>Rules before buying software</h2><p>{e(law[cc]["summary"])} <a href="../../legal/">More on the rules</a>.</p>' if law.get(cc, {}).get("summary") else "")
                + report(nm, f"{BASE}/en/{path}/"))
        out.append(page(path, f"Public software in {the}: who publishes, what is missing | {SITE_NAME}", f"{n:,} public software records linked to {the}: main publishers, in-house IT companies, catalogues, share with a licence, and what is still missing.",
                        [("Countries", "countries"), (nm, path)], body, en, avail, modified, "0.6"))

    # ---- comparison
    row = lambda c, i: [(c["name"], f'<a href="{c["slug"]}/">{e(c["name"])}</a>'), i or "–", (c["score"] or -1, c["score"] if c["score"] is not None else "–"), (c["software"], f'{c["software"]:,}'), p_cell(c["licence_pct"]), p_cell(c["active_pct"]),
                        p_cell(c["metadata_pct"]), p_cell(c["checked_pct"]), p_cell(c["publisher_known_pct"]), c["sources"], f'{c["in_house_with_forge"]} of {c["in_house"]}']
    rest = sorted((c for c in C if c not in order), key=lambda c: c["name"])
    body = ('<h1>Public software by country</h1><p class="lead">How reusable is the public software we can find in each EU country, and how much of each country do we actually know?</p>'
            '<p class="note"><b>Read this with care.</b> The score describes the software <em>we found</em>, not the quality of a country\'s policy. It is the average of three shares: repositories with a licence, updated in the last two years, '
            f'and with a description file such as <code>publiccode.yml</code>. A country read through one good catalogue can score higher than one where we read thousands of repositories. Licences and description files count only where we read the repository. A country is ranked only when we have read at least {MIN_RANK} repositories and half of its records.</p>'
            + grid(["Country", "Position", "Score", "Software records", "With licence", "Updated in two years", "Description file", "Repositories checked", "Publisher identified", "Sources read", "In-house bodies with a forge"],
                   [row(c, i) for i, c in enumerate(order, 1)] + [row(c, None) for c in rest])
            + f'<p>Data: <a href="{BASE}/api/countries.json">countries</a> · <a href="{BASE}/api/publishers.json">publishers</a> (CC BY 4.0) · method: <a href="{REPO}/blob/main/mapping/software/publishers.py" rel="noopener">how publishers are linked</a>.</p>' + report("Countries", f"{BASE}/en/countries/"))
    out.append(page("countries", f"Public software by country: a comparison | {SITE_NAME}", "Comparison of EU countries on the public software we can find: licences, activity, description files, publishers identified and in-house IT companies with a forge.",
                    [("Countries", "countries")], body, en, avail, modified, "0.8", f"- [Public software by country]({BASE}/en/countries/) · [JSON]({BASE}/api/countries.json): comparison and one page per country", "api/countries.json"))
    tot, wf = len(csb), sum(map(has, csb))
    body = (f'<h1>In-house IT companies and shared IT bodies</h1><p class="lead">Public money, public code: {tot} publicly owned IT companies and shared IT bodies in the EU, and where they publish their software. We found a public forge for <b>{wf}</b> of them.</p>'
            '<p>"Not found by us" means that our search did not find a public forge. It does not mean that there is none. If you work for one of these bodies, send us the link and we will add it.</p>'
            '<p>' + " · ".join(f'<a href="#{c["slug"]}">{e(c["name"])}</a>' for c in C if ih[c["code"]]) + "</p>"
            + "".join(f'<h2 id="{c["slug"]}">{e(c["name"])}</h2><p>{c["in_house_with_forge"]} of {c["in_house"]} with a public forge. <a href="../countries/{c["slug"]}/">All public software in {e(THE.get(c["code"], c["name"]))}</a>.</p>' + ih_table(ih[c["code"]], "../") for c in sorted(C, key=lambda c: c["name"]) if ih[c["code"]])
            + report("In-house IT companies", f"{BASE}/en/in-house/"))
    out.append(page("in-house", f"In-house IT companies in the EU and their public software | {SITE_NAME}", f"{tot} publicly owned IT companies and shared IT bodies in the EU by country, with their public forge ({wf} found) and main reusable software.",
                    [("In-house IT companies", "in-house")], body, en, avail, modified, "0.7", f"- [In-house IT companies and their software]({BASE}/en/in-house/): {tot} bodies by country, {wf} with a public forge"))
    dump("api/countries.json", {"generated": modified, "license": "CC BY 4.0", "note": "Shares describe the records we found. score = mean of licence, active and metadata shares.", "countries": C})
    dump("api/publishers.json", {"generated": modified, "license": "CC BY 4.0", "publishers": [{**{k: p.get(k) for k in ("id", "name", "country", "body_id", "ror", "wikidata", "owners", "software", "archived", "evidence")},
                                 "page": f'{BASE}/en/publishers/{href[p["id"]]}/' if p["id"] in href else None} for p in sorted(named, key=lambda p: -p["software"])]})
    return out
