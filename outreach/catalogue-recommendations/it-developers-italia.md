# Developers Italia software catalogue: recommendations for federation readiness

**DRAFT – not sent – 27/12/2026** · source `it-developers-italia` · addressee: AgID / Dipartimento per la trasformazione digitale, organisation level · #27, #12

The Hermes Center, a non-profit association, runs the EU Reuse Software Catalogue (https://eureuse.eu). We measured how easily machines can copy your catalogue and keep it in sync, against a draft federation profile (F1–F14, https://eureuse.eu/en/federation/).

## What works well

- Among the best-scoring catalogues we audited (75/100).
- A keyless REST API (`api.developers.italia.it/v1/software`) with keyset paging; it returns the raw publiccode.yml of every entry.
- 100% of 648 entries link a repository and 96% of them answer publicly; declared licences are SPDX.
- Already federated: 588 solutions in the EU OSS Catalogue.

## Suggested improvements, in order

1. **F9 – a usable change signal.** Read today (27/12/2026): `?from=2026-12-01T00:00:00Z` filters on `createdAt`, and the entries returned all carry an `updatedAt` of this morning (one created in 2022 shows `2026-12-27T01:44:16Z`), so `updatedAt` seems to follow the nightly crawl. Add a field that changes only when the publiccode.yml content changes (`contentUpdatedAt` or a hash) and a filter on it. *Benefit:* federating catalogues fetch only what changed. *Effort:* low to medium.
2. **F14 – expose the origin.** The first half is met: the API `url` and the publiccode.yml `url` can be compared. Add the admission `basis` per entry (`publisher` or `curated`) and mark copies with `isBasedOn`. *Benefit:* users can tell a body's own software from a copy the catalogue keeps. *Effort:* low.
3. **F6 – check licences against the repository.** 52 of 393 comparable entries declare a licence different from the one detected in the repository; 14 use deprecated SPDX ids. A crawler warning to the publisher would do. *Benefit:* reusers can trust the licence filter. *Effort:* low.
4. **F10 – organisation identifier as a URI in the API.** Publishers carry an IPA code (641 of 648 entries, `urn:x-italian-pa:` in publiccode.yml). Exposing it as a resolvable URI in `/v1/publishers` would let other countries link the body. *Effort:* low.
5. **F1/F12/F13 – small items.** A single-file dump; English descriptions (8% of entries have two languages); a real `robots.txt` on `catalogo-software.developers.italia.it` (it returned HTML on 13/12/2026); a licence statement for the API data (F7). *Effort:* low.

## What we measured

- Audit score 75/100 (access 79, freshness 75, quality 75, openness 67): https://eureuse.eu/en/catalogue-health/#c-it-developers-italia
- Level "close": must items F6, F14 partial, all others met.
- Origin: 598 entries where the project describes itself, 42 where the declared url points to another repository (copies or mirrors), 5 unresolved, 3 unknown; admission basis publisher 631, curated 17.
- Entries read 13/12/2026; item 1 re-checked today.

On our side: our audit says "no updated-since filter found"; `from` exists, so we will reword it.

## Offer

We can send the 52 licence differences and the 42 entries with a differing declared url. If we misread anything, please tell us and we will correct the public record.

Hermes Center – EU Reuse Software Catalogue
