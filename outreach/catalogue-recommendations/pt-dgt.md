# dgterritorio on GitHub: recommendation

**DRAFT – not sent – 27/12/2026** · Source `pt-dgt` · To: Direção-Geral do Território (organisation) · Issues #27, #12

## What the account does well

- One public place for the directorate's code: on 27/12/2026 the GitHub API listed 23 public repositories, the same 23 we read on 13/12/2026; all are publicly reachable and none is archived.
- Two thirds of the repositories declare a licence that GitHub detects (15 of 23: MIT, AGPL-3.0, GPL-3.0, GPL-2.0, CC0-1.0), and none of those we compared conflicts with the repository.
- The profile links the directorate's website, so the publishing body is clear.

Federation readiness: 50/100, level "close": two "must" items (F5, F6) are open and one (F7) is not yet measured.

## Suggested improvements, in order

1. **A licence file in the remaining repositories (F6).** On 27/12/2026 the API returned no licence for 8 of 23 repositories. Add a standard `LICENSE` file with unmodified text. *Benefit:* other administrations can lawfully reuse the code. *Effort:* low per repository once the licence is decided.
2. **publiccode.yml in each reusable repository (F5).** Code search for `publiccode.yml` in the account returned 0 results on 27/12/2026. Start with the repositories meant for reuse; the file holds name, description, licence, maintenance status and contact. *Benefit:* the software can be listed in the EU OSS Catalogue and other catalogues without manual entry. *Effort:* about an hour per repository; an online editor exists.
3. **Descriptions, topics and an English line (F11/F12).** 9 of 23 repositories have a description and none has topics. Suggest a one-line description in Portuguese and English and publiccode.yml categories as GitHub topics. *Benefit:* findable by function, also for non-Portuguese readers. *Effort:* low.
4. **Turn the account into a GitHub organisation.** The API reports `"type": "User"` for the account. GitHub can convert it to an organisation without changing repository URLs; the directorate's domain can then be verified, which shows a "Verified" badge, and access no longer depends on one shared login. *Benefit:* reusers can trust that the account is official. *Effort:* low, one-off.
5. **A note on reuse of the metadata (F7).** One line in the profile README that names and descriptions may be reused (CC0 1.0 or CC BY 4.0). *Effort:* low.

## What we measured

| | |
|---|---|
| Entries read (13/12/2026) | 23 public repositories (23 on 27/12/2026) |
| Origin (27/12/2026) | 23 assertions, basis `publisher` |
| Repositories publicly reachable | 100 % |
| Licence detected by the forge | 65 % (15 of 23) |
| publiccode.yml | 0 found |
| In the EU OSS Catalogue | 0 |

Evidence: <https://eureuse.eu/en/catalogue-health/#c-pt-dgt> · profile and levels: <https://eureuse.eu/en/federation/> · data: <https://eureuse.eu/api/catalogue-audit.json>, <https://eureuse.eu/api/origin-summary.json>

## Offer

We can draft a publiccode.yml for one repository of your choice as an example, share our harvester (AGPL-3.0), and re-run the checks after any change. If we misread anything, for example if a licence is stated somewhere we did not look, tell us and we will correct it.
