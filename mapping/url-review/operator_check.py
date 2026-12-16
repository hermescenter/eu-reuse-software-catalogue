#!/usr/bin/env python3
"""Automated operator check of forge organisations (#26): who runs github.com/<org>? No hand review.

For each organisation the URL review found but could not show to be run by a public body, read the GitHub
profile (name, description, website, location) and the organisation's own website (polite scraper of
review.py), then ask an LLM (claude -p, JSON schema) for the operator and its type. The answer is kept only
if its evidence quote is found in the profile or the fetched page (checked in code).
Output: mapping/data/operator-check.jsonl (one row per organisation; last row wins).
Run: python3 mapping/url-review/operator_check.py [org ...]
"""
import json, os, re, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import review as R

OUT = os.path.join(R.ROOT, "mapping", "data", "operator-check.jsonl")
TYPES = ["public_body", "inhouse_company", "association_of_public_bodies", "eu_institution", "university_or_research_public",
         "ngo_or_community", "private_company", "individual", "unknown"]
SCHEMA = {"type": "object", "additionalProperties": False, "required": ["operator", "operator_type", "evidence_quote", "reason"],
          "properties": {"operator": {"type": "string"}, "operator_type": {"type": "string", "enum": TYPES},
                         "evidence_quote": {"type": "string", "description": "verbatim from the material, max 30 words"},
                         "reason": {"type": "string", "description": "max 30 words"}}}
PROMPT = """Who runs this GitHub organisation? Answer ONLY from the material below (GitHub profile and the organisation's own website).
public_body: a government, ministry, agency, region, municipality or other public authority (or an official unit of one).
inhouse_company: a company owned by public bodies that works for them. association_of_public_bodies: an association whose members are public bodies.
university_or_research_public: a public university or public research institute. ngo_or_community: civic tech groups, volunteers, foundations, NGOs, even if they work on government data or are named after an institution.
A name that matches an institution is NOT enough: the material must show the institution itself runs it (official domain, official statement).
If the material does not show it, answer unknown. evidence_quote must be copied verbatim from the material."""


def ask(text):
    cmd = ["claude", "-p", "--output-format", "json", "--json-schema", json.dumps(SCHEMA), "--model", R.MODEL, "--tools", ""]
    for attempt in range(3):
        try:
            r = subprocess.run(cmd, input=text, capture_output=True, text=True, timeout=600, cwd=os.path.join(R.RAW, "_cwd"))
            d = json.loads(r.stdout)
            if not d.get("is_error") and d.get("structured_output"): return d["structured_output"]
        except Exception: pass
        time.sleep(30)
    return None


def main():
    os.makedirs(os.path.join(R.RAW, "_cwd"), exist_ok=True)
    orgs = sys.argv[1:]
    if not orgs:
        orgs = [l.strip() for l in open(os.path.join(R.HERE, "operator_check_orgs.txt")) if l.strip() and not l.startswith("#")]
    for org in orgs:
        p = subprocess.run(["gh", "api", f"orgs/{org}", "--jq", "{login,name,description,blog,location,is_verified}"], capture_output=True, text=True)
        prof = json.loads(p.stdout) if p.returncode == 0 else {"login": org}
        site = (prof.get("blog") or "").strip()
        if site and not site.startswith("http"): site = "https://" + site
        page = R.get_page(site) if site else {"status": "no website"}
        text = page.get("text") or ""
        material = "GITHUB PROFILE:\n" + json.dumps(prof, ensure_ascii=False) + f"\n\nWEBSITE {site} (status {page.get('status')}):\n" + text[:12000]
        a = ask(PROMPT + "\n\n────────\n\n" + material)
        row = {"org": org, "url": f"https://github.com/{org}", "website": site or None, "website_status": page.get("status"), "checked": R.TODAY, "model": R.MODEL}
        if a:
            ok = R.norm_txt(a["evidence_quote"])[:200] in R.norm_txt(material)
            row.update({**a, "quote_found": ok, "operator_type_checked": a["operator_type"] if ok else "unknown"})
        else:
            row.update({"operator_type_checked": "unknown", "reason": "LLM failed"})
        with open(OUT, "a", encoding="utf-8") as f: f.write(json.dumps(row, ensure_ascii=False) + "\n")
        print(org, row.get("operator_type_checked"), "|", row.get("operator"), "|", row.get("reason"), flush=True)


if __name__ == "__main__":
    main()
