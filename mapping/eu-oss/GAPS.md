# EU OSS Catalogue: coverage and gaps

Generated 2026-12-24 by `mapping/eu-oss/coverage.py` (pipeline stage `eu-oss-coverage`) from our harvest of 57 catalogues/forges and the EU OSS Catalogue (1,286 listings, harvest of 2026-12-13). Machine-readable: [`coverage.json`](coverage.json). How the catalogue works: [`HOW-IT-WORKS.md`](HOW-IT-WORKS.md); its sources: [`federation.json`](federation.json).

"Not listed" is a research gap, not proof of absence. Shares are on *software records* (one per upstream repository), not on catalogue entries.

## Headline

- 1,286 EU OSS listings resolve to 1,286 software records; 1,141 of them are also in another catalogue we read.
- Of our 45,369 software records, 2.8 % are in the EU OSS Catalogue (most of ours are plain forge repositories).
- **1,713** active software records listed in a curated catalogue (SILL, Comptoir du Libre, Developers Italia, OpenCatalogi, offentligkod, OS2, DPG; not the repository-level code.gouv.fr dump and NL OSS register) are **not** in the EU OSS Catalogue; 62 of them already have a publiccode.yml-based listing.
- 8 of the 57 catalogues/forges we read are federated (wholly or a selection), 14 more are reached indirectly; the EU OSS Catalogue has 13 providers, 8 of which match a catalogue we harvest.
- 272 EU OSS entries (21.2 %) do not show 'publiccode.yml is valid': per the module's code such entries are no longer updated.

## Per catalogue

| Catalogue | Country | Kind | Federation | Software | In EU OSS | Share | Active software share |
|---|---|---|---|---:|---:|---:|---:|
| `fr-code-gouv` code.gouv.fr - public-sector source code repositories | FR | aggregator | federated (selection only) (Awesome CodeGouvFr) | 17,847 | 14 | 0.1 % | 0.7 % |
| `url-review-orgs` url-review-orgs | AT |  | indirect (entries reach it through other providers) | 9,160 | 179 | 2.0 % | 2.3 % |
| `de-opencode` openCode (Open CoDE) | DE | forge | federated (whole source) (Open Code) | 3,542 | 463 | 13.1 % | 13.9 % |
| `nl-oss-register` Open Source Register (developer.overheid.nl) | NL | registry | federated (whole source) (Developer Overheid) | 3,235 | 7 | 0.2 % | 0.3 % |
| `ch-opencode-swiss` ch-opencode-swiss | CH |  | not federated | 2,437 | 0 | 0.0 % | 0.0 % |
| `code-europa-eu` code.europa.eu | EU | forge | federated (whole source) (Code Europa EU) | 2,305 | 24 | 1.0 % | 1.2 % |
| `url-review` url-review | IE |  | indirect (entries reach it through other providers) | 2,092 | 103 | 4.9 % | 4.6 % |
| `nl-opencatalogi` OpenCatalogi | NL | aggregator | indirect (entries reach it through other providers) | 1,511 | 180 | 11.9 % | 20.0 % |
| `fr-comptoir` Comptoir du Libre | FR | catalogue | indirect (entries reach it through other providers) | 811 | 23 | 2.8 % | 3.2 % |
| `fr-sill` SILL - Socle interministériel de logiciels libres | FR | catalogue | indirect (entries reach it through other providers) | 669 | 22 | 3.3 % | 3.4 % |
| `it-developers-italia` Developers Italia - Catalogo del software open source | IT | catalogue | federated (whole source) (Developers Italia) | 624 | 586 | 93.9 % | 92.2 % |
| `ee-koodivaramu` Koodivaramu (State GitLab) | EE | forge | not federated | 561 | 0 | 0.0 % | 0.0 % |
| `it-italia-github` italia on GitHub | IT | forge-org | indirect (entries reach it through other providers) | 442 | 20 | 4.5 % | 10.1 % |
| `be-imio` IMIO on GitHub | BE | forge-org | indirect (entries reach it through other providers) | 394 | 1 | 0.3 % | 0.5 % |
| `fr-adullact-forge` Forge ADULLACT (gitlab.adullact.net) | FR | forge | not federated | 390 | 0 | 0.0 % | 0.0 % |
| `se-helsingborg` helsingborg-stad on GitHub | SE | forge-org | not federated | 382 | 0 | 0.0 % | 0.0 % |
| `be-vlaanderen` Informatievlaanderen on GitHub | BE | forge-org | not federated | 336 | 0 | 0.0 % | 0.0 % |
| `dpga` Digital Public Goods Registry | INT | registry | indirect (entries reach it through other providers) | 259 | 9 | 3.5 % | 3.9 % |
| `nl-code-overheid` code.overheid.nl | NL | forge | indirect (entries reach it through other providers) | 248 | 1 | 0.4 % | 0.4 % |
| `de-muenchen-opensource` it-at-m on GitHub | DE | forge-org | not federated | 228 | 0 | 0.0 % | 0.0 % |
| `gr-eellak` eellak on GitHub | GR | forge-org | not federated | 216 | 0 | 0.0 % | 0.0 % |
| `gr-grnet` grnet on GitHub | GR | forge-org | not federated | 208 | 0 | 0.0 % | 0.0 % |
| `bg-egov` governmentbg on GitHub | BG | forge-org | not federated | 200 | 0 | 0.0 % | 0.0 % |
| `ch-oss-catalog` ch-oss-catalog | CH |  | not federated | 185 | 0 | 0.0 % | 0.0 % |
| `se-offentligkod` offentligkod.se | SE | catalogue | federated (whole source) (Offentligkod.se) | 166 | 29 | 17.5 % | 18.0 % |
| `gr-grnet-gitlab` GRNET self-hosted GitLab (public projects) | GR | forge | not federated | 139 | 0 | 0.0 % | 0.0 % |
| `pt-fccn` fccn on GitHub | PT | forge-org | not federated | 125 | 0 | 0.0 % | 0.0 % |
| `fi-dvv` vrk-kpa on GitHub | FI | forge-org | not federated | 117 | 0 | 0.0 % | 0.0 % |
| `se-digg` diggsweden on GitHub | SE | forge-org | indirect (entries reach it through other providers) | 95 | 2 | 2.1 % | 4.1 % |
| `pt-ama` amagovpt on GitHub | PT | forge-org | federated (whole source) (ARTE) | 94 | 1 | 1.1 % | 1.4 % |
| `ee-egov` e-gov on GitHub | EE | forge-org | not federated | 92 | 0 | 0.0 % | 0.0 % |
| `gr-ellak-ma` ellak-monades-aristeias on GitHub | GR | forge-org | not federated | 87 | 0 | 0.0 % | 0.0 % |
| `hr-codeforcroatia` codeforcroatia on GitHub | HR | forge-org | not federated | 87 | 0 | 0.0 % | 0.0 % |
| `uk-gchq` gchq on GitHub | GB | forge-org | not federated | 72 | 0 | 0.0 % | 0.0 % |
| `nl-open-webconcept` OpenWebconcept on GitHub | NL | forge-org | not federated | 60 | 0 | 0.0 % | 0.0 % |
| `ch-swiss` swiss on GitHub | CH | forge-org | not federated | 59 | 0 | 0.0 % | 0.0 % |
| `fr-bordeaux-metropole-gitlab` fr-bordeaux-metropole-gitlab | FR |  | not federated | 56 | 0 | 0.0 % | 0.0 % |
| `nl-design-system` nl-design-system on GitHub | NL | forge-org | not federated | 50 | 0 | 0.0 % | 0.0 % |
| `dk-digst-github` digst on GitHub | DK | forge-org | not federated | 46 | 0 | 0.0 % | 0.0 % |
| `es-ctt-github` ctt-gob-es on GitHub | ES | forge-org | not federated | 46 | 0 | 0.0 % | 0.0 % |
| `it-bz-fuss-gitlab` FUSS GitLab (Provincia autonoma di Bolzano) | IT | forge | indirect (entries reach it through other providers) | 46 | 1 | 2.2 % | 4.2 % |
| `fr-lasuite` suitenumerique on GitHub | FR | forge-org | not federated | 44 | 0 | 0.0 % | 0.0 % |
| `be-belgif` belgif on GitHub | BE | forge-org | not federated | 41 | 0 | 0.0 % | 0.0 % |
| `dk-os2` OS2 product portfolio (OS2 IT-løsninger) | DK | catalogue | not federated | 36 | 0 | 0.0 % | 0.0 % |
| `fr-openmairie-gitlab` fr-openmairie-gitlab | FR |  | not federated | 32 | 0 | 0.0 % | 0.0 % |
| `cy-gov-cy` gov-cy on GitHub | CY | forge-org | federated (whole source) (Dept. of IT Services) | 31 | 1 | 3.2 % | 10.0 % |
| `cz-code-gov-cz` Portál otevřeného kódu (code.gov.cz) | CZ | forge | not federated | 29 | 0 | 0.0 % | 0.0 % |
| `sk-slovak-egov` slovak-egov on GitHub | SK | forge-org | not federated | 28 | 0 | 0.0 % | 0.0 % |
| `it-puglia-oros-git` Regione Puglia GitLab (oros-git) | IT | forge | indirect (entries reach it through other providers) | 23 | 11 | 47.8 % | 47.8 % |
| `pt-dgt` dgterritorio on GitHub | PT | forge-org | not federated | 23 | 0 | 0.0 % | 0.0 % |
| `it-italia-software` italia-software on GitHub | IT | forge-org | indirect (entries reach it through other providers) | 13 | 10 | 76.9 % | 100.0 % |
| `pt-azores` GovernoRegionalAcores on GitHub | PT | forge-org | not federated | 12 | 0 | 0.0 % | – % |
| `pt-tml` tmlmobilidade on GitHub | PT | forge-org | not federated | 10 | 0 | 0.0 % | 0.0 % |
| `mt-govmt-mita` GOVMT-MITA on GitHub | MT | forge-org | not federated | 8 | 0 | 0.0 % | – % |
| `it-umbria-rcb` RegioneUmbria-RCB on GitHub | IT | forge-org | indirect (entries reach it through other providers) | 4 | 4 | 100.0 % | 100.0 % |
| `pl-mc-github` Ministerstwo-Cyfryzacji on GitHub | PL | forge-org | not federated | 3 | 0 | 0.0 % | – % |
| `gr-govgr` govgr on GitHub | GR | forge-org | not federated | 1 | 0 | 0.0 % | – % |

Entries that already carry publiccode.yml in the source catalogue: `nl-oss-register` 7 of 129 in EU OSS; `nl-opencatalogi` 1 of 56 in EU OSS; `it-developers-italia` 586 of 624 in EU OSS; `ch-oss-catalog` 0 of 185 in EU OSS.

## Per country

Software records by the country of their publisher/catalogue. *Curated* = listed in at least one curated catalogue (not only a forge).

| Country | Software | In EU OSS | Share | Curated software | Curated share | Our catalogues | EU OSS providers |
|---|---:|---:|---:|---:|---:|---:|---|
| FR | 19,971 | 32 | 0.2 % | 1,090 | 2.3 % | 7 | Awesome CodeGouvFr |
| NL | 4,803 | 8 | 0.2 % | 1,202 | 0.2 % | 5 | Developer Overheid |
| DE | 4,205 | 572 | 13.6 % | 9 | 0.0 % | 2 | Open Code |
| EU | 3,072 | 69 | 2.2 % | 29 | 55.2 % | 1 | Code Europa EU |
| CH | 2,438 | 0 | 0.0 % | 0 | – % | 3 | **none** |
| FI | 1,931 | 1 | 0.1 % | 1 | 100.0 % | 1 | Avoinkoodi.fi |
| IT | 1,592 | 588 | 36.9 % | 722 | 81.2 % | 6 | Developers Italia |
| SE | 1,077 | 29 | 2.7 % | 166 | 17.5 % | 3 | Offentligkod.se |
| BE | 1,001 | 9 | 0.9 % | 0 | – % | 3 | City of Ghent, Open Code Belgium |
| DK | 979 | 0 | 0.0 % | 36 | 0.0 % | 2 | **none** |
| AT | 877 | 1 | 0.1 % | 0 | – % | 1 | **none** |
| EE | 761 | 1 | 0.1 % | 1 | 100.0 % | 2 | **none** |
| GR | 657 | 0 | 0.0 % | 0 | – % | 5 | **none** |
| LU | 411 | 1 | 0.2 % | 1 | 100.0 % | 0 | **none** |
| PT | 272 | 1 | 0.4 % | 0 | – % | 5 | ARTE |
| ES | 221 | 1 | 0.5 % | 1 | 100.0 % | 1 | **none** |
| BG | 215 | 0 | 0.0 % | 0 | – % | 1 | **none** |
| CZ | 214 | 0 | 0.0 % | 0 | – % | 1 | **none** |
| CY | 187 | 1 | 0.5 % | 0 | – % | 1 | Dept. of IT Services |
| IE | 162 | 2 | 1.2 % | 0 | – % | 1 | OGCIO Building Blocks |
| LT | 132 | 1 | 0.8 % | 0 | – % | 0 | **none** |
| HR | 124 | 0 | 0.0 % | 0 | – % | 1 | **none** |
| GB | 72 | 0 | 0.0 % | 0 | – % | 1 | **none** |
| SK | 50 | 0 | 0.0 % | 0 | – % | 1 | **none** |
| SI | 34 | 0 | 0.0 % | 0 | – % | 0 | **none** |
| HU | 30 | 1 | 3.3 % | 0 | – % | 0 | **none** |
| PL | 30 | 0 | 0.0 % | 0 | – % | 1 | **none** |
| LV | 22 | 0 | 0.0 % | 0 | – % | 0 | **none** |
| RO | 14 | 0 | 0.0 % | 0 | – % | 0 | **none** |
| MT | 8 | 0 | 0.0 % | 0 | – % | 1 | **none** |

## Status of every software record

Per record in [`software-status.jsonl`](software-status.jsonl) (one line per software; browsable at https://hermescenter.github.io/eu-reuse-software-catalogue/en/eu-oss/). *covered*: in the EU OSS Catalogue through a provider that corresponds to one of the catalogues listing it (or listed only by the EU OSS Catalogue). *indirect*: in the EU OSS Catalogue, but reached through another provider than the catalogues listing it (e.g. a French SILL entry that is in the catalogue only because its repository is in the manual 'Other' list). *missing*: not in the EU OSS Catalogue; 'reason' is the first blocker on the path provider list -> supported forge -> publiccode.yml -> validation -> catalogue, 'blockers' lists all that apply.

| Status | All records | Active records in a curated catalogue |
|---|---:|---:|
| covered | 1,266 | 406 |
| indirect | 20 | 11 |
| missing | 44,083 | 1,713 |

Why records are missing (first blocker):

| Reason | All records | Active, curated |
|---|---:|---:|
| not in the provider's selection (only part of the source is federated) | 17,941 | 144 |
| not federated (no provider lists it) | 17,305 | 1,419 |
| no publiccode.yml on the default branch (inferred: the forge scan takes only repositories with one) | 5,508 | 0 |
| no publiccode.yml in the repository (checked, or the provider passes only entries with one) | 3,048 | 97 |
| publiccode.yml present but not in the catalogue (invalid file or sync failure) | 143 | 40 |
| unsupported forge (no hosting-platform plugin: Forgejo/Gitea/other) | 104 | 0 |
| repository gone or private | 22 | 5 |
| dropped by the provider (inactive in the source catalogue) | 10 | 6 |
| unexplained (in a provider's reach; publiccode.yml not checked) | 2 | 2 |

## Catalogues not federated

`url-review-orgs` (9,160 sw, 2.0 % reached through other providers), `ch-opencode-swiss` (2,437 sw, 0.0 % reached through other providers), `url-review` (2,092 sw, 4.9 % reached through other providers), `nl-opencatalogi` (1,511 sw, 11.9 % reached through other providers), `fr-comptoir` (811 sw, 2.8 % reached through other providers), `fr-sill` (669 sw, 3.3 % reached through other providers), `ee-koodivaramu` (561 sw, 0.0 % reached through other providers), `it-italia-github` (442 sw, 4.5 % reached through other providers), `be-imio` (394 sw, 0.3 % reached through other providers), `fr-adullact-forge` (390 sw, 0.0 % reached through other providers), `se-helsingborg` (382 sw, 0.0 % reached through other providers), `be-vlaanderen` (336 sw, 0.0 % reached through other providers), `dpga` (259 sw, 3.5 % reached through other providers), `nl-code-overheid` (248 sw, 0.4 % reached through other providers), `de-muenchen-opensource` (228 sw, 0.0 % reached through other providers), `gr-eellak` (216 sw, 0.0 % reached through other providers), `gr-grnet` (208 sw, 0.0 % reached through other providers), `bg-egov` (200 sw, 0.0 % reached through other providers), `ch-oss-catalog` (185 sw, 0.0 % reached through other providers), `gr-grnet-gitlab` (139 sw, 0.0 % reached through other providers), `pt-fccn` (125 sw, 0.0 % reached through other providers), `fi-dvv` (117 sw, 0.0 % reached through other providers), `se-digg` (95 sw, 2.1 % reached through other providers), `ee-egov` (92 sw, 0.0 % reached through other providers), `gr-ellak-ma` (87 sw, 0.0 % reached through other providers), `hr-codeforcroatia` (87 sw, 0.0 % reached through other providers), `uk-gchq` (72 sw, 0.0 % reached through other providers), `nl-open-webconcept` (60 sw, 0.0 % reached through other providers), `ch-swiss` (59 sw, 0.0 % reached through other providers), `fr-bordeaux-metropole-gitlab` (56 sw, 0.0 % reached through other providers), `nl-design-system` (50 sw, 0.0 % reached through other providers), `dk-digst-github` (46 sw, 0.0 % reached through other providers), `es-ctt-github` (46 sw, 0.0 % reached through other providers), `it-bz-fuss-gitlab` (46 sw, 2.2 % reached through other providers), `fr-lasuite` (44 sw, 0.0 % reached through other providers), `be-belgif` (41 sw, 0.0 % reached through other providers), `dk-os2` (36 sw, 0.0 % reached through other providers), `fr-openmairie-gitlab` (32 sw, 0.0 % reached through other providers), `cz-code-gov-cz` (29 sw, 0.0 % reached through other providers), `sk-slovak-egov` (28 sw, 0.0 % reached through other providers), `it-puglia-oros-git` (23 sw, 47.8 % reached through other providers), `pt-dgt` (23 sw, 0.0 % reached through other providers), `it-italia-software` (13 sw, 76.9 % reached through other providers), `pt-azores` (12 sw, 0.0 % reached through other providers), `pt-tml` (10 sw, 0.0 % reached through other providers), `mt-govmt-mita` (8 sw, 0.0 % reached through other providers), `it-umbria-rcb` (4 sw, 100.0 % reached through other providers), `pl-mc-github` (3 sw, 0.0 % reached through other providers), `gr-govgr` (1 sw, 0.0 % reached through other providers).

Indirect = not a provider, but some of its entries reach the EU catalogue because the same repository is also in a provider (mostly Developers Italia, which aggregates Italian forges, or openCoDE).

Notably: the French SILL and Comptoir du Libre (only the 20-project *Awesome* selection of code.gouv.fr is federated), the Dutch OpenCatalogi, Estonia's Koodivaramu, the Danish OS2 portfolio, the DPG registry, and every Greek, Bulgarian, Czech, Slovak, Croatian, Polish, Maltese and Spanish source we read.

## Sync loss: provider source list → EU OSS Catalogue

Each provider's own list (read 2026-12-14 at the endpoint configured in the module) compared with what the EU catalogue shows (2026-12-13).

| Provider | Source list | Unique URLs | In EU OSS | Share | Main reasons for missing entries |
|---|---:|---:|---:|---:|---|
| Awesome CodeGouvFr | 20 | 20 | 14 | 70.0 % | publiccode.yml present but not in the catalogue (invalid file or sync failure): 3; no publiccode.yml in the repository (checked): 3 |
| Open Code Belgium | 10 | 10 | 8 | 80.0 % | publiccode.yml present but not in the catalogue (invalid file or sync failure): 1; not a repository URL / unknown host: 1 |
| Avoinkoodi.fi | 72 | 54 | 1 | 1.9 % | no publiccode.yml in the repository (checked): 43; organisation URL, not a repository: 7; not a repository URL / unknown host: 3 |
| Offentligkod.se | 166 | 166 | 30 | 18.1 % | not a repository URL / unknown host: 104; no publiccode.yml in the repository (checked): 26; forge without a hosting-platform plugin: 3; organisation URL, not a repository: 1; unexplained (publiccode.yml not checked: invalid file, missing file or fetch failure): 1; not a repository URL: 1 |
| Other | 37 | 37 | 35 | 94.6 % | publiccode.yml present but not in the catalogue (invalid file or sync failure): 1; forge without a hosting-platform plugin: 1 |
| Developers Italia | 614 | 610 | 584 | 95.7 % | unexplained (publiccode.yml not checked: invalid file, missing file or fetch failure): 24; repository archived: 1; repository gone or private (repo-health): 1 |
| Developer Overheid | – | – | – | – | HTTP 401 without API key (key required; not requested) |
| Open Code | – | – | – | – | hosting-platform scan (every public project/repository of the instance or organisation with a publiccode.yml on the default branch); not enumerated here |
| Code Europa EU | – | – | – | – | hosting-platform scan (every public project/repository of the instance or organisation with a publiccode.yml on the default branch); not enumerated here |
| ARTE | – | – | – | – | hosting-platform scan (every public project/repository of the instance or organisation with a publiccode.yml on the default branch); not enumerated here |
| Dept. of IT Services | – | – | – | – | hosting-platform scan (every public project/repository of the instance or organisation with a publiccode.yml on the default branch); not enumerated here |
| OGCIO Building Blocks | – | – | – | – | hosting-platform scan (every public project/repository of the instance or organisation with a publiccode.yml on the default branch); not enumerated here |
| City of Ghent | – | – | – | – | hosting-platform scan (every public project/repository of the instance or organisation with a publiccode.yml on the default branch); not enumerated here |

## Important projects missing

active software listed in at least one curated catalogue (kind catalogue/registry/aggregator) and not in the EU OSS Catalogue; ranked by number of curated catalogues, then all catalogues, then publiccode.yml evidence.

### With a publiccode.yml-based listing already (easiest to add)

| Software | Repository | Curated catalogues | Host |
|---|---|---|---|
| GISA Campania (inactive in the source catalogue) | https://github.com/regione-campania/gisa | it-developers-italia, nl-opencatalogi | GitHub |
| Gateway Federa SPID | https://github.com/comunedirimini/gatewayfederaspid | it-developers-italia, nl-opencatalogi | GitHub |
| INGV - HYP2000-WS | https://github.com/ingv/hyp2000-ws | it-developers-italia, nl-opencatalogi | GitHub |
| Istanze Digitali | https://github.com/comunedirimini/istanzeedichiarazioni | it-developers-italia, nl-opencatalogi | GitHub |
| open-government-publications | https://github.com/openwebconcept/open-government-publications | nl-opencatalogi | GitHub |
| plugin-datainmap | https://github.com/openwebconcept/plugin-datainmap | nl-opencatalogi | GitHub |
| plugin-openconvenanten | https://github.com/openwebconcept/plugin-openconvenanten | nl-opencatalogi | GitHub |
| plugin-openwoo | https://github.com/openwebconcept/plugin-openwoo | nl-opencatalogi | GitHub |
| plugin-pdc-base | https://github.com/openwebconcept/plugin-pdc-base | nl-opencatalogi | GitHub |
| plugin-pdc-locations | https://github.com/openwebconcept/plugin-pdc-locations | nl-opencatalogi | GitHub |
| plugin-prefill-gravity-forms | https://github.com/openwebconcept/plugin-prefill-gravity-forms | nl-opencatalogi | GitHub |
| plugin-samenwerkende-catalogi | https://github.com/openwebconcept/plugin-samenwerkende-catalogi | nl-opencatalogi | GitHub |
| plugin/owc-gravityforms-zaaksysteem | https://github.com/openwebconcept/plugin-owc-gravityforms-zaaksysteem | nl-opencatalogi | GitHub |
| themes | https://github.com/nl-design-system/themes | nl-opencatalogi | GitHub |
| MijnZaakNotificaties | https://github.com/sudwest-fryslan/mijnzaaknotificaties | nl-opencatalogi | GitHub |
| NL Wallet | https://github.com/minbzk/nl-wallet | nl-opencatalogi | GitHub |
| Open Forms Builder and API | https://github.com/open-formulieren/open-forms | nl-opencatalogi | GitHub |
| Open Forms SDK | https://github.com/open-formulieren/open-forms-sdk | nl-opencatalogi | GitHub |
| Open Notificaties | https://github.com/open-zaak/open-notificaties | nl-opencatalogi | GitHub |
| Open Zaak | https://github.com/open-zaak/open-zaak | nl-opencatalogi | GitHub |
| Open Zaakbrug | https://github.com/sudwest-fryslan/openzaakbrug | nl-opencatalogi | GitHub |
| RM_DCIM | https://github.com/regione-marche/dcimrm | it-developers-italia | GitHub |
| Temporeale Backend | https://github.com/regione-marche/temporeale-backend | it-developers-italia | GitHub |
| Temporeale Frontend | https://github.com/regione-marche/temporeale-frontend | it-developers-italia | GitHub |
| Utilità per Ambiente e Territorio (inactive in the source catalogue) | https://oros-git.regione.puglia.it/regione-puglia/aet/dipendenze | it-developers-italia | other host |
| WebformulierenVerwerker | https://github.com/sudwest-fryslan/webformulierenverwerker | nl-opencatalogi | GitHub |
| redmine password packer | https://github.com/regione-marche/redmine-password-packer | it-developers-italia | GitHub |
| ANNCSU-PostgreSQL-PDND-sync | https://github.com/comunemontelupofiorentino/anncsu-postgresql-pdnd-sync | it-developers-italia | GitHub |
| EMMA | https://github.com/5tsrl/emma-backend | it-developers-italia | GitHub |
| GTE-Abruzzo | https://github.com/provincia-di-pescara/gte-abruzzo | it-developers-italia | GitHub |

### Listed in the most curated catalogues

| Software | Repository | Curated catalogues | publiccode listing | Countries |
|---|---|---|---|---|
| Docs | https://github.com/suitenumerique/docs | dpga, fr-comptoir, fr-sill | no | FR |
| La Suite Drive | https://github.com/suitenumerique/drive | dpga, fr-comptoir, fr-sill | no | FR |
| La Suite Meet | https://github.com/suitenumerique/meet | dpga, fr-comptoir, fr-sill | no | FR |
| Ansible | https://github.com/ansible/ansible | fr-comptoir, fr-sill, se-offentligkod | no | FR, SE |
| Apache HTTP Server | https://github.com/apache/httpd | fr-comptoir, fr-sill, se-offentligkod | no | FR, SE |
| Chamilo | https://github.com/chamilo/chamilo-lms | dpga, fr-comptoir, fr-sill | no | FR |
| Element | https://github.com/element-hq/element-web | dpga, fr-comptoir, fr-sill | no | FR |
| Grafana | https://github.com/grafana/grafana | fr-comptoir, fr-sill, se-offentligkod | no | FR, SE |
| Nginx Proxy Manager | https://github.com/nginxproxymanager/nginx-proxy-manager | fr-comptoir, fr-sill, se-offentligkod | no | FR, SE |
| Peertube | https://github.com/chocobozzz/peertube | dpga, fr-comptoir, fr-sill | no | FR |
| Prometheus | https://github.com/prometheus/prometheus | fr-comptoir, fr-sill, nl-opencatalogi | no | FR |
| SonarQube | https://github.com/sonarsource/sonarqube | fr-comptoir, fr-sill, se-offentligkod | no | FR, SE |
| joomla! | https://github.com/joomla/joomla-cms | dpga, fr-comptoir, fr-sill | no | FR |
| podman | https://github.com/podman-container-tools/podman | fr-comptoir, fr-sill, se-offentligkod | no | FR, SE |
| SDK Géoportail | https://github.com/ignf/geoportal-sdk | fr-comptoir, fr-sill | no | FR |
| madis | https://gitlab.adullact.net/soluris/madis | fr-comptoir, fr-sill | no | FR |
| pr_prodige | https://gitlab.adullact.net/prodige/pr_prodige | fr-comptoir, fr-sill | no | FR |
| Agent OCS | https://github.com/ocsinventory-ng/windowsagent | fr-comptoir, fr-sill | no | FR |
| Archifiltre | https://github.com/socialgouv/archifiltre-docs | fr-comptoir, fr-sill | no | FR |
| DashLord | https://github.com/socialgouv/dashlord | fr-comptoir, fr-sill | no | FR |
| Démarches simplifiées | https://github.com/demarche-numerique/demarche.numerique.gouv.fr | fr-comptoir, fr-sill | no | FR |
| ESUP-OTP | https://github.com/esupportail/esup-otp-api | fr-comptoir, fr-sill | no | FR |
| Esup-Signature | https://github.com/esupportail/esup-signature | fr-comptoir, fr-sill | no | FR |
| G'MIC | https://github.com/greyclab/gmic | fr-comptoir, fr-sill | no | FR |
| GeoNature | https://github.com/pnx-si/geonature | fr-comptoir, fr-sill | no | FR |
| Geotrek | https://github.com/geotrekce/geotrek-admin | fr-comptoir, fr-sill | no | FR |
| Mes Adresses | https://github.com/baseadressenationale/mes-adresses | fr-comptoir, fr-sill | no | FR |
| OCS Inventory | https://github.com/ocsinventory-ng/ocsinventory-server | fr-comptoir, fr-sill | no | FR |
| OCaml | https://github.com/ocaml/ocaml | fr-comptoir, fr-sill | no | FR |
| geOrchestra | https://github.com/georchestra/georchestra | fr-comptoir, fr-sill | no | FR |
| GISA Campania | https://github.com/regione-campania/gisa | it-developers-italia, nl-opencatalogi | yes | IT |
| Gateway Federa SPID | https://github.com/comunedirimini/gatewayfederaspid | it-developers-italia, nl-opencatalogi | yes | IT |
| INGV - HYP2000-WS | https://github.com/ingv/hyp2000-ws | it-developers-italia, nl-opencatalogi | yes | IT |
| Istanze Digitali | https://github.com/comunedirimini/istanzeedichiarazioni | it-developers-italia, nl-opencatalogi | yes | IT |
| 7zip | https://github.com/ip7z/7zip | fr-comptoir, fr-sill | no | FR |
| ARX Data Anonymization Tool | https://github.com/arx-deidentifier/arx | fr-comptoir, fr-sill | no | FR |
| Acceleo | https://github.com/eclipse-acceleo/acceleo | fr-comptoir, fr-sill | no | FR |
| Additional Alerts | https://github.com/infotelglpi/additionalalerts | fr-comptoir, fr-sill | no | FR |
| AgentJ | https://github.com/probesys/agentj | fr-comptoir, fr-sill | no | FR |
| AlmaLinux |  | fr-comptoir, fr-sill | no | FR |

Missing curated software by country: FR 921, NL 373, ? 206, SE 132, IT 47, DK 34, EU 8, DE 7.

## Stale entries

- publiccode.yml not shown as valid: **272** (21.2 %). the module does not update a solution whose publiccode.yml became invalid (data frozen); new invalid ones are rejected.
- Repository gone or private (our repo-health check, 2026-12-13): **0**; archived on the forge but listed: **7**.
- Development status 'obsolete': 10. Still listed although inactive in Developers Italia: 22.
- Typed differences with other listings of the same software (stale/error): version/stale 87, status/stale 6.
- Age of the latest release shown: < 1 year 501, > 5 years 203, 1-3 years 287, 3-5 years 211, no release date 84.

## Metadata loss

Fields present in the source listing (publiccode.yml-based catalogues: it-developers-italia 610, nl-oss-register 7, nl-opencatalogi 1 pairs) but not shown by the EU OSS Catalogue for the same software:

| Field | Source has it | Missing in EU OSS | Loss |
|---|---:|---:|---:|
| organisation identifier (publiccode organisation.uri / IPA code) | 615 | 615 | 100.0 % |
| depends_on | 267 | 267 | 100.0 % |
| is_based_on (variant of) | 38 | 38 | 100.0 % |
| homepage | 277 | 9 | 3.2 % |
| used_by | 322 | 7 | 2.2 % |
| version | 444 | 9 | 2.0 % |
| maintenance contractors | 191 | 3 | 1.6 % |
| available languages | 598 | 8 | 1.3 % |
| categories | 599 | 8 | 1.3 % |
| platforms | 610 | 8 | 1.3 % |
| licence | 610 | 8 | 1.3 % |

Structural loss (by design, from the module's field configuration): publiccode.yml keys **not mapped** to any EU OSS field: applicationSuite; isBasedOn; dependsOn (open/proprietary/hardware); roadmap; inputTypes; outputTypes; intendedAudience.countries; intendedAudience.unsupportedCountries; localisation.localisationReady; legal.repoOwner; legal.authorsFile; description.<lang>.apiDocumentation; description.<lang>.videos; description.<lang>.awards; organisation (uri, v0.4+); fundedBy; maintenance.contractors.until/website (partly kept in contractor node); it.* country section (accessibility conformance, interoperability, riuso codiceIPA, SPID/CIE/pagoPA/ANPR); other country sections and extension keys. Source: https://gitlab.dhs.tech.ec.europa.eu/ec-europa/digit-joinup-reference/-/tree/592e197317c563a2afa0348878fecda3de6e94b9/web/modules/custom/eu_oss_catalogue/config/install (consulted 2026-12-14). The raw publiccode.yml is stored (`oss_publiccode_yml_content`) but not displayed or exported.

Some 'missing' rows are display choices rather than data loss (e.g. the catalogue shows the latest forge release tag as version, and hides empty fields).

## Languages

Number of `localisation.availableLanguages` per EU OSS entry: 0: 31, 1: 838, 2: 329, 3: 19, 4: 6, 5: 12, 6: 7, 7: 3, 8: 2, 9: 3, 10: 36.
Most frequent: German 551, English 543, Italian 509, French 63, Spanish 52, it-IT 33, Dutch 25, Czech 16, Arabic 15, Danish 14, Bulgarian 14, Swedish 14.

localisation.availableLanguages as shown on the English solution page. Descriptions are stored per language as Drupal translations (one per publiccode.yml description language); our harvest read only the English page, so description-language counts on the EU side are not measured.

## Method and limits

- Matching by normalised repository URL and the identity rules of `mapping/SOFTWARE-IDENTITY.md`; a project listed in the EU catalogue under a different repository (mirror, monorepo, homepage) counts as missing.
- Forge catalogues list repositories, not products: low shares for forges (code.gouv.fr, openCoDE, code.europa.eu) are expected; look at the *curated* columns.
- The EU OSS harvest is from 2026-12-13 and our provider source lists from 2026-12-14; the catalogue syncs daily, so one-day differences are possible.
- Reasons for sync loss are inferred from the module's code (supported forges) and our repository checks; 'unexplained' usually means no or an invalid publiccode.yml, which we did not fetch.
