import json,time,urllib.request,urllib.parse,urllib.error,sys,yaml
H={"User-Agent":"Mozilla/5.0 (research; opensource1st taxonomy)"}
def get(u):
    for a in range(6):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=60).read().decode("utf-8","replace")
        except urllib.error.HTTPError as e:
            if e.code==429: time.sleep(30*(a+1)); continue
            return "ERR %d"%e.code
        except Exception as e: return "ERR "+str(e)
    return "ERR 429"
d=json.load(open(sys.argv[1]))
for x in d:
    if x["path"]: continue
    pid=x["project_id"]
    meta=get(f"https://gitlab.opencode.de/api/v4/projects/{pid}"); time.sleep(2.5)
    try: m=json.loads(meta)
    except Exception: m={}; x["meta_error"]=meta[:40]
    yml=None; br=m.get("default_branch") or "main"
    if m:
        for fn in ("publiccode.yml","publiccode.yaml"):
            r=get(f"https://gitlab.opencode.de/api/v4/projects/{pid}/repository/files/{fn}/raw?ref={urllib.parse.quote(br)}"); time.sleep(2.5)
            if not r.startswith("ERR"):
                try: yml=yaml.safe_load(r)
                except Exception: yml={"_parse_error":True}
                break
    y=yml if isinstance(yml,dict) else {}
    x.update({"path":m.get("path_with_namespace"),"namespace":(m.get("namespace") or {}).get("full_path"),"topics":m.get("topics"),
      "name":y.get("name") or m.get("name") or x["name"],"categories":y.get("categories"),"softwareType":y.get("softwareType"),
      "maintenance":(y.get("maintenance") or {}).get("type") if isinstance(y.get("maintenance"),dict) else None,
      "isBasedOn":y.get("isBasedOn"),"has_publiccode":yml is not None})
    print(pid, x["path"], x["has_publiccode"], flush=True)
json.dump(d,open(sys.argv[1],"w"),ensure_ascii=False)
print("done")
