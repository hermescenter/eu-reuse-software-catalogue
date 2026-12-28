"""Second look before anyone is told that a licence is missing (#45). No LLM, no clones, nothing kept but the finding.

For every repository whose top level has no licence file (root_files.py) and whose licence no source gives, read:
  - licence files anywhere in the first 100 entries of the tree (GitLab, recursive) or in usual folders (GitHub)
  - the README and the package manifests: a licence field, or a licence named in the text
Only the file name and the licence term are recorded, never the text. `result`: found | none | not-readable.
`none` means: not in the top level, README or manifests. It is the only case a page may call "no licence found".
Same rules as root_files.py: >= 5 s per host, Retry-After, resumable. Usage: licence_check.py github|other [--max-hours H]
"""
import collections, concurrent.futures as cf, datetime, json, os, re, subprocess, sys, threading, time, urllib.parse
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from root_files import FORGEJO, LIC, STOP, UA, Host
import urllib.request
OUT = os.path.join(HERE, "licence-check.jsonl"); _lock = threading.Lock()
README = ["README.md", "readme.md", "Readme.md", "README.rst", "README.txt", "README", "README.adoc"]
MANIFEST = ["package.json", "composer.json", "pom.xml", "setup.py", "setup.cfg", "pyproject.toml", "Cargo.toml", "DESCRIPTION", "publiccode.yml", "codemeta.json"]
FOLDERS = ["LICENSES", "docs", "doc", "legal", ".github"]
TERM = re.compile(r"\b(EUPL|AGPL|LGPL|GPL|GNU (?:Affero |Lesser )?General Public Licen[cs]e|Apache[- ]Licen[cs]e|Apache[- ]2(?:\.0)?|MIT Licen[cs]e|BSD[- ][23]|BSD Licen[cs]e|MPL|"
                  r"Mozilla Public Licen[cs]e|CeCILL|ISC Licen[cs]e|CC0|CC[- ]BY(?:-[A-Z]+)*|Creative Commons|European Union Public Licen[cs]e|Etalab|Licence Ouverte|Unlicense|public domain|EPL|"
                  r"(?:licen[cs]ed?|licenza|licencia|lizenz) (?:under|is|sous|unter|:)? ?(?:the )?MIT)\b", re.I)
FIELD = re.compile(r"""(?im)^\s*["']?licen[cs]es?["']?\s*[:=]\s*[{\["']*\s*([A-Za-z0-9][A-Za-z0-9 .+-]{1,60})|<licenses?>[\s\S]{0,200}?<name>\s*([^<]{2,60})""")
NO = re.compile(r"^(unlicensed|none|proprietary|todo|tbd|see |file|text|what license)", re.I)

def term(name, text):
    if name in MANIFEST:
        m = FIELD.search(text); v = (m.group(1) or m.group(2) or "").strip() if m else ""
        return v if v and not NO.match(v) else None
    m = TERM.search(text)
    return m.group(1)[:60] if m else None

def save(k, result, where=None, what=None):
    with _lock, open(OUT, "a", encoding="utf-8") as f:
        f.write(json.dumps({"key": k, "checked": datetime.date.today().isoformat(), "result": result, "file": where, "licence": what}, ensure_ascii=False) + "\n")

def raw(H, path):
    time.sleep(max(0, 5 - (time.time() - H.last)))
    try:
        with urllib.request.urlopen(urllib.request.Request("https://" + H.h + path, headers={"User-Agent": UA}), timeout=40) as r: return r.read(300_000).decode("utf-8", "replace")
    except Exception as e: return "" if getattr(e, "code", None) == 404 else None
    finally: H.last = time.time()

def forge(h, keys):
    H, bad = Host(h), 0
    for n, k in enumerate(keys):
        if time.time() > STOP: return h, n, "time limit"
        path = k.split("/", 1)[1]; q = urllib.parse.quote(path, safe=""); fj = h in FORGEJO
        st, d = H.get("/api/v1/repos/%s/contents" % urllib.parse.quote(path) if fj else "/api/v4/projects/%s/repository/tree?per_page=100" % q)
        if st != 200 or not isinstance(d, list):
            save(k, "not-readable"); bad += 1
            if bad >= 5: return h, n, "stopped after 5 failures in a row (last: %s)" % st
            continue
        bad = 0; names = [x["name"] for x in d]; hit = None; whole = True
        dirs = [x for x in names if x in FOLDERS]
        if dirs and not fj:
            for sub in dirs[:2]:
                s2, e = H.get("/api/v4/projects/%s/repository/tree?per_page=100&path=%s" % (q, urllib.parse.quote(sub)))
                f = next((x["name"] for x in e or [] if LIC.match(x["name"]) or sub == "LICENSES"), None) if s2 == 200 else None
                if f: hit = (sub + "/" + f, f if sub == "LICENSES" else "licence file"); break
        for f in [x for x in names if x in README][:1] + [x for x in names if x in MANIFEST][:3]:
            if hit: break
            fq = urllib.parse.quote(f, safe="")
            t = raw(H, "/api/v1/repos/%s/raw/%s" % (urllib.parse.quote(path), fq) if fj else "/api/v4/projects/%s/repository/files/%s/raw?ref=HEAD" % (q, fq))
            if t is None: whole = False; continue
            v = term(f, t)
            if v: hit = (f, v)
        save(k, "found", *hit) if hit else save(k, "none" if whole else "not-readable")
    return h, len(keys), "done"

def github(keys):
    F = README + MANIFEST; bad = 0
    blobs = " ".join('f%d:object(expression:"HEAD:%s"){... on Blob{text}}' % (i, f) for i, f in enumerate(F))
    trees = " ".join('d%d:object(expression:"HEAD:%s"){... on Tree{entries{name}}}' % (i, f) for i, f in enumerate(FOLDERS))
    for i in range(0, len(keys), 6):
        if time.time() > STOP: break
        ch = keys[i:i + 6]; t0 = time.time()
        q = "query{" + " ".join("r%d:repository(owner:%s,name:%s){%s %s}" % (j, *(json.dumps(x) for x in k.split("/")[1:3]), blobs, trees) for j, k in enumerate(ch)) + "}"
        p = subprocess.run(["gh", "api", "graphql", "-f", "query=" + q], capture_output=True, text=True, timeout=180)
        try: d = json.loads(p.stdout).get("data")
        except ValueError: d = None
        if not d:
            bad += 1; print("FAILED", i, p.stderr[:200], flush=True)
            if bad >= 3: sys.exit("three failures in a row, stopping")
            time.sleep(300); continue
        bad = 0
        for j, k in enumerate(ch):
            r = d.get("r%d" % j)
            if not r: save(k, "not-readable"); continue
            hit = None
            for x, sub in enumerate(FOLDERS):
                f = next((e["name"] for e in (r.get("d%d" % x) or {}).get("entries") or [] if LIC.match(e["name"]) or sub == "LICENSES"), None)
                if f: hit = (sub + "/" + f, f if sub == "LICENSES" else "licence file"); break
            for x, f in enumerate(F):
                if hit: break
                v = term(f, (r.get("f%d" % x) or {}).get("text") or "")
                if v: hit = (f, v)
            save(k, "found", *hit) if hit else save(k, "none")
        time.sleep(max(0, 6 - (time.time() - t0)))

def main():
    rd = lambda p: [json.loads(l) for l in open(os.path.join(HERE, p), encoding="utf-8")] if os.path.exists(os.path.join(HERE, p)) else []
    done = {x["key"] for x in rd("licence-check.jsonl")}
    lic = {re.sub(r"^https?://", "", r["upstream_repo"]).rstrip("/").removesuffix(".git") for r in rd("software.jsonl") if r.get("upstream_repo") and r.get("licence_spdx")}
    by = collections.defaultdict(list)
    for k, x in {x["key"]: x for x in rd("root-files.jsonl")}.items():
        if x["status"] == "ok" and not x.get("licence_file") and not x.get("licence_key") and k not in done and k not in lic: by[k.split("/")[0].lower()].append(k)
    print({h: len(v) for h, v in sorted(by.items(), key=lambda z: -len(z[1]))[:12]}, flush=True)
    if sys.argv[1] == "github": github(by["github.com"]); print("done", flush=True); return
    by.pop("github.com", None)
    if by:
        with cf.ThreadPoolExecutor(len(by)) as ex:
            for f in cf.as_completed([ex.submit(forge, h, ks) for h, ks in by.items()]): print(*f.result(), flush=True)

if __name__ == "__main__": main()
