# ctt-gob-es on GitHub: recommendation

**DRAFT – not sent – 27/12/2026** · Source `es-ctt-github` · To: Secretaría General de Administración Digital, Centro de Transferencia de Tecnología (organisation) · Issues #27, #12

## What the organisation does well

- Widely reused national components are developed in the open under one organisation account: the @firma client and its mobile apps, FIRe, Integr@, Portafirmas, the accessibility observatory validator.
- All 46 repositories we checked are publicly reachable; none is archived or gone.
- It is maintained: on 27/12/2026 the GitHub API showed 14 repositories pushed in 2026, the latest on 24/12/2026.
- Licences are chosen with reuse in mind and stated in the documentation: the `clienteafirma` README says "Es software libre con licencia GPL 2+ y EUPL 1.1".

Federation readiness: 43/100, level "close". Open "must" items: F5, F6.

## Suggested improvements, in order

1. **Put the licence in a file the forge can read (F6).** On 27/12/2026 the API reported an SPDX licence for 5 of 46 repositories, `NOASSERTION` for 7 and none for 34. The licence often exists but only as a sentence in the README: for `clienteafirma` the licence endpoint answers 404. Add `LICENSE` with the unchanged EUPL text (and `LICENSE-GPL` for dual licensing), plus `SPDX-License-Identifier: GPL-2.0-or-later OR EUPL-1.1` in the README. *Benefit:* other administrations and integrators see the terms on the repository page. *Effort:* low, mostly copying files.
2. **publiccode.yml in each reusable repository (F5).** Code search on 27/12/2026 found none. Start with the @firma family: name, `url`, `legal.license`, `developmentStatus`. *Benefit:* the solutions can be harvested by the EU OSS Catalogue and other catalogues; none of these repositories is listed in a federated catalogue today. *Effort:* low per repository.
3. **A description on every repository, with one line in English (F12).** 13 of 46 repositories have an empty description. *Benefit:* reusers outside Spain understand what each component does. *Effort:* very low.
4. **Categories (F11).** One repository has topics; 0 % map to the shared taxonomy. Add `categories` in publiccode.yml from the standard list. *Effort:* very low once item 2 is done.
5. **Link each repository to its CTT solution page.** Use the repository "website" field and `landingURL`. *Effort:* very low.

## What we measured

| | |
|---|---|
| Entries read (13/12/2026) | 46 repositories |
| Origin (27/12/2026) | 46 records, basis `publisher` |
| Repository reachable | 100 % |
| Licence detected by the forge | 11 % (5 of 46); 7 files not recognised |
| publiccode.yml | 0 found |
| In a catalogue federated with the EU OSS Catalogue | 0 % |

Evidence: <https://eureuse.eu/en/catalogue-health/#c-es-ctt-github> · profile and levels: <https://eureuse.eu/en/federation/> · data: <https://eureuse.eu/api/catalogue-audit.json>, <https://eureuse.eu/api/origin-summary.json>

## Offer

We can send the per-repository list, or pre-fill publiccode.yml drafts from the data we hold for you to correct. If we misread a repository or missed where the licence is declared, tell us and we will correct it publicly.
