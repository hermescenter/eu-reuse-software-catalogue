import json, glob, re, os, unicodedata, urllib.parse, collections, datetime
import seeds
from verify import cache, FORGE, head, forge_info, check
TODAY = datetime.date.today().isoformat()
def norm(s): 
    s = unicodedata.normalize("NFKD", s).encode("ascii","ignore").decode().lower()
    return re.sub(r"[^a-z0-9 ]"," ",s)
STOP = set("stadt gemeinde land freistaat region republic republik rijksoverheid ville ville ville grand duche etat anstalt gmbh der die das von van de du des la le les und fur the of bund federal federale".split())
def toks(name): return [t for t in norm(name).split() if len(t)>=4 and t not in STOP]
def dom(u):
    h = urllib.parse.urlparse(u).netloc.lower().replace("www.","")
    return ".".join(h.split(".")[-2:])
def forge_url_ok(u): return bool(FORGE.match(u))
raw = {}
for f in glob.glob("raw/*-??.json"):
    d = json.load(open(f)); model, cc = os.path.basename(f)[:-5].split("-")
    raw[(model,cc)] = d
cand = json.load(open("gh-candidates.json")) if os.path.exists("gh-candidates.json") else {}
LV = {"national":"national","regions":"region","cities":"city","inhouse":"inhouse"}
out = []; inh = {}
def find_item(ans, name):
    n = norm(name).split("(")[0].strip()
    for e in ans:
        if norm(e.get("entity","")).startswith(n[:12]) or n[:12] in norm(e.get("entity","")): return e
def evaluate(name, urls_by_src):
    """urls_by_src: {src: [urls]} -> list of evidence"""
    ev = []; T = toks(name)
    for src, us in urls_by_src.items():
        for u in us:
            if not isinstance(u,str) or not u.startswith("http"): continue
            _, d = check(u); f = d.get("forge")
            ok = d["code"] and (200 <= d["code"] < 400 or d["code"] in (401,403,429))
            e = {"url": u, "source": src, "http": d["code"], "exists": bool(ok)}
            if forge_url_ok(u):
                e["type"] = "forge"
                if f is not None:
                    e["exists"] = f.get("exists", False)
                    if f.get("exists"):
                        blob = norm(" ".join(str(f.get(k) or "") for k in ("login","name","blog","bio")))
                        e["name_match"] = any(t in blob for t in T)
                        e["public_repos"] = f.get("public_repos")
                        e["blog"] = f.get("blog")
            else: e["type"] = "web"
            ev.append(e)
    return ev
def status(ev):
    forges = [e for e in ev if e["type"]=="forge" and e["exists"] and e.get("public_repos")]
    good = [e for e in forges if e.get("name_match")]
    if good:
        srcs = {e["source"] for e in ev if e["type"]=="forge" and e["url"].lower().split("/")[3] in {g["url"].lower().split("/")[3] for g in good}} if True else set()
        conf = "high" if (len(srcs) >= 2 or any(e.get("blog") for e in good)) else "medium"
        return "publishes", conf
    if forges: return "unknown", "low"
    return "none-found", "low"
for cc, s in seeds.S.items():
    models = [m for (m,c) in raw if c==cc]
    for lvl, names in (("national",s["national"]),("regions",s["regions"]),("cities",s["cities"]),("inhouse",s["inhouse"])):
        for name in names:
            src = {}
            runs = []
            for m in models:
                it = find_item(raw[(m,cc)]["answer"], name)
                if it:
                    us = list(it.get("oss_urls") or [])
                    if lvl=="inhouse":
                        for ih in it.get("inhouse") or []:
                            if norm(ih.get("name","")).startswith(norm(name)[:8]): us += (ih.get("oss_urls") or [])
                    src[m] = us; runs.append({"model":m,"date":raw[(m,cc)]["date"],"urls_proposed":len([u for u in us if isinstance(u,str)])})
                    if lvl!="inhouse":
                        for ih in it.get("inhouse") or []:
                            k = norm(ih.get("name",""))
                            if k: inh.setdefault((cc,k),{"name":ih.get("name"),"legal_form":ih.get("legal_form"),"owners":ih.get("owners"),"url":ih.get("url"),"oss":set(),"serves":set(),"models":set()})
                            if k:
                                inh[(cc,k)]["serves"].add(name); inh[(cc,k)]["models"].add(m)
                                for u in ih.get("oss_urls") or []: inh[(cc,k)]["oss"].add((m,u))
            ck = f"{cc}|{lvl}|{name}"
            gh = [c["html_url"] for c in cand.get(ck,[]) if any(t in norm(" ".join(str(c.get(k) or "") for k in ("login","name","blog","description"))) for t in toks(name))]
            if gh: src["github-search"] = gh[:2]
            ev = evaluate(name, src)
            st, conf = status(ev)
            if lvl=="inhouse": st = st
            out.append({"id":f"{cc.lower()}-{LV[lvl]}-{re.sub(r'[^a-z0-9]+','-',norm(name)).strip('-')}", "country":cc, "level":LV[lvl], "name":name, "name_local":name, "population_or_rank":None, "parent_id":None, "website":None,
              "oss_status":st, "forge_urls":[e["url"] for e in ev if e["type"]=="forge" and e["exists"]], "catalogue_refs":[],
              "inhouse_operator":None, "evidence":[{"url":e["url"],"type":e["type"],"date":TODAY,"confidence":conf if (e["type"]=="forge" and e["exists"] and e.get("name_match")) else "low","http":e["http"],"exists":e["exists"],"source":e["source"]} for e in ev],
              "llm_runs":runs, "notes":("in-house candidate seeded by researcher" if lvl=="inhouse" else "")})
# in-house companies proposed by LLMs (not in seeds)
seedn = {(cc,norm(n)) for cc,s in seeds.S.items() for n in s["inhouse"]}
for (cc,k),v in sorted(inh.items()):
    if any(k.startswith(norm(n)[:8]) or norm(n)[:8] in k for c,n in seedn if c==cc): continue
    src = {}
    for m,u in v["oss"]: src.setdefault(m,[]).append(u)
    ev = evaluate(v["name"], src); st, conf = status(ev)
    ws = v["url"]; wsok = None
    if ws and isinstance(ws,str) and ws.startswith("http"):
        ok = head(ws); wsok = 200<=ok["code"]<400 or ok["code"] in (401,403,429)
    out.append({"id":f"{cc.lower()}-inhouse-{re.sub(r'[^a-z0-9]+','-',k).strip('-')}","country":cc,"level":"inhouse","name":v["name"],"name_local":v["name"],"population_or_rank":None,"parent_id":None,"website":ws if wsok else None,
      "oss_status":st,"forge_urls":[e["url"] for e in ev if e["type"]=="forge" and e["exists"]],"catalogue_refs":[],
      "inhouse_operator":{"name":v["name"],"legal_form":v["legal_form"],"term_local":seeds.S[cc]["term"],"url":ws if wsok else None,"owners":[v["owners"]] if v["owners"] else [],"serves":sorted(v["serves"])},
      "evidence":[{"url":e["url"],"type":e["type"],"date":TODAY,"confidence":"low","http":e["http"],"exists":e["exists"],"source":e["source"]} for e in ev],
      "llm_runs":[{"model":m,"date":TODAY} for m in sorted(v["models"])],"notes":"proposed by LLM, existence of company"+(" website verified" if wsok else " NOT verified")})
json.dump(cache,open("urlcache.json","w"))
with open("entities-A.jsonl","w") as f:
    for r in out: f.write(json.dumps(r,ensure_ascii=False)+"\n")
c = collections.Counter((r["country"],r["level"],r["oss_status"]) for r in out)
print(len(out)); print(sorted(c.items()))
