# e-gov on GitHub: recommendation

**DRAFT – not sent – 27/12/2026** · Source `ee-egov` · To: Information System Authority, RIA (organisation) · Issues #27, #12

## What the organisation does well

- Almost every repository says what it is: 85 of 92 have a description (27/12/2026).
- Original work, clearly licensed where a licence is detected: only 5 forks, and 55 repositories under MIT.
- Honest housekeeping: 29 finished repositories are archived rather than left to look alive.
- All 92 repositories are public and reachable (`"public_repos": 92` today, as on 13/12/2026).

Federation readiness: 50/100, level "close". Two "must" items are open (F5, F6); F7 does not apply to a GitHub organisation.

## Suggested improvements, in order

1. **publiccode.yml in the repositories meant for reuse (F5).** The search `org:e-gov filename:publiccode.yml` returned `"total_count": 0` today, as on 13/12/2026. A short file at the root (name, `url`, `legal.license`, `categories`, Estonian and English description) is enough. *Benefit:* other administrations find Estonian components through any catalogue that reads the standard. *Effort:* about an hour per repository.
2. **A licence file GitHub recognises (F6).** 29 repositories show `"license": null` and 2 show `NOASSERTION`. Among the 59 that are neither forks nor archived, 11 have none (for example `ADIT`, `RIHA-Storage`, `TARA-Doku`). A standard `LICENSE` at the root closes it. *Benefit:* a reuser knows at once whether the code may be taken. *Effort:* minutes per repository.
3. **Say how this account relates to Koodivaramu (F14).** We read both as separate sources. One line in an organisation profile README (`.github/profile/README.md`), and the `url` of publiccode.yml pointing to the canonical copy, would tell readers which home is authoritative. *Benefit:* no project is counted twice or read from a stale copy. *Effort:* low.
4. **Reach the EU OSS Catalogue.** The organisation is not among its sources (facet of 12/12/2026) and none of the entries appears in a federated catalogue. After item 1, a request to be added as a source is a small step. *Effort:* low.
5. **Topics and the profile website (F11/F10).** 13 repositories carry a topic and 2 % map to the shared vocabulary; the organisation profile has no website (`"blog": null`). Category names as topics and a link to the authority's site would close both. *Effort:* minutes.

## What we measured

| | |
|---|---|
| Entries read (13/12/2026; same count on 27/12/2026) | 92 public repositories |
| Origin (27/12/2026) | 92 assertions, basis `publisher` |
| Repositories publicly reachable | 100 %; 29 archived; 5 forks |
| Licence detected by the forge | 66 % (61 of 92) |
| In the EU OSS Catalogue | 0 (not a source) |

Evidence: <https://eureuse.eu/en/catalogue-health/#c-ee-egov> · profile and levels: <https://eureuse.eu/en/federation/> · data: <https://eureuse.eu/api/catalogue-audit.json>, <https://eureuse.eu/api/origin-summary.json>

## Offer

We can send the list of repositories without a recognised licence and draft a publiccode.yml for one product. We did not compare this account with Koodivaramu project by project, so item 3 is a question: if we misread the relation, or anything else, tell us and we will correct it publicly.
