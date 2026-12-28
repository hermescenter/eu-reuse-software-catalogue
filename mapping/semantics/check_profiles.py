#!/usr/bin/env python3
"""Code check of the functional profiles (#34, phase 1 pilot; same rule as url-review, #21).

Reads mapping/semantics/raw/*.json (each a list of profiles, or {"profiles": [...]}) written by the
profiling agents and the source text each agent saved in mapping/semantics/raw/sources/<sw_id>.txt.

A statement (one_line, description, each function, user, domain, deployment, integration) is kept
only if
  1. it matches profile.schema.json,
  2. its quote occurs, whitespace-normalised, in the saved source text - in the section of the
     URL it cites when the file is split with `=== SOURCE <url> ===` lines,
  3. it holds no e-mail address or phone number (rule 3),
  4. length limits hold (one line <= 150 characters; description <= 120 words),
  5. a taxonomy_category, when given, exists in mapping/taxonomy/taxonomy.json (otherwise only
     the category is removed).
Dropped statements are counted with their reason. A profile is accepted when its one_line and at
least one function survive and its sw_id is a known software record; fewer than 3 functions marks
it `thin`. `source_hash` is computed here from the saved text, never taken from the model.

Writes profiles-pilot.jsonl and profiles-pilot-summary.json. No network, no LLM.
Usage: python3 mapping/semantics/check_profiles.py [--raw DIR] [--out-prefix profiles-pilot]
"""
import argparse, collections, datetime, glob, hashlib, json, os, re, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
SCHEMA = json.load(open(os.path.join(HERE, "profile.schema.json"), encoding="utf-8"))
ST = SCHEMA["$defs"]["statement"]["properties"]
SINGLE = ["one_line", "description", "deployment"]
LISTS = ["functions", "intended_users", "public_service_domain", "integrations_standards"]
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
PHONE = re.compile(r"(?<![\w/.-])(?:\+|00|\(0|0)\d[\d ()./-]{6,}\d(?![\w/-])")

def has_personal(v):
    """E-mail address, or a phone-like run (international or leading-zero form, 9+ digits, not a date)."""
    if EMAIL.search(v): return True
    return any(len(re.sub(r"\D", "", m.group())) >= 9 and not re.match(r"^\d{4}-\d{2}-\d{2}", m.group())
               for m in PHONE.finditer(v))
MARK = re.compile(r"^=== SOURCE (\S+) ===\s*$", re.M)
TRANS = str.maketrans({"‘": "'", "’": "'", "“": '"', "”": '"', "«": '"', "»": '"',
                       "–": "-", "—": "-", " ": " ", "­": None, "​": None})

def norm(s):
    """Whitespace-normalised form used to look a quote up: NFKC, typographic quotes and dashes
    unified, runs of whitespace collapsed. Case and words are untouched."""
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", s).translate(TRANS)).strip()

def norm_url(u):
    return re.sub(r"^https?://(www\.)?", "", (u or "").strip()).rstrip("/").lower()

def load_source(raw_dir, sw_id):
    p = os.path.join(raw_dir, "sources", sw_id + ".txt")
    if not os.path.isfile(p): return None
    data = open(p, "rb").read()
    text = data.decode("utf-8", "replace")
    sections, parts = {}, MARK.split(text)
    # parts = [preamble, url1, body1, url2, body2, ...]
    for i in range(1, len(parts) - 1, 2):
        k = norm_url(parts[i]); sections[k] = sections.get(k, "") + " " + norm(parts[i + 1])
    return {"hash": "sha256:" + hashlib.sha256(data).hexdigest(), "all": norm(MARK.sub(" ", text)),
            "sections": sections, "chars": len(text)}

def statement_error(st, field, src, source_urls, categories):
    """Reason the statement is dropped, or None. May remove an unknown taxonomy_category in place."""
    if not isinstance(st, dict): return "schema:not-an-object"
    for k in ("text", "quote", "url"):
        if not isinstance(st.get(k), str) or not st[k].strip(): return "schema:missing-" + k
    if "text_en" in st and not isinstance(st["text_en"], str): return "schema:text_en"
    for k in ("text", "text_en", "quote"):
        v = st.get(k)
        if v is None: continue
        if len(v) > ST[k]["maxLength"]: return "schema:%s-too-long" % k
        if len(v.strip()) < ST[k]["minLength"]: return "schema:%s-too-short" % k
        if has_personal(v): return "personal-data"
    if not re.match(r"^https?://", st["url"]): return "schema:url"
    if norm_url(st["url"]) not in source_urls: return "url-not-in-sources"
    if field == "one_line" and max(len(st["text"]), len(st.get("text_en") or "")) > 150: return "one-line-over-150"
    if field == "description" and max(len(st["text"].split()), len((st.get("text_en") or "").split())) > 120:
        return "description-over-120-words"
    if field == "deployment" and st.get("type") not in SCHEMA["properties"]["deployment"]["properties"]["type"]["enum"]:
        return "schema:deployment-type"
    q = norm(st["quote"])
    if len(q) < ST["quote"]["minLength"]: return "schema:quote-too-short"
    sec = src["sections"].get(norm_url(st["url"])) if src["sections"] else src["all"]
    if sec is None: return "quote-url-has-no-saved-text"
    if q not in sec:
        return "quote-in-other-source" if q in src["all"] else "quote-not-found"
    if "taxonomy_category" in st and st["taxonomy_category"] not in categories:
        st["_bad_category"] = st.pop("taxonomy_category")
    return None

def clean(st, field, lang):
    keep = ["text", "text_en", "quote", "url"] + (["type"] if field == "deployment" else []) + \
           (["taxonomy_category"] if field == "public_service_domain" else [])
    out = {k: (st[k].strip() if isinstance(st[k], str) else st[k]) for k in keep if k in st}
    if "text_en" not in out and lang.split("-")[0] == "en": out["text_en"] = out["text"]
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default=os.path.join(HERE, "raw"))
    ap.add_argument("--out-prefix", default=os.path.join(HERE, "profiles-pilot"))
    a = ap.parse_args()
    tax = json.load(open(os.path.join(HERE, "..", "taxonomy", "taxonomy.json"), encoding="utf-8"))
    categories = {c["id"] for d in tax["domains"] for c in d["categories"]}
    known = set()
    for line in open(os.path.join(HERE, "..", "software", "software.jsonl"), encoding="utf-8"):
        known.add(line[11:26] if line.startswith('{"sw_id": "') else json.loads(line)["sw_id"])
    top = SCHEMA["properties"]
    S = {"files": 0, "unreadable_files": [], "profiles_in": 0, "accepted": 0, "thin": 0,
         "rejected_profiles": collections.Counter(), "statements_in": collections.Counter(),
         "statements_kept": collections.Counter(), "dropped_by_reason": collections.Counter(),
         "dropped_by_field": collections.Counter(), "bad_taxonomy_category": 0, "missing_text_en": 0,
         "by_source_language": collections.Counter(), "by_model": collections.Counter()}
    rejected, out, seen = [], [], set()
    for f in sorted(glob.glob(os.path.join(a.raw, "*.json"))):
        S["files"] += 1
        try:
            data = json.load(open(f, encoding="utf-8"))
        except Exception as e:
            S["unreadable_files"].append({"file": os.path.basename(f), "error": str(e)[:120]}); continue
        if isinstance(data, dict): data = data.get("profiles", [])
        if not isinstance(data, list):
            S["unreadable_files"].append({"file": os.path.basename(f), "error": "not a list"}); continue
        for p in data:
            S["profiles_in"] += 1
            sw = p.get("sw_id") if isinstance(p, dict) else None
            def rej(reason):
                S["rejected_profiles"][reason] += 1
                rejected.append({"sw_id": sw, "file": os.path.basename(f), "reason": reason})
            if not isinstance(sw, str) or not re.match(top["sw_id"]["pattern"], sw): rej("schema:sw_id"); continue
            if sw not in known: rej("unknown-sw_id"); continue
            if sw in seen: rej("duplicate"); continue
            lang = p.get("source_language")
            if not isinstance(lang, str) or not re.match(top["source_language"]["pattern"], lang): rej("schema:source_language"); continue
            if not all(isinstance(p.get(k), str) and p[k] for k in ("model", "method")) or \
               not re.match(top["date"]["pattern"], str(p.get("date"))): rej("schema:model-date-method"); continue
            srcs = [s for s in (p.get("sources") or []) if isinstance(s, dict) and re.match(r"^https?://", str(s.get("url")))
                    and s.get("kind") in top["sources"]["items"]["properties"]["kind"]["enum"]]
            if not srcs: rej("schema:sources"); continue
            src = load_source(a.raw, sw)
            if src is None: rej("no-saved-source-text"); continue
            source_urls = {norm_url(s["url"]) for s in srcs}
            rec = {"sw_id": sw, "name": str(p.get("name") or "")[:200], "source_language": lang, "tier": p.get("tier", 1),
                   "sources": [{k: s[k] for k in ("kind", "url", "retrieved") if k in s} for s in srcs[:6]]}
            dropped = []
            def run(field, st, idx=None):
                S["statements_in"][field] += 1
                err = statement_error(st, field, src, source_urls, categories)
                if err:
                    S["dropped_by_reason"][err] += 1; S["dropped_by_field"][field] += 1
                    dropped.append({"field": field if idx is None else "%s[%d]" % (field, idx), "reason": err}); return None
                if st.pop("_bad_category", None):
                    S["bad_taxonomy_category"] += 1
                    dropped.append({"field": "%s[%s].taxonomy_category" % (field, idx), "reason": "unknown-taxonomy-category"})
                c = clean(st, field, lang)
                if "text_en" not in c: S["missing_text_en"] += 1
                S["statements_kept"][field] += 1
                return c
            for field in SINGLE:
                if p.get(field) is not None:
                    c = run(field, p[field])
                    if c: rec[field] = c
            for field in LISTS:
                items = p.get(field) or []
                if not isinstance(items, list): items = [items]
                kept = [c for c in (run(field, st, i) for i, st in enumerate(items[:top[field]["maxItems"]])) if c]
                if kept or field == "functions": rec[field] = kept
            if "one_line" not in rec: rej("one_line-not-supported"); continue
            if not rec["functions"]: rej("no-function-supported"); continue
            rec["thin"] = len(rec["functions"]) < 3
            rec.update(model=p["model"], date=p["date"], method=p["method"], source_hash=src["hash"],
                       check={"checked": datetime.date.today().isoformat(), "source_chars": src["chars"],
                              "kept": sum(1 for k in SINGLE if k in rec) + sum(len(rec.get(k, [])) for k in LISTS),
                              "dropped": dropped})
            seen.add(sw); out.append(rec)
            S["accepted"] += 1; S["thin"] += rec["thin"]
            S["by_source_language"][lang] += 1; S["by_model"][p["model"]] += 1
    out.sort(key=lambda r: r["sw_id"])
    with open(a.out_prefix + ".jsonl", "w", encoding="utf-8") as fo:
        for r in out: fo.write(json.dumps(r, ensure_ascii=False) + "\n")
    tin, tk = sum(S["statements_in"].values()), sum(S["statements_kept"].values())
    S.update(statements_in_total=tin, statements_kept_total=tk,
             share_statements_kept=round(tk / tin, 4) if tin else None,
             rejected=sorted(rejected, key=lambda r: (str(r["sw_id"]), r["reason"])),
             generated=datetime.date.today().isoformat(), issue="#34",
             rule="a statement is kept only if its quote occurs (whitespace-normalised) in the saved source text of the URL it cites")
    for k, v in list(S.items()):
        if isinstance(v, collections.Counter): S[k] = dict(sorted(v.items()))
    json.dump(S, open(a.out_prefix + "-summary.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps({k: S[k] for k in ("files", "profiles_in", "accepted", "thin", "rejected_profiles",
                                        "statements_in_total", "statements_kept_total", "share_statements_kept",
                                        "dropped_by_reason")}, indent=1))

if __name__ == "__main__":
    main()
