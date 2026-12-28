# OpenCatalogi: recommendation

**DRAFT – not sent – 27/12/2026** · Source `nl-opencatalogi` · To: OpenCatalogi (organisation) · Issues #27, #12

## What the catalogue does well

- A public JSON API without a key: on 27/12/2026 `https://api.opencatalogi.nl/api/components?limit=1` answered `HTTP 200` with `"total": 1611`.
- The component schema follows publiccode.yml (`legal`, `isBasedOn`, `usedBy`, `dependsOn`, `publiccodeUrl`), so the model is already close to what a federation needs.
- Every entry has a stable identifier and links a repository; 98 % name an organisation.
- A federated design: municipalities publish from their own repositories.

Federation readiness: 47/100, level "far", with five "must" items open (F2, F5, F6, F7, F14).

## Suggested improvements, in order

1. **A lighter listing (F1).** The single component we fetched today weighed 77 KB because linked objects are embedded; in December 200 components came to about 95 MB. Add a field selection (`?_fields=` or an `embed=false` switch) or a nightly flat `components.json`. *Benefit:* participating municipalities and other catalogues can copy the index in seconds. *Effort:* low to medium.
2. **A licence on the catalogue data (F7).** We found EUPL-1.2 for the software but nothing for the data. A footer line and a `license` field in the API (CC0 1.0). *Effort:* low.
3. **Fill `legal.license` with SPDX (F6).** The component we read today had `"legal": null`. Overall 16 % of entries declare a licence (94 % valid SPDX), and 16 of 97 comparable entries differ from the licence detected in the repository. Fall back to the forge's detected licence and mark its source. *Benefit:* buyers can filter by licence. *Effort:* medium.
4. **Origin of each entry (F14).** Return the repository as a plain URL (today `url` is an internal path, `/api/repositories/<id>`), next to the `url` declared in `publiccode.yml`, and add `basis` (`publisher` for a participating organisation, `forge` or `curated` for discovered repositories). The same component had `"isBasedOn": null`. *Benefit:* users can tell an organisation's own software from a discovered fork. *Effort:* low.
5. **Link check (F2).** Of 1,513 distinct repositories, 91 % are reachable, 141 are not readable and 258 are archived. A `status` field and a filter for archived repositories would cover it. *Effort:* medium.

## What we measured

| | |
|---|---|
| Entries read (13/12/2026) | 1,611 (103 with a full `publiccode.yml`) |
| Origin (27/12/2026) | 76 assertions, 11 observations, 4 unresolved, 1,520 unknown; basis `curated` as we read it |
| Licence declared / valid SPDX | 16 % / 94 % of declared |
| Repositories publicly reachable | 91 % of 1,513 |

Evidence: <https://eureuse.eu/en/catalogue-health/#c-nl-opencatalogi> · profile and levels: <https://eureuse.eu/en/federation/> · data: <https://eureuse.eu/api/catalogue-audit.json>, <https://eureuse.eu/api/origin-summary.json>

## Offer

We can share our harvester (AGPL-3.0), send the 141 unreadable links and the 16 licence differences, or test a lighter endpoint. We classed the admission basis as `curated` from the outside; if entries come only from participating organisations, or if we misread anything else, tell us and we will correct our pages publicly.
