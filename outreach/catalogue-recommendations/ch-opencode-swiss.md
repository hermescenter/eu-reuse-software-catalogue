# opencode.swiss discovery mirror: recommendation

**DRAFT – not sent – 27/12/2026** · Source `ch-opencode-swiss` · To: opencode.swiss (organisation) · Issues #27, #12

## What the mirror does well

- A keyless, paged API with a total count: on 27/12/2026 `https://git.opencode.swiss/api/v1/repos/search` answered `HTTP 200`, `x-total-count: 2441`.
- It is honest about what it is. Each record says `"mirror": true`, gives the upstream in `original_url`, and the description states "Read-only mirror of …" with the owning body. This is the first half of profile item F14, already in place.
- Topics record the administrative level (`federal`) and the metadata gaps (`no-license`, `no-publiccode`): a public to-do list for publishers.
- All 58 upstream repositories we have checked so far are reachable.

Federation readiness: 53/100, level "far", with four "must" items open (F5, F6, F7, F14).

## Suggested improvements, in order

1. **A licence on the mirror's metadata (F7).** We found none. One line on `/meta/about` (CC0 1.0 or CC BY 4.0) covering names, descriptions and topics. *Benefit:* others may reuse the index with certainty. *Effort:* low.
2. **Licence per repository as SPDX (F6).** The API record we read today has no licence field, and the absence is carried as a `no-license` topic. Where the upstream has a recognised licence, add it as a topic (`license-eupl-1.2`) or in a small sidecar file per organisation. *Benefit:* users filter by licence in the Forgejo search. *Effort:* medium.
3. **State the admission basis (F14, second half).** Say per organisation why it is listed (`publisher`: a Swiss public body's own account), in the organisation description or as a topic. *Benefit:* readers and other catalogues can tell first-party publication from curation. *Effort:* low.
4. **A single-file export with a date filter (F1/F9).** A nightly `repos.json`, or documenting `sort=updated`, replaces 49 pages of 50. `robots.txt` currently disallows `/api/`; a line on the about page saying that polite API reading is welcome would remove the doubt. *Effort:* low.
5. **Shared categories and one English line (F11/F12).** Map topics to publiccode.yml categories where the upstream file has them. *Effort:* medium.

## What we measured

| | |
|---|---|
| Entries read (13/12/2026) | 2,438 (2,441 on 27/12/2026) |
| Origin (27/12/2026) | 2,438 observations (mirrors of an upstream), basis `publisher` |
| Licence declared in the mirror | 0 %; our checks so far detect a licence upstream for 69 % |
| Upstreams checked so far | 58, all reachable, 1 archived |

Evidence: <https://eureuse.eu/en/catalogue-health/#c-ch-opencode-swiss> · profile and levels: <https://eureuse.eu/en/federation/> · data: <https://eureuse.eu/api/catalogue-audit.json>, <https://eureuse.eu/api/origin-summary.json>

## Offer

Item F14 of our profile grew out of the publiccode-metadata notes on third-party records, so we would value corrections where we apply it wrongly to this mirror. We can share our harvester (AGPL-3.0) and the licences we detected upstream. If the API is not meant to be read by others, tell us and we will stop.
