"""Merge the country leads that a second LLM pass verified into the discovery data (#36).

No LLM, no network. Reads <dir>/<CC>.json ({verified, rejected, already_known, checked, model}) and writes:
  leads-<checked>-<CC>.jsonl   verified leads, in the README schema plus the verifier's evidence
  rejected.jsonl               refused leads with the reason (AGENTS.md rule 2)
  runs.jsonl, rotation.json    yield and last run of the country
A lead needs an http(s) URL, a quote and a claim, otherwise it goes to rejected.jsonl. A lead with an e-mail
address or a URL already in an earlier leads file is refused too. Rerunning replaces the same country and date.
Usage: python3 merge_verified.py <dir>
"""
import collections, glob, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
THEMES = {"catalogues", "forges", "bodies", "reuse", "software"}
KIND = {"forge-org": "forges", "forge": "forges", "catalogue": "catalogues", "body": "bodies", "reuse": "reuse", "reuse-evidence": "reuse", "software": "software"}
MODEL = {"opus": "claude-opus-5-5"}
MAIL = re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)*\.[a-z]{2,}", re.I)
norm = lambda u: re.sub(r"^https?://(www\.)?", "", (u or "").strip().lower()).rstrip("/")

def rows(p):
    return [json.loads(l) for l in open(p)] if os.path.exists(p) else []

def write(p, rr):
    with open(p, "w") as f:
        for r in rr: f.write(json.dumps(r, ensure_ascii=False) + "\n")

def main(src):
    rejected, runs = rows(os.path.join(HERE, "rejected.jsonl")), rows(os.path.join(HERE, "runs.jsonl"))
    rotation = json.load(open(os.path.join(HERE, "rotation.json")))
    for p in sorted(glob.glob(os.path.join(src, "??.json")) + glob.glob(os.path.join(src, "EU*.json"))):
        d = json.load(open(p)); cc, day = d["country"], d["checked"]
        out = os.path.join(HERE, "leads-%s-%s.jsonl" % (day, cc))
        seen = {norm(x["url"]) for f in glob.glob(os.path.join(HERE, "leads-*.jsonl")) if f != out for x in rows(f)}
        model = MODEL.get(d.get("model"), d.get("model"))
        good, bad = [], [{"country": cc, "url": x.get("url"), "why": x.get("why") or x.get("reason"), "date": day, "model": model} for x in d.get("rejected", [])]
        for x in d["verified"]:
            theme = x.get("theme") if x.get("theme") in THEMES else KIND.get(x.get("kind"))
            claim = x.get("claim") or x.get("what")
            why = None
            if not re.match(r"https?://", x.get("url") or ""): why = "no URL"
            elif not (x.get("quote") and claim): why = "no quote or claim"
            elif not theme: why = "unknown theme: %s" % x.get("kind")
            elif MAIL.search(json.dumps(x, ensure_ascii=False)): why = "contains an e-mail address"
            elif norm(x["url"]) in seen: why = "already in an earlier leads file"
            if why: bad.append({"country": cc, "url": x.get("url"), "why": why, "date": day, "model": "merge_verified.py"}); continue
            seen.add(norm(x["url"]))
            row = {"url": x["url"], "theme": theme, "country": cc, "claim": claim, "quote": x["quote"],
                   "how_found": x.get("how_found"), "already_known": False, "owner_body": x.get("owner_body"),
                   "level": x.get("level"), "repos_or_entries": x.get("repos_or_entries"),
                   "evidence_url": x.get("evidence_url"), "verifier_evidence_url": x.get("verifier_evidence_url"),
                   "verifier_quote": x.get("verifier_quote"), "verifier_note": x.get("verifier_note"),
                   "model": MODEL.get(x.get("model"), x.get("model")) or model, "date": x.get("date") or day, "verified": day}
            good.append({k: v for k, v in row.items() if v is not None})
        write(out, good)
        rejected = [r for r in rejected if (r["country"], r["date"]) != (cc, day)] + bad
        themes = dict(collections.Counter(r["theme"] for r in good))
        runs = [r for r in runs if not (r["country"] == cc and r["date"] == day and r.get("method") == "search + second-pass verification")]
        runs.append({"date": day, "country": cc, "leads": len(d["verified"]) + len(d.get("rejected", [])) + len(d.get("already_known", [])),
                     "verified_leads": len(good), "rejected": len(bad), "already_known": len(d.get("already_known", [])), "themes": themes,
                     "method": "search + second-pass verification", "model": model,
                     "notes": "One agent searched, a second one reopened every page and tried to refute it. Not yet harvested or read by the URL review."})
        for e in rotation["entries"]:
            if e["country"] == cc: e["last_run"] = max(e.get("last_run") or "", day)
        print(cc, "verified", len(good), "rejected", len(bad), "known", len(d.get("already_known", [])), themes)
    write(os.path.join(HERE, "rejected.jsonl"), rejected); write(os.path.join(HERE, "runs.jsonl"), runs)
    with open(os.path.join(HERE, "rotation.json"), "w") as f: f.write(json.dumps(rotation, ensure_ascii=False, indent=1) + "\n")

if __name__ == "__main__": main(sys.argv[1])
