#!/usr/bin/env python3
"""Build the lead files for #30 (offline, deterministic).

  leads-existing.jsonl  in-house IT providers already in mapping/data (entities-*.jsonl overridden by deep-*.jsonl,
                        level "inhouse", with a website) and associations of category a-public-it-providers or
                        e-procurement (track A). Each keeps its existing id in `related_ids`.
  leads-seed.jsonl      agent-proposed leads from mapping/data/llm-log/cost-sharing-seed-*.json.

A lead whose website domain (or, for Italian MEF leads without a website, whose name) matches an earlier lead is
marked `duplicate_of` and gives that lead its URL as `url_hint` and its id in `related_ids`. Order of precedence:
MEF census (it has the authoritative members list) > seed > existing.
Run: python3 mapping/cost-sharing/leads.py   (after mef_it.py)
"""
import glob, json, os, re, sys, urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
DATA = os.path.join(ROOT, "mapping", "data")
sys.path.insert(0, HERE)
from bodies import name_tokens  # noqa: E402

ASSOC_CATS = {"a-public-it-providers", "e-procurement"}


def dom(u):
    if not u: return None
    h = (urllib.parse.urlsplit(u if "://" in u else "https://" + u).hostname or "").lower().removeprefix("www.")
    p = urllib.parse.urlsplit(u).path.strip("/").lower()
    # shared hosts (gov.pl, vlaanderen.be, madrid.es...) are told apart by the first path segment
    return h + ("/" + p.split("/")[0] if p and h in ("gov.pl", "vlaanderen.be", "madrid.es", "ajuntament.barcelona.cat", "aragon.es", "vng.nl", "gov.ie", "mof.gov.cy") else "")


def jl(path):
    for l in open(path, encoding="utf-8"):
        l = l.strip()
        if l:
            try: yield json.loads(l)
            except ValueError: pass


def main():
    mef = list(jl(os.path.join(HERE, "leads-it-mef.jsonl"))) if os.path.exists(os.path.join(HERE, "leads-it-mef.jsonl")) else []
    mef_tok = {x["lead_id"]: set(name_tokens(x["name"])) for x in mef}

    def mef_match(cc, name):
        if cc != "IT": return None
        t = set(name_tokens(name))
        best = None
        for lid, mt in mef_tok.items():
            if t and mt and len(t & mt) / min(len(t), len(mt)) >= 0.99 and len(t & mt) >= 1:
                if best is None or len(mt) < len(mef_tok[best]): best = lid
        return best

    by_dom, hints = {}, {}
    seeds = []
    for f in sorted(glob.glob(os.path.join(DATA, "llm-log", "cost-sharing-seed-*.json"))):
        log = json.load(open(f, encoding="utf-8"))
        for cc, name, url in log["leads"]:
            lid = "seed-" + cc.lower() + "-" + re.sub(r"[^a-z0-9]+", "-", name.lower())[:60].strip("-")
            x = {"lead_id": lid, "country": cc, "name": name, "url": url, "proposed_by": log["model"], "proposed_on": log["date"],
                 "llm_log": os.path.relpath(f, ROOT)}
            m = mef_match(cc, name)
            if m:
                x["duplicate_of"] = m; hints.setdefault(m, url)
            elif dom(url) in by_dom:
                x["duplicate_of"] = by_dom[dom(url)]
            else:
                by_dom[dom(url)] = lid
            seeds.append(x)

    base = {}
    for f in sorted(glob.glob(os.path.join(DATA, "entities-*.jsonl"))) + sorted(glob.glob(os.path.join(DATA, "deep-*.jsonl"))):
        for x in jl(f):
            if x.get("id"): base[x["id"]] = {**base.get(x["id"], {}), **x}
    existing = []
    for x in sorted(base.values(), key=lambda x: x["id"]):
        if x.get("level") != "inhouse" or not x.get("website"): continue
        existing.append({"lead_id": "ent-" + x["id"], "country": x.get("country"), "name": x.get("name_local") or x.get("name"), "name_en": x.get("name"),
                         "url": x["website"], "legal_form": x.get("legal_form"), "related_ids": [x["id"]], "proposed_by": "track-E"})
    for f in sorted(glob.glob(os.path.join(DATA, "associations-*.jsonl"))):
        for x in jl(f):
            if x.get("category") in ASSOC_CATS and x.get("website"):
                existing.append({"lead_id": "assoc-" + x["id"], "country": x.get("country"), "name": x.get("name_local") or x.get("name"), "name_en": x.get("name"),
                                 "url": x["website"], "legal_form": x.get("legal_form"), "related_ids": [x["id"]], "proposed_by": "track-A"})
    rel = {}
    for x in existing:
        m = mef_match(x["country"], x["name"]) or mef_match(x["country"], x.get("name_en") or "")
        d = dom(x["url"])
        if m:
            x["duplicate_of"] = m; hints.setdefault(m, x["url"])
        elif d in by_dom:
            x["duplicate_of"] = by_dom[d]
        else:
            by_dom[d] = x["lead_id"]
        if x.get("duplicate_of"):
            rel.setdefault(x["duplicate_of"], []).extend(x["related_ids"])
    for x in seeds:
        if x["lead_id"] in rel: x["related_ids"] = sorted(set(rel[x["lead_id"]]))
    for x in existing:
        if x["lead_id"] in rel: x["related_ids"] = sorted(set(x["related_ids"] + rel[x["lead_id"]]))

    def write(fn, rows):
        with open(os.path.join(HERE, fn), "w", encoding="utf-8") as f:
            for r in rows: f.write(json.dumps(r, ensure_ascii=False) + "\n")
    write("leads-seed.jsonl", seeds)
    write("leads-existing.jsonl", existing)
    # MEF leads get the URL hint and the related ids of their duplicates (the MEF file itself stays as built by mef_it.py)
    write("hints-it-mef.json".replace(".json", ".jsonl"), [{"lead_id": k, "url_hint": hints.get(k), "related_ids": sorted(set(rel.get(k, [])))}
                                                           for k in sorted(set(hints) | set(rel)) if k.startswith("it-mef-")])
    n = lambda rows: sum(1 for r in rows if not r.get("duplicate_of"))
    print(f"seed {len(seeds)} ({n(seeds)} new), existing {len(existing)} ({n(existing)} new), MEF leads with a URL hint {len(hints)}")


if __name__ == "__main__":
    main()
