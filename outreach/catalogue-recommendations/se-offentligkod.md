# offentligkod.se: recommendation

**DRAFT – not sent – 27/12/2026** · Source `se-offentligkod` · To: NOSAD network (organisation) · Issues #27, #12

## What the catalogue does well

- The whole catalogue in one keyless JSON response: on 27/12/2026 `https://offentligkod.se/api/` answered `HTTP 200` with 166 entries in a `katalog` array (about 107 KB).
- It records **who uses** each software: every entry has a `user` list of organisations with a name and an id. Very few catalogues publish reuse evidence at all.
- 70 % of entries carry a keyword that maps to the shared publiccode.yml categories.
- It is already a source of the EU OSS Catalogue ("SE - Offentligkod.se").

Federation readiness: 44/100, level "far", with five "must" items open (F2, F5, F6, F7, F14).

## Suggested improvements, in order

1. **A repository field, separate from the website (F2).** Today `url` holds either a code repository or a product page: about a third of entries (56 repositories) lead to code. Add `repository` and keep `url` for the homepage. *Benefit:* a municipality sees at once whether it can get the code. *Effort:* low for the field, medium to fill it.
2. **A licence per entry as SPDX (F6).** No licence field exists. Add `license` (`EUPL-1.2`, `MIT`…). We detected a licence in 71 % of the repositories we could read and can hand that list over. *Benefit:* the first question of any reuser, answered in the list. *Effort:* low.
3. **Turn the `publiccode` flag into a link (F5).** 37 entries now carry `"publiccode": "Yes"`. Replacing the flag with the URL of the file lets others read the publisher's own metadata. *Effort:* low.
4. **A licence on the catalogue data (F7).** We found none. One line on the site and a top-level `license` key in the JSON (CC0 1.0 or CC BY 4.0). *Effort:* low.
5. **Origin, dates and a page per entry (F14/F9/F4).** Add `updated` per entry, an anchor or page per `id`, the owning organisation next to the users, and why the entry is listed (`publisher`, or `curated` for software a Swedish body uses but did not write). `robots.txt` answered `HTTP 404` today; a small one with a sitemap helps discovery (F13). *Effort:* medium.

## What we measured

| | |
|---|---|
| Entries read (13/12/2026; same count on 27/12/2026) | 166 |
| Origin (27/12/2026) | 166 catalogue records, basis `publisher` |
| Entries linking a repository | 34 %; 55 of 56 repositories reachable, 1 archived |
| Licence declared | 0 % |

Evidence: <https://eureuse.eu/en/catalogue-health/#c-se-offentligkod> · profile and levels: <https://eureuse.eu/en/federation/> · data: <https://eureuse.eu/api/catalogue-audit.json>, <https://eureuse.eu/api/origin-summary.json>

## Offer

Our harvest of 13/12/2026 did not record the `publiccode` flag, so our audit may be behind: correct us and we will update it publicly. We recorded the basis as `publisher` for all entries, which is probably too coarse for software that is used but not owned; your view would help. We can share the detected licences and our harvester (AGPL-3.0).
