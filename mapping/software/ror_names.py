"""Official names of the publishers we only know by domain (#45), from ROR (Research Organization Registry, CC0).

One request per domain, 6.5 s apart (ROR allows 50 every 5 minutes). A match is kept only if exactly one active
organisation declares the domain itself (not a subdomain) as its domain or website: checked in code, never by rank.
Writes ror-domains.jsonl, append-only and resumable; `status: none` is recorded too.
"""
import datetime, json, os, sys, time, urllib.parse, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from publishers import host, jl
OUT = os.path.join(HERE, "ror-domains.jsonl")

def main():
    done = {x["domain"] for x in jl(OUT)}
    todo = [p["id"][4:] for p in jl(os.path.join(HERE, "publishers.jsonl")) if p["level"] == "domain" and p["id"][4:] not in done]
    print("to ask:", len(todo), flush=True); bad = 0
    for i, d in enumerate(todo, 1):
        time.sleep(6.5)
        req = urllib.request.Request("https://api.ror.org/v2/organizations?query=" + urllib.parse.quote(d),
                                     headers={"User-Agent": "eureuse-publisher-link/1.0 (+https://eureuse.eu/en/contribute/)"})
        try: items = json.load(urllib.request.urlopen(req, timeout=40)).get("items") or []; bad = 0
        except Exception as e:
            bad += 1; print("FAILED", d, e, flush=True)
            if bad >= 3: sys.exit("three failures in a row, stopping")
            time.sleep(60); continue
        hit = [o for o in items if o.get("status") == "active" and (d in (o.get("domains") or [])
               or any(host(l["value"]) == d for l in o.get("links") or [] if l["type"] == "website"))]
        row = {"domain": d, "checked": datetime.date.today().isoformat(), "status": "none" if not hit else "found" if len(hit) == 1 else "ambiguous"}
        if len(hit) == 1:
            o = hit[0]
            row.update(ror=o["id"], name=next(n["value"] for n in o["names"] if "ror_display" in n["types"]), types=o["types"],
                       country=o["locations"][0]["geonames_details"]["country_code"] if o.get("locations") else None)
        with open(OUT, "a", encoding="utf-8") as f: f.write(json.dumps(row, ensure_ascii=False) + "\n")
        if i % 25 == 0: print(i, "/", len(todo), flush=True)
    print("done", flush=True)

if __name__ == "__main__": main()
