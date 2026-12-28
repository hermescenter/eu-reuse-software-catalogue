# grnet on GitHub: recommendation

**DRAFT – not sent – 27/12/2026** · Source `gr-grnet` · To: GRNET, National Infrastructures for Research and Technology (organisation) · Issues #27, #12

## What the organisation does well

- One organisation account for the body's code, with a verified domain: on 27/12/2026 `api.github.com/orgs/grnet` answered `"is_verified": true`, `"public_repos": 207`.
- Every one of the 208 repositories we read on 13/12/2026 was publicly reachable (10 archived).
- Where a licence is detected, it is a valid SPDX identifier in every case, and we found no conflict with the code.

Federation readiness: 50/100 on the 7 criteria the organisation controls, level "close". "Must" items open: F5, F6; not measurable from outside: F7.

## Suggested improvements, in order

1. **publiccode.yml in the repositories meant for reuse (F5).** On 27/12/2026 the code search `org:grnet filename:publiccode.yml` returned `total_count: 0`. Add the file (description in Greek and English, licence, maintainer, categories) to the repositories you want others to reuse; the publiccode.yml validator as a GitHub Action keeps it correct. *Benefit:* your users get one structured description per project, and national catalogues and the EU OSS Catalogue can list the software without manual entry. *Effort:* low per repository; start with the ten most used.
2. **A LICENSE file the platform recognises (F6).** A licence is detected for 127 of 208 repositories (61 %); 19 have a licence file GitHub does not recognise, and for 62 no licence file was detected. Use the standard licence text (the API then shows `license.spdx_id`) and add a file where it is missing. *Benefit:* another administration knows at once whether it may reuse the code. *Effort:* low; the 19 are a quick first step.
3. **Reach a federated catalogue.** The organisation is not a source of the EU OSS Catalogue and none of its entries appears in a federated catalogue. Once step 1 is done for some repositories, a publiccode.yml crawler can read them. *Effort:* low after step 1.
4. **Topics from a shared vocabulary (F11).** 8 % of repositories carry any topic and 1 % map to shared categories. Use publiccode.yml category names as GitHub topics. *Benefit:* visitors can filter by function. *Effort:* low.
5. **State how the descriptions may be reused (F7).** One line in the organisation profile README (CC0 1.0 or CC BY 4.0 for names, descriptions and topics). *Effort:* very low.

## What we measured

| | |
|---|---|
| Entries read (13/12/2026) | 208 public repositories (207 on 27/12/2026) |
| Origin (27/12/2026) | 208 assertions, basis `publisher` |
| Repositories publicly reachable | 100 % (10 archived) |
| Licence detected | 61 % (127 of 208) |
| In the EU OSS Catalogue | 0 (not a source) |

Evidence: <https://eureuse.eu/en/catalogue-health/#c-gr-grnet> · profile and levels: <https://eureuse.eu/en/federation/> · data: <https://eureuse.eu/api/catalogue-audit.json>, <https://eureuse.eu/api/origin-summary.json>

## Offer

We can share our harvester (AGPL-3.0), the list of repositories without a recognised licence, and help draft a publiccode.yml template with Greek and English fields. If we misread anything, tell us and we will correct it publicly.
