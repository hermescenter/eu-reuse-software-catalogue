# Informatievlaanderen on GitHub: recommendation

**DRAFT – not sent – 27/12/2026** · Source `be-vlaanderen` · To: Digitaal Vlaanderen (organisation) · Issues #27, #12

## What the organisation does well

- One organisation account for everything: on 27/12/2026 the GitHub API reported `"public_repos": 336`, the same 336 we read on 13/12/2026, and all 336 repositories answer.
- Active work: the latest push we saw today is dated `2026-12-27T04:02:43Z`, and none of the 100 most recently pushed repositories is archived.
- Good labelling: 82 % of repositories carry topics (89 of the 100 most recent).
- Clear origin: every entry is the organisation's own record (F14 met).

Federation readiness: level "close". Audit score 50/100 on the 7 criteria the organisation controls; the GitHub platform itself is not scored. Two "must" items are open (F5, F6).

## Suggested improvements, in order

1. **`publiccode.yml` in the reusable repositories (F5).** Today's code search for `publiccode.yml` in the organisation returned `"total_count": 0`. Start with the products other administrations could run and add the file at the repository root: name, description in Dutch and English, `legal.license`, maintenance, `categories`. *Benefit:* your users get one accurate description that national catalogues and the EU OSS Catalogue copy automatically, instead of each catalogue guessing. *Effort:* low per repository.
2. **A standard `LICENSE` file everywhere (F6).** GitHub detects a licence for 43 % of repositories (144 of 336). In today's sample of the 100 most recently pushed, 30 had `"license": null`. Add the unmodified licence text as `LICENSE` at the root so the forge reports the SPDX id; seven repositories have a licence file GitHub cannot recognise. *Benefit:* another administration can see at a glance that reuse is permitted. *Effort:* low.
3. **Topics mapped to shared categories (F11).** Topics are present but under 1 % match the `publiccode.yml` categories. The `categories` key of step 1 covers this, or a short published table "topic → category". *Benefit:* your software shows up in thematic searches abroad. *Effort:* low.
4. **A path into a federated catalogue.** None of the 336 entries is listed in a catalogue that feeds the EU OSS Catalogue. Once step 1 is done, registering the repositories with a publiccode.yml crawler is enough. *Effort:* low after step 1.

## What we measured

| | |
|---|---|
| Repositories read (13/12/2026) | 336, all reachable; 17 archived |
| Origin (27/12/2026) | 336 assertions, basis `publisher` |
| `publiccode.yml` | 0 found (13/12 and 27/12/2026) |
| Licence detected by the forge | 43 % (144 of 336) |
| Topics / shared categories | 82 % / under 1 % |

Evidence: <https://eureuse.eu/en/catalogue-health/#c-be-vlaanderen> · profile and levels: <https://eureuse.eu/en/federation/> · data: <https://eureuse.eu/api/catalogue-audit.json>, <https://eureuse.eu/api/origin-summary.json>

## Offer

We can share our harvester (AGPL-3.0), send the list of repositories without a detected licence, or review a `publiccode.yml` template before you roll it out. Many repositories may be internal tooling not meant for reuse; if we counted things that should not be counted, or misread anything else, tell us and we will correct our pages publicly.
