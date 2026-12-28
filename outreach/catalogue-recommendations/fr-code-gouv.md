# code.gouv.fr (public-sector source code repositories): recommendation

**DRAFT – not sent – 27/12/2026** · Source `fr-code-gouv` · To: DINUM, open source team (organisation) · Issues #27, #12

## What the catalogue does well

- The whole inventory is one keyless JSON file: we read 17,851 repositories in a single request.
- Every entry links its repository, carries a last-update date and names the publishing organisation's forge account.
- `robots.txt` and a sitemap with `lastmod` on all 226 URLs.
- It is already a source of the EU OSS Catalogue.

Federation readiness: 59/100, level "far", with four "must" items open (F2, F5, F6, F14).

## Suggested improvements, in order

1. **Confirm the dump is current (F1/F9).** On 27/12/2026 `https://code.gouv.fr/data/repositories.json` answered `Last-Modified: Wed, 18 Sep 2024` (5,985,039 bytes); the newest entry in our copy is dated 2024-08-26. If the data moved, a redirect or a note at the old URL, plus a `generated` date in the file, would do. *Benefit:* reusers stop copying a stale inventory. *Effort:* low.
2. **SPDX licences (F6).** The `li` field is filled for 32 % of entries; 84 % of those are valid SPDX, 2,367 use deprecated or lower-case forms (we saw `"li":"lgpl-2.1"` today). Emit the current SPDX id (`LGPL-2.1-only`) and leave `null` when unknown. *Benefit:* buyers can filter by licence automatically. *Effort:* low (a mapping table at export time).
3. **Flag dead and private links (F2).** Of 17,846 repositories checked, 90 % are public; 1,028 ask for a login, 455 are gone, 505 are archived. A periodic check and a `status` field (`public`, `private`, `gone`, `archived`) would cover it. *Benefit:* users never land on a login page. *Effort:* medium.
4. **Readable keys or a schema, plus a standard view (F5).** Keys such as `fn`, `o`, `li`, `c?`, `p?` need a documented JSON Schema; a second export using publiccode.yml or schema.org `SoftwareSourceCode` names would let others harvest without a custom parser. *Effort:* low for the schema, medium for the export.
5. **State the admission basis (F14).** Entries come from the forge accounts of registered organisations: a top-level `"basis": "publisher"` and the single-letter flags (`f?`, `c?`, `p?`) written out in full would make this explicit. *Effort:* low.

## What we measured

| | |
|---|---|
| Entries read (13/12/2026) | 17,851 |
| Origin (27/12/2026) | 17,851 first-party assertions, basis `publisher` |
| Licence declared / valid SPDX | 32 % / 84 % of declared |
| Repositories publicly reachable | 90 % of 17,846 |

Evidence: <https://eureuse.eu/en/catalogue-health/#c-fr-code-gouv> · profile and levels: <https://eureuse.eu/en/federation/> · data: <https://eureuse.eu/api/catalogue-audit.json>, <https://eureuse.eu/api/origin-summary.json>

## Offer

We can share our harvester and link checker (AGPL-3.0), send the list of 455 gone and 1,028 login-only links, or test a new export before it is published. If we misread anything, in particular if the inventory now lives at another address, tell us and we will correct our pages publicly.
