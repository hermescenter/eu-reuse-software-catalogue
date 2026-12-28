# fccn on GitHub: recommendation

**DRAFT – not sent – 27/12/2026** · Source `pt-fccn` · To: FCCN, digital services of FCT (organisation) · Issues #27, #12

## What the organisation does well

- One organisation account that introduces itself: on 27/12/2026 `api.github.com/orgs/fccn` answered `"public_repos": 125`, with a description of FCCN's mission and a link to its website.
- All 125 repositories we read on 13/12/2026 were publicly reachable; 16 are marked as archived rather than deleted.
- Where a licence is detected, it is a valid SPDX identifier in every case, and we found no conflict with the code.

Federation readiness: 50/100 on the 7 criteria the organisation controls, level "close". "Must" items open: F5, F6; not measurable from outside: F7.

## Suggested improvements, in order

1. **publiccode.yml in the repositories meant for reuse (F5).** On 27/12/2026 the code search `org:fccn filename:publiccode.yml` returned `total_count: 0`. Add the file (description in Portuguese and English, licence, maintainer, categories) to the root of the repositories you want others to reuse; the publiccode.yml validator as a GitHub Action keeps it correct. *Benefit:* universities and administrations get one structured description per project, and catalogues can list the software without manual entry. *Effort:* low per repository.
2. **A LICENSE file the platform recognises (F6).** A licence is detected for 93 of 125 repositories (74 %); 2 have a licence file GitHub does not recognise, and for 30 no licence file was detected. Add the standard licence text (the API then shows `license.spdx_id`). *Benefit:* another institution knows at once whether it may reuse the code. *Effort:* low.
3. **Reach a federated catalogue.** The organisation is not a source of the EU OSS Catalogue and none of its entries appears in a federated catalogue. Once step 1 is done, a publiccode.yml crawler can read the repositories. *Effort:* low after step 1.
4. **Topics from a shared vocabulary (F11).** 7 % of repositories carry a topic and none maps to shared categories. Use publiccode.yml category names as GitHub topics. *Benefit:* visitors can filter by function. *Effort:* low.
5. **Verify the domain and state reuse of the metadata (F7).** The API shows `"is_verified": false`. Verifying `fccn.pt` confirms that the account is official; one line in the profile README can say that names and descriptions may be reused (CC0 1.0 or CC BY 4.0). *Effort:* very low.

## What we measured

| | |
|---|---|
| Entries read (13/12/2026) | 125 public repositories (125 on 27/12/2026) |
| Origin (27/12/2026) | 125 assertions, basis `publisher` |
| Repositories publicly reachable | 100 % (16 archived) |
| Licence detected | 74 % (93 of 125) |
| In the EU OSS Catalogue | 0 (not a source) |

Evidence: <https://eureuse.eu/en/catalogue-health/#c-pt-fccn> · profile and levels: <https://eureuse.eu/en/federation/> · data: <https://eureuse.eu/api/catalogue-audit.json>, <https://eureuse.eu/api/origin-summary.json>

## Offer

We can share our harvester (AGPL-3.0), the list of repositories without a recognised licence, and help draft a publiccode.yml template with Portuguese and English fields. If we misread anything, tell us and we will correct it publicly.
