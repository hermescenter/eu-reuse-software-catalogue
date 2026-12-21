#!/usr/bin/env python3
"""Export the reviewed cost-sharing bodies and public in-house IT companies (#30). Offline, seconds.

Input: mapping/cost-sharing/review.jsonl (bodies.py), leads-*.jsonl, mapping/software/software.jsonl.
Output:
  mapping/data/cost-sharing-bodies.jsonl   one record per accepted body (schema in README.md)
  mapping/cost-sharing/summary.json        counts per country, type, subtype, status
  mapping/cost-sharing/GAPS.md             every lead not accepted, with the reason (research gaps, not proof of absence)

A body is accepted when its site was read and matched the lead, and the reader's answers "public" (or the MEF census
says it is publicly controlled) and "does IT for public administrations" are each backed by a quote found in the
fetched text, and the subtype is not association-network / not-applicable. Facts whose quote was not found are left out.
Run: python3 mapping/cost-sharing/export.py
"""
import collections, glob, json, os, re, sys, urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
from bodies import load_leads, name_tokens, norm  # noqa: E402

OUT = os.path.join(ROOT, "mapping", "data", "cost-sharing-bodies.jsonl")
SW = os.path.join(ROOT, "mapping", "software", "software.jsonl")
COST_SHARING = {"consortium", "inter-municipal-association", "in-house-shared-service-company", "co-development-community", "joint-procurement-body"}
TYPE = lambda st, shared: ("cost_sharing_body" if st in COST_SHARING or (shared and st != "public-it-agency") else
                           "public_it_agency" if st == "public-it-agency" else "in_house_it_company")
OUT_OF_SCOPE = {"association-network", "not-applicable"}
WALL = re.compile(r"captcha|anti-?bot|bot wall|incapsula|cloudflare|not accessible|access denied|could not be extracted|no information", re.I)
EU = "AT BE BG CY CZ DE DK EE ES FI FR GR HR HU IE IT LT LU LV MT NL PL PT RO SE SI SK".split()


def jl(p):
    if not os.path.exists(p): return []
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", norm(s))[:50].strip("-")


def host(u):
    return (urllib.parse.urlsplit(u or "").hostname or "").lower().removeprefix("www.")


def forge_key(u):
    p = urllib.parse.urlsplit(u or "")
    segs = [s for s in p.path.split("/") if s]
    return (host(u) + "/" + segs[0].lower()) if segs else None


GENERIC = set("""consorzio sistema sistemi informativo informativi informatica informatico regione regionale provincia comune citta
metropolitana digitale digital societa servizi service services agenzia agency innovazione innovation software open source pubblica
public amministrazione administration italia italiana nazionale national ente enti azienda gruppo group data dati team project
progetto community comunita ministero ministry department dipartimento office ufficio state stato federal bund land stadt gemeinde
ville region departement commune municipality municipal kommune gemeente""".split())


def distinctive(tokens):
    return [t for t in tokens if t not in GENERIC and len(t) >= 4]


def software_index():
    """maintainer entity ids, maintainer names, repo owners and homepage hosts → sw_ids"""
    by_ent, by_name, by_forge, by_host = (collections.defaultdict(set) for _ in range(4))
    for s in jl(SW):
        for m in s.get("maintainers") or []:
            if m.get("entity_id"): by_ent[m["entity_id"]].add(s["sw_id"])
            t = name_tokens(m.get("name") or "")
            if distinctive(t): by_name[frozenset(t)].add(s["sw_id"])
        k = forge_key(s.get("upstream_repo"))
        if k: by_forge[k].add(s["sw_id"])
        h = host(s.get("homepage"))
        if h: by_host[h].add(s["sw_id"])
    return by_ent, by_name, by_forge, by_host


def entity_forges():
    """forge accounts already recorded for track E/A records (entities overridden by deep files)"""
    out = collections.defaultdict(set)
    for pat in ("entities-*.jsonl", "deep-*.jsonl"):
        for f in sorted(glob.glob(os.path.join(ROOT, "mapping", "data", pat))):
            for x in jl(f):
                for u in (x.get("forge_urls") or []):
                    if isinstance(u, str): out[x.get("id")].add(u)
    return out


def main():
    leads = {x["lead_id"]: x for x in load_leads()}
    eforges = entity_forges()
    rows = {}
    for r in jl(os.path.join(HERE, "review.jsonl")):
        rows[r["lead_id"]] = r           # last row per lead wins (retries)
    by_ent, by_name, by_forge, by_host = software_index()
    out, gaps, stat = [], [], collections.Counter()
    ids = set()
    for lid, lead in leads.items():
        r = rows.get(lid)
        if not r:
            gaps.append((lead, "not reviewed yet", None)); stat["pending"] += 1; continue
        if r["status"] != "reviewed":
            gaps.append((lead, r["status"] + ": " + (r.get("reason") or ""), r)); stat[r["status"]] += 1; continue
        a, ck = r.get("answer") or {}, r.get("checks") or {}
        mef = lid.startswith("it-mef-")
        public = (a.get("is_public") and ck.get("is_public")) or mef
        doesit = a.get("does_it_for_pa") and ck.get("does_it_for_pa")
        st = a.get("subtype")
        if st in OUT_OF_SCOPE or not public or not doesit:
            if WALL.search(a.get("summary_en") or ""):
                why = "not read: anti-robot page (CAPTCHA / bot wall) instead of content"
            elif st == "association-network":
                why = "out of scope: association-network (represents members, does not itself build, host or buy IT)"
            elif not public and a.get("does_it_for_pa"):
                why = "public control not shown on the pages read (IT for public administrations is shown)"
            elif not public:
                why = "public status not shown by a found quote"
            elif not doesit:
                why = "IT for public administrations not shown by a found quote"
            else:
                why = "out of scope: " + st
            why += " — reader: " + (a.get("summary_en") or "")[:160]
            gaps.append((lead, why, r)); stat["rejected: " + why.split(" — ")[0].split(":")[0].split(" (")[0]] += 1; continue
        url, date = r["website"], r["reviewed"]
        pages = [f["url"] for f in r.get("fetched", [])]
        ev = []

        def q(field, quote):
            ev.append({"field": field, "quote": quote, "url_any_of": pages, "date": date, "method": f"site read by {r['model']}, quote found in fetched text"})
        shared = bool(a.get("shared_by_several_public_bodies") and ck.get("shared_by_several_public_bodies"))
        if mef and (lead.get("member_count") or 0) > 1: shared = True
        if public and not mef: q("is_public", a.get("is_public_quote"))
        q("does_it_for_pa", a.get("does_it_for_pa_quote"))
        if shared and ck.get("shared_by_several_public_bodies"): q("shared", a.get("shared_quote"))
        legal = a.get("legal_form") if ck.get("legal_form") else None
        if legal: q("legal_form", a.get("legal_form_quote"))
        members = {}
        if mef:
            src = lead["source"]
            members = {"count": lead["member_count"], "count_source": "MEF census of public holdings " + src["reference_year"],
                       "public_direct_share_pct": lead["public_direct_share_pct"], "kinds": lead["member_categories"],
                       "bodies": [{"name": m["name"], "category": m["category"], "direct_share_pct": m["direct_share_pct"]} for m in lead["members"]],
                       "source_url": src["url"], "source_file": src["file"], "date": src["date"]}
            if lead.get("control_types"): members["control_types"] = lead["control_types"]
        if a.get("member_count") and ck.get("member_count"):
            members["count_on_site"] = a["member_count"]; q("member_count", a.get("member_count_quote"))
            if not mef: members["count"] = a["member_count"]; members["count_source"] = "official site"
        site_bodies = [m["name"] for m, ok in zip(a.get("member_bodies") or [], ck.get("member_bodies") or []) if ok]
        if site_bodies:
            members["named_on_site"] = site_bodies
            for m, ok in zip(a.get("member_bodies") or [], ck.get("member_bodies") or []):
                if ok: q("member", m["quote"])
        if a.get("member_kinds") and not mef: members["kinds_on_site"] = a["member_kinds"]
        scope = sorted({s["area"] for s, ok in zip(a.get("scope") or [], ck.get("scope") or []) if ok})
        for s, ok in zip(a.get("scope") or [], ck.get("scope") or []):
            if ok: q("scope:" + s["area"], s["quote"])
        forges = [f for f, ok in zip(a.get("forges") or [], ck.get("forges") or []) if ok]
        name = (a.get("official_name") if ck.get("official_name") else None) or lead.get("name_en") or lead["name"]
        cc = lead["country"]
        bid = f"csb-{cc.lower()}-{slug(name)}"
        while bid in ids: bid += "-2"
        ids.add(bid)
        related = sorted(set(lead.get("related_ids") or []))
        sw = set()
        how = collections.Counter()
        for e in related:
            if by_ent.get(e): sw |= by_ent[e]; how["maintainer entity id"] += len(by_ent[e])
        known_forges = sorted(set(forges) | {u for e in related for u in eforges.get(e, ())})
        for f in known_forges:
            k = forge_key(f)
            if k and by_forge.get(k): sw |= by_forge[k]; how["repository owner = forge of the body"] += len(by_forge[k])
        # repository owner spelled as the body's name (e.g. github.com/csipiemonte for "CSI Piemonte")
        nt = name_tokens(name)
        for n in (2, 1, 3):
            comp = "".join(nt[:n])
            for fh in ("github.com", "gitlab.com"):
                k = f"{fh}/{comp}"
                if len(comp) >= 6 and by_forge.get(k) and k not in {forge_key(f) for f in known_forges}:
                    sw |= by_forge[k]; how["repository owner = name"] += len(by_forge[k])
        btoks = set()
        for nm in (name, lead["name"], lead.get("name_en") or ""):
            btoks |= set(name_tokens(nm))
        for mt, ids_ in by_name.items():
            if mt <= btoks and (len(mt) >= 2 or len(next(iter(mt))) >= 5):
                sw |= ids_; how["maintainer name"] += len(ids_)
        h = host(url)
        if h and by_host.get(h) and h.count(".") >= 1: sw |= by_host[h]; how["homepage domain"] += len(by_host[h])
        if mef and st == "single-owner-in-house-company" and (lead.get("member_count") or 0) > 1:
            st = "in-house-shared-service-company"      # the MEF census lists several public holders
        typ = TYPE(st, shared)
        rec = {"id": bid, "type": typ, "subtype": st, "country": cc,
               "region": a.get("region") or lead.get("region"), "name": name, "name_registered": lead["name"] if mef else None,
               "tax_code": lead.get("tax_code"), "legal_form": legal, "legal_form_declared": lead.get("legal_form_declared"),
               "ateco_division": lead.get("ateco_division"), "staff_declared": lead.get("staff"),
               "shared_by_several_public_bodies": shared, "members": members or None, "scope": scope,
               "website": url, "forges": forges, "summary_en": a.get("summary_en"),
               "successor_or_merged_into": a.get("successor_or_merged_into"),
               "software": {"count": len(sw), "matched_by": dict(how), "sw_ids": sorted(sw)[:500]} if sw else None,
               "related_ids": related, "evidence": ev,
               "provenance": {"lead_id": lid, "proposed_by": lead.get("proposed_by"), "llm_log": lead.get("llm_log"),
                              "site_match": r.get("site_match"), "located_by": r.get("located_by"), "reviewed": date, "reader_model": r["model"]}}
        out.append({k: v for k, v in rec.items() if v not in (None, "", [], {})})
        stat["accepted"] += 1
    # one body reached through two leads (e.g. MEF census and track E): keep one record, the MEF one first
    merged, by_site = [], {}
    for x in sorted(out, key=lambda x: (not x["provenance"]["lead_id"].startswith("it-mef-"), x["provenance"]["lead_id"])):
        k = (x["country"], host(x["website"]).split(".", 1)[-1] if host(x["website"]).count(".") >= 2 and host(x["website"]).split(".")[0] in ("cloud", "portal", "portale", "home") else host(x["website"]))
        if k in by_site:
            keep = by_site[k]
            keep["related_ids"] = sorted(set(keep.get("related_ids", [])) | set(x.get("related_ids", [])))
            keep["provenance"].setdefault("also_from_leads", []).append(x["provenance"]["lead_id"])
            for f in ("legal_form", "summary_en", "region"):
                if not keep.get(f) and x.get(f): keep[f] = x[f]
            if x.get("software") and not keep.get("software"): keep["software"] = x["software"]
            ids.discard(x["id"]); stat["accepted"] -= 1; stat["merged into another record"] += 1
            continue
        by_site[k] = x; merged.append(x)
    out = merged
    out.sort(key=lambda x: (x["country"], x["type"], x["name"].lower()))
    with open(OUT, "w", encoding="utf-8") as f:
        for x in out: f.write(json.dumps(x, ensure_ascii=False) + "\n")
    per = collections.defaultdict(collections.Counter)
    for x in out:
        per[x["country"]][x["type"]] += 1
    leads_cc = collections.Counter(l["country"] for l in leads.values())
    summary = {"generated_from": "mapping/cost-sharing/review.jsonl", "issue": 30, "leads": len(leads), "status": dict(stat),
               "bodies": len(out), "by_type": dict(collections.Counter(x["type"] for x in out)),
               "by_subtype": dict(collections.Counter(x["subtype"] for x in out)),
               "by_country": {cc: {"leads": leads_cc.get(cc, 0), **per.get(cc, {}), "total": sum(per.get(cc, {}).values())} for cc in EU + ["EU"]},
               "with_software": sum(1 for x in out if x.get("software")), "cost_usd": round(sum(r.get("cost_usd") or 0 for r in rows.values()), 2)}
    json.dump(summary, open(os.path.join(HERE, "summary.json"), "w"), indent=1, ensure_ascii=False)
    with open(os.path.join(HERE, "GAPS.md"), "w", encoding="utf-8") as f:
        f.write("# Cost-sharing bodies: leads not accepted (#30)\n\nGenerated by `export.py`. A lead listed here is a **research gap**, not proof that the body "
                "is out of scope: the site may block robots, be built by scripts, or not say it in words the check could find.\n\n"
                "| Country | Lead | Source | Reason | URLs tried |\n|---|---|---|---|---|\n")
        for lead, why, r in sorted(gaps, key=lambda g: (g[0]["country"], g[0]["name"])):
            tried = ", ".join(r.get("candidate_urls") or []) if r else ""
            f.write(f"| {lead['country']} | {lead['name'].replace('|', '/')} | {lead.get('proposed_by')} | {why.replace('|', '/')[:200]} | {tried} |\n")
    print(f"{len(out)} bodies accepted of {len(leads)} leads; {dict(stat)}; cost ${summary['cost_usd']}")


if __name__ == "__main__":
    main()
