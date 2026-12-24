#!/usr/bin/env python3
"""Federation readiness of every audited source against docs/FEDERATION-PROFILE.md (#27).

Offline. Reads audit.json, writes federation-readiness.json: for each source the profile
items met, partly met and missing, the smallest change for each gap, and a level.
A criterion that is platform-level (score null with source "platform", e.g. GitHub's API for a
GitHub organisation) counts as met: the platform provides it. A null score that was not measured
(e.g. publiccode.yml presence on a self-hosted forge) is "unknown", and a source with an unknown
must item cannot be "ready".
"""
import json, os, datetime
HERE = os.path.dirname(os.path.abspath(__file__))

# id, must/should, label, [(criterion, minimum score)], smallest change
PROFILE = [
    ("F1", "must", "Machine-readable list of every entry, without a key",
     [("api|bulk", 2)], "Publish the full list as one JSON file (or a keyless JSON API) at a stable URL"),
    ("F2", "must", "A public repository URL for each entry",
     [("repo_urls", 2)], "Add the repository URL to every entry and fix or drop dead and private links"),
    ("F3", "must", "Readable by an identified crawler, with documented limits",
     [("bot_access", 2), ("rate_limits", 1)], "Let identified crawlers through the WAF (no CAPTCHA, no JavaScript challenge) and document the rate limit"),
    ("F4", "must", "Stable identifier and permanent page per entry",
     [("stable_ids", 1)], "Give each entry an id that never changes and a permanent URL"),
    ("F5", "must", "publiccode.yml (or another open standard) exposed per entry",
     [("std_metadata", 2)], "Ask publishers to add publiccode.yml to each repository, or expose the metadata in publiccode.yml / DCAT-AP"),
    ("F6", "must", "Licences as SPDX identifiers, consistent with the code",
     [("licences", 2)], "Store licences as SPDX ids and check them against the repository"),
    ("F7", "must", "An open licence on the metadata",
     [("metadata_licence", 1)], "State a licence for the catalogue data (CC0 or CC BY 4.0)"),
    ("F8", "must", "A contact for feedback",
     [("contact", 1)], "Link a contact page or functional address from the catalogue"),
    ("F9", "should", "Incremental sync (change feed or updated-since filter)",
     [("incremental", 2)], "Add an updated-since filter or a change feed (Atom/JSON)"),
    ("F10", "should", "Maintainer organisation with an identifier",
     [("maintainer", 2)], "Record the publishing body as a structured field with an identifier (e.g. IPA code, Wikidata, VAT)"),
    ("F11", "should", "Categories from a shared vocabulary",
     [("categories", 1)], "Map entries to publiccode.yml categories or the shared taxonomy"),
    ("F12", "should", "Descriptions in more than one language",
     [("multilingual", 1)], "Add at least an English description next to the national language"),
    ("F13", "should", "robots.txt and a sitemap with lastmod",
     [("discovery", 1)], "Publish robots.txt allowing the catalogue and a sitemap with lastmod"),
]

def score(crit, cid):
    """max score over alternatives; None = provided by the platform; 'unknown' = not measured."""
    vals = []
    for c in cid.split("|"):
        if c not in crit: continue
        v = crit[c].get("score")
        vals.append(v if v is not None else (None if crit[c].get("source") == "platform" else "unknown"))
    if not vals: return "unknown"
    num = [v for v in vals if isinstance(v, int)]
    if num: return max(num)
    return None if None in vals else "unknown"

def main():
    a = json.load(open(os.path.join(HERE, "audit.json")))
    out = []
    for c in a["catalogues"]:
        cr = c.get("criteria", {})
        items = []
        for fid, lvl, label, reqs, change in PROFILE:
            st = "met"
            for cid, need in reqs:
                s = score(cr, cid)
                if s is None: continue             # provided by the platform
                if s == "unknown": st = "unknown"; break
                if s < need: st = "partial" if s >= 1 else "missing"
            items.append({"id": fid, "level": lvl, "status": st,
                          **({"change": change} if st in ("partial", "missing") else {})})
        must_gap = [i["id"] for i in items if i["level"] == "must" and i["status"] in ("partial", "missing")]
        must_unknown = [i["id"] for i in items if i["level"] == "must" and i["status"] == "unknown"]
        level = ("far" if len(must_gap) > 2 else "close" if must_gap
                 else "to-verify" if must_unknown else "ready")
        out.append({"id": c["id"], "name": c["name"], "maintainer": c.get("maintainer"),
                    "country": c.get("country"), "kind": c.get("kind"), "platform": c.get("platform"),
                    "audit_score": c.get("score"),
                    "federated_eu_oss": (cr.get("federation") or {}).get("score"),
                    "level": level, "must_gaps": must_gap, "must_unknown": must_unknown, "items": items})
    lv = {k: sum(1 for o in out if o["level"] == k) for k in ("ready", "to-verify", "close", "far")}
    gap = {p[0]: sum(1 for o in out if p[0] in o["must_gaps"]) for p in PROFILE if p[1] == "must"}
    doc = {"generated": datetime.date.today().isoformat(), "license": "CC-BY-4.0",
           "about": "Federation readiness per source against the minimum federation profile (docs/FEDERATION-PROFILE.md, #27). Derived from audit.json.",
           "profile": [{"id": p[0], "level": p[1], "label": p[2], "criteria": [r[0] for r in p[3]], "change": p[4]} for p in PROFILE],
           "summary": {"sources": len(out), "levels": lv, "sources_missing_each_must": gap},
           "sources": sorted(out, key=lambda o: (["ready", "to-verify", "close", "far"].index(o["level"]), o["id"]))}
    json.dump(doc, open(os.path.join(HERE, "federation-readiness.json"), "w"), indent=1, ensure_ascii=False)
    print(json.dumps(doc["summary"]))

if __name__ == "__main__":
    main()
