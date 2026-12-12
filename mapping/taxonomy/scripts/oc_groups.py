import json,urllib.request,time,sys
H={"User-Agent":"Mozilla/5.0 (research; opensource1st taxonomy)"}
out={};p=1
while True:
    u=f"https://gitlab.opencode.de/api/v4/groups?top_level_only=true&per_page=100&page={p}"
    r=urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=60)
    d=json.load(r); tp=r.headers.get("x-total-pages")
    for g in d: out[g["path"]]={"kind":"group","name":g["name"],"full_path":g["full_path"]}
    print(p,tp,len(out),flush=True)
    if not d or (tp and p>=int(tp)): break
    p+=1; time.sleep(3)
json.dump(out,open(sys.argv[1],"w"),ensure_ascii=False)
