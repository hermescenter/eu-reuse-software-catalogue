"""Public-sector GitHub organisations listed as catalogues in catalogues/catalogues.json and
mapping/data/deep-catalogues-*.json (url = github.com/<org>), plus forge orgs named in their access field.
Read with the authenticated gh CLI (read-only REST). For forks, the parent repository is read (fork relation)."""
import glob, sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *

ORGS = [  # catalogue_id, org, country
    ("bg-egov", "governmentbg", "BG"), ("ee-egov", "e-gov", "EE"), ("be-vlaanderen", "Informatievlaanderen", "BE"),
    ("be-belgif", "belgif", "BE"), ("se-digg", "diggsweden", "SE"), ("it-italia-github", "italia", "IT"),
    ("fi-dvv", "vrk-kpa", "FI"), ("pt-ama", "amagovpt", "PT"), ("se-helsingborg", "helsingborg-stad", "SE"),
    ("pl-mc-github", "Ministerstwo-Cyfryzacji", "PL"), ("ch-swiss", "swiss", "CH"), ("uk-gchq", "gchq", "GB"),
    ("it-italia-software", "italia-software", "IT"), ("it-umbria-rcb", "RegioneUmbria-RCB", "IT"),
    ("es-ctt-github", "ctt-gob-es", "ES"), ("pt-fccn", "fccn", "PT"), ("pt-dgt", "dgterritorio", "PT"),
    ("pt-tml", "tmlmobilidade", "PT"), ("pt-azores", "GovernoRegionalAcores", "PT"), ("gr-grnet", "grnet", "GR"),
    ("gr-govgr", "govgr", "GR"), ("gr-eellak", "eellak", "GR"), ("gr-ellak-ma", "ellak-monades-aristeias", "GR"),
    ("mt-govmt-mita", "GOVMT-MITA", "MT"), ("cy-gov-cy", "gov-cy", "CY"), ("dk-digst-github", "digst", "DK"),
    ("sk-slovak-egov", "slovak-egov", "SK"), ("hr-codeforcroatia", "codeforcroatia", "HR"),
    ("fr-lasuite", "suitenumerique", "FR"), ("be-imio", "IMIO", "BE"), ("de-muenchen-opensource", "it-at-m", "DE"),
    ("nl-open-webconcept", "OpenWebconcept", "NL"), ("nl-design-system", "nl-design-system", "NL"),
    # 2026-12-27: organisations found by the URL review / discovery run SI, each with its own catalogue id
    ("si-nib-github", "NIB-SI", "SI"), ("si-um-lpm-github", "UM-LPM", "SI"),
    ("cz-msp-github", "MinistryOfJusticeCZ", "CZ"), ("es-aranda-de-duero", "arandadeduero", "ES"),
]

def org_rows(cid, org, country, refresh=False):
    """Listings for every public repository of one GitHub organisation (or user); None if unreadable."""
    if True:
        cp = cache_path("github", org + ".json")
        if refresh or not os.path.exists(cp):
            try:
                info = gh_api("orgs/%s" % org)
            except Exception as e:
                try: info = gh_api("users/%s" % org)
                except Exception as e2:
                    add_unreadable("https://github.com/" + org, "GitHub API: " + str(e2)[:150], "repository list of the organisation (track S)", country); return None
            repos = gh_api("%s/%s/repos?per_page=100&type=public" % ("orgs" if info.get("type") == "Organization" else "users", org))
            parents = {}
            for r in repos:
                if r.get("fork"):
                    try:
                        full = gh_api("repos/%s" % r["full_name"])
                        parents[r["full_name"]] = {"parent": (full.get("parent") or {}).get("html_url"), "source": (full.get("source") or {}).get("html_url")}
                    except Exception: pass
            save_json(cp, {"org": {"login": info.get("login"), "name": info.get("name"), "type": info.get("type"), "blog": info.get("blog")}, "repos": repos, "parents": parents})
            print(cid, org, len(repos), flush=True)
        d = load_json(cp)
        oname = d["org"].get("name") or org
        rows = []
        for r in d["repos"]:
            topics = r.get("topics") or []
            cats, doms = map_codes("pc", topics)
            ex = example_cats(r["name"]); cats = sorted(set(cats) | set(ex)); doms = sorted(set(doms) | {c.split(".")[0] for c in cats})
            lic = (r.get("license") or {}).get("spdx_id")
            par = d["parents"].get(r["full_name"], {})
            rows.append(dict(
                catalogue_entry_id=r["full_name"], catalogue_entry_url=r["html_url"], name_as_listed=r["name"],
                description_as_listed={"und": r["description"]} if r.get("description") else None,
                repo_url=r["html_url"], homepage=r.get("homepage") or None,
                licence_as_listed=lic if lic and lic != "NOASSERTION" else None,
                publisher_as_listed={"name": oname, "id": org},
                categories_as_listed=["topic:" + t for t in topics], taxonomy_categories=cats, taxonomy_domains=doms,
                metadata_format="own (GitHub repository)",
                status_as_listed=("archived" if r.get("archived") else "active") + ("/fork" if r.get("fork") else "") + ("/empty" if r.get("size") == 0 else ""),
                last_update_as_listed=r.get("pushed_at"), country=country,
                forked_from=par.get("source") or par.get("parent"), stars=r.get("stargazers_count"), language=r.get("language"),
                created=r.get("created_at"), raw_hash=sha({k: r.get(k) for k in ("full_name", "description", "pushed_at", "license", "archived", "topics")}),
            ))
        return rows


def main(refresh=False, only=None):
    for cid, org, country in ORGS:
        if only and cid not in only: continue
        rows = org_rows(cid, org, country, refresh)
        if rows is not None: write_listings(cid, rows)


PUBLIC_OPS = {"public_body", "inhouse_company", "association_of_public_bodies", "eu_institution", "university_or_research_public"}


# EU institutions and agencies named with their GitHub organisation in mapping/data/deep-NORDIC-BALTIC-CEE-IE.jsonl
EU_BODIES = ["ec-europa", "ec-jrc", "eea", "enisaeu", "EU-OSHA", "eurofound", "europarl", "eurostat", "OP-TED"]
# recorded next to a public body, but run by an association or a foundation
NOT_PUBLIC = {"slovensko-digital", "technologiestiftung"}


def url_review_orgs(refresh=False):
    """GitHub organisations found by the automated URL review (#21, #26): one catalogue id for all of them,
    skipping organisations already harvested above and those whose operator the review could not show to be public."""
    known = {o.lower() for _, o, _ in ORGS}
    path = os.path.join(SW, "..", "data", "url-review-catalogues.jsonl")
    rows, seen, skipped = [], set(), []
    checked = {}   # operator check of skipped organisations (mapping/url-review/operator_check.py): quote-checked answer wins
    cp = os.path.join(SW, "..", "data", "operator-check.jsonl")
    if os.path.exists(cp):
        for l in open(cp, encoding="utf-8"):
            r = json.loads(l); checked[r["org"].lower()] = r["operator_type_checked"]
    for line in open(path, encoding="utf-8"):
        c = json.loads(line)
        m = re.match(r"https?://(?:www\.)?github\.com/([A-Za-z0-9_.-]+)/?$", c["url"])
        if not m: continue
        if checked.get(m.group(1).lower(), c.get("operator_type")) not in PUBLIC_OPS: skipped.append((m.group(1), checked.get(m.group(1).lower(), c.get("operator_type")))); continue
        org = m.group(1)
        if org.lower() in known or org.lower() in seen: continue
        seen.add(org.lower())
        r = org_rows("url-review-orgs", org, c["country"], refresh)
        for x in r or []:
            x["extra"] = {"found_by": "url-review", "source_url": c["url"]}
        rows += r or []
    # organisations of public in-house IT companies (#41): ownership shown by the declared site/e-mail domain or by a checked quote
    ff = os.path.join(SW, "..", "cost-sharing", "forges-found.jsonl")
    for line in open(ff, encoding="utf-8") if os.path.exists(ff) else []:
        c = json.loads(line)
        m = re.match(r"https?://(?:www\.)?github\.com/([A-Za-z0-9_.-]+)/?$", c["url"])
        if c["what"] != "forge" or not m or c.get("repos") == 0: continue
        org = m.group(1)
        if org.lower() in known or org.lower() in seen: continue
        seen.add(org.lower())
        r = org_rows("url-review-orgs", org, c["id"].split("-")[1].upper(), refresh)
        for x in r or []:
            x["extra"] = {"found_by": "in-house forge search (#41)", "source_url": c["evidence_url"], "body_id": c["id"]}
        rows += r or []
    # organisations found by the discovery agent and confirmed by a second pass (#36), then forges recorded for public bodies
    more = []
    for f in sorted(glob.glob(os.path.join(SW, "..", "discovery", "leads-*.jsonl"))):
        for line in open(f, encoding="utf-8"):
            c = json.loads(line)
            if c["theme"] == "forges" and c.get("verified"): more.append((c["url"], c["country"], {"found_by": "discovery (#36)", "source_url": c.get("verifier_evidence_url") or c["url"]}))
    for f in sorted(glob.glob(os.path.join(SW, "..", "data", "entities-*.jsonl"))):
        for line in open(f, encoding="utf-8"):
            c = json.loads(line)
            for u in c.get("forge_urls") or []: more.append((u, c["country"], {"found_by": "forge of a recorded public body", "source_url": c.get("website") or u, "body_id": c["id"]}))
    more += [("https://github.com/" + o, "EU", {"found_by": "forge of a recorded public body", "source_url": "https://github.com/" + o}) for o in EU_BODIES]
    for url, country, extra in more:
        m = re.match(r"https?://(?:www\.)?github\.com/(?:orgs/)?([A-Za-z0-9_.-]+)/?$", url)
        org = m.group(1) if m else None
        if not org or org.lower() in known or org.lower() in seen: continue
        if org.lower() in NOT_PUBLIC: skipped.append((org, "not a public body")); continue
        if checked.get(org.lower(), "public_body") not in PUBLIC_OPS: skipped.append((org, checked[org.lower()])); continue
        seen.add(org.lower())
        r = org_rows("url-review-orgs", org, country, refresh)
        for x in r or []: x["extra"] = dict(extra)
        rows += r or []
    print("url-review-orgs:", len(seen), "organisations,", len(rows), "repositories; skipped (operator not shown public):",
          ", ".join(f"{o} ({t})" for o, t in skipped), flush=True)
    write_listings("url-review-orgs", rows)

if __name__ == "__main__":
    if "--url-review" in sys.argv: url_review_orgs("--refresh" in sys.argv)
    else: main("--refresh" in sys.argv, [a for a in sys.argv[1:] if not a.startswith("--")])
