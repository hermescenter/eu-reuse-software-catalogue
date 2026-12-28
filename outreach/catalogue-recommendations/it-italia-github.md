# italia on GitHub: recommendation

**DRAFT – not sent – 27/12/2026** · Source `it-italia-github` · To: Dipartimento per la trasformazione digitale / AgID, Developers Italia (organisation) · Issues #27, #12

## What the organisation does well

- One organisation account for the shared building blocks of Italian digital public services: every repository has a clear owner, and all 442 we checked are publicly reachable.
- It is the home of publiccode.yml itself, and uses it: on 27/12/2026 GitHub code search for `org:italia filename:publiccode.yml` returned 45 files in 41 repositories.
- Honest lifecycle signals: 86 repositories are marked archived instead of being left to look alive.
- Licences are mostly machine-readable: GitHub detects one for 341 of 442 repositories (BSD-3-Clause, CC0-1.0, AGPL-3.0, CC-BY-4.0 lead).

Federation readiness: audit score 50/100, level "close", two "must" items open (F5 partial, F6 partial).

## Suggested improvements, in order

1. **publiccode.yml on every repository meant for reuse (F5).** About 9 % have one today. Add the file to the remaining reusable products; for libraries, kits and documentation not meant as "software to adopt", a topic such as `not-for-catalogue` would tell crawlers the absence is deliberate. *Benefit:* the products appear in the national catalogue and, through it, in the EU OSS Catalogue; only 4 % of the entries are listed in a federated catalogue today. *Effort:* low per repository.
2. **A recognised licence file on the rest (F6).** Today the API returns `"license": null` for 82 repositories (67 of the 356 not archived) and `NOASSERTION` for 19. Add a standard `LICENSE` file with unmodified SPDX text, or split dual-licence files into `LICENSES/`. *Benefit:* another administration can tell at a glance whether reuse is allowed. *Effort:* low.
3. **Shared categories (F11).** 207 of 442 repositories carry topics, but only 13 % map to the publiccode.yml category list. Fill `categories` in publiccode.yml, or reuse the same terms as GitHub topics. *Benefit:* users can browse by function across catalogues. *Effort:* low.
4. **A short English line (F12).** Where publiccode.yml exists, add an `en` block under `description`. *Benefit:* reusers outside Italy can find the software. *Effort:* low.

## What we measured

| | |
|---|---|
| Repositories read (13/12/2026) | 442 (442 on 27/12/2026) |
| Origin (27/12/2026) | 442 observations, basis `publisher` |
| Reachable / archived | 100 % / 86 |
| Licence detected by the forge | 77 % (341 of 442); 19 unrecognised |
| publiccode.yml | at least 39 repositories on 13/12/2026; 41 on 27/12/2026 |
| Also in a federated catalogue | 4 % |

Evidence: <https://eureuse.eu/en/catalogue-health/#c-it-italia-github> · profile and levels: <https://eureuse.eu/en/federation/> · data: <https://eureuse.eu/api/catalogue-audit.json>, <https://eureuse.eu/api/origin-summary.json>

## Offer

We can send the list of repositories without a detected licence or without publiccode.yml, and test changes before you publish them. Our harvester is open (AGPL-3.0). We score only what the organisation controls, not the GitHub platform. Code search gives a lower bound and may count example files, so if we misread anything, tell us and we will correct it publicly.
