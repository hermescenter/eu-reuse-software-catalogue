# Upstream tickets: EU OSS Catalogue and publiccode.yml

Ready-to-file issue texts from the Open Source First study of the EU Open Source Solutions Catalogue (issue [#15](https://github.com/hermescenter/eu-reuse-software-catalogue/issues/15), epic [#6](https://github.com/hermescenter/eu-reuse-software-catalogue/issues/6)). **Nothing has been filed.** Filing needs an account on the target tracker and the maintainers' agreement (see `docs/OUTREACH-PLAN.md`). Each ticket gives the context, evidence numbers from our pipeline (harvest of 2026-12-13/14), a proposal, acceptance criteria tied to the targets tracked at https://hermescenter.github.io/eu-reuse-software-catalogue/en/eu-oss/#targets, and links to our pages.

Agent-drafted (Claude Opus 5.5, Claude Code) on 2026-12-14; a human must review each text before filing. Numbers come from `mapping/eu-oss/coverage.json`. If they change, update the ticket before filing.

## Target trackers

| Target | Where to file | Checked |
|---|---|---|
| EU OSS Catalogue (Interoperable Europe Portal, European Commission) | https://code.europa.eu/eu-oss-catalogue/conf/-/issues. This is the only public project of the catalogue team (it holds the "Other" list); issues are enabled; a code.europa.eu account is needed. The portal code (`gitlab.dhs.tech.ec.europa.eu/ec-europa/digit-joinup-reference`) has no public tracker. | 2026-12-14 (GitLab API: project `eu-oss-catalogue/conf`, `issues_enabled: true`) |
| Fallback for the portal | Interoperable Europe contact form: https://interoperable-europe.ec.europa.eu/contact | About page, 2026-12-14 |
| publiccode.yml standard | https://github.com/publiccodeyml/publiccode.yml/issues (Steering Committee) | 2026-12-14 (`gh repo view`: issues enabled) |
| Validator / parser | https://github.com/italia/publiccode-validator-api/issues, https://github.com/italia/publiccode-parser-go/issues | 2026-12-14 |

## Tickets

| # | Title | Target | Status |
|---|---|---|---|
| [01](01-api-bulk-export.md) | Offer a public read-only API and a bulk export of EU OSS Catalogue solutions | EU OSS | draft — not filed |
| [02](02-change-feed.md) | Add a change feed and an `updated_since` filter | EU OSS | draft — not filed |
| [03](03-source-catalogue-ids.md) | Keep the identifier of each source catalogue entry | EU OSS | draft — not filed |
| [04](04-keep-publiccode-keys.md) | Keep `isBasedOn`, `dependsOn`, `organisation.uri` and `supports` from publiccode.yml | EU OSS | draft — not filed |
| [05](05-forgejo-gitea.md) | Support Forgejo/Gitea forges (code.overheid.nl, Codeberg) | EU OSS | draft — not filed |
| [06](06-invalid-publiccode.md) | Handle invalid publiccode.yml visibly, and tell publishers | EU OSS (+ validator) | draft — not filed |
| [07](07-federate-missing-catalogues.md) | Federate the national and regional catalogues that are not providers yet (43 listed with counts) | EU OSS (+ catalogue owners) | draft — not filed |
| [08](08-rate-limits-harvesters.md) | Document rate limits and let polite harvesters through | Interoperable Europe Portal | draft — not filed |
| [09](09-publiccode-procurement-section.md) | publiccode.yml: optional keys for pre-market evaluation (`procurement`) and wider use of `supports` | publiccode.yml standard | draft — not filed |

Related: the [improvement plan](https://hermescenter.github.io/eu-reuse-software-catalogue/en/eu-oss/plan/), the [coverage page](https://hermescenter.github.io/eu-reuse-software-catalogue/en/eu-oss/), the patch proposal in [`proposals/eu-oss-api/`](../../proposals/eu-oss-api/), and per-catalogue recommendations in [`../catalogue-recommendations/`](../catalogue-recommendations/INDEX.md).

When a ticket is filed, replace its status with the issue URL and date, here and in the ticket header.
