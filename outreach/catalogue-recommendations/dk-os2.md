# OS2 product portfolio (OS2 IT-løsninger): recommendation

**DRAFT – not sent – 27/12/2026** · Source `dk-os2` · To: OS2 – Offentligt digitaliseringsfællesskab (organisation) · Issues #27, #12

## What the catalogue does well

- A curated portfolio written by the community that governs the products: every one of the 36 entries has its own stable page and a named owning organisation.
- All entries carry a category, and 94 % map to the shared taxonomy we use across catalogues.
- Server-rendered pages and a sitemap (814 URLs, 698 with `lastmod`).
- The site states a licence for its content. On 27/12/2026 the footer of `https://www.os2.eu/os2-it-loesninger` read: "Indhold på hjemmesiden er licenseret under en Creative Commons Kreditering-DelPåSammeVilkår 4.0 International Licens". Our audit had recorded "no licence found" (F7); that was our misreading and we will correct it.

Federation readiness: 47/100, level "far". Open "must" items: F1, F2, F5, F6, F14.

## Suggested improvements, in order

1. **One JSON file with all products (F1).** Today the list exists only as HTML; the one JSON-LD block we saw describes the site (`"@type": "OnlineStore"`), not the products. A file such as `/os2-it-loesninger.json` with name, page URL, description, status, repository and licence per product. *Benefit:* municipalities and other catalogues reuse the portfolio without scraping. *Effort:* low (36 records).
2. **A repository URL for every product (F2).** We found a repository link on 11 of 36 pages (31 %). Add a `repository` field per product, and say so explicitly where the code is not public. *Benefit:* a buyer reaches the code in one click. *Effort:* low to medium.
3. **Licence per product as an SPDX id (F6).** We found a licence on none of the 36 pages. Add e.g. `"licence": "MPL-2.0"`, checked against the repository's licence file. *Benefit:* reusers check compatibility at once. *Effort:* low.
4. **Origin of each record (F14).** State in the export that the record is written by OS2 about its own product (`"basis": "publisher"`), next to the repository URL. *Effort:* very low once item 1 exists.
5. **publiccode.yml in each repository, with one English line (F5/F12).** *Benefit:* the EU OSS Catalogue can harvest OS2 products; none is listed there today. *Effort:* medium, per product.

## What we measured

| | |
|---|---|
| Entries read (13/12/2026) | 36, all in Danish |
| Origin (27/12/2026) | 36 catalogue records, basis `publisher` |
| Entries with a repository link | 11 (31 %); 10 of 11 distinct repositories publicly reachable, 1 asks for a login |
| Licence per entry | 0 % |
| In the EU OSS Catalogue | 0 |

Evidence: <https://eureuse.eu/en/catalogue-health/#c-dk-os2> · profile and levels: <https://eureuse.eu/en/federation/> · data: <https://eureuse.eu/api/catalogue-audit.json>, <https://eureuse.eu/api/origin-summary.json>

## Offer

We can draft the JSON file from the data we already hold for you to correct, or review a publiccode.yml template. If we misread a page or missed an existing export, tell us and we will correct it publicly.
