# Offer a public read-only API and a bulk export of EU OSS Catalogue solutions

> **Status: draft — not filed.** Target: EU OSS Catalogue team (tracker: https://code.europa.eu/eu-oss-catalogue/conf/-/issues; fallback: https://interoperable-europe.ec.europa.eu/contact). Prepared 2026-12-14 by Open Source First (agent-drafted, human review pending). See [INDEX.md](INDEX.md).

## Context

The EU OSS Catalogue federates national catalogues by reading their public APIs, and its About page makes a public API a condition for a source catalogue to join. The catalogue itself offers no API, no export and no machine-readable view of its solutions. In the portal's public code (`digit-joinup-reference`, module `web/modules/custom/eu_oss_catalogue`, commit `592e1973`, consulted 2026-12-14) every route of the module is under `/admin` and requires `administer eu oss catalogue`. `/eu-oss-catalogue/feed.xml` and `/jsonapi` answered HTTP 429 or 404 when we tried them (2026-12-13).

Anyone who wants to reuse the catalogue, such as a national catalogue, data.europa.eu, a procurement tool or a researcher, has to scrape 1,286 HTML pages. The web application firewall throttles that to about one page per minute (see [08](08-rate-limits-harvesters.md)).

## Evidence

- Our crawlability audit scores the EU OSS Catalogue **41/100**. The criteria *API*, *bulk export* and *incremental updates* all score 0: https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-eu-oss-catalogue
- Of the 51 catalogues and forges we audited, many smaller ones offer an API or a dump (Developers Italia, openCoDE, offentligkod.se, code.gouv.fr, OpenCatalogi).
- How the catalogue works, from its code: https://github.com/hermescenter/eu-reuse-software-catalogue/blob/main/mapping/eu-oss/HOW-IT-WORKS.md

## Proposal

1. `GET /api/eu-oss/v1/solutions?page=&per_page=` returns paged JSON with `next`/`prev` links and a total count, plus `?format=csv`.
2. One record per solution with: node id, title, public URL, `oss_git_url`, providers (`oss_source`), licence, categories, development status, software type, languages, latest release and date, validation status, archived flag, `changed` timestamp. Personal data of maintenance contacts is left out.
3. A complete nightly dump (JSON Lines and CSV) at a stable URL, under an open licence for the metadata (for example CC BY 4.0 or CC0).
4. No key, cache headers (`ETag`, `Last-Modified`) and documented limits.

A patch design for a Drupal submodule is in https://github.com/hermescenter/eu-reuse-software-catalogue/tree/main/proposals/eu-oss-api. It is a proposal and has not been tested on a running portal.

## Acceptance criteria

- [ ] A documented, keyless endpoint returns every non-archived solution with the fields above, paged, in JSON and CSV.
- [ ] A full dump is downloadable in one request and updated at least daily.
- [ ] The metadata licence is stated.
- [ ] The endpoint answers polite automated clients (≥ 1 request/second) without a JavaScript challenge.
- [ ] On our next audit, criteria *API* and *bulk export* score 2 (tracked at https://hermescenter.github.io/eu-reuse-software-catalogue/en/eu-oss/#targets, metric "API + bulk export + change feed").

## Links

- Coverage page: https://hermescenter.github.io/eu-reuse-software-catalogue/en/eu-oss/
- Improvement plan, change 1.1: https://hermescenter.github.io/eu-reuse-software-catalogue/en/eu-oss/plan/
