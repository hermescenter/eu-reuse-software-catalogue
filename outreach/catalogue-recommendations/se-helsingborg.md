# helsingborg-stad on GitHub: recommendation

**DRAFT – not sent – 27/12/2026** · Source `se-helsingborg` · To: City of Helsingborg (organisation) · Issues #27, #12

## What the organisation does well

- A city that publishes its own software in the open: the GitHub API listed 381 public repositories on 27/12/2026, all owned by the organisation account, and all 382 we checked earlier are publicly reachable.
- A clear, permissive default licence: MIT is detected on 219 repositories.
- Careful lifecycle marking: 229 repositories are archived, so a reuser sees at once which code is still maintained.

Federation readiness: audit score 50/100, level "close", two "must" items open (F5 missing, F6 partial).

## Suggested improvements, in order

1. **publiccode.yml on the products other municipalities could adopt (F5).** On 27/12/2026 GitHub code search for `org:helsingborg-stad filename:publiccode.yml` returned 0 files. Start with the handful of maintained applications, not all repositories: one YAML file at the repository root with name, description, licence, maintenance type and contact point of the organisation. *Benefit:* the software becomes readable by national catalogues and by the EU OSS Catalogue, where none of the entries is listed today. *Effort:* low to medium (one file per product).
2. **A recognised licence file on the remaining repositories (F6).** Today the API returns `"license": null` for 135 repositories (54 of the 152 not archived) and `NOASSERTION` for 12. Add the standard `LICENSE` file already used elsewhere in the organisation. *Benefit:* another municipality can reuse the code without having to ask. *Effort:* low, scriptable.
3. **Shared categories (F11).** 146 of 381 repositories carry topics; none map to the publiccode.yml category list. Fill `categories` in publiccode.yml, or use a few of those terms as topics. *Benefit:* users browsing by function find the software next to similar tools from other countries. *Effort:* low.
4. **One English line per product (F12).** An `en` description in publiccode.yml where the repository description is in Swedish. *Benefit:* reach beyond Sweden. *Effort:* low.

## What we measured

| | |
|---|---|
| Repositories read (13/12/2026) | 382 (381 on 27/12/2026) |
| Origin (27/12/2026) | 382 observations, basis `publisher` |
| Reachable / archived | 100 % / 223 (229 on 27/12/2026) |
| Licence detected by the forge | 61 % (234 of 382); 12 unrecognised |
| publiccode.yml | 0 repositories (code search) |
| Also in a federated catalogue | 0 % |

Evidence: <https://eureuse.eu/en/catalogue-health/#c-se-helsingborg> · profile and levels: <https://eureuse.eu/en/federation/> · data: <https://eureuse.eu/api/catalogue-audit.json>, <https://eureuse.eu/api/origin-summary.json>

## Offer

We can send the list of repositories without a detected licence, draft a first publiccode.yml for one product for you to review, and re-run our checks whenever you ask. Our harvester is open (AGPL-3.0). We score only what the organisation controls, not the GitHub platform. If we misread anything, tell us and we will correct it publicly.
