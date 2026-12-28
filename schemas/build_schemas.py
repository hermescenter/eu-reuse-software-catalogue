#!/usr/bin/env python3
"""Data dictionary (#28): infer a JSON Schema for every published data file, merge the
hand-written field descriptions, and write schemas/<name>.schema.json + docs/DATA-DICTIONARY.md.

Run after a build (reads _site/api/ and mapping/). Regenerate when a file changes shape on
purpose; scripts/check_schemas.py (CI) fails when a file stops matching its schema.
Inference rules: a key is required when every record has it AND it is documented in
descriptions.json (documented fields are the contract); types are the union seen;
objects whose keys are codes (countries, ids, dates) become maps (additionalProperties).
New keys are allowed (additionalProperties: true) but reported as undocumented by the check.
"""
import json, os, re, glob, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = os.path.join(ROOT, "schemas")
DESC = json.load(open(os.path.join(S, "descriptions.json")))

# name, path (glob ok, newest wins for jsonl), kind, title
FILES = [
    ("software", "_site/api/software.json", "json", "Software records (compact form used by the Explore page)"),
    ("software-records", "mapping/software/software.jsonl", "jsonl", "Software records, full form"),
    ("relations", "mapping/software/relations.jsonl", "jsonl", "Relations between listings and software records"),
    ("origin", "mapping/software/origin.jsonl", "jsonl", "Origin of each listing: who wrote the record and why it is listed (#37, F14)"),
    ("copy-of", "mapping/software/copy-of.jsonl", "jsonl", "Records written by someone other than the project, linked to the project's repository (#37)"),
    ("origin-summary", "_site/api/origin-summary.json", "json", "Origin and admission basis per source (#37)"),
    ("changes", "mapping/software/changefeed/changes-*.jsonl", "jsonl", "Changes between dated versions of the index (#42)"),
    ("upstreaming-forks", "mapping/upstreaming/classified.jsonl", "jsonl", "Public-sector forks and the kinds of change they hold (#39)"),
    ("upstreaming-analysis", "mapping/upstreaming/analysis.jsonl", "jsonl", "Machine reading of the most divergent forks, with candidate changes (#39)"),
    ("adjudications", "mapping/software/adjudications.jsonl", "jsonl", "Decisions on candidate matches (#24)"),
    ("listings", "mapping/software/listings-it-developers-italia-*.jsonl", "jsonl", "One catalogue entry as harvested (same shape for every listings-*.jsonl)"),
    ("catalogues", "_site/api/catalogues.json", "json", "Catalogues, forges and registries"),
    ("stakeholders", "_site/api/stakeholders.json", "json", "Public bodies, in-house companies and associations"),
    ("cost-sharing", "_site/api/cost-sharing.json", "json", "In-house IT companies and cost-sharing bodies (#30)"),
    ("mapping", "_site/api/mapping.json", "json", "Who publishes open source (public bodies by level)"),
    ("reuse", "_site/api/reuse.json", "json", "Reuse evidence from the automated URL review (#21)"),
    ("catalogue-audit", "_site/api/catalogue-audit.json", "json", "Machine-reuse audit of each catalogue (18 criteria)"),
    ("federation-readiness", "_site/api/federation-readiness.json", "json", "Readiness of each source against the federation profile (#27)"),
    ("eu-oss-coverage", "_site/api/eu-oss-coverage.json", "json", "Coverage of the EU OSS Catalogue"),
    ("eu-oss-status", "_site/api/eu-oss-status.json", "json", "Per software: is it in the EU OSS Catalogue, and why not"),
    ("legal", "_site/api/legal.json", "json", "Rules before procurement, imported from Open Source First"),
    ("numbers", "_site/api/numbers.json", "json", "Headline numbers (one source: numbers/current.json)"),
]
CODEKEY = re.compile(r"^([A-Z]{2}|EU|[a-z]{2}(-[A-Z]{2})?|\d{4}-\d{2}-\d{2}|sw-[0-9a-f]+|[a-z0-9]+(-[a-z0-9]+)+|[a-z]+\.[a-z_.]+)$")

def tname(v):
    return {bool: "boolean", int: "integer", float: "number", str: "string", list: "array", dict: "object", type(None): "null"}[type(v)]

def infer(vals, depth=0, path="", name=""):
    """Schema for a list of sample values."""
    types = sorted({tname(v) for v in vals})
    if "integer" in types and "number" in types: types.remove("integer")
    sch = {"type": types[0] if len(types) == 1 else types}
    objs = [v for v in vals if isinstance(v, dict)]
    if objs and depth < 5:
        keys = {}
        for o in objs:
            for k in o: keys.setdefault(k, []).append(o[k])
        if len(keys) > 25 and sum(bool(CODEKEY.match(k)) for k in keys) > 0.8 * len(keys):
            sch["additionalProperties"] = infer([x for v in keys.values() for x in v][:5000], depth + 1, f"{path}{{}}", name)
        else:
            sub = lambda k: f"{path}.{k}" if path else k
            sch["properties"] = {k: infer(v[:200000], depth + 1, sub(k), name) for k, v in keys.items()}
            req = sorted(k for k, v in keys.items() if len(v) == len(objs) and f"{name}:{sub(k)}" in DESC)
            if req: sch["required"] = req
    arrs = [x for v in vals if isinstance(v, list) for x in v]
    if arrs and depth < 5:
        sch["items"] = infer(arrs[:200000], depth + 1, f"{path}[]", name)
    return sch

def describe(sch, name, path=""):
    d = DESC.get(f"{name}:{path}" if path else name) or (DESC.get("*:" + path.rsplit(".", 1)[-1].rstrip("[]")) if path else None)
    if d: sch["description"] = d
    for k, sub in (sch.get("properties") or {}).items():
        describe(sub, name, f"{path}.{k}" if path else k)
    if isinstance(sch.get("items"), dict): describe(sch["items"], name, f"{path}[]")
    if isinstance(sch.get("additionalProperties"), dict): describe(sch["additionalProperties"], name, f"{path}{{}}")

def load(path, kind):
    files = sorted(glob.glob(os.path.join(ROOT, path)))
    if not files: return None, None
    f = files[-1]
    if kind == "jsonl":
        return [json.loads(l) for l in open(f) if l.strip()], f
    return json.load(open(f)), f

def rows(sch, path="", out=None):
    out = [] if out is None else out
    for k, sub in (sch.get("properties") or {}).items():
        p = f"{path}.{k}" if path else k
        t = sub.get("type"); t = " or ".join(t) if isinstance(t, list) else t
        out.append((p, t, k in sch.get("required", []), sub.get("description", "")))
        rows(sub, p, out)
    if isinstance(sch.get("items"), dict) and sch["items"].get("properties"):
        rows(sch["items"], f"{path}[]", out)
    if isinstance(sch.get("additionalProperties"), dict):
        out.append((f"{path}{{key}}", sch["additionalProperties"].get("type"), False, sch["additionalProperties"].get("description", "map keyed by code")))
        rows(sch["additionalProperties"], f"{path}{{key}}", out)
    return out

def main():
    md = ["# Data dictionary", "",
          "*Generated by `schemas/build_schemas.py` (#28). Every published data file has a JSON Schema in [`schemas/`](../schemas/), checked at every build by `scripts/check_schemas.py`. Data under CC BY 4.0. How to rebuild the numbers: [REPRODUCE.md](REPRODUCE.md).*", "",
          "| File | What | Schema |", "|---|---|---|"]
    body = []
    for name, path, kind, title in FILES:
        data, f = load(path, kind)
        if data is None: print("missing", path, file=sys.stderr); continue
        sch = infer(data if kind == "jsonl" else [data], name=name)
        if kind == "jsonl": sch = {"type": "array", "items": sch}
        describe(sch if kind == "json" else sch["items"], name)
        out = {"$schema": "https://json-schema.org/draft/2020-12/schema",
               "$id": f"https://eureuse.eu/schemas/{name}.schema.json",
               "title": title, "x-file": path, "x-format": kind, **sch}
        json.dump(out, open(os.path.join(S, f"{name}.schema.json"), "w"), indent=1, ensure_ascii=False)
        rel = os.path.relpath(f, ROOT)
        pub = rel.replace("_site/", "https://eureuse.eu/") if rel.startswith("_site/") else rel
        md.append(f"| `{pub if rel.startswith('_site/') else path}` | {title} | [{name}.schema.json](../schemas/{name}.schema.json) |")
        body += ["", f"## {name}", "", title + (f". {DESC[name]}" if name in DESC else "."), "",
                 f"File: `{path}` ({kind.upper()}).", "", "| Field | Type | Required | Meaning |", "|---|---|---|---|"]
        for p, t, req, d in rows(sch if kind == "json" else sch["items"]):
            body.append(f"| `{p}` | {t} | {'yes' if req else ''} | {d} |")
    open(os.path.join(ROOT, "docs", "DATA-DICTIONARY.md"), "w").write("\n".join(md + body) + "\n")
    print(f"{len(FILES)} schemas written")

if __name__ == "__main__":
    main()
