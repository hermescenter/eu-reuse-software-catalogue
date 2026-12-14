# Pre-market evaluation capabilities per software

*Issue [#11](https://github.com/hermescenter/eu-reuse-software-catalogue/issues/11). Drafted 2026-12-14 by an AI agent (Claude Opus 5.5, Claude Code); pending human review. Not legal advice: this lists the **information** an officer needs. It does not say how to weigh it.*

Machine-readable: [`premarket-schema.json`](premarket-schema.json) holds the capabilities, their legal basis, their mapping to publiccode.yml, ADMS-AP and the EU OSS Catalogue, and a proposed publiccode.yml extension. Measured coverage is in [`premarket-coverage.json`](premarket-coverage.json), produced by `premarket.py` (pipeline stage `eu-oss-premarket`).

## Why these fields

**Italy (category A).** Art. 68 CAD requires every administration to compare six solution types before acquiring software: own development, reuse, open source, cloud, proprietary licence, or a mix. Para. 1-bis gives the criteria: total cost; open data formats and interfaces; interoperability standards; guarantees on security, data protection and service levels. Para. 1-ter allows a proprietary licence only after a *reasoned* finding that no adequate reuse or open-source solution exists ([Normattiva](https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legislativo:2005-03-07;82!vig=~art68), consulted 2026-12-05, `countries/IT.json`).

The AgID guidelines turn this into a procedure. For each reuse or open-source candidate, fase 2.2 checks:

- declared conformity with interoperability, data protection, minimum security measures and accessibility (Legge 4/2004);
- coverage of functional and non-functional requirements;
- presence of a maintainer;
- agreements with third parties for installation, customisation and training;
- mandatory dependencies on open or proprietary software;
- internal skills;
- the number and type of other administrations using it;
- project vitality.

These are compared against a TCO estimate, which covers customisation, maintenance, training, data migration and the cost of migrating to another solution. Fase 2.7 requires a documented *accertamento di impossibilità* ([AgID guidelines §2.3.2, §2.5, §2.7](https://docs.italia.it/italia/developers-italia/lg-acquisizione-e-riuso-software-per-pa-docs/it/stabile/acquisizione-software/macro-fase-2-analisi-delle-soluzioni-a-riuso-delle-pa-e-delle-soluzioni-open-source.html), consulted 2026-12-14).

**Equivalents elsewhere** (from `countries/*.json`, consulted 2026-12-05; the categories describe the character of a rule, not a ranking):

| Country | Instrument | What it asks before buying | Capabilities it relies on |
|---|---|---|---|
| ES | RD 203/2021 Art. 64(5); Ley 40/2015 Art. 157 | consult the State directory of reusable applications (CTT) and record the conclusions in the contracting file | function, owner, source code, identity/provenance |
| DE | EGovG § 16a | federal authorities should prefer open-source software and open standards | licence, interoperability |
| HU | Govt. Decree 314/2018 14. § | check the state application catalogue for a suitable application | function, owner, adopters |
| SK | Act 95/2019 § 15 | justify the chosen solution against alternatives for large projects | function, TCO, deployment |
| NL | Forum Standaardisatie list (*pas toe of leg uit*) | use listed open standards for ICT purchases ≥ EUR 50,000 or explain | interoperability, open formats/APIs |
| BG | Electronic Governance Act Art. 58a | open-source, IP-transfer and repository requirements in specifications | licence, source code |
| PT | DL 107/2012 as amended by DL 33/2026 | prior notification and opinion of ARTE on ICT procurement | function, TCO, licence |
| FR | Loi 2016-1321 Art. 16; Décret 2019-1088 Art. 3 | encourage free software and open formats; *avis conforme* of DINUM above thresholds | licence, open formats, exit |
| MT | GMICT P 0097 v3.0 | actively consider open-source software and reuse | licence, maintainer, adopters |
| EU | Interoperable Europe Act Art. 3 | interoperability assessment for binding requirements with cross-border effect | interoperability |

## The capabilities and where they can live

23 capabilities, each with its legal basis and the officer's question, are in `premarket-schema.json`. The table below shows, for each one:

- whether the **standard** can carry it (● present, ◐ partial, ○ missing) in publiccode.yml 0.8.0, ADMS-AP 2.01 and the EU OSS Catalogue's field model (`mapping/eu-oss/HOW-IT-WORKS.md` §3);
- the **share of entries** that carry it, per catalogue, measured on our harvest of 2026-12-13.

<!-- coverage:start -->
*Generated 2026-12-13 by `premarket.py`. Columns 2-4: ● present, ◐ partial, ○ missing in the standard. Numbers: % of entries that carry the capability (– = no field in that catalogue/our listing model). 'DI pc' = Developers Italia records measured on their full publiccode.yml.*

| Capability | publiccode.yml | ADMS-AP | EU OSS | DI pc | `eu-oss-catalogue` | `it-developers-italia` | `fr-sill` | `fr-comptoir` | `nl-opencatalogi` | `se-offentligkod` | `dpga` | `dk-os2` | `nl-oss-register` | `de-opencode` | `code-europa-eu` | `fr-code-gouv` | all |
|---|:-:|:-:|:-:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| Function and features (what it does) | ● | ◐ | ● | 96 | 93 | 96 | 92 | 96 | 4 | 91 | 100 | 100 | 1 | 7 | 4 | 0 | 14 |
| Licence (OSI/SPDX) and its obligations | ● | ◐ | ● | 99 | 99 | 98 | 100 | 100 | 16 | 0 | 100 | 0 | 0 | 0 | 0 | 32 | 31 |
| Owner / publishing administration (titolarità) | ● | ● | ◐ | 91 | 53 | 100 | 0 | 0 | 98 | 0 | 100 | 100 | 100 | 100 | 100 | 100 | 94 |
| Other administrations using it | ◐ | ○ | ◐ | 52 | 44 | 52 | 90 | 0 | 7 | 100 | 0 | 0 | 0 | 0 | 0 | 0 | 5 |
| Maintainer and maintenance model | ● | ◐ | ● | 99 | 98 | 100 | 0 | 0 | 18 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 6 |
| Support, installation and training providers | ◐ | ○ | ◐ | 31 | 27 | 31 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 |
| Project vitality (activity, releases, contributors, longevity) | ○ | ◐ | ● | – | 100 | 100 | 100 | 100 | 100 | 0 | 0 | 0 | 100 | 100 | 100 | 100 | 99 |
| Maturity, version and release date | ● | ● | ● | 97 | 99 | 98 | 100 | 0 | 26 | 0 | 100 | 0 | 0 | 0 | 0 | 0 | 11 |
| Interoperability standards supported | ◐ | ◐ | ○ | 23 | – | – | – | – | – | – | – | – | – | – | – | – | – |
| Open data formats and open interfaces/APIs | ◐ | ◐ | ○ | 18 | – | – | – | – | – | – | – | – | – | – | – | – | – |
| Data portability and exit (migration away) | ○ | ○ | ○ | – | – | – | – | – | – | – | – | – | – | – | – | – | – |
| Security posture | ◐ | ○ | ○ | 38 | – | – | – | – | – | – | – | – | – | – | – | – | – |
| Personal-data protection (GDPR) | ◐ | ○ | ○ | 36 | – | – | – | – | – | – | – | – | – | – | – | – | – |
| Accessibility | ◐ | ○ | ○ | 21 | – | – | – | – | – | – | – | – | – | – | – | – | – |
| Deployment and hosting options (on-premise, cloud, SaaS) | ◐ | ◐ | ◐ | 99 | 99 | 98 | 69 | 0 | 20 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 7 |
| Mandatory dependencies (open, proprietary, hardware) | ● | ◐ | ○ | 43 | 0 | 43 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 |
| Total cost of ownership elements | ○ | ○ | ○ | – | – | – | – | – | – | – | – | – | – | – | – | – | – |
| Technology stack and required skills | ○ | ○ | ○ | – | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 29 | 22 |
| Languages available (UI and documentation) | ● | ● | ● | 96 | 98 | 96 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 5 |
| User, admin and API documentation | ● | ● | ◐ | 39 | 20 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 |
| Integration with national platforms and regulations | ◐ | ○ | ○ | 27 | – | – | – | – | – | – | – | – | – | – | – | – | – |
| Source code publicly available and reachable | ● | ● | ● | 99 | 100 | 100 | 84 | 100 | 100 | 34 | 100 | 31 | 100 | 100 | 100 | 100 | 99 |
| Stable identifier and provenance of the record | ◐ | ● | ◐ | – | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 |

Listings: `eu-oss-catalogue` 1,286, `it-developers-italia` 648, `fr-sill` 672, `fr-comptoir` 816, `nl-opencatalogi` 1,611, `se-offentligkod` 166, `dpga` 259, `dk-os2` 36, `nl-oss-register` 3,238, `de-opencode` 3,542, `code-europa-eu` 2,305, `fr-code-gouv` 17,851; all 37,520. Developers Italia publiccode.yml records: 647 (figures from a previous run).
Additional Developers Italia key-level figures: dependencies_proprietary 9 %, it_section 86 %, multilingual_description 8 %, owner_identifier 82 %, supports_key 1 %.
<!-- coverage:end -->

## What the numbers say

- **Five capabilities have no home in any standard.** Exit and data portability, TCO elements, the technology stack and required skills, security posture beyond a deprecated Italian yes/no flag, and third-party support providers beyond the contracted maintainer have no field in publiccode.yml, ADMS-AP or the EU OSS Catalogue. Yet the Italian procedure asks for all of them, and the cost of migrating away is an explicit part of the TCO.
- **Compliance information is deprecated.** In the publiccode.yml files served by Developers Italia, the security, GDPR, accessibility and interoperability self-declarations sit in the Italian `it.conforme` section, which is deprecated in 0.8.0. Their replacement, the generic `supports` key, is used by about 1 % of the records (see the key-level line under the table). The EU OSS Catalogue maps neither, so this information is lost for officers outside Italy.
- **The EU OSS Catalogue keeps less than its source.** `organisation.uri` (the IPA code of the owner), `dependsOn`, `apiDocumentation` and the `it` section are dropped (`HOW-IT-WORKS.md` §3). These matter for the owner, dependencies, APIs and compliance checks.
- **Non-publiccode catalogues carry the least.** SILL is strong on adopters (organisations using it) and licence but has no maintainer or support data in our model. OpenCatalogi and the forges (openCoDE, code.europa.eu, code.gouv.fr) mostly list repositories with an owner, a date and sometimes a licence: almost nothing a pre-market file needs.
- **Vitality and source availability can be computed** from the forge and need not be declared. Our `repo-health.jsonl` and the EU OSS vitality index already do this.

## Proposed publiccode.yml extension (for discussion)

All keys are optional and additive, organisation-level only (no personal data), and every claim carries a URL an officer can open. Details: `premarket-schema.json` → `publiccode_extension_proposal`.

```yaml
publiccodeYmlVersion: "0.8.0"
organisation:
  uri: "urn:x-italian-pa:c_h501"      # existing key: make it mandatory for public publishers, and keep it in the EU OSS Catalogue
supports:                              # existing key (v0.8.0): standards, regulations, national platforms
  - id: alias:gdpr
  - id: https://www.w3.org/TR/WCAG21/
procurement:                           # proposed namespace
  serviceProviders:
    - name: "Example Coop"
      url: "https://example.org"
      services: [installation, customisation, training, hosting, support]
      countries: [IT, FR]
      sourceURL: "https://example.org/references"
  saasOffers:
    - provider: "Example Cloud"
      url: "https://example.org/saas"
      hostingCountry: "EU"
  referenceDeployments:
    - organisation: {uri: "urn:x-italian-pa:c_f205", name: "Comune di Milano"}
      since: "2024-01-01"
  dataPortability:
    exportFormats: ["text/csv", "https://www.w3.org/TR/json-ld11/"]
    exitDocumentation: "https://example.org/docs/export"
  interfaces:
    - type: REST
      specification: "https://example.org/openapi.yaml"
  security:
    policy: "https://example.org/SECURITY.md"
    sbom: "https://example.org/sbom.spdx.json"
    advisories: "https://example.org/advisories.atom"
  accessibility:
    standard: "https://www.etsi.org/deliver/etsi_en/301500_301599/301549/"
    statement: "https://example.org/accessibility"
  tcoHints:
    licenceCost: 0
    typicalHosting: "2 vCPU, 4 GB RAM, PostgreSQL"
    migrationGuides: ["https://example.org/docs/migrate-from-x"]
  technology:
    languages: [Python, TypeScript]
    runtime: [PostgreSQL, Redis]
metadataReviewed: "2026-12-01"
```

Asks that follow from this (to the publiccode.yml Steering Committee, Developers Italia and Interoperable Europe; see also `docs/EU-INDEX-PROPOSAL.md`):

1. Before removing `it.conforme`, give a migration path to `supports` with aliases for the common self-declarations (GDPR, accessibility standard, national security baseline, national interoperability model).
2. Discuss a `procurement` (or similarly named) optional section along the lines above.
3. EU OSS Catalogue: map `organisation.uri`, `dependsOn`, `apiDocumentation`, `supports` and `isBasedOn`, and expose the raw publiccode.yml it already stores.

## Limits

- Measured on our listings as published. A field we did not copy from a catalogue (for example SILL service providers or Comptoir provider lists) shows as missing here although the catalogue may have it: the proxies are in `premarket.py`, and corrections are welcome.
- Key-level publiccode.yml figures come from Developers Italia's copy of the files (harvest cache of 2026-12-13). They describe Italian publishers, who are pushed towards the `it` section.
- The legal basis column summarises `countries/*.json`, which are agent drafts pending review. The AgID guidelines' legal weight under Art. 71 CAD is not verified (`countries/IT.json`).
