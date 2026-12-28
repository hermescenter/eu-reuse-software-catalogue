# swiss on GitHub: recommendation

**DRAFT – not sent – 27/12/2026** · Source `ch-swiss` · To: Swiss Federal Chancellery (organisation) · Issues #27, #12

## What the organisation does well

- One organisation account for federal open-source code: every repository has a clear public owner, and all 59 we checked are publicly reachable (1 archived).
- It is active: on 27/12/2026 the GitHub API listed 61 public repositories, 40 of them pushed in 2026.
- publiccode.yml is already in use in 9 repositories, and done well: `trustbroker.swiss/publiccode.yml` carries `categories: identity-management`, an English description, `usedBy`, and organisation URIs from `ld.admin.ch`.
- It publishes its own open-source guidelines (`opensource-guidelines`) next to the code.

Federation readiness: 57/100, level "close". Open "must" items: F5, F6 (both partial).

## Suggested improvements, in order

1. **A licence file GitHub recognises in every software repository (F6).** On 27/12/2026 the API reported an SPDX licence for 41 of 61 repositories, `NOASSERTION` for 6 and none for 14 (some of these are documents or working-group spaces, not software). Example: `trustbroker.swiss` declares `AGPL-3.0-or-later` in publiccode.yml, but its `LICENSE.txt` opens with an ASCII-art banner, so the forge cannot identify it. Keep the standard licence text unchanged in `LICENSE` and move the banner to `NOTICE` or the README. *Benefit:* reusers and catalogues see the licence without opening files. *Effort:* low, a few minutes per repository.
2. **publiccode.yml in the remaining reusable repositories (F5).** Code search on 27/12/2026 found the file in 9 repositories. Reuse the trustbroker file as the house template. *Benefit:* the software becomes harvestable by national catalogues and the EU OSS Catalogue; none of the entries is listed in a federated catalogue today. *Effort:* low per repository.
3. **Categories from the publiccode.yml list (F11).** 2 % of entries map to the shared taxonomy; 39 % carry GitHub topics (23 of 61 today). Fill `categories` in each publiccode.yml. *Benefit:* administrations find the software by function. *Effort:* very low once item 2 is done.
4. **Say which repositories are meant for reuse.** A short description on the 5 repositories that have none, and a line in the organisation profile on the licence of the metadata (F7, CC0 suggested). *Effort:* very low.

## What we measured

| | |
|---|---|
| Entries read (13/12/2026) | 59 repositories |
| Origin (27/12/2026) | 59 records, basis `publisher` |
| Repository reachable | 100 % |
| Licence detected by the forge | 70 % (41 of 59); 6 files not recognised |
| publiccode.yml | at least 9 repositories (lower bound) |
| In a catalogue federated with the EU OSS Catalogue | 0 % |

Evidence: <https://eureuse.eu/en/catalogue-health/#c-ch-swiss> · profile and levels: <https://eureuse.eu/en/federation/> · data: <https://eureuse.eu/api/catalogue-audit.json>, <https://eureuse.eu/api/origin-summary.json>

## Offer

We can send the list of repositories per licence status, or pre-fill publiccode.yml drafts from the data we hold for you to correct. If we misread a repository, or some of them are deliberately not software for reuse, tell us and we will correct it publicly.
