# Document rate limits and let polite harvesters through

> **Status: draft — not filed.** Target: Interoperable Europe Portal operators (tracker: https://code.europa.eu/eu-oss-catalogue/conf/-/issues; fallback: https://interoperable-europe.ec.europa.eu/contact). Prepared 2026-12-14 by Open Source First (agent-drafted, human review pending). See [INDEX.md](INDEX.md).

## Context

The portal's web application firewall answers automated requests with HTTP 429 and a "Sorry" page that carries a JavaScript challenge. It does so from datacenter and residential addresses, and also for clients that identify themselves with a user-agent and contact token. It sends no `Retry-After` header. No rate limits or harvesting rules are documented, and robots.txt says nothing about the catalogue.

## Evidence

- Our harvest of the 1,286 solution pages (2026-12-12/13) needed a real browser, 10 s between requests and 45–60 s back-offs: about one page per minute. Audit criteria *rate limits* = 0 and *bot access* = 0: https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-eu-oss-catalogue
- Official news pages on the same host also answered 429 to our server (2026-12-14), so we had to read them through a third-party fetch service: https://github.com/hermescenter/eu-reuse-software-catalogue/blob/main/mapping/eu-oss/unreadable.json
- Under the Interoperable Europe Act (Reg. (EU) 2024/903, Art. 8), the portal is meant to make interoperability solutions available for reuse.

## Proposal

1. Document the limits (requests per minute per client) and send `Retry-After` with every 429.
2. Let identified, polite clients through without a JavaScript challenge (for example, a user-agent with a contact URL and ≤ 1 request/second), or allowlist the export endpoints of [01](01-api-bulk-export.md) and [02](02-change-feed.md). With those endpoints, harvesters no longer need to crawl the pages.
3. Publish robots.txt rules and a sitemap with `lastmod` for `/eu-oss-catalogue/solutions/`.

## Acceptance criteria

- [ ] Limits are documented and 429 responses carry `Retry-After`.
- [ ] A polite, identified client can read the catalogue (or its export) without a browser.
- [ ] On our next audit, criteria *rate limits* and *bot access* score at least 1 (tracked through the audit score at https://hermescenter.github.io/eu-reuse-software-catalogue/en/eu-oss/#targets).

## Links

- Improvement plan, change 1.6: https://hermescenter.github.io/eu-reuse-software-catalogue/en/eu-oss/plan/
