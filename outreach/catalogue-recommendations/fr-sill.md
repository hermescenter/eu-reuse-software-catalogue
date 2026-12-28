# SILL (Socle interministériel de logiciels libres): recommendations for federation readiness

**DRAFT – not sent – 27/12/2026** · source `fr-sill` · addressee: DINUM, Pôle Open Source et Communs Numériques, organisation level (https://code.gouv.fr/fr/contact/) · #27, #12

The Hermes Center, a non-profit association, runs the EU Reuse Software Catalogue (https://eureuse.eu). We measured how easily machines can copy the SILL and keep it in sync, against a draft federation profile (F1–F14, https://eureuse.eu/en/federation/).

## What works well

- The whole catalogue is one keyless JSON file, `https://code.gouv.fr/sill/api/sill.json`. Read today (27/12/2026): HTTP 200, 672 entries, latest `updateTime` 24/12/2026.
- Every entry has a stable id, a page and an update time.
- It records which administrations use each software (609 of 672 entries), and links Wikidata and Comptoir du Libre identifiers.

## Suggested improvements, in order

1. **F2 – a repository for every entry, and a link check.** Today 561 of 672 entries (83.5%) carry `softwareExternalData.codeRepositoryUrl`. Of 553 distinct repositories we tested, 78% answered publicly (53 gone, 13 behind a login, 56 not readable as git); 38 point to an organisation page. Fill the missing ones and run a periodic check. *Benefit:* agents can inspect the code of what is recommended. *Effort:* medium.
2. **F6 – one SPDX identifier per entry.** The top-level `license` field mixes forms: today we saw "MIT licence" (45 entries) next to "MIT" (43), and "GNU GPLv2", "GPLv3+", "GPL". 40% of values are valid SPDX. Normalise the field, or add `licenseSpdx`. *Benefit:* reliable licence filters. *Effort:* low (160 distinct strings today).
3. **F14 – state the origin.** Add `"basis": "curated"` and, where the project has a publiccode.yml, the `url` it declares. *Benefit:* readers can tell the SILL's recommendation from the project's own description. *Effort:* low.
4. **F5 – a standard view of the same data.** A publiccode.yml-shaped or DCAT-AP export beside `sill.json`. *Benefit:* others can federate the SILL without a custom adapter. *Effort:* medium.
5. **F9/F12 – an updated-since parameter or change feed, and an English description.** *Benefit:* cheaper syncs, readers outside France. *Effort:* low to medium.

## What we measured

- Audit score 62/100 (access 92, freshness 75, quality 33, openness 50): https://eureuse.eu/en/catalogue-health/#c-fr-sill
- Must items F2, F14 missing; F5, F6 partial.
- Origin: 672 records written by the catalogue (curated).
- Licences: 17 of 135 comparable entries differ from the licence detected in the repository.
- 2% of entries also appear in a catalogue federated with the EU OSS Catalogue: https://eureuse.eu/en/eu-oss/
- Entries read 13/12/2026; file, field counts and licence strings re-checked today.

One point to confirm: we recorded the data licence as "Etalab open licence, to confirm". A licence statement inside or next to `sill.json` would settle it (F7).

## Offer

We can send the list of unreachable repositories and a proposed mapping of your licence strings to SPDX. If we misread anything, please tell us and we will correct the public record.

Hermes Center – EU Reuse Software Catalogue
