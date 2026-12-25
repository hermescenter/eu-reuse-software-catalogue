# Catalogue audit: how easy is each software catalogue to crawl and keep up to date?

Generated 2026-12-25 by `audit.py` (stage `catalogue-audit`, track C) from the track S harvest, repository health, access checks and the light checks in `mapping/catalogue-audit/checks-2026-12-25.json`. Machine-readable: `audit.json` (per catalogue: scores, findings with evidence, prioritised recommendations). Public dashboard: `/en/catalogue-health/`; JSON `/api/catalogue-audit.json`.

Scores describe how **reusable by machines** a catalogue is today, as we measured it: they are not a ranking of the catalogues' value, nor of the software they list. A low score often reflects a choice that made sense locally (e.g. a small curated list on a web page). Every score has dated evidence; corrections are welcome (issues or pull requests).

## Method

1. **Scope:** every catalogue, registry, aggregator, forge and public-sector GitHub organisation harvested in track S (`mapping/software/`), plus the EU OSS Catalogue and the openCoDE directory (harvests still running: partial data, flagged).
2. **Offline evidence:** listings as published (`listings-*.jsonl`), repository reachability and forge-detected licences (`repo-health.jsonl`), typed differences (`diffs.jsonl`), the harvesters' notes on how each source had to be read (`harvest/*.py`), unreadable sources and access-check rounds (`mapping/data/access-checks/`, `access-failures.jsonl`), the catalogue records (`catalogues/catalogues.json`, `mapping/data/deep-catalogues-*.json`) and the EU OSS Catalogue source facet (`mapping/taxonomy/sources/eu-oss-catalogue-facets-2026-12-12.json`). Curated facts are in `profiles.py` with source and date.
3. **Light checks (`audit.py --probe`):** robots.txt and sitemap, API headers (pagination, rate limits, updated-since filter), API documentation URL, a contact page on the maintainer's website, publiccode.yml count per GitHub organisation (GitHub code search, lower bound), SPDX licence list. Read only, >= 5 s between requests to one host; no requests to the EU OSS Catalogue host while its harvest runs (Wayback Machine used instead); residential route only to diagnose a refusal. Functional contact addresses are kept outside the repository.
4. **Scoring:** each criterion 2 (good), 1 (partial), 0 (missing or blocking), or not applicable (e.g. sitemaps for GitHub organisations). Catalogue score = points / (2 x applicable criteria) x 100. Bands: good >= 75, fair 50-74, needs work < 50.
5. **Recommendations:** one per criterion below 2, prioritised: *high* = a blocker for crawling (API, bulk export, bot/WAF access, rate limits, JavaScript) or missing core data (repository links, licences, standard metadata) at 0; *medium* = other 0s and partial blockers/freshness; *low* = the rest. Each states the evidence and the expected benefit for public bodies and reuse.

## Criteria and rubric

| Criterion | Group | 2 = good | 1 = partial | 0 = missing |
|---|---|---|---|---|
| Machine-readable API (`api`) | Access for crawlers | documented, keyless read API | API exists but needs a key or is undocumented/static only | no API: HTML scraping or browser needed |
| Bulk export (`bulk`) | Access for crawlers | complete dump in one or few files | complete list only by paging or many detail requests | no export |
| Pagination and filters (`pagination`) | Access for crawlers | paged API with filters | HTML pages only / limited filters | no way to page through all entries |
| Rate limits (`rate_limits`) | Access for crawlers | no throttling observed, or limits documented with standard headers | workable but undocumented limits or throttling | aggressive throttling (HTTP 429) blocks complete harvesting |
| Bot / WAF access (`bot_access`) | Access for crawlers | readable by an identified crawler from a datacenter IP | readable only with workarounds (other user-agent, residential IP) | blocked from every route or only a headless browser passes |
| Readable without JavaScript (`server_rendered`) | Access for crawlers | JSON or server-rendered HTML | server-rendered but behind a JavaScript challenge | client-side rendering only |
| robots.txt and sitemap (`discovery`) | Access for crawlers | robots.txt allows the catalogue and a sitemap with lastmod exists | one of the two | neither |
| Incremental updates (`incremental`) | Keeping copies up to date | change feed or documented updated-since filter | records carry update dates (or sitemap lastmod) but no feed/filter | no update information |
| Stable identifiers (`stable_ids`) | Keeping copies up to date | stable id and a permanent page per entry | id but no per-entry page | no stable id |
| Standard metadata (`std_metadata`) | Metadata quality | publiccode.yml / DCAT-AP / ADMS-AP / DOAP / schema.org exposed | partly standard, or standard used internally but not exposed | own format only |
| Repository URLs (`repo_urls`) | Metadata quality | >= 90 % of entries link a repository and >= 95 % of links are publicly reachable | partly | few links or many dead/private links |
| Licences (SPDX, consistent) (`licences`) | Metadata quality | declared as SPDX ids, consistent with the forge | declared for part of the entries, or not SPDX | mostly missing |
| Maintainer organisation (`maintainer`) | Metadata quality | structured organisation field (with identifier) | name only / partial | missing |
| Shared category vocabulary (`categories`) | Metadata quality | >= 60 % of entries mapped to a shared vocabulary | 15-59 % | < 15 % |
| Multilingual metadata (`multilingual`) | Metadata quality | >= 20 % of entries in two or more languages | some | none |
| Open licence of the metadata (`metadata_licence`) | Openness and federation | explicit open licence verified | stated as open, licence text not verified | no licence statement found |
| Federation with the EU OSS Catalogue (`federation`) | Openness and federation | source of the EU OSS Catalogue covering >= 50 % of its entries | partial (small share, or indirectly through a federated catalogue) | not federated |
| Contact / feedback channel (`contact`) | Openness and federation | contact page found on the maintainer's website | only a homepage or forge profile | none found |

## Results

**58 catalogues/sources audited** ([('forge-org', 33), ('forge', 12), ('catalogue', 8), ('aggregator', 3), ('registry', 2)] by kind). Score distribution: median 53, min 36, max 80; bands: good 4, fair 37, needs work 17.

| Catalogue | Maintainer | Country | Kind | Listings | Score | Top recommendation |
|---|---|---|---|---:|---:|---|
| `code-europa-eu` code.europa.eu | European Commission (DG DIGIT) | EU | forge | 2,305 | 80 | Expose a standard metadata format (medium) |
| `cz-code-gov-cz` Portál otevřeného kódu (code.gov.cz) | Digital and Information Agency (DIA) | CZ | forge | 29 | 75 | Federate with the EU OSS Catalogue (medium) |
| `ee-koodivaramu` Koodivaramu (State GitLab) | Information System Authority (RIA) | EE | forge | 561 | 75 | Federate with the EU OSS Catalogue (medium) |
| `it-developers-italia` Developers Italia - Catalogo del software open source | AgID / Dipartimento per la trasformazione digitale | IT | catalogue | 648 | 75 | Publish a complete bulk export (medium) |
| `de-opencode` openCode (Open CoDE) | ZenDiS (Zentrum für Digitale Souveränität) for Bund and Länder | DE | forge | 3,542 | 73 | Document rate limits and allow polite crawlers (medium) |
| `gr-grnet-gitlab` GRNET self-hosted GitLab (public projects) | GRNET - National Infrastructures for Research and Technology | GR | forge | 139 | 71 | Federate with the EU OSS Catalogue (medium) |
| `it-puglia-oros-git` Regione Puglia GitLab (oros-git) | Regione Puglia / InnovaPuglia | IT | forge | 23 | 71 | Classify entries with a shared vocabulary (medium) |
| `nl-code-overheid` code.overheid.nl | Dutch government (Ministry of the Interior and Kingdom Relations) | NL | forge | 248 | 68 | Add a change feed or an updated-since filter (medium) |
| `ch-oss-catalog` OSS-Katalog (opensource.admin.ch) | Swiss Federal Chancellery | CH | catalogue | 187 | 67 | Publish a complete bulk export (medium) |
| `fr-adullact-forge` Forge ADULLACT (gitlab.adullact.net) | ADULLACT | FR | forge | 390 | 67 | Add a recognised LICENSE file to every repository (high) |
| `it-bz-fuss-gitlab` FUSS GitLab (Provincia autonoma di Bolzano) | Autonomous Province of Bolzano (FUSS project) | IT | forge | 46 | 67 | Add a recognised LICENSE file to every repository (high) |
| `de-muenchen-opensource` it-at-m on GitHub | City of Munich - it@M / OSPO | DE | forge-org | 228 | 64 | Add publiccode.yml to reusable repositories (medium) |
| `it-consiglio-puglia-gitlab` Consiglio Regionale della Puglia GitLab | Consiglio regionale della Puglia | IT | forge | 0 | 64 | Check repository links and fix dead or private ones (high) |
| `it-italia-software` italia-software on GitHub | Dipartimento per la trasformazione digitale (Developers Italia) | IT | forge-org | 13 | 64 | Add a recognised LICENSE file to every repository (high) |
| `it-salerno-riuso` Comune di Salerno - riuso GitLab | Comune di Salerno | IT | forge | 0 | 64 | Check repository links and fix dead or private ones (high) |
| `nl-design-system` nl-design-system on GitHub | NL Design System (BZK-funded community) | NL | forge-org | 50 | 64 | Add publiccode.yml to reusable repositories (medium) |
| `fr-sill` SILL - Socle interministériel de logiciels libres | DINUM (Pôle Open Source et Communs Numériques) | FR | catalogue | 672 | 62 | Check repository links and fix dead or private ones (high) |
| `de-opencode-softwareverzeichnis` openCoDE Softwareverzeichnis | ZenDiS (Zentrum für Digitale Souveränität) for Bund and Länder | DE | catalogue | 442 | 61 | Offer a documented, keyless read-only API (high) |
| `fr-code-gouv` code.gouv.fr - public-sector source code repositories | DINUM (Pôle Open Source et Communs Numériques) | FR | aggregator | 17,851 | 59 | Expose a standard metadata format (high) |
| `bg-egov` governmentbg on GitHub | Ministry of e-Government (BG) | BG | forge-org | 200 | 57 | Add publiccode.yml to reusable repositories (high) |
| `ch-swiss` swiss on GitHub | Swiss Federal Chancellery | CH | forge-org | 59 | 57 | Add publiccode.yml to reusable repositories (medium) |
| `cy-gov-cy` gov-cy on GitHub | Deputy Ministry of Research, Innovation and Digital Policy (DSF) | CY | forge-org | 31 | 57 | Add publiccode.yml to reusable repositories (medium) |
| `fr-lasuite` suitenumerique on GitHub | DINUM (La Suite numérique) | FR | forge-org | 44 | 57 | Add publiccode.yml to reusable repositories (medium) |
| `it-umbria-rcb` RegioneUmbria-RCB on GitHub | Regione Umbria | IT | forge-org | 4 | 57 | Add a recognised LICENSE file to every repository (high) |
| `pt-ama` amagovpt on GitHub | ARTE - Agência para a Reforma Tecnológica do Estado | PT | forge-org | 94 | 57 | Add a recognised LICENSE file to every repository (high) |
| `se-digg` diggsweden on GitHub | Digg - Agency for Digital Government | SE | forge-org | 95 | 57 | Add publiccode.yml to reusable repositories (medium) |
| `nl-oss-register` Open Source Register (developer.overheid.nl) | Developer Overheid (Dutch government, Ministry of the Interior / Logius) | NL | registry | 3,238 | 56 | Publish a complete bulk export (high) |
| `ch-opencode-swiss` opencode.swiss discovery mirror | opencode.swiss (Swiss public-sector forge initiative) | CH | aggregator | 2,438 | 53 | Declare licences as SPDX identifiers, consistent with the code (high) |
| `dpga` Digital Public Goods Registry | Digital Public Goods Alliance | INT | registry | 259 | 53 | Check repository links and fix dead or private ones (high) |
| `be-imio` IMIO on GitHub | iMio (intercommunale for Walloon local authorities) | BE | forge-org | 394 | 50 | Add a recognised LICENSE file to every repository (high) |
| `be-vlaanderen` Informatievlaanderen on GitHub | Digitaal Vlaanderen (Flemish Government) | BE | forge-org | 336 | 50 | Add publiccode.yml to reusable repositories (high) |
| `ee-egov` e-gov on GitHub | Information System Authority (RIA) | EE | forge-org | 92 | 50 | Add publiccode.yml to reusable repositories (high) |
| `gr-govgr` govgr on GitHub | Hellenic Republic Digital Service (gov.gr) | GR | forge-org | 1 | 50 | Add publiccode.yml to reusable repositories (high) |
| `gr-grnet` grnet on GitHub | GRNET - National Infrastructures for Research and Technology | GR | forge-org | 208 | 50 | Add publiccode.yml to reusable repositories (high) |
| `it-italia-github` italia on GitHub | Dipartimento per la trasformazione digitale / AgID (Developers Italia) | IT | forge-org | 442 | 50 | Add publiccode.yml to reusable repositories (medium) |
| `mt-govmt-mita` GOVMT-MITA on GitHub | Malta Information Technology Agency (MITA) | MT | forge-org | 8 | 50 | Add publiccode.yml to reusable repositories (high) |
| `nl-open-webconcept` OpenWebconcept on GitHub | Open Webconcept (municipal community) | NL | forge-org | 60 | 50 | Add publiccode.yml to reusable repositories (high) |
| `pt-azores` GovernoRegionalAcores on GitHub | Governo Regional dos Açores | PT | forge-org | 12 | 50 | Add publiccode.yml to reusable repositories (high) |
| `pt-dgt` dgterritorio on GitHub | Direção-Geral do Território | PT | forge-org | 23 | 50 | Add publiccode.yml to reusable repositories (high) |
| `pt-fccn` fccn on GitHub | FCCN - digital services of FCT | PT | forge-org | 125 | 50 | Add publiccode.yml to reusable repositories (high) |
| `se-helsingborg` helsingborg-stad on GitHub | City of Helsingborg | SE | forge-org | 382 | 50 | Add publiccode.yml to reusable repositories (high) |
| `dk-os2` OS2 product portfolio (OS2 IT-løsninger) | OS2 - Offentligt digitaliseringsfællesskab | DK | catalogue | 36 | 47 | Offer a documented, keyless read-only API (high) |
| `fr-comptoir` Comptoir du Libre | ADULLACT | FR | catalogue | 816 | 47 | Expose a standard metadata format (high) |
| `nl-opencatalogi` OpenCatalogi | OpenCatalogi (Gemeente Rotterdam and participating municipalities; built by Conduction) | NL | aggregator | 1,611 | 47 | Publish a complete bulk export (high) |
| `se-offentligkod` offentligkod.se | NOSAD network (Swedish public-sector open-source community) | SE | catalogue | 166 | 44 | Expose a standard metadata format (high) |
| `be-belgif` belgif on GitHub | FPS BOSA (Belgian Interoperability Framework) | BE | forge-org | 41 | 43 | Add publiccode.yml to reusable repositories (high) |
| `es-ctt-github` ctt-gob-es on GitHub | Secretaría General de Administración Digital (CTT) | ES | forge-org | 46 | 43 | Add publiccode.yml to reusable repositories (high) |
| `fi-dvv` vrk-kpa on GitHub | Digital and Population Data Services Agency (DVV) | FI | forge-org | 117 | 43 | Add publiccode.yml to reusable repositories (high) |
| `pt-tml` tmlmobilidade on GitHub | Transportes Metropolitanos de Lisboa | PT | forge-org | 10 | 43 | Add publiccode.yml to reusable repositories (high) |
| `sk-slovak-egov` slovak-egov on GitHub | Ministry of Investments, Regional Development and Informatisation (MIRRI) | SK | forge-org | 28 | 43 | Add publiccode.yml to reusable repositories (high) |
| `uk-gchq` gchq on GitHub | GCHQ | GB | forge-org | 72 | 43 | Add publiccode.yml to reusable repositories (high) |
| `eu-oss-catalogue` EU Open Source Solutions Catalogue | European Commission (DG DIGIT, Interoperable Europe / OSOR) | EU | catalogue | 1,286 | 41 | Let identified, polite crawlers through (high) |
| `bg-git-egov` Хранилище за изходен код (git.egov.bg, GitLab) | Ministry of e-Government (BG) / IAIEU | BG | forge | 0 | 40 | Let identified, polite crawlers through (high) |
| `dk-digst-github` digst on GitHub | Danish Agency for Digital Government (Digitaliseringsstyrelsen) | DK | forge-org | 46 | 36 | Add publiccode.yml to reusable repositories (high) |
| `gr-eellak` eellak on GitHub | GFOSS - Open Technologies Alliance (EELLAK) | GR | forge-org | 216 | 36 | Add publiccode.yml to reusable repositories (high) |
| `gr-ellak-ma` ellak-monades-aristeias on GitHub | GFOSS - Open Source Excellence Units | GR | forge-org | 87 | 36 | Add publiccode.yml to reusable repositories (high) |
| `hr-codeforcroatia` codeforcroatia on GitHub | Code for Croatia (civic tech association) | HR | forge-org | 87 | 36 | Add publiccode.yml to reusable repositories (high) |
| `pl-mc-github` Ministerstwo-Cyfryzacji on GitHub | Ministry of Digital Affairs (PL) | PL | forge-org | 3 | 36 | Add publiccode.yml to reusable repositories (high) |

## Most common improvement areas

| Criterion | Measured | Good | Partial | Missing | Recommended to | High priority for |
|---|---:|---:|---:|---:|---:|---:|
| Federation with the EU OSS Catalogue | 57 | 2 | 13 | 42 | 55 | 0 |
| Standard metadata | 48 | 5 | 17 | 26 | 43 | 26 |
| Licences (SPDX, consistent) | 48 | 7 | 22 | 19 | 41 | 19 |
| Contact / feedback channel | 58 | 31 | 27 | 0 | 27 | 0 |
| Bulk export | 25 | 4 | 16 | 5 | 21 | 5 |
| robots.txt and sitemap | 25 | 5 | 16 | 4 | 20 | 0 |
| Maintainer organisation | 55 | 35 | 16 | 4 | 20 | 0 |
| Rate limits | 25 | 9 | 15 | 1 | 16 | 1 |
| Shared category vocabulary | 55 | 6 | 3 | 46 | 16 | 0 |
| Incremental updates | 25 | 10 | 12 | 3 | 15 | 0 |
| Open licence of the metadata | 13 | 0 | 3 | 10 | 13 | 0 |
| Multilingual metadata | 12 | 0 | 2 | 10 | 12 | 0 |
| Repository URLs | 57 | 48 | 2 | 7 | 9 | 7 |
| Machine-readable API | 25 | 19 | 2 | 4 | 6 | 4 |
| Bot / WAF access | 25 | 22 | 1 | 2 | 3 | 2 |
| Stable identifiers | 22 | 19 | 3 | 0 | 3 | 0 |
| Readable without JavaScript | 25 | 23 | 2 | 0 | 2 | 0 |
| Pagination and filters | 19 | 18 | 1 | 0 | 1 | 0 |

## Gaps and limits

- Catalogues recorded in `catalogues/catalogues.json` / `mapping/data/deep-catalogues-*.json` but **not harvested** in track S are not audited yet (e.g. GEMMA Softwarecatalogus, Common Ground componentencatalogus, Italian regional reuse catalogues, Spanish CTT directory, Slovak MetaIS, Interoperable Europe solutions); they need a harvester first.
- The EU OSS Catalogue and the openCoDE directory were still being harvested: their data metrics are partial and will change on the next run.
- Repository health was still running for part of the repositories (`repos_checked` vs `repos_distinct` in `audit.json`).
- publiccode.yml presence is measured only for GitHub organisations (code search, lower bound); anonymous GitLab/Forgejo instances do not offer file search, so `std_metadata` for self-hosted forges reflects the forge metadata only.
- Rate limits are judged from what we observed at our polite pace; a limit we never hit is not visible.
- Contact pages are found automatically on the maintainer's homepage; a missing contact link may exist elsewhere on the site.

Outreach drafts based on this audit: `outreach/catalogue-recommendations/` (nothing is sent before the decisions in `docs/OUTREACH-PLAN.md`).
