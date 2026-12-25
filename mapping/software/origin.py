"""Origin of every listing (#37, profile item F14 in docs/FEDERATION-PROFILE.md).

Two parts, after the publiccode-metadata notes "Third-Party Catalog Records" and "Seeds and Admission"
(https://codeberg.org/open-source-ecosystem/publiccode-metadata):

1. Who wrote the record. `declared_url` (the `url` the project's publiccode.yml declares, or the original a mirror
   points to) against `fetched_from` (the repository the record was read from), normalised: scheme, trailing slash,
   `.git` and host case ignored.
     assertion   - same repository: the project published the record (or the forge shows the repository itself)
     observation - different repository: someone else wrote it (a copy, a mirror, a catalogue-side file)
     unresolved  - the declared url is not a repository (homepage, placeholder), so the comparison cannot run
     unknown     - nothing to compare
2. Why it is listed. `admission_basis` from the scope.basis vocabulary: publisher, forge, dependency, request,
   curated, or unknown; set per source below, per record where the source says more.

Nothing is merged or deleted: observations get a `copy-of` relation to the record of the declared repository,
so a copy stays visible as evidence of reuse and the totals do not change.
Writes mapping/software/origin.jsonl, mapping/software/copy-of.jsonl, mapping/software/origin-summary.json.
"""
import collections, datetime, glob, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
FORGE_HOSTS = ("github.com", "gitlab.com", "codeberg.org", "bitbucket.org", "framagit.org", "sourceforge.net")

# Admission basis per source: why the source lists what it lists.
BASIS = {
    # forge instances walked repository by repository (many owners)
    "code-europa-eu": "forge", "de-opencode": "forge", "ee-koodivaramu": "forge", "nl-code-overheid": "forge",
    "fr-adullact-forge": "forge",
    # catalogues that choose software for their readers
    "fr-sill": "curated", "fr-comptoir": "curated", "nl-opencatalogi": "curated",
    # projects apply to be listed
    "dpga": "request",
    # a GitHub organisation the Italian catalogue uses to hold copies of third-party projects
    "it-italia-software": "curated",
}
NOTES = {
    "eu-oss-catalogue": "aggregator: the basis of the national source is not exposed per entry",
    "it-developers-italia": "publisher for entries matched to an onboarded publisher; curated for copies the catalogue keeps itself (publisher '_', e.g. italia-software)",
    "url-review": "publisher: listed because a page read by url-review shows a public body publishes it",
    "url-review-orgs": "publisher: forge organisation of a public body verified by url-review",
}
UNKNOWN_BASIS = {"eu-oss-catalogue"}

def norm(u):
    if not u or not isinstance(u, str): return None
    u = u.strip().lower()
    u = re.sub(r"^[a-z+]+://", "", u); u = re.sub(r"^git@([^:]+):", r"\1/", u)
    u = re.sub(r"^www\.", "", u); u = u.split("#")[0].split("?")[0].rstrip("/")
    u = re.sub(r"\.git$", "", u)
    return u or None

def is_repo(n):
    if not n: return False
    parts = n.split("/")
    if parts[0] in FORGE_HOSTS: return len(parts) >= 3 and parts[1] not in ("orgs", "topics", "explore")
    return len(parts) >= 3 and ("git" in parts[0] or "code" in parts[0] or "forge" in parts[0] or "/-/" not in n)

def basis_for(r):
    cid = r["catalogue_id"]
    if cid in UNKNOWN_BASIS: return "unknown"
    if cid == "it-developers-italia":
        p = r.get("publisher_as_listed") or {}
        return "publisher" if p.get("name") and p.get("name") != "_" else "curated"
    return BASIS.get(cid, "publisher")

def main():
    sw_by_repo = {}
    for l in open(os.path.join(HERE, "software.jsonl")):
        s = json.loads(l)
        k = norm(s.get("upstream_repo"))
        if k: sw_by_repo.setdefault(k, s["sw_id"])
    listing_sw = {}
    for l in open(os.path.join(HERE, "relations.jsonl")):
        r = json.loads(l)
        if r.get("type") == "same" and str(r.get("to", "")).startswith("sw-"): listing_sw.setdefault(r["from"], r["to"])
    rows, rels = [], []
    summ = collections.defaultdict(collections.Counter)
    today = datetime.date.today().isoformat()
    files = sorted(glob.glob(os.path.join(HERE, "listings-*.jsonl")))
    latest = {}
    for f in files:   # one file per source: the latest
        latest[re.sub(r"-\d{4}-\d{2}-\d{2}\.jsonl$", "", os.path.basename(f))] = f
    for f in sorted(latest.values()):
        for l in open(f):
            r = json.loads(l); ex = r.get("extra") or {}
            fetched = norm(ex.get("fetched_via") or r.get("repo_url"))   # a mirror: the record was read from the mirror
            status = r.get("status_as_listed") or ""
            declared, how = None, None
            if ex.get("pc_url"): declared, how = ex["pc_url"], "publiccode.yml url"
            elif ex.get("mirror_of"): declared, how = ex["mirror_of"], "forge mirror original_url"
            dn = norm(declared)
            if declared and fetched:
                origin = "assertion" if dn == fetched else ("observation" if is_repo(dn) else "unresolved")
            elif declared:
                origin = "unresolved" if not is_repo(dn) else "unknown"
            elif fetched and norm(r.get("catalogue_entry_url")) == fetched and "/mirror" not in status:
                origin, how = "assertion", "record read from the repository itself (forge metadata)"
            else:
                origin = "unknown"
            basis = basis_for(r)
            row = {"listing_id": r["listing_id"], "catalogue_id": r["catalogue_id"], "fetched_from": ex.get("fetched_via") or r.get("repo_url"),
                   "declared_url": declared, "origin": origin, "origin_method": how, "admission_basis": basis, "checked": today}
            rows.append(row)
            summ[r["catalogue_id"]][origin] += 1; summ[r["catalogue_id"]]["basis:" + basis] += 1
            if origin == "observation":
                frm = listing_sw.get(r["listing_id"]); to = sw_by_repo.get(dn)
                rels.append({"from": frm or r["listing_id"], "to": to or ("repo:" + dn), "type": "copy-of",
                             "listing_id": r["listing_id"], "fetched_from": ex.get("fetched_via") or r.get("repo_url"), "declared_url": declared,
                             "evidence_url": r.get("catalogue_entry_url"), "method": "origin: " + how,
                             "confidence": "high", "status": "confirmed", "same_record": bool(frm and to and frm == to)})
    with open(os.path.join(HERE, "origin.jsonl"), "w") as o:
        for x in rows: o.write(json.dumps({k: v for k, v in x.items() if v is not None}, ensure_ascii=False) + "\n")
    with open(os.path.join(HERE, "copy-of.jsonl"), "w") as o:
        for x in rels: o.write(json.dumps(x, ensure_ascii=False) + "\n")
    tot = collections.Counter()
    for c in summ.values():
        for k, v in c.items(): tot[k] += v
    out = {"generated": today, "license": "CC-BY-4.0",
           "about": "Origin of every listing (#37, F14): who wrote the record (assertion/observation/unresolved/unknown) and why it is listed (admission basis). Nothing merged or removed; observations linked by copy-of relations.",
           "totals": dict(tot), "copy_of_relations": len(rels),
           "copies_of_software_in_index": sum(1 for x in rels if not x["to"].startswith("repo:")),
           "notes": NOTES, "per_source": {k: dict(v) for k, v in sorted(summ.items())}}
    json.dump(out, open(os.path.join(HERE, "origin-summary.json"), "w"), indent=1, ensure_ascii=False)
    print(json.dumps(out["totals"]), "copy-of", len(rels))

if __name__ == "__main__":
    main()
