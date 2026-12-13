"""SILL (Socle interministériel de logiciels libres): https://code.gouv.fr/sill/api/sill.json"""
import sys, os, datetime
sys.path.insert(0, os.path.dirname(__file__))
from common import *

URL = "https://code.gouv.fr/sill/api/sill.json"
CID = "fr-sill"

def ms(t):
    return datetime.datetime.fromtimestamp(t / 1000, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ") if t else None

def main(refresh=False):
    p = cache_path("sill.json")
    if refresh or not os.path.exists(p):
        save_json(p, fetch_json(URL))
    rows = []
    for s in load_json(p):
        ext = s.get("softwareExternalData") or {}
        ids = ext.get("identifiers") or []
        cross, wd = {}, None
        for i in ids:
            at = (i.get("subjectOf") or {}).get("additionalType")
            if at == "ComptoirDuLibre" and i.get("additionalType") == "Software": cross["fr-comptoir"] = str(i.get("value"))
            if at == "wikidata": wd = i.get("value")
        if ext.get("sourceSlug") == "wikidata" and not wd: wd = ext.get("externalId")
        if ext.get("sourceSlug") == "comptoir-du-libre": cross.setdefault("fr-comptoir", str(ext.get("externalId")))
        orgs = []
        for a in ext.get("authors") or []:
            if a.get("@type") == "Organization": orgs.append(a.get("name"))
            for af in a.get("affiliations") or []:
                if af.get("@type") == "Organization" and af.get("name"): orgs.append(af["name"])
        orgs = sorted(set(o for o in orgs if o))
        cats, doms = map_codes("sill", s.get("categories"))
        ex = example_cats(s["name"])
        cats = sorted(set(cats) | set(ex))
        if not cats and not doms:
            txt = " ".join([s["name"], s.get("description") or "", " ".join(map(str, s.get("keywords") or []))])
            for c in sill_keyword_cats(txt):
                if c.startswith("domain:"): doms = [c[7:]]
                else: cats = [c]
        doms = sorted(set(doms) | {c.split(".")[0] for c in cats})
        deref = s.get("dereferencing")
        rows.append(dict(
            catalogue_entry_id=str(s["id"]),
            catalogue_entry_url="https://code.gouv.fr/sill/fr/software?id=%s" % s["id"],
            name_as_listed=s["name"],
            description_as_listed={"fr": s.get("description")},
            repo_url=ext.get("codeRepositoryUrl"),
            homepage=ext.get("url"),
            version_as_listed=(s.get("latestVersion") or {}).get("semVer"),
            licence_as_listed=s.get("license"),
            publisher_as_listed=None,   # SILL lists software, not publishers; author affiliations are contributor data and are not copied
            categories_as_listed=s.get("categories"),
            taxonomy_categories=cats, taxonomy_domains=doms,
            metadata_format="own (SILL JSON)",
            metadata_file_url=URL,
            status_as_listed=("dereferenced: %s" % deref.get("reason") if deref else ("in observation" if s.get("isStillInObservation") else "referenced")),
            last_update_as_listed=ms(s.get("updateTime")),
            platforms=s.get("runtimePlatforms"),
            cross_ids=cross, wikidata=wd,
            country="FR",
            similar_external=[{"name": x.get("name") if isinstance(x.get("name"), str) else (x.get("name") or {}).get("en") or (x.get("name") or {}).get("fr"),
                               "wikidata": x.get("externalId") if x.get("sourceSlug") == "wikidata" else None,
                               "source": x.get("sourceSlug"), "isLibreSoftware": x.get("isLibreSoftware")} for x in s.get("similarExternalSoftwares") or []],
            keywords=s.get("keywords"),
            from_french_public_service=(s.get("customAttributes") or {}).get("isFromFrenchPublicService"),
            version_min=(s.get("customAttributes") or {}).get("versionMin"),
            referenced_since=ms(s.get("referencedSinceTime")),
            n_organisations_using=len(s.get("userAndReferentCountByOrganization") or {}),
            repo_last_commit=(((ext.get("repoMetadata") or {}).get("healthCheck") or {}).get("lastCommit") or {}).get("dateCreated"),
            external_source=ext.get("sourceSlug"),
            raw_hash=sha(s),
        ))
    write_listings(CID, rows)

if __name__ == "__main__":
    main("--refresh" in sys.argv)
