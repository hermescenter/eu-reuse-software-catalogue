#!/usr/bin/env python3
"""LLM classification of software records without a functional category (#25).

Reads mapping/software/software.jsonl (+ listing descriptions) and the shared taxonomy; batches of 40 records go to
`claude -p` with a JSON schema. Only category ids that exist in taxonomy.json are kept (checked in code).
Output (resumable): mapping/taxonomy/llm-classification.jsonl  {sw_id, kind, categories, model, date}.
build_software.py uses it only where no catalogue gives a category (taxonomy_source "llm").
Run: python3 mapping/taxonomy/classify.py [--limit N] [--batch 40]
"""
import argparse, glob, json, os, re, subprocess, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SW = os.path.join(ROOT, "mapping", "software")
OUT = os.path.join(HERE, "llm-classification.jsonl")
CWD = os.path.expanduser("~/.cache/eu-reuse-claude-cwd")     # empty dir: claude -p in a huge dir eats RAM
MODEL = os.environ.get("CLASSIFY_MODEL", "claude-sonnet-5-5")
KINDS = ["end_user_application", "platform_or_service", "component_or_library", "infrastructure_or_config", "website_or_content",
         "documentation_or_guidelines", "data_or_standard", "template_or_example", "other"]
TODAY = time.strftime("%Y-%m-%d")


def taxonomy():
    t = json.load(open(os.path.join(HERE, "taxonomy.json"), encoding="utf-8"))
    cats = {}
    for d in t["domains"]:
        for c in d.get("categories", []):
            cats[c["id"]] = f'{c["label"]}: {c.get("definition", "")[:160]}'
    return cats


def descriptions():
    """First description per listing id (English preferred), from the latest listing files."""
    out = {}
    for f in glob.glob(os.path.join(SW, "listings-*.jsonl")):
        for line in open(f, encoding="utf-8"):
            l = json.loads(line)
            d = l.get("description_as_listed") or {}
            if isinstance(d, dict) and d:
                txt = d.get("en") or next(iter(d.values()))
                if txt: out[l["listing_id"]] = re.sub(r"\s+", " ", str(txt))[:300]
    return out


def ask(cats, batch):
    schema = {"type": "object", "additionalProperties": False, "required": ["items"],
              "properties": {"items": {"type": "array", "items": {"type": "object", "additionalProperties": False,
                             "required": ["id", "kind", "categories"],
                             "properties": {"id": {"type": "string"}, "kind": {"type": "string", "enum": KINDS},
                                            "categories": {"type": "array", "maxItems": 3, "items": {"type": "string"}}}}}}}
    prompt = ("Classify software published by European public administrations. For each record give its kind and 0-3 functional "
              "categories from the list below (ids only). Use a category only if the name/description clearly fits its definition; "
              "libraries, configs, templates and websites often have no category (empty list). Answer for every id.\n\nCATEGORIES:\n"
              + "\n".join(f"{k} = {v}" for k, v in cats.items()) + "\n\nRECORDS:\n" + "\n".join(json.dumps(b, ensure_ascii=False) for b in batch))
    cmd = ["claude", "-p", "--output-format", "json", "--json-schema", json.dumps(schema), "--model", MODEL, "--tools", ""]
    for attempt in range(3):
        err = ""
        try:
            r = subprocess.run(cmd, input=prompt, capture_output=True, text=True, timeout=900, cwd=CWD)
            d = json.loads(r.stdout)
            if not d.get("is_error") and d.get("structured_output"):
                return d["structured_output"]["items"]
            err = str(d.get("result"))
        except Exception as ex:
            err = str(ex)
        time.sleep(600 if re.search(r"limit|quota|overloaded", err, re.I) else 30)
    return []


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--limit", type=int, default=0); ap.add_argument("--batch", type=int, default=40)
    a = ap.parse_args()
    os.makedirs(CWD, exist_ok=True)
    cats = taxonomy(); desc = descriptions()
    done = set()
    if os.path.exists(OUT):
        done = {json.loads(l)["sw_id"] for l in open(OUT, encoding="utf-8") if l.strip()}
    order = {"active": 0, "maintained-by-community": 1, "unmaintained": 2, "archived": 3}
    todo = []
    for line in open(os.path.join(SW, "software.jsonl"), encoding="utf-8"):
        s = json.loads(line)
        if s["taxonomy_categories"] or s["sw_id"] in done: continue
        todo.append(s)
    todo.sort(key=lambda s: (order.get(s["status"], 4), -(s.get("n_catalogues") or 0)))
    if a.limit: todo = todo[:a.limit]
    print(f"{len(todo)} records to classify with {MODEL}", flush=True)
    for i in range(0, len(todo), a.batch):
        chunk = todo[i:i + a.batch]
        batch = [{"id": str(j), "name": s["canonical_name"], "repo": s.get("upstream_repo"), "homepage": s.get("homepage"),
                  "description": next((desc[x] for x in s.get("listing_ids", []) if x in desc), ""),
                  "publisher": next((m.get("name") for m in s.get("maintainers") or [] if m.get("name")), None)}
                 for j, s in enumerate(chunk)]
        ans = {x["id"]: x for x in ask(cats, batch)}
        with open(OUT, "a", encoding="utf-8") as f:
            for j, s in enumerate(chunk):
                x = ans.get(str(j))
                if not x: continue
                ok = [c for c in x["categories"] if c in cats]
                f.write(json.dumps({"sw_id": s["sw_id"], "kind": x["kind"], "categories": ok,
                                    "rejected": [c for c in x["categories"] if c not in cats] or None, "model": MODEL, "date": TODAY}) + "\n")
        print(f"{time.strftime('%H:%M:%S')} {min(i + a.batch, len(todo))}/{len(todo)} ({len(ans)}/{len(chunk)} answered)", flush=True)


if __name__ == "__main__":
    main()
