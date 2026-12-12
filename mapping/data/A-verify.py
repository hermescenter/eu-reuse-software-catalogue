import json, glob, re, subprocess, sys, urllib.parse, concurrent.futures as cf, os
CACHE = "urlcache.json"
cache = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
FORGE = re.compile(r"^https?://(?:www\.)?(github\.com|gitlab\.com|codeberg\.org|bitbucket\.org)/([^/?#]+)", re.I)
def head(u):
    r = subprocess.run(["curl","-sL","-m","20","-A","Mozilla/5.0 (research; opensource1st)","-o","/dev/null","-w","%{http_code} %{url_effective}",u],capture_output=True,text=True)
    p = r.stdout.strip().split(" ",1)
    try: code=int(p[0])
    except Exception: code=0
    return {"code":code,"final":p[1] if len(p)>1 else ""}
def forge_info(u):
    m = FORGE.match(u)
    if not m or m.group(1).lower()!="github.com": return None
    login = m.group(2)
    r = subprocess.run(["gh","api",f"users/{login}"],capture_output=True,text=True)
    try: o=json.loads(r.stdout)
    except Exception: return {"exists":False}
    if "login" not in o: return {"exists":False}
    return {"exists":True,"login":o["login"],"type":o.get("type"),"name":o.get("name"),"blog":o.get("blog"),"bio":o.get("bio"),"public_repos":o.get("public_repos")}
def check(u):
    if u in cache: return u,cache[u]
    d = head(u)
    d["forge"] = forge_info(u)
    cache[u]=d; return u,d
def urls_of(ans):
    for e in ans:
        for u in e.get("oss_urls") or []: yield u
        for ih in e.get("inhouse") or []:
            if ih.get("url"): yield ih["url"]
            for u in ih.get("oss_urls") or []: yield u
if __name__=="__main__":
    allu=set()
    for f in glob.glob("raw/*-??.json"):
        for u in urls_of(json.load(open(f))["answer"]):
            if isinstance(u,str) and u.startswith("http"): allu.add(u)
    print(len(allu),"urls")
    with cf.ThreadPoolExecutor(6) as ex:
        for i,(u,d) in enumerate(ex.map(check,sorted(allu))):
            pass
    json.dump(cache,open(CACHE,"w"),indent=1)
