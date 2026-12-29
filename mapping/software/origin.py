"""Origin of every listing (#37, profile item F14 in docs/FEDERATION-PROFILE.md).

Two parts, after the publiccode-metadata notes "Third-Party Catalog Records" and "Seeds and Admission"
(https://codeberg.org/open-source-ecosystem/publiccode-metadata):

1. Who wrote the record. `declared_url` (the `url` the project's publiccode.yml declares, or the original a mirror
   points to) against `fetched_from` (the repository the record was read from), normalised: scheme, trailing slash,
   `.git` and host case ignored.
     assertion        - same repository: the project published the record (or the forge shows the repository itself)
     observation      - different repository: someone else wrote it (a copy, a mirror, a catalogue-side file)
     catalogue-record - the catalogue wrote the record about the project (curated entry, no file in the repository):
                        attributed to the catalogue, not an assertion by the project and not a copy
     unresolved       - the declared url is missing or not a repository (homepage, placeholder, the parent group
                        of the repository): no comparison
     unknown          - nothing to compare
   Where the declared url comes from, in this order: the source's own record (extra.pc_url), the forge's mirror
   field (extra.mirror_of), then, for sources that read publiccode.yml without exposing its `url` (EU OSS Catalogue,
   Dutch OSS register, OpenCatalogi), the file read from the repository by declared_url.py (declared-urls.jsonl).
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
    "catalogue-record": "the catalogue wrote the record about a project (fr-sill, fr-comptoir, dpga, se-offentligkod, dk-os2, and url-review entries read from a page that is not the repository): attributed to the catalogue, not an assertion by the project",
    "fr-code-gouv": "assertion by forge metadata: the code.gouv.fr dump relays the forge's own fields for each repository and adds no record of its own",
    "declared-urls": "for sources that read publiccode.yml without exposing its url (eu-oss-catalogue, nl-oss-register, nl-opencatalogi) the file was read from the repository by declared_url.py; repositories on hosts not read stay unknown",
    "eu-oss-catalogue": "aggregator: the basis of the national source is not exposed per entry",
    "it-developers-italia": "publisher for entries matched to an onboarded publisher; curated for copies the catalogue keeps itself (publisher '_', e.g. italia-software)",
    "url-review": "publisher: listed because a page read by url-review shows a public body publishes it",
    "url-review-orgs": "publisher: forge organisation of a public body verified by url-review",
    "in-house-gitlab": "publisher: GitLab host or group of an in-house IT body, verified (#41)",
    "discovered-gitlab": "publisher: GitLab host or group of a public body, verified (#36)",
}
UNKNOWN_BASIS = {"eu-oss-catalogue"}

# Sources whose records are written by the catalogue itself (checked in harvest/h_*.py on 2026-12-27): the entry is a
# catalogue-side description of a project, with at most a link to a repository; nothing is read from the repository.
CATALOGUE_RECORD = {
    "fr-sill": "record written by the catalogue (SILL JSON, curated entry)",
    "fr-comptoir": "record written by the catalogue (Comptoir du Libre JSON, curated entry)",
    "dpga": "record written by the catalogue (DPG registry JSON, from the project's application)",
    "se-offentligkod": "record written by the catalogue (offentligkod.se JSON)",
    "dk-os2": "record written by the catalogue (OS2 product page)",
    "at-a-sit-plus": "record written by the catalogue (project card on the A-SIT Plus page)",
    "bg-dev-portal": "record written by the catalogue (entry of the dev.egov.bg register)",
    "fr-openmairie": "record written by the catalogue (openMairie application page)",
    "lu-lhc-code": "record written by the catalogue (Code @ LHC project page)",
    "se-skr-dela": "record written by the catalogue (SKR DELA solution page)",
    "si-nio": "record written by the catalogue (NIO portal JSON)",
    "url-review": "record written by this index from a page read by url-review (not the repository itself)",
}
# Sources that relay forge metadata of each repository without adding a record of their own: the code.gouv.fr dump
# (repositories.json) carries only forge fields (name, description, licence, language, fork flag, platform).
FORGE_RELAY = {
    "fr-code-gouv": "record read from the repository itself (forge metadata), relayed by the code.gouv.fr open-data dump",
}

def load_declared():
    """declared-urls.jsonl (declared_url.py): repo_key -> row; the last row per repository wins."""
    out = {}
    p = os.path.join(HERE, "declared-urls.jsonl")
    if os.path.exists(p):
        for l in open(p):
            if l.strip():
                d = json.loads(l); out[norm(d["repo_key"])] = d
    return out

def norm(u):
    if not u or not isinstance(u, str): return None
    u = u.strip().lower()
    u = re.sub(r"^[a-z+]+://", "", u); u = re.sub(r"^git@([^:]+):", r"\1/", u)
    u = re.sub(r"^www\.", "", u); u = u.split("#")[0].split("?")[0].rstrip("/")
    u = re.sub(r"\.git$", "", u)
    return u or None

def repo_root(n):
    """A declared url that points inside a repository (a file, a branch, the web IDE) names that repository."""
    if not n: return n
    n = re.sub(r"^([^/]+)/-/ide/project/(.+?)(/(edit|tree|blob|merge_requests)/.*)?$", r"\1/\2", n)
    n = n.split("/-/")[0]
    parts = n.split("/")
    if parts[0] in ("github.com", "codeberg.org", "bitbucket.org") and len(parts) > 3 and parts[3] in ("tree", "blob", "src", "raw", "wiki", "issues", "releases"):
        n = "/".join(parts[:3])
    return n.rstrip("/") or None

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
    declared_read = load_declared()
    rows, rels = [], []
    summ = collections.defaultdict(collections.Counter); methods = collections.defaultdict(collections.Counter)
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
            elif fetched and (r.get("metadata_format") or "").startswith("publiccode") and fetched in declared_read:
                d = declared_read[fetched]   # the source read publiccode.yml but does not expose its url: we read the file
                if d.get("declared_url"):
                    declared, how = d["declared_url"], "publiccode.yml read from the repository, %s" % d.get("checked")
                elif d.get("file"):
                    how = "publiccode.yml read from the repository, %s: the file declares no url" % d.get("checked")
                else:
                    how = "publiccode.yml not read from the repository, %s: %s" % (d.get("checked"), d.get("error") or "no answer")
            dn = repo_root(norm(declared))
            cid = r["catalogue_id"]
            if how and not declared and "declares no url" in how:
                origin = "unresolved"
            elif declared and fetched:
                if dn == fetched: origin = "assertion"
                elif dn and fetched.startswith(dn + "/"): origin = "unresolved"   # the declared url is a parent group or owner, not a repository
                else: origin = "observation" if is_repo(dn) else "unresolved"
            elif declared:
                origin = "unresolved" if not is_repo(dn) else "unknown"
            elif fetched and norm(r.get("catalogue_entry_url")) == fetched and "/mirror" not in status:
                origin, how = "assertion", "record read from the repository itself (forge metadata)"
            elif cid in FORGE_RELAY and fetched:
                origin, how = "assertion", FORGE_RELAY[cid]
            elif cid in CATALOGUE_RECORD:
                origin, how = "catalogue-record", CATALOGUE_RECORD[cid]
            else:
                origin = "unknown"
            basis = basis_for(r)
            row = {"listing_id": r["listing_id"], "catalogue_id": r["catalogue_id"], "fetched_from": ex.get("fetched_via") or r.get("repo_url"),
                   "declared_url": declared, "origin": origin, "origin_method": how, "admission_basis": basis, "checked": today}
            rows.append(row)
            summ[r["catalogue_id"]][origin] += 1; summ[r["catalogue_id"]]["basis:" + basis] += 1
            if (how or "").startswith("publiccode.yml read"): summ[r["catalogue_id"]]["read_by_index"] += 1   # known because we read the file, not because the source says it
            methods[re.sub(r", \d{4}-\d{2}-\d{2}", "", (how or "none").split(": ")[0])][origin] += 1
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
           "about": "Origin of every listing (#37, F14): who wrote the record (assertion/observation/catalogue-record/unresolved/unknown) and why it is listed (admission basis). Nothing merged or removed; observations linked by copy-of relations.",
           "listings": len(rows), "totals": dict(tot), "by_method": {k: dict(v) for k, v in sorted(methods.items())},
           "copy_of_relations": len(rels),
           "copies_of_software_in_index": sum(1 for x in rels if not x["to"].startswith("repo:")),
           "notes": NOTES, "per_source": {k: dict(v) for k, v in sorted(summ.items())}}
    json.dump(out, open(os.path.join(HERE, "origin-summary.json"), "w"), indent=1, ensure_ascii=False)
    print(json.dumps(out["totals"]), "copy-of", len(rels))

if __name__ == "__main__":
    main()
