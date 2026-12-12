import json, subprocess, time, urllib.parse, seeds
res = {}
for cc, s in seeds.S.items():
    for lvl in ("national","regions","cities","inhouse"):
        for n in s[lvl]:
            base = n.split("(")[0].strip()
            q = base + (" " + {"DE":"Stadt","AT":"Stadt","NL":"gemeente","BE":"","LU":"ville","FR":"ville"}[cc] if lvl=="cities" else "")
            r = subprocess.run(["gh","api","-X","GET","search/users","-f",f"q={q} type:org","-f","per_page=4"],capture_output=True,text=True)
            try: items = json.loads(r.stdout)["items"]
            except Exception: items = []; print("ERR", n, r.stderr[:80])
            out=[]
            for it in items[:4]:
                d = subprocess.run(["gh","api",f"orgs/{it['login']}"],capture_output=True,text=True)
                try: o=json.loads(d.stdout)
                except Exception: continue
                out.append({k:o.get(k) for k in("login","name","description","blog","location","public_repos","html_url")})
            res[f"{cc}|{lvl}|{n}"]=out
            time.sleep(2.2)
    json.dump(res,open("gh-candidates.json","w"),ensure_ascii=False,indent=1)
