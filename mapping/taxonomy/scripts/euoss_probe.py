import json,re,time,urllib.request,unicodedata,sys
names=json.load(open(sys.argv[1])); out={}
def slug(n):
    n=unicodedata.normalize("NFKD",n).encode("ascii","ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+","-",n).strip("-")
for n in names:
    for s in dict.fromkeys([slug(n), slug(n)+"-0"]):
        u="https://interoperable-europe.ec.europa.eu/eu-oss-catalogue/solutions/"+s
        try:
            r=urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0"}),timeout=40); h=r.read().decode("utf-8","replace")
            ti=re.search(r"<title>(.*?)</title>",h,re.S)
            out[n]={"url":u,"title":ti.group(1).strip() if ti else None}; print(n,u,out[n]["title"],flush=True); break
        except Exception as e: pass
        time.sleep(2)
json.dump(out,open(sys.argv[2],"w"),ensure_ascii=False,indent=1)
print("done",len(out))
