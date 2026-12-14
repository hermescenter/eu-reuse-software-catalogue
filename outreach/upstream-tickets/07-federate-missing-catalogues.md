# Federate the national and regional catalogues that are not providers yet

> **Status: draft — not filed.** Target: EU OSS Catalogue team (tracker: https://code.europa.eu/eu-oss-catalogue/conf/-/issues; fallback: https://interoperable-europe.ec.europa.eu/contact), copied to each catalogue owner through our per-catalogue drafts in [`outreach/catalogue-recommendations/`](../catalogue-recommendations/INDEX.md) (not sent). Prepared 2026-12-14 by Open Source First (agent-drafted, human review pending). See [INDEX.md](INDEX.md).

## Context

The EU OSS Catalogue has 13 providers: Developers Italia, Open Code (DE), Code Europa EU, Offentligkod.se, Awesome CodeGouvFr, Developer Overheid, Open Code Belgium, Avoinkoodi.fi, and the GitHub organisations of Cyprus, Ireland (OGCIO), Portugal (AMA) and Ghent, plus a manual "Other" list. Its About page names more Member State catalogues as a priority. We read 51 public-sector catalogues, registries and forges. **8** of them are providers, **12** reach the EU catalogue only indirectly (some of their entries are also in a provider), and **31** do not reach it at all.

## Evidence

- Per catalogue and per country: https://hermescenter.github.io/eu-reuse-software-catalogue/en/eu-oss/#catalogue and https://hermescenter.github.io/eu-reuse-software-catalogue/en/eu-oss/#country
- **1,713** active software records listed in a curated catalogue are not in the EU catalogue; for **1,419** of them the first blocker is that no provider lists them: https://hermescenter.github.io/eu-reuse-software-catalogue/en/eu-oss/#reasons
- 17 of the 27 Member States have no provider among the sources we read.

The 43 catalogues and forges that are not providers (generated from `mapping/eu-oss/coverage.json`, 2026-12-14; "missing" counts software records per catalogue, so a record listed in two catalogues counts twice):

| Catalogue | Country | Kind | Software we read | Indirectly in EU OSS | Missing | Our audit page |
|---|---|---|---:|---:|---:|---|
| OpenCatalogi (`nl-opencatalogi`) | NL | aggregator | 1,511 | 180 | 1,331 | [audit](https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-nl-opencatalogi) |
| Comptoir du Libre (`fr-comptoir`) | FR | catalogue | 811 | 23 | 788 | [audit](https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-fr-comptoir) |
| SILL - Socle interministériel de logiciels libres (`fr-sill`) | FR | catalogue | 669 | 22 | 647 | [audit](https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-fr-sill) |
| Koodivaramu (State GitLab) (`ee-koodivaramu`) | EE | forge | 561 | 0 | 561 | [audit](https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-ee-koodivaramu) |
| italia on GitHub (`it-italia-github`) | IT | forge-org | 442 | 20 | 422 | [audit](https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-it-italia-github) |
| IMIO on GitHub (`be-imio`) | BE | forge-org | 394 | 1 | 393 | [audit](https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-be-imio) |
| Forge ADULLACT (gitlab.adullact.net) (`fr-adullact-forge`) | FR | forge | 390 | 0 | 390 | [audit](https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-fr-adullact-forge) |
| helsingborg-stad on GitHub (`se-helsingborg`) | SE | forge-org | 382 | 0 | 382 | [audit](https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-se-helsingborg) |
| Informatievlaanderen on GitHub (`be-vlaanderen`) | BE | forge-org | 336 | 0 | 336 | [audit](https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-be-vlaanderen) |
| Digital Public Goods Registry (`dpga`) | INT | registry | 259 | 9 | 250 | [audit](https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-dpga) |
| code.overheid.nl (`nl-code-overheid`) | NL | forge | 248 | 1 | 247 | [audit](https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-nl-code-overheid) |
| it-at-m on GitHub (`de-muenchen-opensource`) | DE | forge-org | 228 | 0 | 228 | [audit](https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-de-muenchen-opensource) |
| eellak on GitHub (`gr-eellak`) | GR | forge-org | 216 | 0 | 216 | [audit](https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-gr-eellak) |
| grnet on GitHub (`gr-grnet`) | GR | forge-org | 208 | 0 | 208 | [audit](https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-gr-grnet) |
| governmentbg on GitHub (`bg-egov`) | BG | forge-org | 200 | 0 | 200 | [audit](https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-bg-egov) |
| GRNET self-hosted GitLab (public projects) (`gr-grnet-gitlab`) | GR | forge | 139 | 0 | 139 | [audit](https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-gr-grnet-gitlab) |
| fccn on GitHub (`pt-fccn`) | PT | forge-org | 125 | 0 | 125 | [audit](https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-pt-fccn) |
| vrk-kpa on GitHub (`fi-dvv`) | FI | forge-org | 117 | 0 | 117 | [audit](https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-fi-dvv) |
| diggsweden on GitHub (`se-digg`) | SE | forge-org | 95 | 2 | 93 | [audit](https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-se-digg) |
| e-gov on GitHub (`ee-egov`) | EE | forge-org | 92 | 0 | 92 | [audit](https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-ee-egov) |
| ellak-monades-aristeias on GitHub (`gr-ellak-ma`) | GR | forge-org | 87 | 0 | 87 | [audit](https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-gr-ellak-ma) |
| codeforcroatia on GitHub (`hr-codeforcroatia`) | HR | forge-org | 87 | 0 | 87 | [audit](https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-hr-codeforcroatia) |
| gchq on GitHub (`uk-gchq`) | GB | forge-org | 72 | 0 | 72 | [audit](https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-uk-gchq) |
| OpenWebconcept on GitHub (`nl-open-webconcept`) | NL | forge-org | 60 | 0 | 60 | [audit](https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-nl-open-webconcept) |
| swiss on GitHub (`ch-swiss`) | CH | forge-org | 59 | 0 | 59 | [audit](https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-ch-swiss) |
| nl-design-system on GitHub (`nl-design-system`) | NL | forge-org | 50 | 0 | 50 | [audit](https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-nl-design-system) |
| digst on GitHub (`dk-digst-github`) | DK | forge-org | 46 | 0 | 46 | [audit](https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-dk-digst-github) |
| ctt-gob-es on GitHub (`es-ctt-github`) | ES | forge-org | 46 | 0 | 46 | [audit](https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-es-ctt-github) |
| FUSS GitLab (Provincia autonoma di Bolzano) (`it-bz-fuss-gitlab`) | IT | forge | 46 | 1 | 45 | [audit](https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-it-bz-fuss-gitlab) |
| suitenumerique on GitHub (`fr-lasuite`) | FR | forge-org | 44 | 0 | 44 | [audit](https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-fr-lasuite) |
| belgif on GitHub (`be-belgif`) | BE | forge-org | 41 | 0 | 41 | [audit](https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-be-belgif) |
| OS2 product portfolio (OS2 IT-løsninger) (`dk-os2`) | DK | catalogue | 36 | 0 | 36 | [audit](https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-dk-os2) |
| Portál otevřeného kódu (code.gov.cz) (`cz-code-gov-cz`) | CZ | forge | 29 | 0 | 29 | [audit](https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-cz-code-gov-cz) |
| slovak-egov on GitHub (`sk-slovak-egov`) | SK | forge-org | 28 | 0 | 28 | [audit](https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-sk-slovak-egov) |
| dgterritorio on GitHub (`pt-dgt`) | PT | forge-org | 23 | 0 | 23 | [audit](https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-pt-dgt) |
| Regione Puglia GitLab (oros-git) (`it-puglia-oros-git`) | IT | forge | 23 | 11 | 12 | [audit](https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-it-puglia-oros-git) |
| GovernoRegionalAcores on GitHub (`pt-azores`) | PT | forge-org | 12 | 0 | 12 | [audit](https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-pt-azores) |
| tmlmobilidade on GitHub (`pt-tml`) | PT | forge-org | 10 | 0 | 10 | [audit](https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-pt-tml) |
| GOVMT-MITA on GitHub (`mt-govmt-mita`) | MT | forge-org | 8 | 0 | 8 | [audit](https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-mt-govmt-mita) |
| italia-software on GitHub (`it-italia-software`) | IT | forge-org | 13 | 10 | 3 | [audit](https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-it-italia-software) |
| Ministerstwo-Cyfryzacji on GitHub (`pl-mc-github`) | PL | forge-org | 3 | 0 | 3 | [audit](https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-pl-mc-github) |
| govgr on GitHub (`gr-govgr`) | GR | forge-org | 1 | 0 | 1 | [audit](https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-gr-govgr) |
| RegioneUmbria-RCB on GitHub (`it-umbria-rcb`) | IT | forge-org | 4 | 4 | 0 | [audit](https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-it-umbria-rcb) |
Several of these list products rather than repositories (SILL, Comptoir du Libre, OS2, DPG registry) or have few publiccode.yml files. Federating them needs the changes in [04](04-keep-publiccode-keys.md) and, for product catalogues, an ingestion path that does not require publiccode.yml (improvement plan, change 2.3).

## Proposal

1. Publish the onboarding procedure for new providers: criteria, who decides, and how a catalogue applies.
2. Add first the sources with the most curated content and a usable API: **SILL** (`code.gouv.fr/sill/api/sill.json`), **Comptoir du Libre**, **OpenCatalogi** (NL), **OS2** (DK), the **DPG registry**. Then the forges of Member States with no provider: Koodivaramu (EE), ADULLACT (FR), GRNET (GR), and the GitHub organisations of Bulgaria, Croatia, Czechia, Slovakia, Spain (CTT), Denmark (Digitaliseringsstyrelsen), Flanders and Belgif (BE), Helsingborg and DIGG (SE), Munich (DE), DVV (FI), FCCN and DGT (PT), Malta (MITA) and Poland.
3. For each new provider, publish the provider-side list and the outcome per entry (see [03](03-source-catalogue-ids.md)).

## Acceptance criteria

- [ ] An onboarding procedure is public.
- [ ] Phase targets tracked at https://hermescenter.github.io/eu-reuse-software-catalogue/en/eu-oss/#targets: providers ≥ 15 / 20 / 27; our catalogues federated ≥ 10 / 18 / 30; Member States with a provider ≥ 12 / 17 / 22; active curated software in the EU catalogue ≥ 22 % / 40 % / 65 %.

## Links

- Improvement plan, changes 2.2, 2.3 and 3.1: https://hermescenter.github.io/eu-reuse-software-catalogue/en/eu-oss/plan/
- Catalogue health audit with per-catalogue recommendations: https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/
- EU-wide index proposal: https://github.com/hermescenter/eu-reuse-software-catalogue/blob/main/docs/EU-INDEX-PROPOSAL.md
