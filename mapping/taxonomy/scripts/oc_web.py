import re,html,json,time,urllib.request,sys
H={"User-Agent":"Mozilla/5.0"}
def get(u):
    for a in range(3):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=60).read().decode("utf-8","replace")
        except Exception as e: err=str(e); time.sleep(10)
    return "ERR "+err
pcs=re.findall(r"^- ([a-z-]+)",open(sys.argv[3]).read(),re.M)
import os
facet={}
for c in ([] if os.path.exists(sys.argv[2]) else pcs):
    t=get("https://software.opencode.de/de/verzeichnis?categories=categories-"+c)
    t2=re.sub(r'<script.*?</script>|<style.*?</style>','',t,flags=re.S); s=re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>',' | ',t2))); s=re.sub(r'(\| )+','| ',s)
    m=re.search(r'\| (\d+) \| Suchergebnisse',s); facet[c]=int(m.group(1)) if m else None
    print(c,facet[c],flush=True); time.sleep(3)
if facet: json.dump(facet,open(sys.argv[2],"w"))
d=json.load(open(sys.argv[1]))
for x in d:
    if x["path"]: continue
    t=get("https://software.opencode.de/de/"+x["slug"])
    cats=re.findall(r'href="/de/verzeichnis\?search=&amp;categories=categories-([a-z-]+)"',t)
    m=re.findall(r'href="(https://gitlab\.opencode\.de/[^"]+)"',t)
    gl=m[0] if m else None
    x["categories_web"]=sorted(set(cats)) or None
    x["gitlab_url_web"]=gl
    if gl: x["namespace"]="/".join(gl.split("gitlab.opencode.de/")[1].split("/")[:-1])
    print(x["slug"],x["categories_web"],gl,flush=True); time.sleep(3)
json.dump(d,open(sys.argv[1],"w"),ensure_ascii=False)
print("done")
