# Track S: software identity across catalogues

Data model: [`../SOFTWARE-IDENTITY.md`](../SOFTWARE-IDENTITY.md) (followed as written; fields added here are listed below).
Generated 2026-12-29 by `build_software.py` from the catalogue harvests in this folder. Machine-readable stats: `build-stats.json`.

**70,817 listings** from **72 catalogues/forges** → **62,758 canonical software records**.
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

| Catalogue | Listings | Retrieved |
|---|---:|---|
| `url-review-orgs` | 24,586 | 2026-12-28 |
| `fr-code-gouv` | 17,851 | 2026-12-13 |
| `de-opencode` | 3,542 | 2026-12-13 |
| `nl-oss-register` | 3,238 | 2026-12-13 |
| `url-review` | 2,454 | 2026-12-28 |
| `ch-opencode-swiss` | 2,438 | 2026-12-13 |
| `code-europa-eu` | 2,305 | 2026-12-13 |
| `nl-opencatalogi` | 1,611 | 2026-12-13 |
| `discovered-gitlab` | 1,348 | 2026-12-28 |
| `eu-oss-catalogue` | 1,286 | 2026-12-13 |
| `eu-floss-pso-ospos` | 1,198 | 2026-12-27 |
| `fr-comptoir` | 816 | 2026-12-13 |
| `fr-sill` | 672 | 2026-12-13 |
| `it-developers-italia` | 648 | 2026-12-13 |
| `in-house-gitlab` | 611 | 2026-12-28 |
| `ee-koodivaramu` | 561 | 2026-12-13 |
| `it-italia-github` | 442 | 2026-12-13 |
| `be-imio` | 394 | 2026-12-13 |
| `fr-adullact-forge` | 390 | 2026-12-13 |
| `se-helsingborg` | 382 | 2026-12-13 |
| `be-vlaanderen` | 336 | 2026-12-13 |
| `dpga` | 259 | 2026-12-13 |
| `nl-code-overheid` | 248 | 2026-12-13 |
| `de-muenchen-opensource` | 228 | 2026-12-13 |
| `gr-eellak` | 216 | 2026-12-13 |
| `gr-grnet` | 208 | 2026-12-13 |
| `bg-egov` | 200 | 2026-12-13 |
| `ch-oss-catalog` | 187 | 2026-12-13 |
| `se-offentligkod` | 166 | 2026-12-13 |
| `gr-grnet-gitlab` | 139 | 2026-12-13 |
| `pt-fccn` | 125 | 2026-12-13 |
| `fi-dvv` | 117 | 2026-12-13 |
| `bg-dev-portal` | 100 | 2026-12-27 |
| `se-digg` | 95 | 2026-12-13 |
| `pt-ama` | 94 | 2026-12-13 |
| `ee-egov` | 92 | 2026-12-13 |
| `gr-ellak-ma` | 87 | 2026-12-13 |
| `hr-codeforcroatia` | 87 | 2026-12-13 |
| `uk-gchq` | 72 | 2026-12-13 |
| `si-nio` | 68 | 2026-12-27 |
| `nl-open-webconcept` | 60 | 2026-12-13 |
| `ch-swiss` | 59 | 2026-12-13 |
| `si-nib-github` | 57 | 2026-12-27 |
| `fr-bordeaux-metropole-gitlab` | 56 | 2026-12-16 |
| `nl-design-system` | 50 | 2026-12-13 |
| `dk-digst-github` | 46 | 2026-12-13 |
| `es-ctt-github` | 46 | 2026-12-13 |
| `fr-openmairie` | 46 | 2026-12-27 |
| `it-bz-fuss-gitlab` | 46 | 2026-12-13 |
| `fr-lasuite` | 44 | 2026-12-13 |
| `be-belgif` | 41 | 2026-12-13 |
| `dk-os2` | 36 | 2026-12-13 |
| `fr-openmairie-gitlab` | 32 | 2026-12-16 |
| `cy-gov-cy` | 31 | 2026-12-13 |
| `cz-code-gov-cz` | 29 | 2026-12-13 |
| `sk-slovak-egov` | 28 | 2026-12-13 |
| `cz-msp-github` | 23 | 2026-12-27 |
| `it-puglia-oros-git` | 23 | 2026-12-13 |
| `pt-dgt` | 23 | 2026-12-13 |
| `at-a-sit-plus` | 22 | 2026-12-27 |
| `lu-lhc-code` | 20 | 2026-12-27 |
| `si-um-lpm-github` | 19 | 2026-12-27 |
| `es-aranda-de-duero` | 18 | 2026-12-27 |
| `it-italia-software` | 13 | 2026-12-13 |
| `pt-azores` | 12 | 2026-12-13 |
| `pt-tml` | 10 | 2026-12-13 |
| `si-fmf-gitlab` | 9 | 2026-12-27 |
| `mt-govmt-mita` | 8 | 2026-12-13 |
| `se-skr-dela` | 5 | 2026-12-27 |
| `it-umbria-rcb` | 4 | 2026-12-13 |
| `pl-mc-github` | 3 | 2026-12-13 |
| `gr-govgr` | 1 | 2026-12-13 |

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

Model fields: `listing_id, catalogue_id, catalogue_entry_id, catalogue_entry_url, name_as_listed, description_as_listed{lang:text}, repo_url, version_as_listed, licence_as_listed, publisher_as_listed{name,id}, maintainer_as_listed, categories_as_listed[], metadata_format, metadata_file_url, retrieved, raw_hash`.
Added: `repo_key` (normalised repo URL), `homepage`, `taxonomy_categories[]` / `taxonomy_domains[]` (unified taxonomy, track T, via the crosswalk in `mapping/taxonomy/taxonomy.json`), **`used_in_sectors[]`**, `status_as_listed`, `last_update_as_listed`, `release_date`, `maintenance_type`, `software_type`, `platforms`, `languages`, `used_by` (organisations), `is_based_on`, `depends_on`, `cross_ids` (e.g. SILL↔Comptoir), `wikidata`, `country`, `similar_external` (SILL), `extra{}` (catalogue-specific raw fields).
Descriptions are truncated to 600 characters; e-mail addresses are masked everywhere.

**Functional categories vs usage sectors.** `taxonomy_categories` holds only *what the software is*: publiccode.yml `categories` (Developers Italia, openCoDE, OpenCatalogi, EU OSS, forge topics using publiccode codes), SILL categories (+ the taxonomy's keyword rules), offentligkod keywords, the Comptoir *generic* (`generique/*`) and tooling (`outillage/*`) areas, and example names verified in the taxonomy. Lists that say *where* a software is used go to `used_in_sectors[]`: Comptoir `cartographie/metiers/*` (e.g. QGIS or Joomla! listed under "culture-patrimoine" or "famille-enfance-education-scolaire" because municipalities use them there), publiccode.yml `intendedAudience.scope`, DPG `sectors`. 26,300 software records have at least one functional category; 2,984 have usage sectors.

## Canonical software

Fields of the model: `sw_id, canonical_name, upstream_repo, homepage, licence_spdx[], primary_listing_id, taxonomy_categories[], substitutes[], maintainers[], status, first_seen, last_checked`. Added: `licence_families[]` (coarse families used for comparisons; `licence_spdx[]` keeps only SPDX-shaped declared values, or the forge-detected SPDX id when no catalogue declares one), `taxonomy_domains[], used_in_sectors[], countries[], listing_ids[], catalogues[], n_catalogues, wikidata[], last_activity, repo_health{result,scope,archived}, duplicate_listings_in[]`.

- `sw_id` = `sw-` + sha1(upstream repo key, or primary listing id when there is no repo)[:12]: stable across re-runs.
- `primary_listing_id`: the listing whose publiccode.yml `url` is the upstream repo; else the listing of the forge that hosts the repo; else the listing of the maintaining body's national catalogue (aggregators last).
- `maintainers[]`: organisations only — forge owner matched to an entity (`mapping/data/entities-*.jsonl` `forge_urls`) and publishers as listed (`entity_id` when the name matches an entity exactly).
- `status`: `archived` (forge flag), `unmaintained` (last repository activity > 2 years, or repository gone), `maintained-by-community` (publiccode maintenance type), else `active`.
- `countries[]`: from the listings' country (publisher/catalogue country; EU OSS listings take the country of their source catalogue); aggregator catalogues (OpenCatalogi, DPG) contribute a country only when nothing else does.
- `substitutes[]`: `basis: "sill-similar"` = the SILL record of this software declares the proprietary product similar and the product's category matches the software's category (taxonomy rule §1.6); `sill-similar-unfiltered` = declared but category does not match (kept for review); `taxonomy-category` = proprietary products the taxonomy lists for one of the software's categories (indirect).

Software by number of catalogues listing it:

| Catalogues | Software |
|---|---:|
| 1 | 56,391 |
| 2 | 5,445 |
| 3 | 692 |
| 4 | 183 |
| 5 | 40 |
| 6 | 3 |
| 7 | 4 |

Status: maintained-by-community 242, unmaintained 26,960, active 28,976, archived 6,580.

Top countries (software records): FR 21,688, NL 5,763, DE 5,695, EU 5,288, IT 3,119, FI 3,040, BE 2,561, CH 2,438, DK 1,949, SE 1,622, AT 1,291, GR 1,173, CZ 1,106, EE 1,064, ES 834.

## Matching

Rules applied in order (spec §Matching rules); **never merged on name alone**.
1. Normalised repo URL (host+path, lower-case, no `.git`, UI sub-paths cut; GitHub renames resolved through the GitHub API (247 renames); declared mirrors: Forgejo `mirror` original URL and GitHub `mirrorUrl` (111)).
2. publiccode.yml `url` and Developers Italia aliases; catalogue cross-links SILL ↔ Comptoir (744 links read).
3. Wikidata QID.
4. Name (+ licence) → **candidate** relations only (`status: candidate`): `same` (name+licence equal, confidence low; or licence unknown, very-low) and `same-name-different-software` (licences differ). A stop-list removes generic repo names (api, docs, frontend…). Same owner/name on two forges → candidate `mirror`.

Listing → software relations by method: repo-url 70,601, publiccode url/alias 33, catalogue cross-link 120, repo-url (Forgejo mirror original_url) 63.
Listings appearing twice in the same catalogue for one software (catalogue duplicates or monorepos): it-developers-italia 18, url-review 181, url-review-orgs 2, fr-sill 3, nl-oss-register 3, nl-opencatalogi 62, fr-comptoir 5, ch-opencode-swiss 1, ch-oss-catalog 2, fr-code-gouv 1, bg-dev-portal 1.

## Relation types

| Software → software relation (status) | Count |
|---|---:|
| fork (confirmed) | 5,444 |
| depends-on (confirmed) | 791 |
| variant (confirmed) | 91 |
| component-of (confirmed) | 101 |
| deployment (confirmed) | 126 |
| distribution (confirmed) | 12 |
| successor-of (confirmed) | 1 |
| same (confirmed) | 1,282 |
| mirror (confirmed) | 732 |
| mirror (candidate) | 8 |
| same-name-different-software (candidate) | 93 |
| same (candidate) | 1,604 |
| same-name-different-software (confirmed) | 815 |

Listing → software: same 70,754, mirror 63.

Sources of software → software relations: `fork` (forge fork flag: GitHub parent/source, GitLab `forked_from_project`, Forgejo parent, OpenCatalogi `forked_from`), `variant` (publiccode.yml `isBasedOn`), `depends-on` (publiccode.yml `dependsOn`, target is `name:<dependency>`; `to_resolved` when the name matches exactly one SILL/Comptoir/Wikidata record), `component-of` (OpenCatalogi `applicationSuite`, target `suite:<name>`), `distribution` (openDesk component list), `deployment` (SILL `instances`: the body operating an instance, target `org:<name>`, `entity_id` when matched), `successor-of` (SILL dereferencing reason naming a replacement). External targets use prefixes `repo:`, `name:`, `suite:`, `org:`.

## Typed differences

For every pair of listings of the same software (`same`/`mirror`), per field. Types: `stale` (one listing is behind: lower version, archived on the forge but listed as active, last update > 365 days apart), `conflict` (contradictory facts: incompatible licences, different repo URLs, disjoint categories, different maintainers), `enrichment` (one listing has data the other lacks, or a narrower category set), `scope` (mirror-specific differences, naming), `error` (verifiably wrong, with evidence: the listed repository is not found / its host no longer resolves, from both routes). A repository that requires authentication is a `conflict` (listed as open source, not publicly readable).

| Diff type | Count |
|---|---:|
| enrichment | 16,788 |
| scope | 1,322 |
| stale | 2,836 |
| conflict | 3,053 |
| error | 499 |

By field/type: `licence/enrichment` 2,595, `last_update/stale` 2,582, `platforms/enrichment` 2,374, `metadata_format/enrichment` 2,354, `categories/enrichment` 2,253, `description/enrichment` 2,207, `languages/enrichment` 2,073, `version/enrichment` 1,851, `repo_url/conflict` 1,263, `name/scope` 1,061, `maintainer/enrichment` 1,042, `languages/conflict` 558, `repo_url/error` 499, `maintainer/conflict` 480, `licence/conflict` 459, `repo_url/scope` 260, `status/stale` 129, `version/stale` 125, `categories/conflict` 123, `status/conflict` 88, `maintenance_type/conflict` 56, `repo_url/enrichment` 39, `platforms/conflict` 26, `maintainer/scope` 1.

Licence comparison works on SPDX families (`GPL-3.0-only` ≈ `GPL-3.0-or-later` ≈ "GNU GPL"); it is coarse on purpose and a `conflict` is a review task, not a finding. Listing-vs-forge rows (`relation: listing-vs-forge`) compare the licence declared in a catalogue with the licence detected by the forge API (GitHub `licenseInfo`, GitLab `license`).

## Repository health

`repo_health.py`: 34,766 distinct repositories checked so far (parallel ≤ 4, ≥ 5 s between requests to the same host). Non-GitHub repos: `git ls-remote --heads` (GIT_TERMINAL_PROMPT=0, 60 s timeout), failures retried through the residential tunnel. **GitHub repos** (≈12k): checked through the GitHub GraphQL API (existence, archived, empty, licence, renames, mirror, fork parent) in batches of 100; `git ls-remote` for all of them at 5 s/host would take ~17 h and adds no information for github.com, which does not block datacenter IPs — run `repo_health.py --github-ls-remote` to do it anyway.

| Result (datacenter) | Repos |
|---|---:|
| ok | 32,137 |
| auth-required | 1,414 |
| dns-fail | 467 |
| not-found | 238 |
| empty-repo | 220 |
| http-error-429 | 117 |
| error | 61 |
| http-error-403 | 35 |
| timeout | 35 |
| http-error-503 | 11 |
| not-git | 10 |
| http-error-502 | 6 |
| tls-fail | 5 |
| conn-refused | 5 |
| http-error-307 | 3 |
| http-error-402 | 1 |
| http-error-500 | 1 |

Scope (`ok`; `datacenter_blocked` = readable only from the residential IP; `auth-required` = both routes ask for credentials, i.e. private repository or public project with restricted repository — on github.com this is also what a deleted repo returns; `gone` = not found or host no longer resolves on both routes; `blocked_everywhere` = other errors on both routes): ok 32,357, auth-required 1,087, gone 654, blocked_everywhere 631, datacenter_blocked 35, unknown 2. Residential retries: auth-required 1,118, dns-fail 465, conn-refused 329, not-found 193, tls-fail 86, error 67, http-error-429 53, ok 35, http-error-403 33, not-git 12, timeout 7, http-error-307 3, http-error-502 2, http-error-503 2, proxy-error 2, http-error-402 1, http-error-500 1. Archived (forge flag): 1,570. Licence detected by forge API: 9,068.
Hosts readable only from a residential IP (`datacenter_blocked`): gitlab.unistra.fr (32), gitlab.univ-nantes.fr (3). Blocked everywhere: github.com (212), gitlab.unistra.fr (85), gitlab.univ-nantes.fr (64), gitlab.in2p3.fr (43), gitlab.univ-lille.fr (25), gitlab.opencode.de (22), gitlab.maisondelasimulation.fr (14), gitlab.com (10), gitlab-fil.univ-lille.fr (9), forgemia.inra.fr (8), gitlab.emi.u-bordeaux.fr (7), code.europa.eu (7), gitlab-forge.din.developpement-durable.gouv.fr (6), src.koda.cnrs.fr (6), adullact.net (5), gitlab.mbb.univ-montp2.fr (4), gitlab.mbb.cnrs.fr (4), git.savannah.gnu.org (4), forge.grandlyon.com (3), forge.naos-cluster.tech (3).

## Substitutes (proprietary products)

Software records per proprietary product (bases `sill-similar` + `taxonomy-category`):

| Product | Software records |
|---|---:|
| IBM InfoSphere DataStage | 2,130 |
| Informatica | 2,130 |
| Sketch Engine | 1,674 |
| WordSmith Tools | 1,674 |
| Sencha Ext JS | 1,608 |
| Dataiku | 1,545 |
| GraphPad Prism | 1,545 |
| LabVIEW | 1,545 |
| MATLAB | 1,545 |
| SAS | 1,545 |
| Stata | 1,545 |
| Tableau | 1,545 |
| Contentful | 998 |
| Squarespace | 998 |
| Webflow | 998 |
| Splunk | 736 |
| Axiell | 611 |
| Axiell Collections | 611 |
| The Museum System | 611 |
| Microsoft Teams | 566 |
| Pronote | 510 |
| Microsoft Hyper-V | 502 |
| Nutanix | 502 |
| VMware | 502 |
| VMware ESXi | 502 |

Directly declared by the SILL and category-checked (`sill-similar`): Microsoft Windows 5, Sublime Text 5, Apple macOS 4, JetBrains WebStorm 4, Microsoft Office 4, VMware 4, Microsoft Teams 3, GitHub 3, Microsoft Project 3, Microsoft Word 3, Atlassian Jira 3, MATLAB 3, Microsoft Excel 3, MobaXterm 3, Adobe Acrobat 3.

Alternatives to **Microsoft 365** products (Office, Word, Excel, PowerPoint, Outlook, Teams, SharePoint, OneNote, Access, Project, …): 1,462 software records by category, of which 18 declared directly in the SILL.

| Microsoft product | Software records (any basis) | declared in SILL |
|---|---:|---:|
| Microsoft Teams | 566 | 3 |
| Microsoft Clipchamp | 324 | 2 |
| Microsoft Access | 281 | 2 |
| Microsoft Word | 252 | 3 |
| Microsoft Excel | 252 | 3 |
| Microsoft OneNote | 210 | 2 |
| Microsoft Project | 193 | 3 |
| Microsoft SharePoint | 173 | 1 |
| Microsoft 365 / Microsoft Office (kontorpakke) | 122 | 0 |
| Microsoft Office | 122 | 4 |
| Microsoft PowerPoint | 122 | 2 |
| Microsoft 365 / Microsoft Office (templates) | 64 | 0 |
| Microsoft Outlook | 14 | 1 |


## Known limits

- Coverage = the catalogues and forges listed above. Catalogues without a readable listing are in `unreadable.json` (git.egov.bg API 403; NL OSS register API key; EU OSS Catalogue export) and in the taxonomy's `unreadable.json` (GEMMA Softwarecatalogus, Common Ground, CTT…).
- Forge catalogues (code.gouv.fr, openCoDE, code.europa.eu, GitHub orgs) list *repositories*, not products: many records are libraries, configuration or documentation repos. `n_catalogues` and the presence in a curated catalogue (Developers Italia, SILL, Comptoir, openCoDE directory, EU OSS, OpenCatalogi) separate products from plain repos.
- Matching relies on repo URLs: the same software listed with a homepage instead of a repository, or with an unrelated mirror, is not merged; those pairs appear as name candidates for review.
- Categories for forge listings come only from topics using publiccode.yml codes and from verified example names, so most forge repos have no category.
- `last_update` semantics differ by catalogue (metadata modification vs last push); staleness diffs are indicative.
- publiccode.yml `maintenance.contractors` and `usedBy` are copied as published (organisations; a contractor may be a sole trader).
- Mirrors are detected only when declared (Forgejo, GitHub API); GitLab import mirrors are not visible anonymously → candidate `mirror` relations by identical owner/name.
- Repository health is a snapshot of 2026-12-29; GitLab archived flags come from the forge listing or the per-project API (only for repos with a declared licence or a curated-catalogue listing).
