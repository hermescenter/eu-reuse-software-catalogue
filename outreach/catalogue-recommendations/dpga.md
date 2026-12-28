# Digital Public Goods Registry: recommendation

**DRAFT – not sent – 27/12/2026** · Source `dpga` · To: Digital Public Goods Alliance (organisation) · Issues #27, #12

## What the registry does well

- The whole registry in one keyless JSON response: on 27/12/2026 `https://app.digitalpublicgoods.net/api/dpgs` answered `HTTP 200` with 259 records (about 2.6 MB).
- Every record has a stable identifier (`dpgid`), a `repositories` list and `openlicenses` with an evidence URL for the licence, which is rare.
- Licences are declared for 100 % of entries, 98 % as valid SPDX.
- Admission is explicit and documented: an entry exists because it was nominated and reviewed against the DPG Standard.

Federation readiness: 53/100, level "far", with four "must" items open (F2, F5, F7, F14).

## Suggested improvements, in order

1. **Repository links (F2).** Of 255 distinct repositories checked, 171 (67 %) are publicly readable; 43 are gone, 37 are not readable as a git repository, 4 require a login. Today's response still has 24 `repositories[].url` values holding several URLs in one string. A periodic link check, one URL per array item, and a `status` (`archived`, `moved`) per repository. *Benefit:* reviewers and adopters always reach the code that the DPG status rests on. *Effort:* medium.
2. **A licence on the registry data (F7).** We found none. One line on the registry page and a `license` key in the API (CC0 1.0 or CC BY 4.0). *Benefit:* others may republish the registry with certainty. *Effort:* low.
3. **A date per record (F9, helps F14).** Today's records have no date field at all. Add `updatedAt` and `reviewedAt`. *Benefit:* users see how recent a review is; aggregators fetch only what changed. *Effort:* low.
4. **A permanent page per entry and origin fields (F4/F14).** A URL built on `dpgid`, and two explicit fields: who wrote the record (`recordSource: "dpga-review"`) and the admission basis (`request`). *Benefit:* citations that do not break. *Effort:* low to medium.
5. **A standard view (F5/F11).** Alongside the DPG Standard JSON, a mapping of sectors to publiccode.yml categories (7 % map today). *Effort:* medium.

## What we measured

| | |
|---|---|
| Entries read (13/12/2026; same count on 27/12/2026) | 259 |
| Origin (27/12/2026) | 259 catalogue records, basis `request` |
| Repositories publicly readable | 171 of 255 checked (67 %) |
| Entries with a last-update date | 0 % |

Evidence: <https://eureuse.eu/en/catalogue-health/#c-dpga> · profile and levels: <https://eureuse.eu/en/federation/> · data: <https://eureuse.eu/api/catalogue-audit.json>, <https://eureuse.eu/api/origin-summary.json>

## Offer

Our profile was written for European public-sector catalogues; where it fits a global registry badly, tell us and we will record it. We can share the list of unreachable repository URLs with what each answered, and our harvester (AGPL-3.0). If we misread a field, we will correct it publicly.
