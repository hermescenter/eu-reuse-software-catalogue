# slovak-egov on GitHub: recommendation

**DRAFT – not sent – 27/12/2026** · Source `sk-slovak-egov` · To: Ministry of Investments, Regional Development and Informatisation, MIRRI (organisation) · Issues #27, #12

## What the organisation account does well

- One public place for Slovak e-government code: on 27/12/2026 the GitHub API listed 28 public repositories for the organisation, the same 28 we read on 13/12/2026; all are publicly reachable.
- The account is an organisation whose profile links the ministry's website, so the publishing body is clear.
- 19 of 28 repositories carry a description, and the licences that are declared are valid SPDX identifiers (including EUPL-1.2).

Federation readiness: 43/100, level "close": two "must" items (F5, F6) are open and one (F7) is not yet measured.

## Suggested improvements, in order

1. **A licence file in every repository (F6).** On 27/12/2026 the API returned no licence for 20 of 28 repositories and `NOASSERTION` for 2 more (a licence file GitHub does not recognise); 6 are detected (MIT, EUPL-1.2, GPL-2.0). Add a standard `LICENSE` file with unmodified text. *Benefit:* without it, other administrations cannot lawfully reuse the code. *Effort:* low per repository once the licence is decided.
2. **publiccode.yml in each reusable repository (F5).** Code search for `publiccode.yml` in the organisation returned 0 results on 27/12/2026. Start with the repositories meant for reuse. *Benefit:* the software can be listed in the EU OSS Catalogue and other catalogues without manual entry. *Effort:* about an hour per repository; an online editor exists.
3. **Topics from a shared vocabulary and an English line (F11/F12).** 3 of 28 repositories have topics. Suggest publiccode.yml categories as GitHub topics and a one-line English description. *Benefit:* findable by function, also for non-Slovak readers. *Effort:* low.
4. **Verify the organisation's domain.** The API reports `is_verified: false`. Verifying the ministry's domain in the organisation settings shows a "Verified" badge. *Benefit:* reusers can trust that the account is official. *Effort:* one DNS record.
5. **A note on reuse of the metadata (F7), and archive what is retired.** One line in the organisation profile README that names and descriptions may be reused (CC0 1.0), and the "archived" flag on repositories no longer maintained (1 is archived today). *Effort:* low.

## What we measured

| | |
|---|---|
| Entries read (13/12/2026) | 28 public repositories (28 on 27/12/2026) |
| Origin (27/12/2026) | 28 assertions, basis `publisher` |
| Repositories publicly reachable | 100 % |
| Licence detected by the forge | 21 % (6 of 28) |
| publiccode.yml | 0 found |
| In the EU OSS Catalogue | 0 |

Evidence: <https://eureuse.eu/en/catalogue-health/#c-sk-slovak-egov> · profile and levels: <https://eureuse.eu/en/federation/> · data: <https://eureuse.eu/api/catalogue-audit.json>, <https://eureuse.eu/api/origin-summary.json>

## Offer

We can draft a publiccode.yml for one repository of your choice as an example, share our harvester (AGPL-3.0), and re-run the checks after any change. If we misread anything, for example if a licence is stated somewhere we did not look, tell us and we will correct it.
