# Support Forgejo/Gitea forges (code.overheid.nl, Codeberg)

> **Status: draft — not filed.** Target: EU OSS Catalogue team (tracker: https://code.europa.eu/eu-oss-catalogue/conf/-/issues; fallback: https://interoperable-europe.ec.europa.eu/contact). Prepared 2026-12-14 by Open Source First (agent-drafted, human review pending). See [INDEX.md](INDEX.md).

## Context

Hosting-platform plugins exist only for GitHub, gitlab.com, self-hosted GitLab and Bitbucket (`MOD/src/Plugin/eu_oss_catalogue/HostingPlatform/`, consulted 2026-12-14). A repository on another forge is skipped even when a provider lists it and it has a valid publiccode.yml. Forgejo and Gitea are used by public bodies (the Dutch government forge `code.overheid.nl`) and by public-interest projects on Codeberg.

## Evidence

- **104** software records are in a provider's reach but blocked only by their forge. All are on `code.overheid.nl`: https://hermescenter.github.io/eu-reuse-software-catalogue/en/eu-oss/#reasons. The list is at https://hermescenter.github.io/eu-reuse-software-catalogue/en/eu-oss/#reason=forge&status=missing
- `https://codeberg.org/LiberaForms/server` was accepted into the "Other" list (`code.europa.eu/eu-oss-catalogue/conf`, merge request of 2026-04-16) but is not in the catalogue (2026-12-13).

## Proposal

Add a Forgejo/Gitea hosting-platform plugin using the Gitea-compatible REST API (`/api/v1/repos/{owner}/{repo}`, `/contents/publiccode.yml`, `/releases/latest`, `/tags`). It reads the same data the other plugins read: default branch, publiccode.yml, latest release, stars, forks, open issues and pull requests. Then add `code.overheid.nl` and `codeberg.org` as known instances in the API guesser.

## Acceptance criteria

- [ ] A repository on a Forgejo/Gitea instance with a valid publiccode.yml, listed by a provider, becomes a solution.
- [ ] `codeberg.org/LiberaForms/server` appears in the catalogue.
- [ ] On our next measurement, the count of records blocked only by their forge is 0 (tracked at https://hermescenter.github.io/eu-reuse-software-catalogue/en/eu-oss/#targets).

## Links

- Improvement plan, change 2.1: https://hermescenter.github.io/eu-reuse-software-catalogue/en/eu-oss/plan/
- How the catalogue reads forges: https://github.com/hermescenter/eu-reuse-software-catalogue/blob/main/mapping/eu-oss/HOW-IT-WORKS.md#6-federation-and-synchronisation-issue-4
