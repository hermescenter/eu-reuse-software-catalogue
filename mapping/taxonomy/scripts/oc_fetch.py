import re,json,time,urllib.request,urllib.parse,sys,yaml
H={"User-Agent":"Mozilla/5.0 (research; opensource1st taxonomy)"}
def get(u):
    try: return urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=60).read().decode("utf-8","replace")
    except Exception as e: return "ERR "+str(e)
out=sys.argv[1]
slugs=[]
for p in range(1,51):
    t=get(f"https://software.opencode.de/de/verzeichnis?page={p}")
    for s in re.findall(r'href="/de/([a-z0-9-]+-([0-9]+))"',t):
        if s not in slugs: slugs.append(s)
    time.sleep(3)
print("slugs",len(slugs),flush=True)
res=[]
for slug,pid in slugs:
    meta=get(f"https://gitlab.opencode.de/api/v4/projects/{pid}")
    try: m=json.loads(meta)
    except Exception: m={}
    yml=None
    br=m.get("default_branch") or "main"
    for fn in ("publiccode.yml","publiccode.yaml"):
        r=get(f"https://gitlab.opencode.de/api/v4/projects/{pid}/repository/files/{fn}/raw?ref={urllib.parse.quote(br)}")
        if not r.startswith("ERR"):
            try: yml=yaml.safe_load(r)
            except Exception: yml={"_parse_error":True}
            break
        time.sleep(0.5)
    y=yml if isinstance(yml,dict) else {}
    res.append({"slug":slug,"project_id":int(pid),"path":m.get("path_with_namespace"),"namespace":(m.get("namespace") or {}).get("full_path"),
        "topics":m.get("topics"),"name":y.get("name") or m.get("name"),"categories":y.get("categories"),"softwareType":y.get("softwareType"),
        "maintenance":(y.get("maintenance") or {}).get("type") if isinstance(y.get("maintenance"),dict) else None,
        "isBasedOn":y.get("isBasedOn"),"has_publiccode":yml is not None,
        "url":"https://software.opencode.de/de/"+slug})
    time.sleep(0.7)
json.dump(res,open(out,"w"),ensure_ascii=False)
print("done",len(res))
