# governmentbg on GitHub: recommendation

**DRAFT – not sent – 27/12/2026** · Source `bg-egov` · To: Ministry of e-Government, Bulgaria (organisation) · Issues #27, #12

## What the organisation does well

- It says plainly what it is for. On 27/12/2026 `api.github.com/orgs/governmentbg` answered `"description": "A place to publish and collaborate on government-commissioned projects"`, `"public_repos": 200`.
- Licences are well covered: a licence is detected for 179 of 200 repositories (90 %), all valid SPDX identifiers, with no conflict with the code.
- All 200 repositories we read on 13/12/2026 were publicly reachable.

Federation readiness: 57/100 on the 7 criteria the organisation controls, level "close". "Must" item open: F5; not measurable from outside: F7.

## Suggested improvements, in order

1. **publiccode.yml in the repositories (F5).** On 27/12/2026 the code search `org:governmentbg filename:publiccode.yml` returned `total_count: 0`. Add the file (description in Bulgarian and English, licence, maintainer, categories) to each repository meant for reuse; it could be asked of contractors at delivery, next to the licence. *Benefit:* each system gets one structured description that administrations can search, and catalogues can list it without manual entry. *Effort:* low per repository.
2. **Reach the EU OSS Catalogue.** The organisation is not a source of that catalogue and none of its entries appears in a federated one. Once step 1 covers some repositories, a publiccode.yml crawler can read them. *Effort:* low after step 1.
3. **Topics from a shared vocabulary (F11).** We found no topic on any of the 200 repositories. Use publiccode.yml category names as GitHub topics, plus one for the owning administration. *Benefit:* visitors can filter 200 repositories by function and by body. *Effort:* low.
4. **Close the last licence gaps (F6).** 21 repositories have no detected licence; 4 of them have a licence file GitHub does not recognise. Using the standard licence text makes the API show `license.spdx_id`. *Effort:* low.
5. **Verify the domain and state reuse of the metadata (F7).** The API shows `"is_verified": false`. Verifying the ministry's domain confirms to readers that the account is official; one line in the profile README can say that names and descriptions may be reused (CC0 1.0 or CC BY 4.0). *Effort:* very low.

## What we measured

| | |
|---|---|
| Entries read (13/12/2026) | 200 public repositories (200 on 27/12/2026) |
| Origin (27/12/2026) | 200 assertions, basis `publisher` |
| Repositories publicly reachable | 100 % |
| Licence detected | 90 % (179 of 200) |
| In the EU OSS Catalogue | 0 (not a source) |

Evidence: <https://eureuse.eu/en/catalogue-health/#c-bg-egov> · profile and levels: <https://eureuse.eu/en/federation/> · data: <https://eureuse.eu/api/catalogue-audit.json>, <https://eureuse.eu/api/origin-summary.json>

## Offer

We can share our harvester (AGPL-3.0), the list of repositories without a recognised licence, and help draft a publiccode.yml template with Bulgarian and English fields. A separate note covers `git.egov.bg`. If we misread anything, tell us and we will correct it publicly.
