# it-at-m on GitHub: recommendation

**DRAFT – not sent – 27/12/2026** · Source `de-muenchen-opensource` · To: City of Munich, it@M / Open Source Programme Office (organisation) · Issues #27, #12

## What the organisation does well

- Licences are in good order: GitHub detects a licence for 84 % of repositories (192 of 228), all valid SPDX ids. In today's sample of the 100 most recently pushed repositories only 5 had `"license": null`.
- `publiccode.yml` is already in use: today's code search returned `"total_count": 5` (BayernID-Plugin, ELSTER_NEZO_Plugin, eNoVa-Editor, ehrenamt-justiz, mucgpt).
- One organisation account with a public website behind it; on 27/12/2026 the API reported `"public_repos": 228`, all reachable, latest push `2026-12-27T16:11:09Z`.
- Clear origin: every entry is the city's own record (F14 met).

Federation readiness: level "close", audit score 64/100 on the criteria the organisation controls. One "must" item is open (F5, partial).

## Suggested improvements, in order

1. **Extend `publiccode.yml` from 5 repositories to every reusable product (F5).** The five existing files are a ready template. Add the file to the products other cities could run, with `legal.license`, `maintenance`, `categories`, and `description` in German and English. *Benefit:* other municipalities find Munich's software in national catalogues and the EU OSS Catalogue with the city's own wording. *Effort:* low per repository.
2. **A path into a federated catalogue.** None of the 228 entries is listed today in a catalogue that feeds the EU OSS Catalogue. Registering the repositories that carry `publiccode.yml` with a catalogue that crawls it would close this. *Benefit:* reach across the EU without extra maintenance. *Effort:* low after step 1.
3. **Topics and categories (F11).** 22 % of repositories carry a topic and 4 % map to the shared categories; in today's sample 72 of 100 had no topic. The `categories` key in `publiccode.yml` covers the products; GitHub topics help for the rest. *Effort:* low.
4. **Mark what is archived, forked or internal.** 45 repositories are archived, and 9 of the 100 most recent are forks of other projects. A `developmentStatus` in `publiccode.yml` and a short topic such as `fork` or `internal` would let catalogues skip them. *Benefit:* visitors see the maintained products first. *Effort:* low.

## What we measured

| | |
|---|---|
| Repositories read (13/12/2026) | 228, all reachable; 45 archived |
| Origin (27/12/2026) | 228 assertions, basis `publisher` |
| `publiccode.yml` | at least 5 of 228 (code search, lower bound) |
| Licence detected by the forge | 84 % (192 of 228) |
| Topics / shared categories | 22 % / 4 % |

Evidence: <https://eureuse.eu/en/catalogue-health/#c-de-muenchen-opensource> · profile and levels: <https://eureuse.eu/en/federation/> · data: <https://eureuse.eu/api/catalogue-audit.json>, <https://eureuse.eu/api/origin-summary.json>

## Offer

We can share our harvester (AGPL-3.0), send the lists behind each number (repositories without a licence, without `publiccode.yml`), or test a `publiccode.yml` against the validator before you publish it. Code search gives a lower bound, so there may be more files than the five we found; if we misread anything, tell us and we will correct our pages publicly.
