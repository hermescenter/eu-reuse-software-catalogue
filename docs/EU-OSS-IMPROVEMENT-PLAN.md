# EU OSS Catalogue: limitations and a phased improvement plan

*Issue [#14](https://github.com/hermescenter/eu-reuse-software-catalogue/issues/14), epic [#6](https://github.com/hermescenter/eu-reuse-software-catalogue/issues/6). Draft for review, written 2026-12-14 by an AI agent (Claude Opus 5.5, Claude Code) from the evidence in [`mapping/eu-oss/`](../mapping/eu-oss/). Rendered at https://hermescenter.github.io/eu-reuse-software-catalogue/en/eu-oss/plan/. Targets and their current values are tracked at https://hermescenter.github.io/eu-reuse-software-catalogue/en/eu-oss/#targets (definitions: [`mapping/eu-oss/targets.json`](../mapping/eu-oss/targets.json)). No vendor endorsement; not legal advice.*

## Purpose and framing

The EU Open Source Solutions Catalogue (EU OSS Catalogue, Interoperable Europe Portal, European Commission) is the only EU-level showcase of public-sector open source that federates national sources. This plan is **offered to its team, to the owners of national and regional catalogues, to publishers and to the publiccode.yml Steering Committee** as a contribution to extending it. It does not propose to replace it: the companion [EU-wide index proposal](EU-INDEX-PROPOSAL.md) is designed to feed the catalogue, not compete with it.

Every limitation below cites a measurement from our harvest (51 catalogues and forges, 34,820 software records, EU OSS harvest of 2026-12-13, provider lists of 2026-12-14) or a file of the catalogue's public source code (module `eu_oss_catalogue` in `digit-joinup-reference`, commit `592e1973`, consulted 2026-12-14; see [HOW-IT-WORKS](../mapping/eu-oss/HOW-IT-WORKS.md)). Measurements are ours; corrections are welcome as GitHub issues.

## 1. Limitations, with evidence

### L1. No machine access: no API, no bulk export, no change feed

- The module consumes public APIs but exposes none: its routes are admin-only (`eu_oss_catalogue.routing.yml`); `/eu-oss-catalogue/feed.xml` and `/jsonapi` answer 429/404 ([unreadable.json](../mapping/eu-oss/unreadable.json)).
- Our crawlability audit scores the catalogue **41/100** ("needs work"); criteria *API*, *bulk export* and *incremental updates* all score 0: https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-eu-oss-catalogue
- Consequence: national catalogues, data.europa.eu, researchers and procurement tools can reuse the catalogue only by scraping 1,286 HTML pages, which the web application firewall throttles to about one page per minute (L8).

### L2. Federation covers few sources, and some only in part

- 13 providers; **8 of the 51** catalogues and forges we read are providers, **12** are reached only indirectly, **31** not at all: https://hermescenter.github.io/eu-reuse-software-catalogue/en/eu-oss/#catalogue
- 17 of the 27 Member States have no provider among the sources we read; none of the Greek, Bulgarian, Czech, Slovak, Croatian, Polish, Maltese, Spanish, Estonian or Danish sources is federated: https://hermescenter.github.io/eu-reuse-software-catalogue/en/eu-oss/#country
- France is federated only through the 20-project *Awesome* list of code.gouv.fr; the SILL (669 software) and Comptoir du Libre (811) are not providers. 17,941 records are missing because they are "not in the provider's selection".
- Of the **2,130 active software records listed in a curated catalogue**, **19.6 %** are in the EU catalogue; **1,713** are missing, 1,419 of them because no provider lists them: https://hermescenter.github.io/eu-reuse-software-catalogue/en/eu-oss/#reasons

### L3. The unit is a repository with a valid publiccode.yml; product catalogues cannot join

- The admission rule (public git repository on GitHub, GitLab or Bitbucket with a valid publiccode.yml, reached through a provider's public API) fits Developers Italia (93.9 % of its software is in the EU catalogue) but excludes catalogues whose unit is a product (SILL, Comptoir du Libre, OS2) and most software outside Italy, where publiccode.yml adoption is low.
- avoinkoodi.fi: 1 of 54 listed URLs reaches the catalogue (43 have no publiccode.yml); offentligkod.se: 30 of 166 (104 entries are web pages, not repositories): https://hermescenter.github.io/eu-reuse-software-catalogue/en/eu-oss/#sync
- Whole-forge scans list build repositories, Helm charts and mirrors as separate "solutions" (e.g. `zammad`, `zammad-opencode-build`, `zammad-upstream-chart`).

### L4. Data read but dropped: identifiers and relations

- No identifier of the source catalogue entry is kept (no Developers Italia UUID, no openCoDE project id); deduplication relies on the exact git URL only.
- `organisation.uri` (and the Italian IPA code) is lost for **100 %** of the 615 records that carry it; `dependsOn` for 100 % of 267; `isBasedOn` for 100 % of 38; `supports`, `intendedAudience.countries`, `fundedBy` and the country sections (Italian accessibility, interoperability, SPID/CIE/pagoPA declarations) are not mapped: https://hermescenter.github.io/eu-reuse-software-catalogue/en/eu-oss/#fields
- The raw publiccode.yml is stored (`oss_publiccode_yml_content`) but neither shown nor exported.

### L5. Invalid publiccode.yml freezes entries, silently

- Per `MOD/README.md`, an invalid file blocks a new solution and freezes an existing one. **272 entries (21.2 %)** do not show "publiccode.yml is valid"; their data are no longer updated: https://hermescenter.github.io/eu-reuse-software-catalogue/en/eu-oss/#stale
- **143** records in a provider's reach have a publiccode.yml but are not in the catalogue (invalid file or sync failure); 40 of them are active software in curated catalogues.
- There is no notification to publishers and no public validation report, so a broken file stays broken.

### L6. Forgejo/Gitea and other forges are not supported

- Hosting-platform plugins exist only for GitHub, gitlab.com, self-hosted GitLab and Bitbucket. **104** records in a provider's reach are blocked only by their forge, mostly the Dutch government forge `code.overheid.nl` (Forgejo); `codeberg.org/liberaforms/server` was accepted in the manual list on 2026-04-16 but does not appear.

### L7. Stale information

- 7 repositories archived on the forge are still listed; 22 entries inactive in Developers Italia are still listed; 87 entries show an older version than another catalogue; 201 show a latest release older than five years.

### L8. Rate limits without guidance for harvesters

- The site answers polite crawlers with HTTP 429 and a JavaScript challenge, from datacenter and residential addresses alike; no documented limits, no `Retry-After`, no exception for identified harvesters. Our harvest needed 10 s per request plus 45–60 s back-offs and a headless browser (audit evidence, criterion *rate limits*).

### L9. Pre-market evaluation needs are not carried

- Of 23 capabilities a public officer needs for a comparative evaluation (CAD art. 68 and equivalents), the EU OSS fields fully show **7**; interoperability, open formats, security, data protection, accessibility, dependencies, TCO and exit/portability are missing: https://hermescenter.github.io/eu-reuse-software-catalogue/en/eu-oss/#premarket
- Even in Developers Italia, where publiccode.yml is mandatory, only 22.7 % of files declare interoperability and 0.9 % use `supports`.

### L10. Governance and feedback

- Feedback goes only through the portal's contact form: there is no public issue tracker for the catalogue, no named team, and no written onboarding procedure for new providers (About page, consulted 2026-12-14). The "Other" list on code.europa.eu (`eu-oss-catalogue/conf`, 52 merge requests) is the only open contribution path.

## 2. Plan: iterative changes in three phases

Each change names who acts: **(a)** the EU OSS portal, **(b)** national and regional catalogues, **(c)** publishers of publiccode.yml, **(d)** the publiccode.yml standard. Each phase ends with measurable targets that we recompute on every build and show at https://hermescenter.github.io/eu-reuse-software-catalogue/en/eu-oss/#targets.

### Phase 1: quick wins (by 2027-06-30)

Low cost, no change to the admission rule.

| # | Who | Change | Fixes | Evidence |
|---|---|---|---|---|
| 1.1 | (a) | Read-only **JSON/CSV export** with paging, keyless, cacheable; draft patch in [`proposals/eu-oss-api/`](../proposals/eu-oss-api/) | L1 | audit 41/100 |
| 1.2 | (a) | **Change feed**: `updated_since` filter and a feed of created/updated/archived solutions | L1, L7 | criterion *incremental* = 0 |
| 1.3 | (a) | Keep and expose **source entry IDs** (`provider` + source id/URL) | L4 | 0 source IDs kept |
| 1.4 | (a) | Map `organisation.uri`, `isBasedOn`, `dependsOn`, `supports` to fields and show them | L4, L9 | 100 % loss |
| 1.5 | (a) | Publish a **validation report** per solution and per provider; tell publishers (via the provider or the `maintenance` contact role, not personal data) when a file becomes invalid | L5 | 272 frozen, 143 blocked |
| 1.6 | (a) | Document **rate limits** and let identified, polite harvesters through (or offer the export so they do not need to crawl) | L8 | 429 + JS challenge |
| 1.7 | (b) | URL-list providers (offentligkod.se, avoinkoodi.fi) list **repository URLs**, not web pages or organisations | L3 | 104 + 7 non-repository URLs |
| 1.8 | (c) | Fix invalid files: start with the 62 active curated records that have a publiccode.yml-based listing but are missing | L5 | list on /en/eu-oss/ |
| 1.9 | (a)(b) | Open a **public tracker** for the catalogue (code.europa.eu project) and a written onboarding procedure for providers | L10 | contact form only |

**Targets, phase 1**: audit score ≥ 60; API + bulk + change feed ≥ 4 of 6; loss of organisation identifier, `isBasedOn`, `dependsOn` = 0 %; frozen entries ≤ 15 %; missing curated software with publiccode.yml ≤ 30; providers ≥ 15; member states with a provider ≥ 12.

### Phase 2: widen federation (by 2027-12-31)

| # | Who | Change | Fixes | Evidence |
|---|---|---|---|---|
| 2.1 | (a) | **Forgejo/Gitea hosting-platform plugin** (code.overheid.nl, Codeberg) | L6 | 104 blocked |
| 2.2 | (a)(b) | Federate the **missing catalogues** with the largest curated content first: SILL, Comptoir du Libre, OpenCatalogi, OS2, DPG registry; then forges of states with no provider (Koodivaramu, ADULLACT, GRNET, Greek, Bulgarian, Czech, Slovak, Croatian, Spanish, Danish sources) | L2 | 1,419 curated records not federated |
| 2.3 | (a)(d) | Accept **product-level records** from catalogues without publiccode.yml through a mapping (SILL/Comptoir JSON, ADMS-AP, DCAT-AP), marked as "from catalogue X", with a path to a full publiccode.yml later | L3 | product catalogues excluded |
| 2.4 | (a) | Group build repos, charts and mirrors of one product under the product (use `isBasedOn`, `applicationSuite`, source IDs) | L3, L4 | whole-forge scans |
| 2.5 | (a) | Optional **ADMS-AP / DCAT-AP output** of the export, so data.europa.eu and Joinup can harvest it | L1 | not ADMS-AP today |
| 2.6 | (b) | Catalogues publish their own export with stable IDs and an updated-since filter (per-catalogue recommendations: https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/) | L1, L2 | median audit score 50/100 |
| 2.7 | (c) | Publishers in federated sources add publiccode.yml (openCoDE, code.europa.eu, offentligkod.se, avoinkoodi.fi) and declare `organisation.uri`, `supports`, `dependsOn` | L3, L9 | sync loss per provider |

**Targets, phase 2**: API + bulk + change feed = 6 of 6; audit score ≥ 75; providers ≥ 20; our catalogues federated ≥ 18; member states with a provider ≥ 17; active curated software in the EU catalogue ≥ 40 %; unsupported-forge blocks = 0; frozen ≤ 8 %; offentligkod.se list share ≥ 50 %; avoinkoodi.fi ≥ 35 %; EU OSS shows ≥ 13 of 23 pre-market capabilities.

### Phase 3: one EU-wide, multilingual reuse index (by 2028-12-31)

| # | Who | Change | Fixes | Evidence |
|---|---|---|---|---|
| 3.1 | (a)(b) | Every national and regional catalogue federated, or harvested through the EU-wide index (see [EU-INDEX-PROPOSAL](EU-INDEX-PROPOSAL.md)) | L2 | 31 sources unreached |
| 3.2 | (d) | Optional publiccode.yml **`procurement` section** (service providers, SaaS offers, reference deployments, exit/portability, TCO elements, conformance claims with links), proposed to the Steering Committee ([schema proposal](../mapping/eu-oss/premarket-schema.json)) | L9 | 3 capabilities missing everywhere |
| 3.3 | (a) | Show pre-market capabilities on solution pages and as search filters; multilingual descriptions marked original vs machine-translated | L9 | 7 of 23 shown |
| 3.4 | (c) | Publishers declare interoperability, accessibility, security and data-protection information in publiccode.yml | L9 | 22.7 % interoperability (DI) |

**Targets, phase 3**: providers ≥ 27; our catalogues federated ≥ 30; member states with a provider ≥ 22; active curated software in the EU catalogue ≥ 65 %; frozen ≤ 3 %; EU OSS shows ≥ 16 of 23 pre-market capabilities; `supports` used by ≥ 40 % and interoperability declared by ≥ 60 % of Developers Italia files.

## 3. How progress is measured

- The metrics are computed by `scripts/eu_oss.py` (function `metrics()`) from the outputs of the pipeline stages `eu-oss-sources`, `eu-oss-coverage`, `eu-oss-premarket` and `catalogue-audit`; they are published at https://hermescenter.github.io/eu-reuse-software-catalogue/api/eu-oss-targets.json and shown at https://hermescenter.github.io/eu-reuse-software-catalogue/en/eu-oss/#targets.
- A new measurement needs a new EU OSS harvest. The site rate-limits crawlers (L8), so until an export exists we re-harvest at most monthly, at about one page per minute.
- Targets are proposals for discussion with the EU OSS team, catalogue owners and the Steering Committee. They become commitments only if those bodies adopt them.

## 4. Upstream actions prepared

Ready-to-file tickets (not filed) are in [`outreach/upstream-tickets/`](../outreach/upstream-tickets/INDEX.md): API and bulk export, change feed, source IDs, dropped publiccode.yml keys, Forgejo/Gitea, invalid publiccode.yml handling and notification, federation of missing catalogues, rate limits for harvesters. A patch design for the export and the change feed is in [`proposals/eu-oss-api/`](../proposals/eu-oss-api/).

## 5. Open questions

- Is anonymous read access through the portal's existing REST configuration (`rest.resource.entity.node`) allowed for `oss_solution` nodes? If yes, phase 1.1 could start as documentation.
- Who decides which catalogues become providers, and on which criteria beyond the About page?
- Would the EU OSS team accept product-level records without publiccode.yml (2.3), or should these stay in a separate EU-wide index that links to the catalogue?
- Are solution descriptions machine-translated, and if so are translations marked?
