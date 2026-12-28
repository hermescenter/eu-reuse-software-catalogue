"""Official names of the publishers known only by domain (#45). Two open registries, both CC0, a handful of requests:

  1. ROR data dump (one zip from Zenodo, kept in raw/ror/): the organisation whose website or domain is the domain itself
  2. Wikidata, for the domains still without a name: the item whose official website (P856) is the bare domain

Kept only when exactly one active organisation answers (checked in code). Several answers: `ambiguous`, with the names;
none: `none`. Writes publisher-names.jsonl, rebuilt at every run.
"""
import collections, datetime, glob, json, os, re, sys, time, urllib.parse, urllib.request, zipfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from publishers import host, jl
OUT = os.path.join(HERE, "publisher-names.jsonl"); RAW = os.path.join(HERE, "raw", "ror"); UA = {"User-Agent": "eureuse-publisher-link/1.0 (+https://eureuse.eu/en/contribute/)"}

NOT_ORG = re.compile(r"software|package|programming|platform|messaging|portal|website|science project|mailing list|incentive|computing|\bproject\b", re.I)   # a product, not a body

def get(u, accept="application/json"): return urllib.request.urlopen(urllib.request.Request(u, headers={**UA, "Accept": accept}), timeout=300)

def ror():
    z = sorted(glob.glob(os.path.join(RAW, "*.zip")))
    if not z:
        f = json.load(get("https://zenodo.org/api/communities/ror-data/records?size=1&sort=newest"))["hits"]["hits"][0]["files"][0]; time.sleep(5)
        os.makedirs(RAW, exist_ok=True); p = os.path.join(RAW, f["key"])
        with get(f["links"]["self"], "*/*") as r, open(p + ".part", "wb") as o:
            while b := r.read(1 << 20): o.write(b)
        os.rename(p + ".part", p); z = [p]
    with zipfile.ZipFile(z[-1]) as a: return json.loads(a.read(next(n for n in a.namelist() if n.endswith(".json")))), os.path.basename(z[-1])

def wikidata(domains):
    R = collections.defaultdict(dict)
    for i in range(0, len(domains), 40):
        v = " ".join("<%s://%s%s%s>" % (s, w, d, t) for d in domains[i:i + 40] for s in ("https", "http") for w in ("www.", "") for t in ("", "/"))
        q = ("SELECT ?o ?u ?cc ?l ?ror (GROUP_CONCAT(DISTINCT ?tl;separator='|') AS ?types) WHERE { VALUES ?u {%s} ?o wdt:P856 ?u; wdt:P31 ?t. "
             "FILTER NOT EXISTS {?o wdt:P576 ?end} FILTER NOT EXISTS {?o wdt:P31 wd:Q5} OPTIONAL {?o wdt:P17/wdt:P297 ?cc} OPTIONAL {?o wdt:P6782 ?ror} "
             "OPTIONAL {?t rdfs:label ?tl FILTER(LANG(?tl)='en')} SERVICE wikibase:label {bd:serviceParam wikibase:language 'mul,en,fr,de,nl,it,es,sv,da,fi,pl,pt'. ?o rdfs:label ?l} } "
             "GROUP BY ?o ?u ?cc ?l ?ror") % v
        req = urllib.request.Request("https://query.wikidata.org/sparql", data=urllib.parse.urlencode({"query": q}).encode(), headers={**UA, "Accept": "application/sparql-results+json"})
        for b in json.load(urllib.request.urlopen(req, timeout=90))["results"]["bindings"]:
            g = lambda k: (b.get(k) or {}).get("value")
            ty = [t for t in (g("types") or "").split("|") if t]
            if ty and all(NOT_ORG.search(t) or t == "organization" for t in ty) and any(NOT_ORG.search(t) for t in ty): continue
            R[host(g("u"))][g("o")] = {"wikidata": g("o").replace("http://", "https://").replace("/entity/", "/wiki/"), "name": g("l"), "country": g("cc"), "types": sorted((g("types") or "").split("|"))}
        time.sleep(6)
    return R

def main():
    todo = [p["id"][4:] for p in jl(os.path.join(HERE, "publishers.jsonl")) if p["level"] == "domain"]; want = set(todo); D, src = ror(); hit = collections.defaultdict(dict)
    for o in D:
        if o["status"] != "active": continue
        for d in {*(o.get("domains") or []), *(host(l["value"]) for l in o.get("links") or [] if l["type"] == "website")} & want: hit[d][o["id"]] = o
    # several organisations on one domain: the one whose website is the bare address, not a page below it
    for d, h in hit.items():
        if len(h) > 1:
            top = {i: o for i, o in h.items() if any(l["type"] == "website" and host(l["value"]) == d and not urllib.parse.urlparse(l["value"]).path.strip("/") for l in o["links"])}
            if len(top) == 1: hit[d] = top
    W = wikidata([d for d in todo if len(hit[d]) != 1]); c = collections.Counter(); today = datetime.date.today().isoformat()
    with open(OUT, "w", encoding="utf-8") as f:
        for d in todo:
            row = {"domain": d, "checked": today}
            if len(hit[d]) == 1:
                o = next(iter(hit[d].values())); row.update(status="found", source=src, ror=o["id"], name=next(n["value"] for n in o["names"] if "ror_display" in n["types"]), types=o["types"],
                    country=o["locations"][0]["geonames_details"]["country_code"] if o.get("locations") else None)
            elif len(W[d]) == 1: row.update(status="found", source="Wikidata P856", **next(iter(W[d].values())))
            elif hit[d] or W[d]: row.update(status="ambiguous", names=sorted({x["name"] or "" for x in W[d].values()} | {next(n["value"] for n in o["names"] if "ror_display" in n["types"]) for o in hit[d].values()}))
            else: row["status"] = "none"
            c[row["status"], row.get("source")] += 1; f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(dict(c))

if __name__ == "__main__": main()
