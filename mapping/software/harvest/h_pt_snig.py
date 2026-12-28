"""SNIG / RNDG (PT, Direcao-Geral do Territorio): GeoNetwork 4 metadata catalogue of geographic data.

Scope check + harvester.  The catalogue is an INSPIRE geodata registry (datasets, series, OGC services),
not a software catalogue.  This script does NOT download the ~5200 geodata records: it asks the public
GeoNetwork search API (Elasticsearch proxy, POST /srv/api/search/records/_search) for
  1. the resource-type / service-type breakdown of the whole catalogue (size=0 aggregations),
  2. the records whose resource type is software-like (software, application, model, tool ...),
  3. the records that mention a source forge (github, gitlab, ...) in any field or link,
  4. the records whose title mentions software / source code.
A listing is written only for records of (2).  Records of (3)/(4) are datasets/services that merely link to a
forge (e.g. an ontology repository): they are reported in scope-check.json ("forge_linked_non_software"), not
listed.  OGC service endpoints (WMS/WFS/OGC API) are data services, not reusable software, and are not listed.
Raw responses are cached in raw/pt-snig/ (resumable; --refresh re-fetches).  <= 10 requests, >= 5 s apart.
If no record qualifies no listings file is written and raw/pt-snig/scope-check.json records the evidence.
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *

CID = "pt-snig"
BASE = "https://snig.dgterritorio.gov.pt/rndg/srv"
API = BASE + "/api/search/records/_search"
REC = BASE + "/por/catalog.search#/metadata/%s"
SOFT_TYPES = ["software", "application", "nonGeographicDataset-software", "model", "tool", "sourceCode"]
FORGES = ["github.com", "gitlab.com", "gitlab", "bitbucket.org", "codeberg.org", "sourceforge.net"]
SRC = ["uuid", "resourceTitleObject", "resourceAbstractObject", "resourceType", "serviceType", "link",
       "OrgForResource", "ownerOrgForResourceObject", "pointOfContactOrgForResourceObject", "licenseObject",
       "MD_LegalConstraintsOtherConstraintsObject", "changeDate", "resourceDate", "tag", "cl_topic"]

QUERIES = {
    "types": {"size": 0, "track_total_hits": True, "aggs": {
        "resourceType": {"terms": {"field": "resourceType", "size": 50}},
        "serviceType": {"terms": {"field": "serviceType", "size": 50}},
        "isHarvested": {"terms": {"field": "isHarvested", "size": 5}},
        "isTemplate": {"terms": {"field": "isTemplate", "size": 5}}}},
    "software-types": {"size": 200, "track_total_hits": True, "_source": SRC,
        "query": {"terms": {"resourceType": SOFT_TYPES}}},
    "forge-any": {"size": 200, "track_total_hits": True, "_source": SRC,
        "query": {"query_string": {"query": " OR ".join('"%s"' % f for f in FORGES)}}},
    "forge-links": {"size": 200, "track_total_hits": True, "_source": SRC,
        "query": {"bool": {"should": [{"wildcard": {"link.urlObject.default": {"value": "*%s*" % f, "case_insensitive": True}}} for f in FORGES],
                           "minimum_should_match": 1}}},
    "title-software": {"size": 200, "track_total_hits": True, "_source": SRC,
        "query": {"query_string": {"query": 'software OR "código fonte" OR "codigo fonte" OR "open source" OR "código aberto" OR plugin',
                                   "fields": ["resourceTitleObject.*"]}}},
}

def ask(name, refresh=False):
    p = cache_path(CID, name + ".json")
    if not refresh and os.path.exists(p): return load_json(p)
    st, b = fetch(API, data=json.dumps(QUERIES[name]).encode(), headers={"Content-Type": "application/json"}, pace=max(PACE, 5))
    if st != 200:
        save_json(cache_path(CID, name + ".error.json"), {"status": st, "body": b[:500].decode("utf-8", "replace"), "date": DATE})
        print("!! HTTP", st, name); return None
    d = json.loads(b); save_json(p, d); return d

def txt(o):
    if isinstance(o, dict): return o.get("default") or next(iter(o.values()), None)
    return o

def links(s):
    l = s.get("link") or []
    if isinstance(l, dict): l = [l]
    return [(txt(x.get("urlObject")) or "", x.get("protocol") or "") for x in l if isinstance(x, dict)]

def org(s):
    for k in ("ownerOrgForResourceObject", "pointOfContactOrgForResourceObject"):
        v = s.get(k)
        if isinstance(v, list) and v: v = v[0]
        if v: return txt(v)
    v = s.get("OrgForResource")
    return (v[0] if isinstance(v, list) and v else v) or None

def main(refresh=False):
    res = {n: ask(n, refresh) for n in QUERIES}
    t = res["types"]
    if not t:
        add_unreadable(API, "GeoNetwork search API did not answer (see raw/pt-snig/*.error.json)", "scope check of SNIG/RNDG", "PT"); return
    agg = {k: {b["key"]: b["doc_count"] for b in v["buckets"]} for k, v in t["aggregations"].items()}
    cand, why = {}, {}
    for n in ("software-types", "forge-any", "forge-links", "title-software"):
        for h in ((res[n] or {}).get("hits") or {}).get("hits", []):
            s = h["_source"]; u = s.get("uuid") or h["_id"]
            cand[u] = s; why.setdefault(u, []).append(n)
    rows, linked = [], []
    for u, s in sorted(cand.items()):
        rt = s.get("resourceType") or []
        rt = rt if isinstance(rt, list) else [rt]
        repos = [x for x, _ in links(s) if looks_like_repo(x)]
        if not (set(rt) & set(SOFT_TYPES)):                              # geodata / OGC service: out of scope
            if repos: linked.append({"uuid": u, "title": txt(s.get("resourceTitleObject")), "resource_type": rt, "forge_links": repos[:5]})
            continue
        rows.append(dict(
            catalogue_entry_id=u, catalogue_entry_url=REC % u, name_as_listed=txt(s.get("resourceTitleObject")),
            description_as_listed={"pt": mask(txt(s.get("resourceAbstractObject")))},
            repo_url=repos[0] if repos else None, publisher_as_listed={"name": org(s)} if org(s) else None,
            licence_as_listed=txt((s.get("licenseObject") or [None])[0]) if isinstance(s.get("licenseObject"), list) else None,
            categories_as_listed=rt, metadata_format="ISO 19115/19139 (GeoNetwork 4 index)",
            metadata_file_url=BASE + "/api/records/%s/formatters/xml" % u,
            last_update_as_listed=s.get("changeDate"), country="PT", matched_by=why[u], other_repos=repos[1:6], raw_hash=sha(s)))
    summary = {"catalogue_id": CID, "api": API, "date": DATE, "method": "GeoNetwork search API aggregations + 4 targeted queries (code, no LLM)",
               "records_total": t["hits"]["total"]["value"], "aggregations": agg,
               "hits": {n: ((res[n] or {}).get("hits") or {}).get("total", {}).get("value") if res[n] else "error" for n in QUERIES if n != "types"},
               "candidates_examined": len(cand), "forge_linked_non_software": linked, "software_listings": len(rows),
               "verdict": "software catalogue" if rows else "out of scope: geodata metadata catalogue, no software records"}
    save_json(cache_path(CID, "scope-check.json"), summary)
    print(json.dumps(summary, ensure_ascii=False, indent=1))
    if rows: write_listings(CID, rows)
    else: print("no software records: no listings file written")

if __name__ == "__main__":
    main("--refresh" in sys.argv)
