"""EU OSS Catalogue integration view (/en/eu-oss/) and improvement plan page (/en/eu-oss/plan/).

Reads the outputs of the stages ``eu-oss-coverage`` and ``eu-oss-premarket`` (``mapping/eu-oss/coverage.json``,
``software-status.jsonl``, ``premarket-schema.json``, ``premarket-coverage.json``, ``federation.json``, ``targets.json``)
plus ``mapping/catalogue-audit/audit.json`` and ``docs/EU-OSS-IMPROVEMENT-PLAN.md``. Writes the two pages with their
Markdown twins and ``_site/api/eu-oss-coverage.json``, ``eu-oss-status.json`` (compact, for the explorer in
``assets/views.js``), ``eu-oss-status.csv``, ``eu-oss-premarket.json``, ``eu-oss-targets.json``.

Framing: an integration view offered to the EU OSS Catalogue team, to extend that catalogue, not to replace it.
Charts are build-time HTML (readable without JavaScript and in the Markdown twin); missing input never breaks the build.
"""
from __future__ import annotations

import collections
import csv
import datetime as dt
import html
import io
import json
import re

from common import BASE, LICENSE, OUT, REPO, ROOT, e, html_to_text, md_inline
from pages import shell
from seo import graph
from views import MAP, bars, dump, explorer, jsonl, load, tiles

EUD = MAP / "eu-oss"
EU_SOL = "https://interoperable-europe.ec.europa.eu/eu-oss-catalogue/solutions/"
EU_HOME = "https://interoperable-europe.ec.europa.eu/eu-oss-catalogue"
EU27 = {"AT", "BE", "BG", "HR", "CY", "CZ", "DK", "EE", "FI", "FR", "DE", "GR", "HU", "IE", "IT", "LV", "LT", "LU", "MT", "NL", "PL", "PT", "RO", "SK", "SI", "ES", "SE"}
ST_ORDER = ("covered", "indirect", "missing")
ST_LABEL = {"covered": "covered", "indirect": "indirect (via another provider)", "missing": "missing"}
DOC = f"{REPO}/blob/main/mapping/eu-oss/"


# ---------------------------------------------------------------- charts

def legend() -> str:
    return ('<p class="sbl" aria-hidden="true">' + "".join(f'<span><i class="s-{k[:3]}"></i>{e(ST_LABEL[k])}</span>' for k in ST_ORDER) + "</p>")


def stacked(rows: list[tuple[str, dict]], aria: str, href=None) -> str:
    """100 % stacked bars covered / indirect / missing, one row per label; counts and share printed (never colour alone)."""
    out = []
    for lab, cnt in rows:
        tot = sum(cnt.get(k, 0) for k in ST_ORDER)
        if not tot:
            continue
        inn = cnt.get("covered", 0) + cnt.get("indirect", 0)
        segs = "".join(f'<i class="s-{k[:3]}" style="width:{cnt.get(k, 0) * 100 / tot:.2f}%"></i>' for k in ST_ORDER if cnt.get(k))
        tip = f"{lab}: " + ", ".join(f"{ST_LABEL[k]} {cnt.get(k, 0):,}" for k in ST_ORDER) + f" of {tot:,}"
        name = f'<a href="{e(href(lab))}">{e(lab)}</a>' if href else e(lab)
        out.append(f'<li title="{e(tip)}"><span class="vl">{name}</span><span class="sr">: </span><span class="sb" aria-hidden="true">{segs}</span>'
                   f'<span class="vv">{inn * 100 / tot:.1f} %<small> {inn:,}/{tot:,}</small></span>'
                   f'<span class="sr"> ({", ".join(f"{ST_LABEL[k]} {cnt.get(k, 0):,}" for k in ST_ORDER)})</span></li>')
    return legend() + f'<ul class="vz vz3" aria-label="{e(aria)}">{"".join(out)}</ul>' if out else '<p class="small">No data yet.</p>'


def level(status: str) -> str:
    cls = {"present": "h5", "partial": "h3", "missing": "h1"}.get(status, "h0")
    return f'<td class="{cls}">{e(status or "·")}</td>'


def pctcell(v) -> str:
    if v is None:
        return '<td class="h0" title="no field in the listing model that could carry it">·</td>'
    step = 0 if v == 0 else 1 + min(4, int(v / 20.0001))
    return f'<td class="h{step}" data-v="{v}">{v:.0f} %</td>'


# ---------------------------------------------------------------- data

def status_rows() -> list[dict]:
    return jsonl(EUD / "software-status.jsonl")


def metrics(cov: dict, pm: dict, schema: dict, fed: dict, audit: dict) -> dict:
    """Current value of each improvement-plan metric (ids in mapping/eu-oss/targets.json)."""
    s, ss = cov["summary"], cov.get("software_status", {})
    eu = next((c for c in (audit or {}).get("catalogues", []) if c["id"] == "eu-oss-catalogue"), None)
    ca = ss.get("curated_active", {})
    cat = sum(ca.values()) or 1
    loss = {r["field"]: r["loss_pct"] for r in cov["metadata_loss"]["fields"]}
    sync = {r["provider_id"]: r.get("share_pct") for r in cov["sync_loss"]}
    di = (pm or {}).get("publiccode_developers_italia", {}).get("pct", {})
    rel = [loss.get("is_based_on (variant of)"), loss.get("depends_on")]
    rel = [x for x in rel if x is not None]
    return {
        "audit_score": eu["score"] if eu else None,
        "machine_access": sum((eu["criteria"][k]["score"] or 0) for k in ("api", "bulk", "incremental")) if eu else None,
        "providers": s["providers"],
        "member_states_with_provider": len({x["country"] for x in fed.get("sources", []) if x.get("country") in EU27}),
        "catalogues_federated": s["catalogues_federated"],
        "curated_active_in_eu_pct": round(100 * (ca.get("covered", 0) + ca.get("indirect", 0)) / cat, 1),
        "curated_missing_with_publiccode": s["curated_active_missing_with_publiccode"],
        "frozen_pct": cov["stale"]["publiccode_invalid_pct"],
        "invalid_missing": ss.get("missing_by_reason", {}).get("invalid", 0),
        "unsupported_forge": ss.get("missing_by_reason", {}).get("forge", 0),
        "loss_org_identifier": loss.get("organisation identifier (publiccode organisation.uri / IPA code)"),
        "loss_relations": round(sum(rel) / len(rel), 1) if rel else None,
        "sync_offentligkod": sync.get("offentligkod_se"),
        "sync_avoinkoodi": sync.get("avoinkoodi_fi"),
        "eu_premarket_present": sum(1 for c in (schema or {}).get("capabilities", []) if c["eu_oss"]["status"] == "present"),
        "pc_supports_key": di.get("supports_key"),
        "pc_interoperability": di.get("interoperability"),
    }


def targets_section(tg: dict, cur: dict) -> str:
    if not tg:
        return ""
    ph = tg["phases"]
    aud = {"portal": "EU OSS portal", "national": "national/regional catalogues", "publishers": "publishers", "standard": "publiccode.yml standard"}
    rows = []
    for m in tg["metrics"]:
        v = cur.get(m["id"])
        up = m["direction"] == "up"
        nxt = next((p for p in sorted(ph) if v is None or (v < m["targets"][p] if up else v > m["targets"][p])), None)
        if v is None:
            state = '<span class="st">not measured</span>'
        elif nxt is None:
            state = '<span class="st ok">all phase targets met</span>'
        elif (v > m["baseline"]) if up else (v < m["baseline"]):
            state = f'<span class="st warn">improving; next: phase {nxt}</span>'
        elif v == m["baseline"]:
            state = f'<span class="st">at baseline; next: phase {nxt}</span>'
        else:
            state = f'<span class="st bad">worse than baseline; next: phase {nxt}</span>'
        rows.append(f'<tr><th scope=row>{e(m["label"])}</th><td>{e(aud.get(m["audience"], m["audience"]))}</td><td>{m["baseline"]}</td>'
                    f'<td><b>{"–" if v is None else v}</b></td>' + "".join(f'<td>{"≥" if up else "≤"} {m["targets"][p]}</td>' for p in sorted(ph))
                    + f'<td>{state}</td></tr>')
    heads = "".join(f'<th scope=col title="{e(ph[p]["summary"])}">Phase {p}<br><span class="small">by {e(ph[p]["by"])}</span></th>' for p in sorted(ph))
    return ('<section id="targets"><h2>Targets of the improvement plan, tracked here</h2>'
            f'<p>The <a href="plan/">improvement plan</a> sets measurable targets per phase. Each value below is recomputed from our data on every build '
            f'(baseline {e(tg["baseline_date"])}; definitions in <a href="{DOC}targets.json" rel="noopener">targets.json</a>). Targets are our proposal, not commitments by the EU OSS team or by catalogue owners.</p>'
            '<div class="tw"><table><thead><tr><th scope=col>Metric</th><th scope=col>Who acts</th><th scope=col>Baseline</th><th scope=col>Now</th>'
            f'{heads}<th scope=col>Progress</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div></section>')


# ---------------------------------------------------------------- the coverage page

def eu_oss_view(en: dict, avail: list[str], modified: str) -> list[dict]:
    cov = load(EUD / "coverage.json", None)
    url = f"{BASE}/en/eu-oss/"
    title = "EU OSS Catalogue: what is covered, what is missing and why | EU Reuse Software Catalogue"
    crumbs = '<nav class="crumbs" aria-label="Breadcrumb"><a href="../../">EU Reuse Software Catalogue</a> › <a href="../catalogues/">Sources</a> › EU OSS Catalogue coverage</nav>'
    if not cov:
        body = crumbs + '<h1>EU OSS Catalogue coverage</h1><p class="note">Not generated yet (stage <code>eu-oss-coverage</code>).</p>'
        ld = graph("en", title, "Not generated yet.", url, modified, "WebPage", [("EU Reuse Software Catalogue", f"{BASE}/en/"), ("EU OSS coverage", url)], avail)
        return [write_page("eu-oss", 2, title, "EU OSS Catalogue coverage: not generated yet.", url, body, en, avail, ld, "0.6", f"- [EU OSS Catalogue coverage]({url}): not generated yet")]
    rows = status_rows()
    pm = load(EUD / "premarket-coverage.json", {}) or {}
    schema = load(EUD / "premarket-schema.json", {}) or {}
    fed = load(EUD / "federation.json", {}) or {}
    tg = load(EUD / "targets.json", {}) or {}
    audit = load(MAP / "catalogue-audit" / "audit.json", {}) or {}
    s, ss, st = cov["summary"], cov.get("software_status", {}), cov["stale"]
    reasons = ss.get("reasons", {})
    gen = cov["generated"]
    cats = {c["id"]: c for c in cov["catalogues"]}

    # ---- downloads (JSON + CSV)
    dump("api/eu-oss-coverage.json", cov)
    dump("api/eu-oss-premarket.json", {"schema": schema, "coverage": pm})
    cur = metrics(cov, pm, schema, fed, audit)
    dump("api/eu-oss-targets.json", {**tg, "current": cur, "computed": gen})
    cat_names = {k: v["name"] for k, v in cats.items()}
    items = []
    for r in rows:
        it = {"i": r["sw"], "n": r.get("n") or r["sw"], "r": re.sub(r"^https?://(www\.)?", "", r.get("r") or ""), "c": r.get("c", []), "k": r.get("k", []),
              "s": r["status"], "w": r.get("reason"), "b": r.get("blockers", []) if len(r.get("blockers", [])) > 1 else [], "e": r.get("eu", []), "v": r.get("via", []), "f": r.get("flags", []),
              "p": r.get("pc") if r.get("pc") != "unknown" else None, "u": int(bool(r.get("curated"))), "a": int(bool(r.get("active")))}
        items.append({k: v for k, v in it.items() if v not in ([], None, "", 0) or k in ("i", "n", "s")})
    dump("api/eu-oss-status.json", {"generated": gen, "license": "CC BY 4.0", "source": f"{DOC}software-status.jsonl",
                                    "fields": {"i": "software id (link: /en/software/#sw=<id>)", "n": "name", "r": "repository", "c": "countries", "k": "catalogues (ids)",
                                               "s": "EU OSS status", "w": "reason code (missing)", "b": "all blockers (when more than one; else [w])", "e": "EU OSS solution slug(s)", "v": "EU OSS provider(s) it came through",
                                               "f": "flags", "p": "publiccode.yml evidence (yes/no; absent = unknown)", "u": "listed in a curated catalogue", "a": "active"},
                                    "definitions": ss.get("definitions", {}), "reasons": reasons, "flags": ss.get("flags", {}), "catalogues": cat_names,
                                    "eu_url": EU_SOL, "items": items})
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["sw_id", "name", "repository", "countries", "catalogues", "eu_oss_status", "reason", "all_blockers", "eu_oss_urls", "via_providers",
                "flags", "publiccode_evidence", "curated", "active", "software_page"])
    for r in rows:
        w.writerow([r["sw"], r.get("n") or "", r.get("r") or "", " ".join(r.get("c", [])), " ".join(r.get("k", [])), r["status"],
                    reasons.get(r.get("reason"), "") if r["status"] == "missing" else "", "; ".join(reasons.get(b, b) for b in r.get("blockers", [])),
                    " ".join(EU_SOL + x for x in r.get("eu", [])), "; ".join(r.get("via", [])), "; ".join(r.get("flags", [])), r.get("pc", ""),
                    int(bool(r.get("curated"))), int(bool(r.get("active"))), f"{BASE}/en/software/#sw={r['sw']}"])
    (OUT / "api" / "eu-oss-status.csv").write_text(buf.getvalue(), "utf-8")

    # ---- statistics computed from the per-software file
    cur_act = [r for r in rows if r.get("curated") and r.get("active")]
    by_cc_all, by_cc_cur = collections.defaultdict(collections.Counter), collections.defaultdict(collections.Counter)
    for r in rows:
        for c in r.get("c", []):
            by_cc_all[c][r["status"]] += 1
    for r in cur_act:
        for c in r.get("c", []):
            by_cc_cur[c][r["status"]] += 1

    def share(cnt):
        t = sum(cnt.values())
        return (cnt.get("covered", 0) + cnt.get("indirect", 0)) / t if t else 0
    cc_all = sorted([(c, v) for c, v in by_cc_all.items() if sum(v.values()) >= 25 or v.get("covered")], key=lambda x: (-share(x[1]), -sum(x[1].values())))
    cc_cur = sorted([(c, v) for c, v in by_cc_cur.items() if sum(v.values()) >= 5], key=lambda x: (-share(x[1]), -sum(x[1].values())))
    cat_rows = sorted([(c["name"], c.get("status_counts", {}), c) for c in cov["catalogues"]], key=lambda x: (-share(x[1]), -x[2]["software"]))
    curated_kinds = ("catalogue", "registry", "aggregator")
    cat_cur = [x for x in cat_rows if x[2]["kind"] in curated_kinds or x[2]["federation"].startswith("federated")]
    cat_forge = [x for x in cat_rows if x not in cat_cur]
    name2id = {c["name"]: c["id"] for c in cov["catalogues"]}

    mr = ss.get("missing_by_reason", {})
    mr_cur = ss.get("curated_active_missing_by_reason", {})
    reason_all = bars([(reasons.get(k, k), v, k) for k, v in mr.items()], "Missing software records by first blocker", total=sum(mr.values()), href=lambda r: f"#reason={r[2]}&status=missing")
    reason_cur = bars([(reasons.get(k, k), v, k) for k, v in mr_cur.items()], "Missing active curated software by first blocker", total=sum(mr_cur.values()),
                      href=lambda r: f"#reason={r[2]}&status=missing&curated=listed+in+a+curated+catalogue&active=active")
    blk = collections.Counter(b for r in cur_act if r["status"] == "missing" for b in r.get("blockers", []))
    blk_cur = bars([(reasons.get(k, k), v) for k, v in blk.most_common()], "Every blocker that applies to missing active curated software (one record can have several)", total=len(mr_cur) and sum(mr_cur.values()))

    # sync loss and frozen entries
    sync = "".join(f'<tr><th scope=row>{e(r["label"])}</th><td>{r["unique_urls"]}</td><td>{r["in_eu_oss"]}</td><td data-v="{r["share_pct"]}" style="white-space:nowrap">{r["share_pct"]} %</td>'
                   f'<td class="small">{e("; ".join(f"{k}: {v}" for k, v in r["missing_reasons"].items()))}</td></tr>'
                   for r in cov["sync_loss"] if r.get("unique_urls"))
    nosync = ", ".join(f'{r["label"]} ({r["note"].split(";")[0][:90]})' for r in cov["sync_loss"] if not r.get("unique_urls"))
    age = st["latest_release_age"]
    age_bars = bars([(k, age.get(k, 0)) for k in ("< 1 year", "1-3 years", "3-5 years", "> 5 years", "no release date")], "Age of the latest release shown on EU OSS entries", total=sum(age.values()))
    via = collections.Counter(v for r in rows if r["status"] != "missing" for v in r.get("via", []))
    via_bars = bars(via.most_common(), "EU OSS entries by the provider they came through", href=lambda r: f"#via={r[0]}")
    loss = "".join(f'<tr><th scope=row>{e(r["field"])}</th><td>{r["source_has"]}</td><td>{r["missing_in_eu_oss"]}</td><td data-v="{r["loss_pct"]}">{r["loss_pct"]} %</td></tr>'
                   for r in cov["metadata_loss"]["fields"])
    struct = cov["metadata_loss"]["structural"]
    langs = cov["languages"]

    # pre-market capabilities
    caps = schema.get("capabilities", [])
    pdi = pm.get("publiccode_developers_italia", {}).get("pct", {})
    pall = pm.get("all_listings", {}).get("pct", {})
    peu = pm.get("per_catalogue", {}).get("eu-oss-catalogue", {}).get("pct", {})
    cap_rows = "".join(f'<tr><th scope=row title="{e(c["need"])}">{e(c["label"])}</th>{level(c["publiccode"]["status"])}{level(c["adms_ap"]["status"])}{level(c["eu_oss"]["status"])}'
                       f'{pctcell(pdi.get(c["id"]))}{pctcell(peu.get(c["id"]))}{pctcell(pall.get(c["id"]))}</tr>' for c in caps)
    cap_cnt = {k: collections.Counter(c[k]["status"] for c in caps) for k in ("publiccode", "adms_ap", "eu_oss")}
    prem = ('<section id="premarket"><h2>Pre-market capabilities: what an officer needs, and who carries it</h2>'
            f'<p>Before buying or building software, public bodies in several Member States must compare existing solutions (Italy: <em>valutazione comparativa</em>, CAD art. 68 and AgID guidelines; equivalents in our <a href="../#matrix">country matrix</a>). '
            f'We listed {len(caps)} capabilities that comparison needs and checked whether publiccode.yml, ADMS-AP 2.01 and the EU OSS Catalogue fields can carry each one, then measured how often catalogue entries actually carry it '
            f'(<a href="{DOC}PREMARKET-CAPABILITIES.md" rel="noopener">method</a>, <a href="{DOC}premarket-schema.json" rel="noopener">schema</a>, data: <a href="{BASE}/api/eu-oss-premarket.json">JSON</a>).</p>'
            + tiles([("capabilities", len(caps)), ("fully carried by publiccode.yml", cap_cnt["publiccode"].get("present", 0)), ("by ADMS-AP", cap_cnt["adms_ap"].get("present", 0)),
                     ("shown by EU OSS", cap_cnt["eu_oss"].get("present", 0)), ("missing in all three", sum(1 for c in caps if all(c[k]["status"] == "missing" for k in ("publiccode", "adms_ap", "eu_oss"))))])
            + '<div class="tw"><table class="hm sortable"><caption>Capability × format (present / partial / missing) and measured share of entries carrying it. Darker = more; the value is printed in every cell; · = no field could carry it.</caption>'
            '<thead><tr><th scope=col>Capability</th><th scope=col>publiccode.yml</th><th scope=col>ADMS-AP</th><th scope=col>EU OSS fields</th>'
            '<th scope=col>Developers Italia publiccode.yml (measured)</th><th scope=col>EU OSS entries (measured)</th><th scope=col>All listings we harvested</th></tr></thead>'
            f'<tbody>{cap_rows}</tbody></table></div>'
            f'<p class="small">Measured shares use proxies on the listings as published ({e(pm.get("about", ""))}). We propose optional publiccode.yml keys for the missing capabilities (namespace <code>procurement</code>, for the publiccode.yml Steering Committee): see the <a href="{DOC}PREMARKET-CAPABILITIES.md" rel="noopener">extension proposal</a>.</p></section>')

    ca = ss.get("curated_active", {})
    ntot = sum(ss.get("by_status", {}).values())
    body = (crumbs + '<h1>EU OSS Catalogue: what is covered, what is missing and why</h1>'
            f'<p class="lead">The <a href="{EU_HOME}" rel="noopener">EU Open Source Solutions Catalogue</a> (Interoperable Europe, European Commission) federates {s["providers"]} sources and shows {s["eu_oss_listings"]:,} solutions. '
            f'We harvested {s["catalogues_harvested"]} public-sector catalogues, registries and forges ({s["our_software_total"]:,} software records) and checked, record by record, whether each one reaches the EU catalogue, and if not, what blocks it. '
            'This is an <strong>integration view offered to the EU OSS team and to catalogue owners</strong>: its purpose is to help extend the EU catalogue, not to replace it.</p>'
            f'<p class="note">Generated {e(gen)} from the stage <code>eu-oss-coverage</code> (EU OSS harvest of 2026-12-13, provider lists of 2026-12-14). Matching is by normalised repository URL; a project listed under another URL counts as missing. '
            '"Missing" is a research gap, not proof of absence; reasons are inferred from the catalogue\'s public source code and our checks. Corrections are welcome through '
            f'<a href="{REPO}/issues" rel="noopener">GitHub issues</a>. How the catalogue works: <a href="{DOC}HOW-IT-WORKS.md" rel="noopener">HOW-IT-WORKS</a> · gaps report: <a href="{DOC}GAPS.md" rel="noopener">GAPS</a> · '
            'plan: <a href="plan/">improvement plan</a> · <a href="#downloads">downloads</a>.</p>'
            + tiles([("EU OSS solutions", s["eu_oss_listings"]), ("providers", s["providers"]), ("our catalogues federated", f'{s["catalogues_federated"]} of {s["catalogues_harvested"]}'),
                     ("reached only indirectly", s["catalogues_indirect"]), ("active curated software in EU OSS", f'{cur["curated_active_in_eu_pct"]} %'),
                     ("active curated software missing", s["curated_active_missing"]), ("frozen entries (no valid publiccode.yml)", f'{st["publiccode_invalid_pct"]} %')])
            + '<nav class="small" aria-label="On this page"><a href="#status">Status</a> · <a href="#country">Per country</a> · <a href="#catalogue">Per catalogue</a> · <a href="#reasons">Why missing</a> · '
            '<a href="#sync">Sync loss</a> · <a href="#stale">Frozen and stale</a> · <a href="#fields">Lost fields</a> · <a href="#premarket">Pre-market</a> · <a href="#targets">Targets</a> · <a href="#browse">Every software</a> · <a href="#downloads">Downloads</a></nav>'
            '<section id="status"><h2>Status of every software record</h2>'
            f'<p><b>Covered</b>: {e(ss.get("definitions", {}).get("covered", ""))}. <b>Indirect</b>: {e(ss.get("definitions", {}).get("indirect", ""))}. <b>Missing</b>: not in the EU OSS Catalogue; the reason is the first blocker on the path provider list → supported forge → publiccode.yml → validation → catalogue.</p>'
            + stacked([("All records", ss.get("by_status", {})), ("Active, curated", ca)], "EU OSS status of software records")
            + '<p class="small">Curated catalogues select products (SILL, Comptoir du Libre, Developers Italia, OpenCatalogi, offentligkod.se, OS2, DPG registry); forges and repository dumps (code.gouv.fr, openCoDE, code.europa.eu, NL OSS register) list every repository, so their low shares are expected.</p></section>'
            '<section id="country"><h2>Per country</h2><div class="grid2">'
            f'<div class="card"><h3>All software records</h3><p class="small">Countries with at least 25 records or any record in the EU catalogue; sorted by share in the EU OSS Catalogue. Click a country to filter the list.</p>'
            + stacked(cc_all, "EU OSS status per country, all records", href=lambda c: f"#country={c.split()[0]}&status=missing") + '</div>'
            f'<div class="card"><h3>Active software in curated catalogues</h3><p class="small">Countries with at least 5 such records.</p>'
            + stacked(cc_cur, "EU OSS status per country, active curated software", href=lambda c: f"#country={c.split()[0]}&curated=listed+in+a+curated+catalogue&active=active") + '</div></div>'
            f'<p class="small">Countries with no EU OSS provider among the sources we read: {e(", ".join(c["country"] for c in cov["countries"] if not c["eu_oss_providers"] and c["software"] >= 5))}.</p></section>'
            '<section id="catalogue"><h2>Per catalogue</h2><p>For each catalogue: entries that reach the EU OSS Catalogue through that catalogue\'s own provider (covered), through another provider (indirect), or not at all (missing).</p><div class="grid2">'
            f'<div class="card"><h3>Curated and federated catalogues</h3>{stacked([(n, c) for n, c, _ in cat_cur], "EU OSS status per curated or federated catalogue", href=lambda n: f"#catalogue={name2id.get(n, n)}")}</div>'
            f'<div class="card"><h3>Forges and GitHub organisations</h3>{stacked([(n, c) for n, c, _ in cat_forge], "EU OSS status per forge or organisation", href=lambda n: f"#catalogue={name2id.get(n, n)}")}</div></div>'
            '<details class="card"><summary>All catalogues: federation status and counts</summary><div class="tw"><table class="sortable"><thead><tr><th scope=col>Catalogue</th><th scope=col>Country</th><th scope=col>Kind</th><th scope=col>Federation</th>'
            '<th scope=col>Software</th><th scope=col>Covered</th><th scope=col>Indirect</th><th scope=col>Missing</th><th scope=col>Share</th></tr></thead><tbody>'
            + "".join(f'<tr><th scope=row data-v="{e(c["name"])}"><a href="../catalogue-health/#c-{e(c["id"])}">{e(c["name"])}</a></th><td>{e(c["country"] or "")}</td><td>{e(c["kind"] or "")}</td><td>{e(c["federation"])}{(" (" + e(", ".join(c["providers"])) + ")") if c["providers"] else ""}</td>'
                      f'<td data-v="{c["software"]}">{c["software"]:,}</td>' + "".join(f'<td data-v="{c.get("status_counts", {}).get(k, 0)}">{c.get("status_counts", {}).get(k, 0):,}</td>' for k in ST_ORDER)
                      + f'<td data-v="{c["share_pct"] or 0}">{c["share_pct"]} %</td></tr>' for c in cov["catalogues"])
            + '</tbody></table></div></details></section>'
            '<section id="reasons"><h2>Why software is missing</h2><div class="grid2">'
            f'<div class="card"><h3>All missing records, by first blocker</h3>{reason_all}</div>'
            f'<div class="card"><h3>Active curated software, by first blocker</h3>{reason_cur}<h3>Every blocker that applies</h3>{blk_cur}</div></div>'
            '<p class="small">Forge-scan providers (openCoDE, code.europa.eu, GitHub organisations) take only repositories with a publiccode.yml on the default branch, so for their other repositories "no publiccode.yml" is inferred, not checked. '
            'For URL-list providers we checked publiccode.yml in each listed repository that is missing.</p></section>'
            '<section id="sync"><h2>Sync loss: provider list → EU OSS Catalogue</h2>'
            f'<p>Each provider\'s own list (read 2026-12-14 at the endpoint configured in the module) compared with what the EU catalogue shows (2026-12-13).</p>'
            '<div class="tw"><table class="sortable"><thead><tr><th scope=col>Provider</th><th scope=col>URLs in its list</th><th scope=col>In EU OSS</th><th scope=col>Share</th><th scope=col>Why the rest is missing</th></tr></thead>'
            f'<tbody>{sync}</tbody></table></div><p class="small">Not enumerated: {e(nosync)}.</p>'
            f'<div class="card"><h3>EU OSS entries by provider</h3>{via_bars}</div></section>'
            '<section id="stale"><h2>Frozen and stale entries</h2>'
            + tiles([("not showing a valid publiccode.yml (frozen)", f'{st["publiccode_invalid"]} ({st["publiccode_invalid_pct"]} %)'), ("repository archived on the forge, still listed", st["repo_archived_on_forge"]),
                     ("development status 'obsolete'", st["development_status_obsolete"]), ("inactive in Developers Italia, still listed", len(st["still_listed_but_inactive_in_developers_italia"])),
                     ("older version than another catalogue", st["stale_or_error_diffs_with_other_listings"].get("version/stale", 0))])
            + f'<p>{e(st["publiccode_invalid_note"][0].upper() + st["publiccode_invalid_note"][1:])}. Publishers are not notified (no notification mechanism in the module), so a broken file stays broken. <a href="#flag=frozen">List the frozen entries</a>.</p>'
            f'<div class="card"><h3>Age of the latest release shown</h3>{age_bars}</div></section>'
            '<section id="fields"><h2>Metadata lost on the way</h2>'
            f'<p>Fields present in the source publiccode.yml-based listing ({e(", ".join(f"{k} {v}" for k, v in cov["metadata_loss"]["pairs_compared"].items()))} pairs) but not shown by the EU OSS Catalogue for the same software:</p>'
            '<div class="tw"><table class="sortable"><thead><tr><th scope=col>Field</th><th scope=col>Source has it</th><th scope=col>Missing in EU OSS</th><th scope=col>Loss</th></tr></thead>'
            f'<tbody>{loss}</tbody></table></div>'
            f'<p class="small">By design, the module maps none of these publiccode.yml keys: {e("; ".join(struct["not_mapped"]))} (<a href="{e(struct["evidence"])}" rel="noopener">field configuration</a>, consulted {e(struct["consulted"])}). '
            'The raw publiccode.yml is stored but neither shown nor exported.</p>'
            f'<p class="small">Languages: {e(langs["note"])} Entries by number of declared languages: {e(", ".join(f"{k}: {v}" for k, v in langs["available_languages_count"].items()))}.</p></section>'
            + prem + targets_section(tg, cur)
            + '<section id="browse"><h2>Every software record and its EU OSS status</h2>'
            '<p class="small">Search and filter all records. Each row opens the reason, every blocker, the EU OSS entry when there is one, and a link to the full record with all catalogue listings in <a href="../software/">Explore software</a>. Default order: missing first, curated and active first.</p>'
            + explorer("euoss", "Search name, repository, catalogue…", "../../api/eu-oss-status.json")
            + '</section>'
            '<section id="downloads"><h2>Downloads and method</h2><ul>'
            f'<li><a href="{BASE}/api/eu-oss-status.csv">Every software record with status and reason (CSV)</a> · <a href="{BASE}/api/eu-oss-status.json">same as JSON</a> · source <a href="{DOC}software-status.jsonl" rel="noopener">software-status.jsonl</a></li>'
            f'<li><a href="{BASE}/api/eu-oss-coverage.json">All coverage numbers (JSON)</a> · <a href="{DOC}coverage.json" rel="noopener">coverage.json</a> · <a href="{DOC}GAPS.md" rel="noopener">GAPS.md</a></li>'
            f'<li><a href="{BASE}/api/eu-oss-premarket.json">Pre-market capability schema and coverage (JSON)</a></li>'
            f'<li><a href="{BASE}/api/eu-oss-targets.json">Improvement-plan targets with current values (JSON)</a></li>'
            f'<li>Providers and their endpoints: <a href="{DOC}federation.json" rel="noopener">federation.json</a>; unreadable sources: <a href="{DOC}unreadable.json" rel="noopener">unreadable.json</a></li>'
            f'<li>Code: <a href="{DOC}coverage.py" rel="noopener">coverage.py</a> (stage <code>eu-oss-coverage</code>), <a href="{REPO}/blob/main/pipeline/PIPELINE.md" rel="noopener">pipeline</a>. Licence of our data: CC BY 4.0.</li></ul>'
            f'<p>Related: <a href="../catalogue-health/#eu-oss">catalogue health</a> (crawlability audit, EU OSS score {cur["audit_score"]}/100) · <a href="../health/">research health</a> · <a href="plan/">improvement plan</a> · '
            f'<a href="{REPO}/tree/main/outreach/upstream-tickets" rel="noopener">draft upstream tickets</a> · <a href="{REPO}/tree/main/proposals/eu-oss-api" rel="noopener">API/export patch proposal</a> · '
            f'<a href="{REPO}/blob/main/docs/EU-INDEX-PROPOSAL.md" rel="noopener">EU-wide index proposal</a>.</p></section>')
    desc = (f"Which of {s['our_software_total']:,} public-sector software records from {s['catalogues_harvested']} catalogues reach the EU OSS Catalogue, and why the others do not: "
            f"per country and catalogue, sync loss, {st['publiccode_invalid_pct']} % frozen entries, lost fields, pre-market capabilities, searchable list and CSV.")
    ld = graph("en", title, desc, url, modified, "WebPage", [("EU Reuse Software Catalogue", f"{BASE}/en/"), ("Health", f"{BASE}/en/health/"), ("EU OSS coverage", url)], avail,
               extra=[{"@type": "Dataset", "@id": f"{url}#dataset", "name": "Coverage of the EU Open Source Solutions Catalogue, per software record", "description": desc,
                       "url": url, "dateModified": modified, "license": LICENSE, "isAccessibleForFree": True, "creator": {"@id": f"{BASE}/#org"}, "publisher": {"@id": f"{BASE}/#org"},
                       "keywords": ["EU OSS Catalogue", "Interoperable Europe", "publiccode.yml", "federation", "open source", "public sector", "software reuse"],
                       "spatialCoverage": {"@type": "Place", "name": "European Union"}, "temporalCoverage": gen,
                       "variableMeasured": ["EU OSS status (covered, indirect, missing)", "reason missing", "country", "catalogue", "publiccode.yml evidence", "frozen entry", "sync loss", "metadata loss", "pre-market capability coverage"],
                       "isBasedOn": [EU_HOME, f"{DOC}HOW-IT-WORKS.md"],
                       "distribution": [{"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": f"{BASE}/api/eu-oss-status.csv"},
                                        {"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": f"{BASE}/api/eu-oss-status.json"},
                                        {"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": f"{BASE}/api/eu-oss-coverage.json"},
                                        {"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": f"{BASE}/api/eu-oss-premarket.json"}]}],
               page_extra={"mainEntity": {"@id": f"{url}#dataset"}})
    out = [write_page("eu-oss", 2, title, desc, url, body, en, avail, ld, "0.7",
                      f"- [EU OSS Catalogue coverage]({url}) · [Markdown]({url}index.md) · [CSV]({BASE}/api/eu-oss-status.csv) · [JSON]({BASE}/api/eu-oss-coverage.json): "
                      f"which of {s['our_software_total']:,} public-sector software records reach the EU Open Source Solutions Catalogue and why the others do not (per country, catalogue, reason; sync loss, frozen entries, lost fields, pre-market capabilities)",
                      script=True)]
    p = plan_view(en, avail, modified)
    if p:
        out.append(p)
    return out


# ---------------------------------------------------------------- the improvement plan page

def md_to_html(md: str) -> str:
    """Small Markdown renderer for our own documents: headings (with ids), paragraphs, lists, tables, code blocks, quotes."""
    out, lines, i = [], md.split("\n"), 0

    def inline(s):
        s = md_inline(s)
        s = re.sub(r'(?<!href=")(?<!">)(https?://[^\s<)]+[^\s<).,;:])', r'<a href="\1" rel="noopener">\1</a>', s)
        return re.sub(r'\[([^\]]+)\]\(((?!https?:)[^)\s]+)\)', lambda m: f'<a href="{rel(m[2])}">{m[1]}</a>', s)

    def rel(u):
        u = html.unescape(u)
        if u.startswith("#"):
            return u
        if u.startswith("../"):
            return f"{REPO}/blob/main/" + re.sub(r"^(\.\./)+", "", u)
        return f"{REPO}/blob/main/docs/" + u.removeprefix("./")
    while i < len(lines):
        ln = lines[i]
        if ln.startswith("```"):
            j = i + 1
            while j < len(lines) and not lines[j].startswith("```"):
                j += 1
            out.append("<pre><code>" + e("\n".join(lines[i + 1:j])) + "</code></pre>")
            i = j + 1
            continue
        m = re.match(r"^(#{1,4}) (.*)", ln)
        if m:
            lvl = len(m[1])
            hid = re.sub(r"[^a-z0-9]+", "-", re.sub(r"<[^>]+>", "", m[2]).lower()).strip("-")
            out.append(f'<h{lvl} id="{hid}">{inline(m[2])}</h{lvl}>')
            i += 1
            continue
        if ln.startswith("|") and i + 1 < len(lines) and re.match(r"^\|[\s:|-]+\|$", lines[i + 1].strip()):
            head = [c.strip() for c in ln.strip().strip("|").split("|")]
            i += 2
            body = []
            while i < len(lines) and lines[i].startswith("|"):
                body.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            out.append('<div class="tw"><table><thead><tr>' + "".join(f"<th scope=col>{inline(c)}</th>" for c in head) + "</tr></thead><tbody>"
                       + "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in body) + "</tbody></table></div>")
            continue
        if re.match(r"^\s*([-*]|\d+\.) ", ln):
            ordered = bool(re.match(r"^\s*\d+\. ", ln))
            items = []
            while i < len(lines) and (re.match(r"^\s*([-*]|\d+\.) ", lines[i]) or (lines[i].startswith("  ") and lines[i].strip() and items)):
                if re.match(r"^\s*([-*]|\d+\.) ", lines[i]):
                    items.append(re.sub(r"^\s*([-*]|\d+\.) ", "", lines[i]))
                else:
                    items[-1] += " " + lines[i].strip()
                i += 1
            tag = "ol" if ordered else "ul"
            out.append(f"<{tag}>" + "".join(f"<li>{inline(x)}</li>" for x in items) + f"</{tag}>")
            continue
        if ln.startswith(">"):
            buf = []
            while i < len(lines) and lines[i].startswith(">"):
                buf.append(lines[i].lstrip("> "))
                i += 1
            out.append(f'<p class="note">{inline(" ".join(buf))}</p>')
            continue
        if not ln.strip():
            i += 1
            continue
        buf = []
        while i < len(lines) and lines[i].strip() and not re.match(r"^(#{1,4} |```|\||>|\s*([-*]|\d+\.) )", lines[i]):
            buf.append(lines[i].strip())
            i += 1
        out.append(f"<p>{inline(' '.join(buf))}</p>")
    return "\n".join(out)


def plan_view(en: dict, avail: list[str], modified: str) -> dict | None:
    f = ROOT / "docs" / "EU-OSS-IMPROVEMENT-PLAN.md"
    if not f.exists():
        return None
    md = f.read_text("utf-8")
    m = re.match(r"# (.*)\n", md)
    h1 = m[1] if m else "EU OSS Catalogue improvement plan"
    body_md = md[m.end():] if m else md
    url = f"{BASE}/en/eu-oss/plan/"
    title = f"{h1} | EU Reuse Software Catalogue"
    desc = ("Argued limitations of the EU Open Source Solutions Catalogue, with evidence, and a phased plan of changes for the portal, national catalogues, "
            "publishers' publiccode.yml and the publiccode.yml standard, with measurable targets tracked on /en/eu-oss/.")
    body = ('<nav class="crumbs" aria-label="Breadcrumb"><a href="../../../">EU Reuse Software Catalogue</a> › <a href="../">EU OSS Catalogue coverage</a> › Improvement plan</nav>'
            f'<h1>{md_inline(h1)}</h1><p class="small">Rendered from <a href="{REPO}/blob/main/docs/EU-OSS-IMPROVEMENT-PLAN.md" rel="noopener">docs/EU-OSS-IMPROVEMENT-PLAN.md</a>; '
            'targets and their current values: <a href="../#targets">tracked on the coverage page</a>.</p>' + md_to_html(body_md))
    ld = graph("en", title, desc, url, modified, "Article", [("EU Reuse Software Catalogue", f"{BASE}/en/"), ("EU OSS coverage", f"{BASE}/en/eu-oss/"), ("Improvement plan", url)], avail)
    return write_page("eu-oss/plan", 3, title, desc, url, body, en, avail, ld, "0.6",
                      f"- [EU OSS Catalogue improvement plan]({url}) · [Markdown]({url}index.md): limitations with evidence and phased, measurable changes for the portal, national catalogues, publishers and the publiccode.yml standard")


def write_page(slug_: str, depth: int, title: str, desc: str, url: str, body: str, en: dict, avail: list[str], ld: dict, prio: str, llms_line: str,
               script: bool = False) -> dict:
    page = shell(title, desc, url, depth, body, en, avail, ld)
    if script:
        page = page.replace("</body>", f'<script src="{"../" * depth}assets/views.js" defer></script></body>')
    d = OUT / "en" / slug_
    d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(page, "utf-8")
    (d / "index.md").write_text(f"# {title}\n\nURL: {url} · Language: en\n\n{html_to_text(page)}\n", "utf-8")
    return {"page": {"loc": url, "lastmod": dt.date.today().isoformat(), "priority": prio, "freq": "weekly"}, "llms": llms_line}
