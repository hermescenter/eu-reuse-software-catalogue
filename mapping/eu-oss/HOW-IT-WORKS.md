# How the EU OSS Catalogue works

*Issue [#7](https://github.com/hermescenter/eu-reuse-software-catalogue/issues/7) (and federation section for [#8](https://github.com/hermescenter/eu-reuse-software-catalogue/issues/8)). Researched 2026-12-14 by an AI agent (Claude Opus 5.5, Claude Code); pending human review. Every claim cites a source and the date it was consulted. "Inferred" marks conclusions drawn from code or data rather than stated by the operator.*

The **EU Open Source Solutions Catalogue** (EU OSS Catalogue, <https://interoperable-europe.ec.europa.eu/eu-oss-catalogue>) is a section of the European Commission's Interoperable Europe Portal. It does not hold code and it does not accept direct submissions. Once a day it pulls lists of repositories from national catalogues, a few forges and GitHub organisations, and one manual list. It then reads each repository's **publiccode.yml**, validates it, and stores one Drupal page ("node") per repository.

Its main source is the portal's own open code. The portal is the *digit-joinup-reference* repository on the Commission's public GitLab, and the catalogue is the Drupal module [`web/modules/custom/eu_oss_catalogue`](https://gitlab.dhs.tech.ec.europa.eu/ec-europa/digit-joinup-reference/-/tree/592e197317c563a2afa0348878fecda3de6e94b9/web/modules/custom/eu_oss_catalogue). We read commit `592e1973` (2026-12-11), which matches portal release 2.18.1 shown in the site footer, on 2026-12-14. Below, `MOD/` stands for that module path at that commit and `CFG/` for `config/sync/` of the same repository. Links are pinned to the commit.

## 1. In one paragraph

A daily cron job (`CFG/ultimate_cron.job.eu_oss_catalogue_cron.yml`, rule `0+@ 2 * * *`, at most `cron_max_runs_per_day: 2` per `CFG/eu_oss_catalogue.settings.yml`) queues one fetch job per **provider**. Each provider plugin produces a list of repository URLs: from a catalogue API (Developers Italia, the Dutch OSS register), a JSON URL list (code.gouv.fr *Awesome*, offentligkod.se, avoinkoodi.fi, Fedict/ospo), or a scan of a whole GitLab instance or GitHub organisation (openCoDE, code.europa.eu, gov-cy, amagovpt, ogcio, StadGent). Hosting-platform plugins then read each repository through the GitHub GraphQL API (authenticated), the GitLab GraphQL/REST API (anonymous) or the Bitbucket API. They collect `publiccode.yml` from the default branch, the latest release tag and date, stars, forks, open issues and merge requests. The file is validated by a hosted instance of [italia/publiccode-validator-api](https://github.com/italia/publiccode-validator-api): an invalid file blocks the creation of a new solution and freezes an existing one. A queue worker maps publiccode.yml keys to Drupal fields. Solutions are keyed on the git URL, so a repository reached from two providers is a single page that lists both sources. When a provider stops returning a repository, the solution loses that source and is archived once it has none left. A separate weekly job computes the Developers Italia **vitality index**. Sources: `MOD/README.md`, `MOD/src/EuOssCatalogue.php`, `MOD/src/EuOssCatalogueParserPluginBase.php`, `MOD/modules/eu_oss_vitality_index/README.md` (all consulted 2026-12-14).

## 2. Scope, owner, governance

| Fact | Source (consulted) |
|---|---|
| A "cloud-based repository of open source solutions developed by or for, or which are useful for public sector bodies across the EU"; **led by the European Commission**, funded by the **FOSSEPS** Pilot Project and the **FOSSEPS 2** Preparatory Action. | [About page](https://interoperable-europe.ec.europa.eu/eu-oss-catalogue/about) (2026-12-14) |
| "A federated platform that aggregates OSS from national, regional and local catalogues across EU Member States using public APIs", plus "exceptional standalone open source software and notable third-party tools". | About page (2026-12-14) |
| Launched **31 March 2025** with "over 640 solutions" from five catalogues: Awesome CodeGouvFr, Code Europa EU, Developer Overheid, Developers Italia, Open CoDE. | [Launch news](https://interoperable-europe.ec.europa.eu/interoperable-europe/news/eu-open-source-solutions-catalogue-now-live), published 31/03/2025 (2026-12-14, read through a fetch service: HTTP 429 from our server) |
| "More than 1,000 open source solutions … sourced from 12 national and regional catalogues"; moved "from its initial minimum viable product (MVP) phase to full production"; the Preparatory Action "advanced the governance of the publiccode.yml metadata standard". | [FOSSEPS key outcomes](https://interoperable-europe.ec.europa.eu/collection/ec-ospo/news/fosseps-preparatory-action-key-outcomes-and-achievements), published 11/06/2026 (2026-12-14) |
| "Adding a valid publiccode.yml file is now a prerequisite for onboarding"; a publiccode.yml Steering Committee of six members was set up. | [OSOR news](https://interoperable-europe.ec.europa.eu/collection/open-source-observatory-osor/news/publiccodeyml-and-public-sector-open-source-software), 14/01/2026 (2026-12-14) |
| Conditions to join: (1) scope (complete, standalone OSS for the public sector); (2) public git repository; (3) a `publiccode.yml` in the repository; (4) the source catalogue exposes its data through a **public API** "enabling automated federation and synchronisation". | About page (2026-12-14) |
| Legal frame: the catalogue is part of the Interoperable Europe Portal, so **Art. 8(3)** of the Interoperable Europe Act (Reg. (EU) 2024/903) applies. The publiccode.yml, public git and public API conditions are "current practical conditions for that specific integration route, not … general legal requirements of Article 8(4)". | [Guidelines, pathway 6](https://interoperable-europe.ec.europa.eu/collection/guidelines-sharing-interoperability-solutions/pathway-6) (2026-12-14, through a fetch service) |
| Stated priorities: more Member State catalogues, front- and back-end improvements, publiccode.yml adoption and governance, data quality. | About page (2026-12-14) |
| Feedback goes through the portal contact form only; no named team, mailing list or public issue tracker for the catalogue. | About page; launch news (2026-12-14) |

Code ownership and history: the module's own `MOD/publiccode.yml` declares `url: https://code.europa.eu/digit-b2/eu_oss_catalogue`, `softwareVersion 0.1`, `releaseDate 2023-10-01` and describes it as "the first MVP". That repository is not public (it is not listed by the code.europa.eu API). A 2023 prototype by an individual developer, [itamair/eu_oss_catalogue_section](https://github.com/itamair/eu_oss_catalogue_section) (consulted 2026-12-14), already used Drupal *migrate* to read `api.developers.italia.it/v1/software` and the openCoDE and code.europa.eu GitLab APIs. The production module is a rewrite that keeps the same idea.

## 3. Data model

A solution is a Drupal node of type `oss_solution` with fields prefixed `oss_`. Contacts and contractors are separate node types (`oss_contact`, `oss_contractor`). Each field declares in its configuration which publiccode.yml path feeds it (`MOD/config/install/field.field.node.oss_solution.*.yml`, third-party setting `eu_oss_catalogue.publiccode_yml.resolvers`, consulted 2026-12-14):

| EU OSS field | Source | Notes |
|---|---|---|
| title | `name` | |
| `oss_git_url` | provider / `url` | **the identity key** (`loadByProperties(['oss_git_url' => …])`) |
| `oss_landing_url`, `oss_logo` | `landingURL`, `logo` | logo verified as an absolute URL |
| `oss_short_description`, `oss_long_description`, `oss_features`, `oss_documentation`, `oss_screenshots` | `description/[lang]/…` | **translatable**: one Drupal translation per description language |
| `oss_categories` | `categories` | vocabulary `oss_category` (106 publiccode terms). Unknown values are logged and still created, which is why the facet holds free-text values such as "digital citizenship" |
| `oss_development_status`, `oss_software_type`, `oss_platforms` | `developmentStatus`, `softwareType`, `platforms` | |
| `oss_license` | `legal/license` | vocabulary `oss_licence` |
| `oss_owner` | `legal/mainCopyrightOwner` | free text, no identifier |
| `oss_maintenance_type`, `oss_maintenance_contacts`, `oss_maintenance_contractors` | `maintenance/…` | contacts/contractors become nodes (person names are published on the site; we do not copy them) |
| `oss_available_languages` | `localisation/availableLanguages` | |
| `oss_scope` | `intendedAudience/scope` | |
| `oss_used_by` | `usedBy` | free-text vocabulary |
| `oss_release_date`, `oss_software_version` | **forge**: latest release tag and date; publiccode.yml `releaseDate`/`softwareVersion` only when the forge has no release (`preserve_not_empty`) | |
| `oss_git_stars`, `oss_git_forks`, `oss_git_open_issues`, `oss_git_open_pull_requests`, `oss_git_description`, `oss_default_branch`, `oss_platform_reference`, `oss_hosting_platform` | **forge API** | |
| `oss_source` | provider(s) | multi-valued: one solution, several sources |
| `oss_publiccode_yml_content`, `oss_publiccode_yml_version`, `oss_source_hash` | raw file, version, hash | stored but not exposed |
| `oss_validation_status`, `oss_validation_issues`, `oss_archived` | validator / cleanup | |
| `oss_vitality_index`, `oss_vitality_index_range` | computed weekly (submodule) | |

**Not mapped**: `applicationSuite`, `isBasedOn`, `dependsOn`, `roadmap`, `inputTypes`/`outputTypes`, `intendedAudience.countries`, `localisation.localisationReady`, `legal.repoOwner`, `organisation.uri`, `fundedBy`, `description.*.apiDocumentation`/`videos`/`awards`, and every country section (e.g. the Italian `it:` block on accessibility conformance, interoperability, SPID/CIE/pagoPA, `riuso.codiceIPA`). These are read but dropped. `coverage.py` measures the loss (see [GAPS.md](GAPS.md#metadata-loss)).

**Not ADMS-AP.** EU OSS solutions are ordinary Drupal nodes. They are not the ADMS-AP RDF "interoperability solutions" that the older Joinup part of the portal manages (`joinup_rdf`, `sparql_endpoint` modules). Our `catalogues.json` listed the catalogue's metadata as "ADMS-AP 2.01 (JSON-LD)"; this is corrected to publiccode.yml in this change. The site's REST configuration enables `GET` on nodes in `jsonld`, `rdfxml`, `turtle`… with cookie authentication (`CFG/rest.resource.entity.node.yml`). Whether anonymous users may read `oss_solution` nodes that way is **not verified** (see `unreadable.json`).

## 4. Identifiers and URLs

- Internal id: the Drupal node id, not shown in the public URL.
- Public URL: `/eu-oss-catalogue/solutions/[node:title]` (`CFG/pathauto.pattern.node__oss_solution.yml`). The slug comes from the **name**, so homonyms get `-0`, `-1` suffixes (`openproject`, `openproject-1`; `domismp-0`) and a renamed project probably gets a new URL (inferred; pathauto update behaviour not checked).
- No identifier of the source catalogue entry is kept: no Developers Italia UUID, no openCoDE project id (only `oss_platform_reference`, the forge-side reference). The link back to the source is the provider label alone. Cross-catalogue deduplication relies only on the exact git URL.
- 24 language prefixes (`/it/…`, `/de/…`); the portal marks some content as machine-translated (launch news page, 2026-12-14). Joinup's configuration includes the EC **eTranslation** connector (`CFG/tmgmt.translator.ec_etranslation.yml`). Whether solution descriptions are machine-translated automatically is not verified, but the English QGIS description reads like a machine translation of the Italian text ("LPG", "c + +"; harvest cache 2026-12-13).

## 5. API, endpoints, access

| Endpoint | Status (date) | Evidence |
|---|---|---|
| `/eu-oss-catalogue/solutions?page=N` (20 per page, server-rendered, facets by category, status, scope, software type, source) | readable, but WAF throttles to about 1 page/min (HTTP 429 "Sorry" page) | `mapping/software/harvest/h_eu_oss.py`, harvest 2026-12-13 |
| `/eu-oss-catalogue/solutions/<slug>` | readable as above | harvest cache, 1,286 pages |
| `/eu-oss-catalogue/source/<provider_id>` | one page per source (type, country, description, weblinks); no counts, no API URL | [developers_italia](https://interoperable-europe.ec.europa.eu/eu-oss-catalogue/source/developers_italia) (2026-12-14) |
| `/eu-oss-catalogue/feed.xml`, `/jsonapi` | 429 / 404 | `mapping/software/unreadable.json` (2026-12-13) |
| Bulk export, change feed, SPARQL, OAI-PMH, DCAT/ADMS-AP | **none found** for EU OSS solutions | module routes are admin-only (`MOD/eu_oss_catalogue.routing.yml`) |

The catalogue therefore **consumes** public APIs but **offers none**. Our [catalogue audit](../catalogue-audit/README.md) scores it 41/100 (audit of 2026-12-14 on the complete harvest; 44 on the partial one), mainly for this reason.

## 6. Federation and synchronisation (issue #12)

Machine-readable: [`federation.json`](federation.json) (each provider with endpoint, mechanism, our matching catalogue and evidence links). Source lists as read by us on 2026-12-14: [`sources-2026-12-14.json`](sources-2026-12-14.json) (`fetch_sources.py`, stage `eu-oss-sources`).

| Provider (label on the site) | Plugin id | Mechanism | What is read | EU OSS solutions (2026-12-12) |
|---|---|---|---|---:|
| Developers Italia (IT) | `developers_italia` | catalogue API | `api.developers.italia.it/v1/software?all=false` (active records); each repository is then read on its forge, and the repository's own publiccode.yml is preferred to the catalogue copy | 588 |
| Open Code (DE) | `hosting_platform:open_code` | forge scan | every public project of `gitlab.opencode.de` with a publiccode.yml (GitLab GraphQL), **not** the curated openCoDE Softwareverzeichnis | 572 |
| Code Europa EU | `hosting_platform:code_europa_eu` | forge scan | every public project of `code.europa.eu` with a publiccode.yml | 29 |
| Offentligkod.se (SE) | `offentligkod_se` | URL list | `offentligkod.se/api/` → `katalog[].url` | 29 |
| Awesome CodeGouvFr (FR) | `awesome_code_gouv_fr` | URL list | `code.gouv.fr/data/awesome.json` (20 projects), not the SILL nor the 17,851 repositories | 14 |
| Open Code Belgium (BE) | `imio` | URL list | `raw.githubusercontent.com/Fedict/ospo/…/projects.json` (FPS BOSA OSPO list, 10 projects); the plugin id and weblink say IMIO | 8 |
| Developer Overheid (NL) | `developer_overheid` | catalogue API (**API key**) | `api.developer.overheid.nl/oss-register/v1/repositories?publiccode=true` | 7 |
| OGCIO Building Blocks (IE) | `hosting_platform:ogcio` | GitHub org scan | `github.com/ogcio` | 2 |
| Avoinkoodi.fi (FI) | `avoinkoodi_fi` | URL list | three JSON files over plain `http://`, many entries are organisation or web URLs | 1 |
| Dept. of IT Services (CY) | `hosting_platform:dmrid_dits` | GitHub org scan | `github.com/gov-cy` | 1 |
| ARTE (PT) | `hosting_platform:arte` | GitHub org scan | `github.com/amagovpt` | 1 |
| City of Ghent (BE, local) | `hosting_platform:city_of_ghent` | GitHub org scan | `github.com/StadGent` | 1 |
| Other | `custom:other` | manual list | [`code.europa.eu/eu-oss-catalogue/conf`](https://code.europa.eu/eu-oss-catalogue/conf) `projects.json` (confirmed 2026-12-14: plugin [`joinup_oss_catalogue/.../Provider/CustomOther.php`](https://gitlab.dhs.tech.ec.europa.eu/ec-europa/digit-joinup-reference/-/blob/592e197317c563a2afa0348878fecda3de6e94b9/web/modules/custom/joinup_communities/joinup_oss_catalogue/src/Plugin/eu_oss_catalogue/Provider/CustomOther.php), `apiUrl` `https://code.europa.eu/eu-oss-catalogue/conf/-/raw/main/projects.json`, outside the `eu_oss_catalogue` module), updated through merge requests (52 MRs, 2025-12-02 → 2026-11-26) whose CI runs the publiccode.yml parser on new GitHub, gitlab.com and codeberg.org URLs. 35 of its 37 URLs are exactly the 35 "Other" solutions | 35 |

Provider plugins: `MOD/src/Plugin/eu_oss_catalogue/Provider/*.php`; hosting-platform configs: `CFG/eu_oss_catalogue.hosting_platform.*.yml` (consulted 2026-12-14). The About page table lists the same 12 sources plus "Other".

**Protocol.** The catalogue never exchanges ADMS-AP or DCAT-AP. It reads a list of git URLs from each source (any JSON, with configurable root and URL keys) and then the `publiccode.yml` in each repository through the forge's API. National catalogues are used as **lists of pointers**. Their own enrichments (Developers Italia publisher codes, openCoDE directory curation, offentligkod descriptions) are not taken, except that Developers Italia's copy of publiccode.yml is used when the repository has none.

**Frequency.** Fetch jobs are queued once a day; solutions are created and updated by the queue worker on later cron runs. The vitality index is computed weekly (`CFG/eu_oss_vitality_index.settings.yml`: `cron_frequency: 7`; job launched daily at 04:00). The About page promises "seamless synchronisation" but states no schedule (2026-12-14).

**Supported forges.** Hosting-platform plugins exist for GitHub, gitlab.com, self-hosted GitLab and Bitbucket (`MOD/src/Plugin/eu_oss_catalogue/HostingPlatform/`). **Forgejo/Gitea (Codeberg, code.overheid.nl), SourceHut, plain git, Mercurial and SVN are not supported.** As a result, `codeberg.org/liberaforms/server` was accepted in the conf repository on 2026-04-16 but does not appear in the catalogue, and the Dutch government forge `code.overheid.nl` cannot be scanned.

**Observed failures and losses** (details and numbers: [GAPS.md](GAPS.md#sync-loss-provider-source-list--eu-oss-catalogue)):
- Developer Overheid needs an API key that the portal holds and the public does not: the Dutch source list is not reproducible.
- avoinkoodi.fi lists organisation URLs (`github.com/omahoito`) and web pages: 1 of 54 URLs reaches the catalogue.
- offentligkod.se lists many non-repository URLs (project or vendor websites).
- An invalid publiccode.yml freezes a solution (`MOD/README.md`, "For existing solutions (updates)"): 21 % of the solutions we harvested do not show "publiccode.yml is valid".
- Unit mismatch: whole-forge scans list every repository with a publiccode.yml (helm charts, build repos, upstream mirrors) as separate "solutions", e.g. `zammad`, `zammad-opencode-build`, `zammad-upstream-chart`.

## 7. Update cycle of a single solution

1. Daily fetch: the provider returns the URL; the hosting platform returns the project with its publiccode.yml.
2. Validation (publiccode-validator-api at `CFG/eu_oss_catalogue.settings.yml: publiccode_api_url`, an AWS App Runner host): invalid + new → rejected; invalid + existing → only timestamps and hash updated.
3. Parse: forge data overwrites stars, forks, issues and the latest release; publiccode fields are re-resolved, and the language with most `features` becomes the node language (`MOD/src/Plugin/eu_oss_catalogue/Parser/PublicCodeYml.php`, `getRelevantLangcode`).
4. A new revision is saved with a log message ("Update, because data has been changed in …").
5. Cleanup after the fetch: missing from the provider → provider removed → archived if no provider is left.

## 8. What this means for our project

- The EU OSS Catalogue is a **publiccode.yml aggregator over forges**, not a federation of catalogue records. Its coverage of a country is bounded by (a) whether a national source is a provider and (b) how many repositories carry a valid publiccode.yml.
- It keeps none of the identifiers needed to link back to source catalogue entries or across forks, mirrors and variants (`isBasedOn` is dropped). Our `mapping/software` model (SOFTWARE-IDENTITY) holds that information; the EU catalogue does not.
- With no export, other services cannot build on it without scraping; the proposal in [`docs/EU-INDEX-PROPOSAL.md`](../../docs/EU-INDEX-PROPOSAL.md) starts from this.

## 9. Corrections to earlier records in this repository

- `catalogues/build_catalogues.py` → `catalogues.json`: EU OSS `metadata` "ADMS-AP 2.01 (JSON-LD)" → publiccode.yml; count `n/v` → 1,286 (2026-12-12/13).
- Same file, ES CTT: "federated with EU OSS catalogue" → not a provider on 2026-12-14.
- `catalogues/build_catalogues.py` wrote `catalogues.json`/`.csv` into the working directory instead of `catalogues/`; fixed.

## 10. Open questions

- Is anonymous `GET /node/{nid}?_format=jsonld` allowed for `oss_solution`? (Not tried: rate limits.)
- ~~How is the "Other" (`custom:other`) provider configured?~~ Answered 2026-12-14: it reads the conf repository's `projects.json` (`CustomOther.php` in the `joinup_oss_catalogue` module, see §6).
- Additional facts found while drafting the export proposal (issue #16, [`proposals/eu-oss-api/README.md`](../../proposals/eu-oss-api/README.md), all at commit `592e1973`, consulted 2026-12-14): archived solutions are hidden from everyone without `administer eu oss catalogue` ([`MOD/src/Hook/EuOssCatalogueAccessHooks.php`](https://gitlab.dhs.tech.ec.europa.eu/ec-europa/digit-joinup-reference/-/blob/592e197317c563a2afa0348878fecda3de6e94b9/web/modules/custom/eu_oss_catalogue/src/Hook/EuOssCatalogueAccessHooks.php)); no role in `CFG/user.role.*.yml` has `restful get entity:node` (anonymous and authenticated have only `restful get assessment_report`), so the REST resource for nodes is probably not open to the public (Drupal core behaviour not verified); when the language with the most features changes, the parser deletes and re-creates the node (`MOD/src/Plugin/eu_oss_catalogue/Parser/PublicCodeYml.php`, as read by the drafting agent), losing its revision history; `joinup_oss_catalogue` flags translations for re-translation by TMGMT jobs with eTranslation enabled, which suggests machine translation of descriptions (job configuration not verified).
- Are solution descriptions machine-translated by eTranslation, and are the translations marked?
- Does a title change create a new URL alias (pathauto update action), breaking links?
- Who decides which catalogues become providers, and is there a written onboarding procedure beyond the About page?

## Sources (all consulted 2026-12-14 unless stated)

- About page: <https://interoperable-europe.ec.europa.eu/eu-oss-catalogue/about>
- Launch news (31/03/2025): <https://interoperable-europe.ec.europa.eu/interoperable-europe/news/eu-open-source-solutions-catalogue-now-live>
- FOSSEPS outcomes (11/06/2026): <https://interoperable-europe.ec.europa.eu/collection/ec-ospo/news/fosseps-preparatory-action-key-outcomes-and-achievements>
- OSOR on publiccode.yml (14/01/2026): <https://interoperable-europe.ec.europa.eu/collection/open-source-observatory-osor/news/publiccodeyml-and-public-sector-open-source-software>
- Guidelines pathway 6: <https://interoperable-europe.ec.europa.eu/collection/guidelines-sharing-interoperability-solutions/pathway-6>
- data.europa.eu news (11/03/2026): <https://data.europa.eu/en/news-events/news/discover-eu-open-source-solutions-catalogue-strengthening-collaboration-across>
- Portal source code, module and config: <https://gitlab.dhs.tech.ec.europa.eu/ec-europa/digit-joinup-reference> @ `592e197317c563a2afa0348878fecda3de6e94b9`
- "Other" list: <https://code.europa.eu/eu-oss-catalogue/conf> (`projects.json`, `.gitlab-ci.yml`, merge requests)
- Prototype (2023): <https://github.com/itamair/eu_oss_catalogue_section>
- publiccode.yml standard: <https://yml.publiccode.tools/>; validator: <https://github.com/italia/publiccode-validator-api>; vitality ranges: <https://github.com/italia/publiccode-crawler/blob/main/vitality-ranges.yml>
- Our harvest: `mapping/software/listings-eu-oss-catalogue-2026-12-13.jsonl`, facets `mapping/taxonomy/sources/eu-oss-catalogue-facets-2026-12-12.json`
- Unreadable or unverified URLs: [`unreadable.json`](unreadable.json)
