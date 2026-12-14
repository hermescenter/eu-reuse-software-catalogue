"""Writes mapping/software/README.md from build-stats.json (called at the end of build_software.py)."""
import json, os
SW = os.path.dirname(os.path.abspath(__file__))

def table(d, h1, h2, limit=None):
    rows = list(d.items())[:limit] if limit else list(d.items())
    return "| %s | %s |\n|---|---:|\n" % (h1, h2) + "".join("| %s | %s |\n" % (k, f"{v:,}" if isinstance(v, int) else v) for k, v in rows)

def main():
    st = json.load(open(os.path.join(SW, "build-stats.json"), encoding="utf-8"))
    rh = st["repo_health"]
    listing_rows = "| Catalogue | Listings | Retrieved |\n|---|---:|---|\n" + "".join(
        "| `%s` | %s | %s |\n" % (c, f"{n:,}", st["catalogue_dates"].get(c, "")) for c, n in st["listings_per_catalogue"].items())
    md = f"""# Track S: software identity across catalogues

Data model: [`../SOFTWARE-IDENTITY.md`](../SOFTWARE-IDENTITY.md) (followed as written; fields added here are listed below).
Generated {st['generated']} by `build_software.py` from the catalogue harvests in this folder. Machine-readable stats: `build-stats.json`.

**{st['n_listings']:,} listings** from **{len(st['listings_per_catalogue'])} catalogues/forges** → **{st['n_software']:,} canonical software records**.
Categories describe what the software does; they are not a ranking or a recommendation. No vendor endorsement. "Not listed" is a research gap, not proof of absence.

## Files

| File | Content |
|---|---|
| `listings-<catalogue>-<date>.jsonl` | one row per catalogue entry, **as published** (never overwritten by the canonical view) |
| `software.jsonl` | canonical software records (one per upstream work) |
| `relations.jsonl` | typed relations listing→software (`same`, `mirror`) and software→software (`fork`, `variant`, `depends-on`, `component-of`, `distribution`, `deployment`, `successor-of`, `same-name-different-software`, candidate `same`/`mirror`) |
| `diffs.jsonl` | typed differences between listings of the same software, and between a listing and the forge |
| `repo-health.jsonl` | one row per distinct repository URL: reachability (datacenter / residential), archived flag, detected licence |
| `unreadable.json` | catalogues/APIs we could not read (merged into `mapping/build_access_index.py`) |
| `build-stats.json` | all counts used in this README |
| `harvest/` | one harvester per catalogue (`h_*.py`), shared helpers (`common.py`), `run_all.py` |
| `repo_health.py`, `build_software.py`, `make_readme.py` | health check, matching/diff build, this README |
| `raw/` | cached raw responses (git-ignored, re-created by the harvesters) |

Re-run: `python3 harvest/run_all.py` (add `--refresh` to re-fetch) → `python3 repo_health.py` (resumable, hours) → `python3 build_software.py` (offline, seconds).

## Listings per catalogue

{listing_rows}
Notes on sources:
- **Developers Italia**: API `/v1/software?all=true` (includes 34 inactive entries), publiccode.yml parsed; publisher from `/v1/publishers` code-hosting prefixes.
- **SILL**: `sill.json` API incl. dereferenced entries; Comptoir and Wikidata ids from `softwareExternalData.identifiers`; `similarExternalSoftwares` kept as `similar_external`. Author/referent data (persons) not copied.
- **Comptoir du Libre**: `softwares.json` + per-software detail (tags, "works well with"); licence names from `licenses.json`; categories from the Comptoir *cartographie* by exact name. Reviews and user accounts not copied.
- **EU OSS Catalogue**: no JSON/RSS export reachable (feed.xml and plain requests → HTTP 429 WAF page); search pages and solution pages rendered with headless Chrome (no CAPTCHA, no login). Technical contacts not copied.
- **OpenCatalogi**: `api.opencatalogi.nl/api/components` (1,611 components, ~95 MB per 200 because linked objects are embedded; reduced on download). It is an aggregator (also Italian, Taiwanese… repos), so its listings carry no country.
- **NL Open Source Register**: JSON API needs an API key (HTTP 401) → server-rendered pages `/repositories/pagina/N` (default and `?publiccode=false` views).
- **openCoDE**: projects from the full inventory of 2026-12-12 (`mapping/data/opencode/projects.json`, personal namespaces excluded) + fresh archived list; the curated *Softwareverzeichnis* re-enumerated (50 pages) with GitLab project and publiccode.yml per entry.
- **GitLab forges** (code.europa.eu, Koodivaramu, code.gov.cz, ADULLACT, GRNET, Italian regional forges): anonymous `/api/v4/projects`, archived via `?archived=true`, publisher = top-level group; projects in personal namespaces excluded. ADULLACT serves an anti-bot HTML page to browser user-agents, so a plain bot UA is used there.
- **GitHub organisations** listed as catalogues (governmentbg, italia, e-gov, diggsweden, suitenumerique, IMIO, it-at-m, …) via the GitHub REST API; parents of forks read.
- **code.gouv.fr**: open-data dump `repositories.json` (17k repos of French public bodies incl. universities/research), owners from `organizations/json/all.json`. Undocumented flags kept raw in `extra.flags`.
- **code.overheid.nl** (Forgejo), **offentligkod.se**, **OS2** (product pages → repo links), **DPG registry** (owner organisation only; contacts dropped).

## Listing fields (model + additions)

Model fields: `listing_id, catalogue_id, catalogue_entry_id, catalogue_entry_url, name_as_listed, description_as_listed{{lang:text}}, repo_url, version_as_listed, licence_as_listed, publisher_as_listed{{name,id}}, maintainer_as_listed, categories_as_listed[], metadata_format, metadata_file_url, retrieved, raw_hash`.
Added: `repo_key` (normalised repo URL), `homepage`, `taxonomy_categories[]` / `taxonomy_domains[]` (unified taxonomy, track T, via the crosswalk in `mapping/taxonomy/taxonomy.json`), **`used_in_sectors[]`**, `status_as_listed`, `last_update_as_listed`, `release_date`, `maintenance_type`, `software_type`, `platforms`, `languages`, `used_by` (organisations), `is_based_on`, `depends_on`, `cross_ids` (e.g. SILL↔Comptoir), `wikidata`, `country`, `similar_external` (SILL), `extra{{}}` (catalogue-specific raw fields).
Descriptions are truncated to 600 characters; e-mail addresses are masked everywhere.

**Functional categories vs usage sectors.** `taxonomy_categories` holds only *what the software is*: publiccode.yml `categories` (Developers Italia, openCoDE, OpenCatalogi, EU OSS, forge topics using publiccode codes), SILL categories (+ the taxonomy's keyword rules), offentligkod keywords, the Comptoir *generic* (`generique/*`) and tooling (`outillage/*`) areas, and example names verified in the taxonomy. Lists that say *where* a software is used go to `used_in_sectors[]`: Comptoir `cartographie/metiers/*` (e.g. QGIS or Joomla! listed under "culture-patrimoine" or "famille-enfance-education-scolaire" because municipalities use them there), publiccode.yml `intendedAudience.scope`, DPG `sectors`. {st['with_taxonomy']:,} software records have at least one functional category; {st['with_sectors']:,} have usage sectors.

## Canonical software

Fields of the model: `sw_id, canonical_name, upstream_repo, homepage, licence_spdx[], primary_listing_id, taxonomy_categories[], substitutes[], maintainers[], status, first_seen, last_checked`. Added: `licence_families[]` (coarse families used for comparisons; `licence_spdx[]` keeps only SPDX-shaped declared values, or the forge-detected SPDX id when no catalogue declares one), `taxonomy_domains[], used_in_sectors[], countries[], listing_ids[], catalogues[], n_catalogues, wikidata[], last_activity, repo_health{{result,scope,archived}}, duplicate_listings_in[]`.

- `sw_id` = `sw-` + sha1(upstream repo key, or primary listing id when there is no repo)[:12]: stable across re-runs.
- `primary_listing_id`: the listing whose publiccode.yml `url` is the upstream repo; else the listing of the forge that hosts the repo; else the listing of the maintaining body's national catalogue (aggregators last).
- `maintainers[]`: organisations only — forge owner matched to an entity (`mapping/data/entities-*.jsonl` `forge_urls`) and publishers as listed (`entity_id` when the name matches an entity exactly).
- `status`: `archived` (forge flag), `unmaintained` (last repository activity > 2 years, or repository gone), `maintained-by-community` (publiccode maintenance type), else `active`.
- `countries[]`: from the listings' country (publisher/catalogue country; EU OSS listings take the country of their source catalogue); aggregator catalogues (OpenCatalogi, DPG) contribute a country only when nothing else does.
- `substitutes[]`: `basis: "sill-similar"` = the SILL record of this software declares the proprietary product similar and the product's category matches the software's category (taxonomy rule §1.6); `sill-similar-unfiltered` = declared but category does not match (kept for review); `taxonomy-category` = proprietary products the taxonomy lists for one of the software's categories (indirect).

Software by number of catalogues listing it:

{table({str(k): v for k, v in st['software_by_n_catalogues'].items()}, 'Catalogues', 'Software')}
Status: {', '.join(f'{k} {v:,}' for k, v in st['status'].items())}.

Top countries (software records): {', '.join(f'{k} {v:,}' for k, v in list(st['countries'].items())[:15])}.

## Matching

Rules applied in order (spec §Matching rules); **never merged on name alone**.
1. Normalised repo URL (host+path, lower-case, no `.git`, UI sub-paths cut; GitHub renames resolved through the GitHub API ({st['renames']} renames); declared mirrors: Forgejo `mirror` original URL and GitHub `mirrorUrl` ({st['declared_mirrors']})).
2. publiccode.yml `url` and Developers Italia aliases; catalogue cross-links SILL ↔ Comptoir ({st['cross_links']} links read).
3. Wikidata QID.
4. Name (+ licence) → **candidate** relations only (`status: candidate`): `same` (name+licence equal, confidence low; or licence unknown, very-low) and `same-name-different-software` (licences differ). A stop-list removes generic repo names (api, docs, frontend…). Same owner/name on two forges → candidate `mirror`.

Listing → software relations by method: {', '.join(f'{k} {v:,}' for k, v in st['merge_methods'].items())}.
Listings appearing twice in the same catalogue for one software (catalogue duplicates or monorepos): {', '.join(f'{k} {v}' for k, v in st['duplicates_in_catalogue'].items()) or 'none'}.

## Relation types

{table(st['relation_types'], 'Software → software relation (status)', 'Count')}
Listing → software: {', '.join(f'{k} {v:,}' for k, v in st['listing_relations'].items())}.

Sources of software → software relations: `fork` (forge fork flag: GitHub parent/source, GitLab `forked_from_project`, Forgejo parent, OpenCatalogi `forked_from`), `variant` (publiccode.yml `isBasedOn`), `depends-on` (publiccode.yml `dependsOn`, target is `name:<dependency>`; `to_resolved` when the name matches exactly one SILL/Comptoir/Wikidata record), `component-of` (OpenCatalogi `applicationSuite`, target `suite:<name>`), `distribution` (openDesk component list), `deployment` (SILL `instances`: the body operating an instance, target `org:<name>`, `entity_id` when matched), `successor-of` (SILL dereferencing reason naming a replacement). External targets use prefixes `repo:`, `name:`, `suite:`, `org:`.

## Typed differences

For every pair of listings of the same software (`same`/`mirror`), per field. Types: `stale` (one listing is behind: lower version, archived on the forge but listed as active, last update > 365 days apart), `conflict` (contradictory facts: incompatible licences, different repo URLs, disjoint categories, different maintainers), `enrichment` (one listing has data the other lacks, or a narrower category set), `scope` (mirror-specific differences, naming), `error` (verifiably wrong, with evidence: the listed repository is not found / its host no longer resolves, from both routes). A repository that requires authentication is a `conflict` (listed as open source, not publicly readable).

{table(st['diff_types'], 'Diff type', 'Count')}
By field/type: {', '.join(f'`{k}` {v:,}' for k, v in sorted(st['diff_fields'].items(), key=lambda x: -x[1]))}.

Licence comparison works on SPDX families (`GPL-3.0-only` ≈ `GPL-3.0-or-later` ≈ "GNU GPL"); it is coarse on purpose and a `conflict` is a review task, not a finding. Listing-vs-forge rows (`relation: listing-vs-forge`) compare the licence declared in a catalogue with the licence detected by the forge API (GitHub `licenseInfo`, GitLab `license`).

## Repository health

`repo_health.py`: {rh['checked']:,} distinct repositories checked so far (parallel ≤ 4, ≥ 5 s between requests to the same host). Non-GitHub repos: `git ls-remote --heads` (GIT_TERMINAL_PROMPT=0, 60 s timeout), failures retried through the residential tunnel. **GitHub repos** (≈12k): checked through the GitHub GraphQL API (existence, archived, empty, licence, renames, mirror, fork parent) in batches of 100; `git ls-remote` for all of them at 5 s/host would take ~17 h and adds no information for github.com, which does not block datacenter IPs — run `repo_health.py --github-ls-remote` to do it anyway.

{table(rh['result_dc'], 'Result (datacenter)', 'Repos')}
Scope (`ok`; `datacenter_blocked` = readable only from the residential IP; `auth-required` = both routes ask for credentials, i.e. private repository or public project with restricted repository — on github.com this is also what a deleted repo returns; `gone` = not found or host no longer resolves on both routes; `blocked_everywhere` = other errors on both routes): {', '.join(f'{k} {v:,}' for k, v in rh['scope'].items())}. Residential retries: {', '.join(f'{k} {v:,}' for k, v in rh['result_res'].items()) or 'none'}. Archived (forge flag): {rh['archived']:,}. Licence detected by forge API: {rh['licence_detected']:,}.
Hosts readable only from a residential IP (`datacenter_blocked`): {', '.join(f'{k} ({v})' for k, v in rh['datacenter_blocked_hosts'].items()) or 'none'}. Blocked everywhere: {', '.join(f'{k} ({v})' for k, v in rh['blocked_hosts'].items()) or 'none'}.

## Substitutes (proprietary products)

Software records per proprietary product (bases `sill-similar` + `taxonomy-category`):

{table(st['substitutes_top'], 'Product', 'Software records', 25)}
Directly declared by the SILL and category-checked (`sill-similar`): {', '.join(f'{k} {v}' for k, v in list(st['substitutes_direct_top'].items())[:15])}.

Alternatives to **Microsoft 365** products (Office, Word, Excel, PowerPoint, Outlook, Teams, SharePoint, OneNote, Access, Project, …): {st['alternatives_to_microsoft_365']['software_any_basis']:,} software records by category, of which {st['alternatives_to_microsoft_365']['software_direct_sill']} declared directly in the SILL.

| Microsoft product | Software records (any basis) | declared in SILL |
|---|---:|---:|
""" + "".join("| %s | %s | %s |\n" % (p, v["any_basis"], v["sill_direct"]) for p, v in st["microsoft_365_by_product"].items()) + f"""

## Known limits

- Coverage = the catalogues and forges listed above. Catalogues without a readable listing are in `unreadable.json` (git.egov.bg API 403; NL OSS register API key; EU OSS Catalogue export) and in the taxonomy's `unreadable.json` (GEMMA Softwarecatalogus, Common Ground, CTT…).
- Forge catalogues (code.gouv.fr, openCoDE, code.europa.eu, GitHub orgs) list *repositories*, not products: many records are libraries, configuration or documentation repos. `n_catalogues` and the presence in a curated catalogue (Developers Italia, SILL, Comptoir, openCoDE directory, EU OSS, OpenCatalogi) separate products from plain repos.
- Matching relies on repo URLs: the same software listed with a homepage instead of a repository, or with an unrelated mirror, is not merged; those pairs appear as name candidates for review.
- Categories for forge listings come only from topics using publiccode.yml codes and from verified example names, so most forge repos have no category.
- `last_update` semantics differ by catalogue (metadata modification vs last push); staleness diffs are indicative.
- publiccode.yml `maintenance.contractors` and `usedBy` are copied as published (organisations; a contractor may be a sole trader).
- Mirrors are detected only when declared (Forgejo, GitHub API); GitLab import mirrors are not visible anonymously → candidate `mirror` relations by identical owner/name.
- Repository health is a snapshot of {st['generated']}; GitLab archived flags come from the forge listing or the per-project API (only for repos with a declared licence or a curated-catalogue listing).
"""
    open(os.path.join(SW, "README.md"), "w", encoding="utf-8").write(md)

if __name__ == "__main__":
    main()
