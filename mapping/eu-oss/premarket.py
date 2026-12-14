"""Stage `eu-oss-premarket` (offline): how many catalogue entries carry the information a public officer needs for a
pre-market evaluation (Italian valutazione comparativa, CAD art. 68). Capabilities and mappings: premarket-schema.json.

Reads  mapping/eu-oss/premarket-schema.json, mapping/software/listings-*.jsonl (latest per catalogue),
       mapping/software/raw/developers-italia/software.json (harvest cache, git-ignored; optional: full publiccode.yml)
Writes mapping/eu-oss/premarket-coverage.json and the generated table in PREMARKET-CAPABILITIES.md (between markers).
When the cache is missing, the publiccode.yml key-level figures of the previous run are kept and flagged.
"""
import collections, glob, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SW = os.path.join(ROOT, "mapping", "software")
DI_RAW = os.path.join(SW, "raw", "developers-italia", "software.json")
SHOW = ["eu-oss-catalogue", "it-developers-italia", "fr-sill", "fr-comptoir", "nl-opencatalogi", "se-offentligkod", "dpga", "dk-os2",
        "nl-oss-register", "de-opencode", "code-europa-eu", "fr-code-gouv"]


def nz(v):
    return bool(v) and v != {} and v != [] and v != "und"


def ef(l):
    return set((l.get("extra") or {}).get("other_fields") or [])


PROXY = {
    "functional_fit": lambda l: nz(l.get("categories_as_listed") or l.get("taxonomy_categories")) and nz(l.get("description_as_listed")),
    "licence": lambda l: nz(l.get("licence_as_listed")),
    "owner": lambda l: nz(l.get("publisher_as_listed")) or nz((l.get("maintainer_as_listed") or {}).get("copyright_owner") if isinstance(l.get("maintainer_as_listed"), dict) else None) or "oss-owner" in ef(l),
    "adopters": lambda l: nz(l.get("used_by")) or ((l.get("extra") or {}).get("n_organisations_using") or 0) > 0 or "oss-used-by" in ef(l),
    "maintainer": lambda l: nz(l.get("maintenance_type")) or nz(l.get("maintainer_as_listed")),
    "support_providers": lambda l: (isinstance(l.get("maintainer_as_listed"), dict) and nz(l["maintainer_as_listed"].get("contractors"))) or "oss-maintenance-contractors" in ef(l),
    "vitality": lambda l: nz(l.get("last_update_as_listed")) or nz((l.get("extra") or {}).get("repo_last_commit")) or nz((l.get("extra") or {}).get("vitality")),
    "maturity": lambda l: nz(l.get("version_as_listed")) or nz(l.get("release_date")) or (nz(l.get("status_as_listed")) and str(l.get("status_as_listed")).lower() not in ("active", "archived", "inactive")),
    "deployment": lambda l: nz(l.get("platforms")) or nz(l.get("software_type")),
    "dependencies": lambda l: nz(l.get("depends_on")),
    "localisation": lambda l: nz(l.get("languages")),
    "documentation": lambda l: "oss__documentation" in ef(l),
    "source_code": lambda l: nz(l.get("repo_url")),
    "identity_provenance": lambda l: nz(l.get("catalogue_entry_id")) and nz(l.get("catalogue_entry_url")),
    "skills_stack": lambda l: nz((l.get("extra") or {}).get("language")),
}


def get(d, path):
    for p in path.split("."):
        if isinstance(d, dict):
            d = d.get(p)
        else:
            return None
    return d


def pc_checks(pc):
    """Capability -> bool on a parsed publiccode.yml (Developers Italia copy)."""
    it = pc.get("it") or pc.get("IT") or {}
    desc = pc.get("description") or {}
    dvals = [v for v in desc.values() if isinstance(v, dict)]
    sup = pc.get("supports") or []
    conf = it.get("conforme") or {}
    return {
        "functional_fit": bool(pc.get("categories")) and any(v.get("shortDescription") for v in dvals),
        "licence": bool(get(pc, "legal.license")),
        "owner": bool(get(pc, "organisation.uri") or get(pc, "legal.mainCopyrightOwner")),
        "owner_identifier": bool(get(pc, "organisation.uri") or get(it, "riuso.codiceIPA")),
        "adopters": bool(pc.get("usedBy")),
        "maintainer": bool(get(pc, "maintenance.type")),
        "support_providers": bool(get(pc, "maintenance.contractors")),
        "maturity": bool(pc.get("developmentStatus") and (pc.get("softwareVersion") or pc.get("releaseDate"))),
        "interoperability": bool(conf.get("modelloInteroperabilita")) or bool(sup),
        "open_formats_apis": any(v.get("apiDocumentation") for v in dvals) or bool(pc.get("inputTypes") or pc.get("outputTypes")),
        "security": bool(conf.get("misureMinimeSicurezza")),
        "data_protection": bool(conf.get("gdpr")) or any("gdpr" in str(s).lower() for s in sup),
        "accessibility": bool(conf.get("lineeGuidaDesign")),
        "deployment": bool(pc.get("softwareType") and pc.get("platforms")),
        "dependencies": bool(pc.get("dependsOn")),
        "dependencies_proprietary": bool(get(pc, "dependsOn.proprietary")),
        "localisation": bool(get(pc, "localisation.availableLanguages")),
        "multilingual_description": len(dvals) >= 2,
        "documentation": any(v.get("documentation") for v in dvals),
        "national_platforms": any(bool(v) for v in (it.get("piattaforme") or {}).values()) or bool(sup),
        "supports_key": bool(sup),
        "source_code": bool(pc.get("url")),
        "it_section": bool(it),
    }


def main():
    schema = json.load(open(os.path.join(HERE, "premarket-schema.json"), encoding="utf-8"))
    caps = [c["id"] for c in schema["capabilities"]]
    files = {}
    for p in glob.glob(os.path.join(SW, "listings-*-????-??-??.jsonl")):
        m = re.match(r"listings-(.+)-(\d{4}-\d{2}-\d{2})\.jsonl$", os.path.basename(p))
        if m and (m[1] not in files or m[2] > files[m[1]][0]):
            files[m[1]] = (m[2], p)
    per_cat, total = {}, collections.Counter()
    n_all = 0
    for cid, (_, p) in sorted(files.items()):
        cnt, n = collections.Counter(), 0
        with open(p, encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                l = json.loads(line); n += 1
                for c, fn in PROXY.items():
                    if fn(l):
                        cnt[c] += 1
        if n:
            per_cat[cid] = {"listings": n, "pct": {c: round(100 * cnt[c] / n, 1) if c in PROXY else None for c in caps}}
            total.update(cnt); n_all += n
    prev = {}
    outp = os.path.join(HERE, "premarket-coverage.json")
    if os.path.exists(outp):
        prev = json.load(open(outp, encoding="utf-8")).get("publiccode_developers_italia") or {}
    if os.path.exists(DI_RAW):
        import yaml
        recs = json.load(open(DI_RAW, encoding="utf-8"))
        cc, n = collections.Counter(), 0
        for r in recs:
            try:
                pc = yaml.safe_load(r.get("publiccodeYml") or "") or {}
            except yaml.YAMLError:
                continue
            if not isinstance(pc, dict):
                continue
            n += 1
            for k, v in pc_checks(pc).items():
                cc[k] += bool(v)
        di = {"records": n, "source": "mapping/software/raw/developers-italia/software.json (harvest cache 2026-12-13; publiccode.yml as served by api.developers.italia.it)",
              "pct": {k: round(100 * v / n, 1) for k, v in sorted(cc.items())}, "stale": False}
    else:
        di = dict(prev, stale=True, note="harvest cache missing: figures from the previous run")
    out = {"generated": max(v[0] for v in files.values()), "stage": "eu-oss-premarket", "script": "mapping/eu-oss/premarket.py",
           "about": "Share of catalogue entries (%) that carry each pre-market capability, measured on the listings as published (proxies in premarket.py) and, for Developers Italia, on the full publiccode.yml. None = no field in our listing model that could carry it.",
           "capabilities": caps, "per_catalogue": per_cat,
           "all_listings": {"listings": n_all, "pct": {c: round(100 * total[c] / n_all, 1) if c in PROXY else None for c in caps}},
           "publiccode_developers_italia": di}
    with open(outp, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    write_table(schema, out)
    print("eu-oss-premarket:", n_all, "listings;", di.get("records"), "DI publiccode.yml")


def write_table(schema, out):
    md = os.path.join(HERE, "PREMARKET-CAPABILITIES.md")
    if not os.path.exists(md):
        return
    txt = open(md, encoding="utf-8").read()
    a, b = "<!-- coverage:start -->", "<!-- coverage:end -->"
    if a not in txt:
        return
    cats = [c for c in SHOW if c in out["per_catalogue"]]
    di = out["publiccode_developers_italia"].get("pct", {})
    S = {"present": "●", "partial": "◐", "missing": "○"}
    L = [f"*Generated {out['generated']} by `premarket.py`. Columns 2-4: ● present, ◐ partial, ○ missing in the standard. Numbers: % of entries that carry the capability "
         "(– = no field in that catalogue/our listing model). 'DI pc' = Developers Italia records measured on their full publiccode.yml.*\n",
         "| Capability | publiccode.yml | ADMS-AP | EU OSS | DI pc | " + " | ".join(f"`{c}`" for c in cats) + " | all |",
         "|---|:-:|:-:|:-:|--:|" + "--:|" * len(cats) + "--:|"]
    for c in schema["capabilities"]:
        row = [c["label"], S[c["publiccode"]["status"]], S[c["adms_ap"]["status"]], S[c["eu_oss"]["status"]],
               "–" if di.get(c["id"]) is None else f"{di[c['id']]:.0f}"]
        for cid in cats:
            v = out["per_catalogue"][cid]["pct"].get(c["id"])
            row.append("–" if v is None else f"{v:.0f}")
        v = out["all_listings"]["pct"].get(c["id"])
        row.append("–" if v is None else f"{v:.0f}")
        L.append("| " + " | ".join(row) + " |")
    L.append(f"\nListings: " + ", ".join(f"`{c}` {out['per_catalogue'][c]['listings']:,}" for c in cats) + f"; all {out['all_listings']['listings']:,}."
             + (f" Developers Italia publiccode.yml records: {out['publiccode_developers_italia'].get('records')}"
                + (" (figures from a previous run)." if out["publiccode_developers_italia"].get("stale") else ".")))
    extra = {k: v for k, v in di.items() if k not in {c["id"] for c in schema["capabilities"]}}
    if extra:
        L.append("Additional Developers Italia key-level figures: " + ", ".join(f"{k} {v:.0f} %" for k, v in extra.items()) + ".")
    txt = txt.split(a)[0] + a + "\n" + "\n".join(L) + "\n" + b + txt.split(b)[1]
    open(md, "w", encoding="utf-8").write(txt)


if __name__ == "__main__":
    main()
