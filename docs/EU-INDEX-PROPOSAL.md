# One EU-wide multilingual index of public-sector software catalogues: a proposal

*Issue [#10](https://github.com/hermescenter/eu-reuse-software-catalogue/issues/10), epic [#6](https://github.com/hermescenter/eu-reuse-software-catalogue/issues/6). Draft for maintainers' review, written 2026-12-14 by an AI agent (Claude Opus 5.5, Claude Code). It builds on the evidence in [`mapping/eu-oss/`](../mapping/eu-oss/): [how the EU OSS Catalogue works](../mapping/eu-oss/HOW-IT-WORKS.md), [its federation](../mapping/eu-oss/federation.json), [coverage and gaps](../mapping/eu-oss/GAPS.md), [pre-market capabilities](../mapping/eu-oss/PREMARKET-CAPABILITIES.md). No vendor endorsement; not legal advice.*

## 1. The problem in numbers (our harvest, 2026-12-13/14)

- The EU OSS Catalogue lists **1,286** solutions from **13 providers**. Two thirds of them come from Italy and Germany: 588 from Developers Italia and 572 from openCoDE.
- Of the **51 catalogues and forges** we read, **8** are providers of the EU OSS Catalogue, **12** reach it only indirectly (some of their projects are also in a provider), and **31** do not reach it at all. Among them: SILL and Comptoir du Libre (FR), OpenCatalogi (NL), Koodivaramu (EE), OS2 (DK), the DPG registry, and every Greek, Bulgarian, Czech, Slovak, Croatian, Polish, Maltese and Spanish source.
- **1,713** active software records listed in a curated catalogue are not in the EU OSS Catalogue. For example, the French *La Suite* tools, PeerTube and Element are listed in SILL, Comptoir and DPG, and Open Zaak and Open Forms in OpenCatalogi with a publiccode.yml.
- The EU catalogue's admission rule (a valid publiccode.yml in a public GitHub/GitLab/Bitbucket repository, reached through a provider's public API) excludes:
  - catalogues whose unit is a *product*, not a repository (SILL, Comptoir, OS2);
  - repositories on Forgejo/Gitea (code.overheid.nl, Codeberg);
  - most software outside Italy, because publiccode.yml adoption is low there (e.g. 0 of the 46 repositories of Spain's CTT GitHub organisation; 43 of 54 avoinkoodi.fi repositories have none).
- The EU catalogue offers **no export, API or change feed**. It drops source identifiers, and with them `organisation.uri`, `isBasedOn`, `dependsOn` and the compliance declarations. 21 % of its entries do not show a valid publiccode.yml and are therefore frozen. Its search runs only on the English page and on machine translations.

The officer who must run a pre-market evaluation needs one search over **all** these sources in their own language. The search must show where each record comes from and what each source says.

## 2. Principles

1. **Complement, do not replicate.** The EU OSS Catalogue stays the curated, publiccode.yml-based showcase. The index covers what it cannot: any catalogue, any metadata format, any forge. Each record links back to the catalogue entry (and to the EU OSS page when one exists) instead of re-publishing descriptions as its own.
2. **Catalogue records as published, never overwritten.** The data model is [`mapping/SOFTWARE-IDENTITY.md`](../mapping/SOFTWARE-IDENTITY.md): `software` (one canonical work) ← `listing` (one per catalogue entry) with typed `sw_relation` (same, mirror, fork, variant, distribution, deployment…) and typed `listing_diff` (stale, conflict, enrichment, error). Disagreements between catalogues are data, sent back to their owners.
3. **Pull from public sources, push nothing.** No submission form and no new obligations for publishers. Sources are read politely: ≥ 5 s per host, `Retry-After` honoured, no CAPTCHA, no login.
4. **Open by default.** Open code, open data (CC BY 4.0 for our own data; each source's licence kept per record), and a public API and dumps from day one.
5. **Multilingual by design, with provenance.** An original text is always marked as such, and a machine translation as machine-made, with engine and date.

## 3. Architecture

```
 sources (≈ 60 today)                    index core                                  consumers
 ─────────────────────                   ──────────                                  ─────────
 publiccode.yml catalogues ─┐
   (DI, openCoDE, EU OSS…)  │   ┌──────────────┐   ┌────────────────┐   ┌─────────────┐   web UI (24 languages)
 ADMS-AP / DCAT-AP feeds ───┼──►│ adapters     │──►│ listing store  │──►│ identity &  │──► REST + JSON-LD API
   (Joinup, national DCAT)  │   │ (1 per src)  │   │ (as published, │   │ dedup       │──► dumps (JSONL, RDF)
 own JSON/CSV/HTML ─────────┤   │ + access log │   │  dated, hashed)│   │ (§5)        │──► change feed (§4.3)
   (SILL, Comptoir, OS2…)   │   └──────────────┘   └────────────────┘   └─────┬───────┘──► ADMS-AP/DCAT-AP export
 forges (GitLab, GitHub,    │                                                 │            (for data.europa.eu,
   Forgejo orgs/instances) ─┘                                       ┌─────────▼────────┐    Interoperable Europe)
                                                                    │ enrichment:       │
                                                                    │ repo health,      │──► diff reports to
                                                                    │ vitality, licence │    catalogue owners
                                                                    │ check, taxonomy,  │
                                                                    │ translation (MT)  │
                                                                    └───────────────────┘
```

This is the pipeline this repository already runs: `pipeline/stages.json`, stages `software-harvest`, `software-match`, `repo-health`, `catalogue-audit`, `eu-oss-coverage`. The proposal turns it from a research snapshot into a service.

### 3.1 Adapters (ingestion)

| Source type | Protocol | Notes |
|---|---|---|
| publiccode.yml catalogues | catalogue API (Developers Italia `/v1/software`, openCoDE, OpenCatalogi) or forge scan | keep the catalogue's own id and URL. Unlike the EU OSS module, do not re-derive everything from the repository |
| ADMS-AP / DCAT-AP | RDF dumps, SPARQL, DCAT-AP feeds | for Joinup interoperability solutions and any national catalogue already publishing DCAT-AP (data.europa.eu style harvesting) |
| own formats | JSON/CSV/HTML adapters (SILL `sill.json`, Comptoir, offentligkod API, OS2 pages…) | product-level catalogues are first-class, not second to repositories |
| forges | GitLab/GitHub/**Forgejo** APIs | public-sector organisations and instances, including code.overheid.nl and Codeberg |

Each adapter is a pipeline stage with declared inputs and outputs, polite pacing and an `unreadable.json` for failures (the stage contract in `pipeline/PIPELINE.md`).

### 3.2 Federation formats

- **In:** publiccode.yml (any version, via `publiccode-parser`), ADMS-AP 2.x, DCAT-AP 3 (software as `dcat:Resource`, or as a DCAT-AP application profile once one exists for software), schema.org `SoftwareApplication` (SILL), and catalogue-specific JSON.
- **Out:** the index's own JSON (listing + software + relations), an **ADMS-AP export** (one `adms:Asset` per software, one `dcat:Distribution` per repository/listing, `dct:relation` for typed relations) and a publiccode.yml-compatible view. With these, the EU OSS Catalogue and data.europa.eu can consume the index instead of crawling sources twice.

## 4. Freshness: change feeds instead of re-crawls

1. **Per-listing hash and dates.** `raw_hash`, `retrieved`, `last_update_as_listed`. An unchanged hash means no downstream work.
2. **Source-side incremental reads.** Use `updated_since`/`last_activity_after` filters where catalogues offer them (GitLab does; Developers Italia exposes `updatedAt`). Our catalogue audit tracks which sources do (criterion "Incremental updates").
3. **Index-side change feed.** An Atom/JSON feed and a `GET /changes?since=` endpoint listing created, updated, archived and merged records with the field-level diff. Catalogue owners and the EU OSS Catalogue subscribe instead of re-crawling.
4. **Cadence.** Daily for API sources, weekly for HTML sources, monthly for repository health. Archived entries are kept and marked, never silently deleted (the EU OSS module archives as well).

## 5. Stable identifiers and deduplication

- `sw_id = "sw-" + sha1(normalised upstream repo key)[:12]`; when there is no repository, the id is derived from the primary listing. It is stable across runs and already used in `mapping/software/software.jsonl`.
- `listing_id = <catalogue_id>:<catalogue_entry_id>`; the catalogue's own id is never replaced.
- **Matching rules, in order** (SOFTWARE-IDENTITY §Matching):
  1. normalised repository URL, with forge renames and declared mirrors resolved;
  2. publiccode.yml `url`/`isBasedOn`/`dependsOn` and catalogue cross-links (SILL↔Comptoir, EU OSS↔source catalogue);
  3. Wikidata QID, purl/SPDX ids;
  4. name + licence + maintainer only as a **candidate** for human review.

  Never merge on name alone; homonyms get explicit `same-name-different-software` links.
- Merges and splits are published as events in the change feed, with a redirect from the old `sw_id`.
- **Organisation identifiers:** keep `organisation.uri` (e.g. IPA codes), and map to national registers and Wikidata where available. This needs the EU OSS Catalogue and others to stop dropping them.

## 6. Multilingual search over 24 languages

- **Original-language text first.** Many records exist only in Italian, German, French or Dutch; 8 % of Developers Italia publiccode.yml files have descriptions in two or more languages.
- **Machine translation as a labelled layer.** The EC's eTranslation service (which the Interoperable Europe portal already has configured), or an open model, translates name, short description and features into the 24 official languages. Each text is tagged `{lang, origin: "publisher"|"machine", engine, date}`. Machine text is used for retrieval and shown with a label. Publishers can supply their own translation through publiccode.yml `description.<lang>`; it then replaces the machine text.
- **Language-independent facets.** The unified functional taxonomy (`mapping/taxonomy/`, crosswalked from publiccode.yml categories, SILL, Comptoir, OpenCatalogi, offentligkod, the EIRA ABBs) carries labels in 24 languages, as do licences (SPDX), countries and pre-market capabilities. Facet search then works the same in every language.
- **Engine.** Per-language analysers (stemming, compound splitting for DE/NL/FI/SV/HU) in an open-source search engine, plus multilingual embeddings for cross-language recall ("gestione protocollo" should find "Dokumentenmanagement").
- **The UI itself** is translated like this site's: English reference, 23 translations, human review tracked in `research/TRANSLATION-REVIEW.md`.

## 7. What the index shows an officer (pre-market view)

For each software, the capabilities of [`PREMARKET-CAPABILITIES.md`](../mapping/eu-oss/PREMARKET-CAPABILITIES.md), each with **source, date and catalogue**:

- licence (declared vs forge-detected);
- owner and adopters;
- maintainer and support providers;
- vitality and repository health;
- maturity;
- interoperability, security, data-protection and accessibility declarations;
- deployment options and dependencies;
- languages and documentation.

The view also states the gaps explicitly ("not declared in any catalogue we read"). Comparisons between candidates are side by side, with an export to the administration's file (e.g. as an annex to the Italian *documento di valutazione comparativa* or the Spanish CTT consultation record). The index does not score or rank software: categories A–E and the capabilities describe, they do not recommend.

## 8. Governance

- **Owner options** (to be decided by maintainers and partners):
  - (a) an independent, non-profit consortium of public-sector OSPOs and catalogue owners, with the Commission as observer;
  - (b) hosted within Interoperable Europe as a component next to the EU OSS Catalogue;
  - (c) a national catalogue acting as EU hub.

  The draft favours (a) for neutrality, or (b) if the Commission commits to the open API and the source-preserving model.
- **Steering:** one seat per participating catalogue owner, plus civil society and academia. Decisions on adapters, taxonomy and data model are taken in public issues.
- **Data policy:**
  - organisation-level data only; personal contacts are never copied (already a rule here);
  - each record keeps its source licence;
  - the index's own data is CC BY 4.0.
- **Corrections loop:** every `conflict`/`error` diff becomes a review task. Confirmed issues are reported to the catalogue owner. Our audit drafts in `outreach/catalogue-recommendations/` are the template.
- **Funding:** small. One maintainer team runs the adapters and the API; catalogue owners contribute their adapter if they want it maintained centrally. Candidate EU programmes are not named here until checked.

## 9. Concrete asks

### To Interoperable Europe (EU OSS Catalogue)

1. **Publish an export**: daily JSONL/JSON-LD dump and a read API (`/solutions?updated_since=`), including the raw publiccode.yml the module already stores (`oss_publiccode_yml_content`). Allow identified crawlers through the WAF or document the rate limit.
2. **Keep identifiers**: source catalogue entry id and URL, `organisation.uri`, `isBasedOn`, `dependsOn`, `supports`. Publish the solution id in the page (not only a title-based slug).
3. **Widen the providers**:
   - accept product-level catalogues (SILL, Comptoir, OS2, OpenCatalogi) through an adapter or ADMS-AP, not only publiccode.yml-in-repository;
   - add a Forgejo/Gitea hosting-platform plugin (code.overheid.nl, Codeberg; the liberaforms MR of 2026-04-16 is accepted but not imported);
   - publish the list of providers and their last successful sync with counts. The module logs them already.
4. **Document onboarding**: who decides that a catalogue becomes a provider, how long it takes, and the conf repository route for single projects.
5. **Show the freeze**: mark solutions whose publiccode.yml became invalid (21 % of entries) with the date of the last good sync, and notify the publisher.
6. **Translations**: label machine-translated descriptions and keep the original language visible.

### To national and regional catalogue owners

1. Offer a **keyless, documented read API or dump** with `updated_since` and stable ids. For example, the NL OSS register API currently needs a key, and the EU OSS Catalogue uses one the public cannot reproduce.
2. Use **repository URLs, not organisation or web URLs**, in the lists sent to the EU OSS Catalogue (avoinkoodi.fi: 7 organisation URLs; offentligkod.se: 104 non-repository URLs).
3. Encourage publishers to add **publiccode.yml**. Where a catalogue holds richer data (SILL service providers, Comptoir testimonials, OS2 product pages), expose it in a standard form (publiccode.yml `procurement` proposal, ADMS-AP or schema.org).
4. Publish a **metadata licence** (only 0 of 11 measured sources had a verified open licence for their metadata; catalogue audit).

### To the publiccode.yml Steering Committee

1. A migration path from the deprecated `it.conforme` section to `supports` aliases, before removal.
2. An optional procurement section (service providers, SaaS offers, data portability, interfaces, security policy/SBOM, accessibility statement, TCO hints, technology stack) as in `PREMARKET-CAPABILITIES.md`.

## 10. Roadmap

| Phase | When | Deliverable | Status |
|---|---|---|---|
| 0. Evidence | done (2026-12) | 51 catalogues harvested, identity model, audit, EU OSS coverage and gaps, pre-market capability schema | this repository |
| 1. Read-only index MVP | +3 months | public JSON API, dumps and change feed over `mapping/software`; English UI with facets; daily adapters for API sources | builds on existing stages |
| 2. Multilingual | +6 months | 24-language facets, machine-translated descriptions with provenance, cross-language search | needs a translation service decision |
| 3. Federation out | +9 months | ADMS-AP and publiccode.yml-compatible exports; diff reports to catalogue owners; EU OSS Catalogue invited to consume the feed | needs Interoperable Europe dialogue |
| 4. Pre-market view | +12 months | side-by-side comparison and export for comparative-assessment files; procurement extension pilot with 3–5 publishers | needs the Steering Committee |
| 5. Governance | in parallel | consortium or hosting decision, steering group, data policy | maintainers |

## 11. Risks and open questions

- **Duplication of effort with the EU OSS Catalogue.** Mitigation: never re-host descriptions, link back, and offer our feed to them. If Interoperable Europe adopts an export and wider providers, the index shrinks to the parts they do not cover.
- **Source load and access.** Some sources block datacenter IPs or need keys (catalogue audit: 17 of 56 sources "need work"). Mitigation: polite pacing and dialogue with owners.
- **Products vs repositories.** Forge sources inflate counts with libraries and configuration repositories. The index must keep both levels and default to products in the UI.
- **Machine translation quality** in legal and technical vocabulary. Use labels, publisher overrides and human review for the taxonomy.
- **Legal reading.** Whether national pre-procurement rules (e.g. ES RD 203/2021 Art. 64) could reference an EU index as a valid search source is a question for each Member State, not for this proposal.
