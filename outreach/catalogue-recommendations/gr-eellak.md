# eellak on GitHub: recommendation

**DRAFT – not sent – 27/12/2026** · Source `gr-eellak` · To: GFOSS – Open Technologies Alliance (organisation) · Issues #27, #12

## What the organisation does well

- A long public record of Greek open-source work in one organisation account: on 27/12/2026 the GitHub API reported `"public_repos": 216`, the same 216 we read on 13/12/2026, and all answer.
- Finished projects are archived instead of deleted (105 of 216), so links keep working and the status is honest.
- Clear origin: every entry is the organisation's own record (F14 met).

Federation readiness: level "close". Audit score 36/100 on the criteria the organisation controls; the GitHub platform itself is not scored. Two "must" items are open (F5, F6).

## Suggested improvements, in order

1. **A standard `LICENSE` file in every repository (F6).** GitHub detects a licence for 31 % of repositories (67 of 216); 23 more have a licence file it cannot recognise. In today's sample of the 100 most recently pushed, 48 had `"license": null` and 11 were reported as `NOASSERTION`. Add the unmodified licence text as `LICENSE` at the root; for archived projects one last commit before re-archiving is enough. *Benefit:* students, administrations and companies can see that reuse is permitted. *Effort:* low.
2. **`publiccode.yml` in the live projects (F5).** Today's code search returned `"total_count": 0`. Start with the non-archived repositories meant for reuse: name, description in Greek and English, `legal.license`, `maintenance`, `categories`. *Benefit:* the projects become readable by national catalogues and the EU OSS Catalogue without anyone retyping them. *Effort:* low per repository.
3. **Topics and descriptions (F11, F12).** 12 % of repositories carry a topic and under 1 % map to the shared categories; in today's sample 86 of 100 had no topic and 28 no description. A one-line English description and two or three topics per live project. *Effort:* low.
4. **A reachable contact page (F8).** The organisation's website did not answer our request today (`Connection timed out after 25001 milliseconds`), as on our earlier check; this may be a block on our network only. A contact line in the organisation profile README on GitHub would work for everyone. *Effort:* low.

## What we measured

| | |
|---|---|
| Repositories read (13/12/2026) | 216, all reachable; 105 archived |
| Origin (27/12/2026) | 216 assertions, basis `publisher` |
| `publiccode.yml` | 0 found (13/12 and 27/12/2026) |
| Licence detected by the forge | 31 % (67 of 216) |
| Topics / shared categories | 12 % / under 1 % |

Evidence: <https://eureuse.eu/en/catalogue-health/#c-gr-eellak> · profile and levels: <https://eureuse.eu/en/federation/> · data: <https://eureuse.eu/api/catalogue-audit.json>, <https://eureuse.eu/api/origin-summary.json>

## Offer

We can share our harvester (AGPL-3.0), send the list of repositories without a detected licence, or review a `publiccode.yml` template. Many repositories are student or event projects where full metadata may not be worth the work; if we counted things that should not be counted, or misread anything else, tell us and we will correct our pages publicly.
