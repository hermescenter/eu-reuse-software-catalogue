#!/usr/bin/env python3
"""#41: accepted forges, reuse portals and products of the in-house bodies that had no forge -> forges-found.jsonl.

Offline. Sources:
  step 1  forge-discovery.jsonl (forge_discovery.py, no LLM): status "found" (declared website/e-mail domain, or a forge
          on the body's own domain). A forge on the domain of a parent organisation (site on a sub-path) is left out.
  step 2  --verified <dir>: what an LLM found on the web and a second, independent LLM check confirmed by opening the page.
Usage: python3 merge_forges.py --verified <dir with N.json>
"""
import glob, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))

def main():
    rows, seen = [], set()
    def add(**r):
        k = (r["id"], (r.get("url") or "").rstrip("/").lower(), r["what"])
        if not r.get("url") or k in seen: return
        seen.add(k); rows.append({a: b for a, b in r.items() if b is not None})
    for l in open(os.path.join(HERE, "forge-discovery.jsonl")):
        x = json.loads(l)
        if x["status"] != "found" or x["site_on_subpath"]: continue
        for f in x["found"]:
            n = f.get("public_repos", f.get("public_projects"))
            how = {"selfhosted": "forge on the body's own domain, public API answered",
                   "github": "organisation's " + (f.get("match") or ""), "gitlab": f.get("match")}[x["phase"]]
            add(id=x["id"], what="forge", url=f["url"], kind=f["kind"], repos=n, method="step 1, in code: " + how,
                evidence_url=f["url"], date=x["checked"])
    d = sys.argv[sys.argv.index("--verified") + 1]
    for p in sorted(glob.glob(os.path.join(d, "*.json"))):
        for b in json.load(open(p)):
            for what, key in (("forge", "verified_forges"), ("reuse-portal", "verified_reuse_portals"), ("product", "verified_products")):
                for f in b.get(key) or []:
                    if not (f.get("evidence_url") and f.get("quote")): continue
                    add(id=b["id"], what=what, url=f.get("url") or f.get("repo_url"), name=f.get("name"), kind=f.get("kind"),
                        repos=f.get("public_repos"), method="step 2: web research by an LLM, confirmed by a second LLM check that opened the page",
                        evidence_url=f["evidence_url"], quote=f["quote"], date=b.get("checked"), model="claude-fable-5-2, then " + str(b.get("model")))
    rows.sort(key=lambda r: (r["id"], r["what"], r["url"]))
    with open(os.path.join(HERE, "forges-found.jsonl"), "w") as f:
        for r in rows: f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(len(rows), "rows,", len({r["id"] for r in rows if r["what"] == "forge"}), "bodies with a forge")

if __name__ == "__main__":
    main()
