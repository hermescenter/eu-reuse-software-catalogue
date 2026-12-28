"""Fill in the messages to in-house IT companies (#43). Sends nothing.

Reads the texts of one language (<lang>.md) and the addresses kept outside git; writes the filled messages to
~/outreach-private/ (chmod 600). Usage: python3 prepare.py it IT 10
"""
import collections, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); PRIV = os.path.expanduser("~/outreach-private")
jl = lambda p: [json.loads(l) for l in open(p, encoding="utf-8")]
lang, cc, n = sys.argv[1], sys.argv[2], int(sys.argv[3])
T = {k: (s.group(1), s.group(2).strip()) for k in "AB" for s in [re.search(r"## %s\n\nOggetto: ([^\n]+)\n\n(.+?)(?=\n## |\Z)" % k, open(os.path.join(HERE, lang + ".md"), encoding="utf-8").read(), re.S)]}
B = jl(os.path.join(ROOT, "mapping/data/cost-sharing-bodies.jsonl")); A = {a["id"]: a for a in jl(PRIV + "/in-house-addresses.jsonl") if a["status"] == "found"}
of = collections.defaultdict(set)
for x in jl(os.path.join(ROOT, "mapping/software/software-publishers.jsonl")):
    for p in x["publishers"]: of[p["id"]].add(x["sw_id"])
S = {r["sw_id"]: r for r in jl(os.path.join(ROOT, "mapping/software/software.jsonl"))}
PEC = re.compile(r"@(.*\.)?(pec|cert|legalmail|postacert)\b", re.I)   # certified mailboxes often refuse ordinary e-mail
for a in A.values(): a["addresses"] = [x for x in a["addresses"] if not PEC.search(x["address"])]
A = {i: a for i, a in A.items() if a["addresses"]}
todo = [b for b in B if b["country"] == cc and b["id"] in A]; known = [b for b in todo if b.get("forges")]; new = [b for b in todo if not b.get("forges")]
pick = known[:n // 2] + new[:n - len(known[:n // 2])]
out = []
for i, b in enumerate(pick, 1):
    k = "B" if b.get("forges") else "A"; ids = of.get(b["id"], ())
    top = [S[s]["canonical_name"] for s in sorted((x for x in ids if len(S[x]["canonical_name"]) > 3), key=lambda s: (-S[s]["n_catalogues"], S[s]["canonical_name"].lower()))[:3]]
    found = "\nCi risultano %d software%s.\n" % (len(ids), (", fra cui " + ", ".join(top)) if len(ids) > 3 else ": " + ", ".join(top)) if len(ids) > 1 else ""
    body = T[k][1].format(name=re.split(r"\s+[-–]\s+", b["name"])[0], total=len(B), forges="\n".join(b.get("forges") or []), found=found, page="https://eureuse.eu/en/in-house/#" + cc.lower(), signature="[firma da decidere]").replace("..\n", ".\n")
    a = A[b["id"]]["addresses"]
    out.append("## %d. %s\n\nA: %s (trovato su %s)\nOggetto: %s\n\n%s\n" % (i, b["name"], a[0]["address"], a[0]["found_on"], T[k][0], body))
p = "%s/messaggi-%s.md" % (PRIV, lang); fd = os.open(p, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
with os.fdopen(fd, "w", encoding="utf-8") as f: f.write("# Primi %d messaggi, da approvare. Nessuno è stato inviato.\n\n" % len(out) + "\n---\n\n".join(out))
print(p, len(out))
