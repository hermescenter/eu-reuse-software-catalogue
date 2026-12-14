# HANDOFF — split from Open Source First (written 2026-12-14)

Decision (Fabio, 14/12/2026): split the project in two.
- **hermescenter/opensource1st** keeps the *legal research*: comparison matrix, 28 country analyses (`countries/`), reform analyses (`analyses/`), translations (`i18n/`), changelog, legal track (L). It will publish per-country, per-language **pre-market evaluation procedures as structured data** (`api/procedures/<cc>.<lang>.json`, to be built) for this site to embed.
- **hermescenter/eu-reuse-software-catalogue** (this repo) takes the *catalogue*: software, listings, identity/dedup, catalogues, catalogue audit, EU OSS Catalogue study, stakeholders (public bodies, in-house companies, associations), taxonomy, access failures, LLM sweeps, work queue for tracks C E A T S X Q, the views `/software`, `/stakeholders`, `/catalogues`, `/catalogue-health`, `/eu-oss`, `/health`, `/mapping`, and the weekly snapshot.
Design rationale (agreed in the opensource1st session): two autonomous sites linked by a versioned data contract; the catalogue shows "how to buy software in <country>" from the legal site's procedure data with a canonical link back; the "check reuse" step deep-links into this catalogue's search. Procedures shown only when reviewed by a national expert ("guidance, not legal advice").

## What to move (from /home/ubuntu/progetti/opensource-1st, keep history)
`mapping/`, `catalogues/`, `outreach/catalogue-recommendations/`, `outreach/upstream-tickets/`, `proposals/`, `docs/EU-INDEX-PROPOSAL.md`, `docs/EU-OSS-IMPROVEMENT-PLAN.md`, `pipeline/` (catalogue stages + snapshot config), `tools/release/`, `tests/test_snapshot.py`, `research/tracks/` (C E A T S X Q V), `research/queue/`, `AGENT-QUICKSTART.md` (adapt), relevant parts of `AGENTS.md`, `scripts/views.py`, `scripts/catalogue_health.py`, `assets/views.js` + needed CSS, and the page-building helpers from `scripts/common.py`/`seo.py`/`pages.py` (`catalogues_page`, `mapping_page`, eu-oss pages). Outreach directory (`outreach/directory.csv`, `build_directory.py`) concerns both projects: keep in opensource1st, link from here.
Suggested method: `pip install --user git-filter-repo`, clone opensource1st to a temp dir, `git filter-repo --path ... ` for the list above, then merge into this repo (`git pull --allow-unrelated-histories`), then write a standalone build (`scripts/build.py` producing `site/` or `_site/` → update `.github/workflows/pages.yml`).

## Before starting
- Wait until opensource1st has no running agents writing these paths (in the opensource1st session: EU OSS pages/plan/tickets/patch agent for issues #9–#12, LLM sweep agent for ChatGPT/DeepSeek). Pull the latest main first.
- GitHub issues #2–#12 (label `eu-oss-catalogue`) live in opensource1st: transfer them (`gh issue transfer`) after the move.
- Background jobs that write `mapping/software/**` in the opensource1st checkout (`finalize.sh`, repo_health) must be finished or moved.
- After the move, in opensource1st: delete moved paths, keep redirects (meta refresh pages at old URLs `/en/software/` etc. → new site), update nav, AGENTS.md, PIPELINE.md, snapshot config; run `python3 pipeline/run.py`.
- Weekly snapshot: new config here (store `/home/mxmap.it/snapshots/eu-reuse-software-catalogue`, cron Sunday, ok di Fabio 13/12 for snapshots); adjust opensource1st's include list.

## Access
- Push: SSH deploy key `~/.ssh/id_ed25519_gh_eureuse`, remote alias `gh-eureuse:` (workflow files can only be pushed this way; the `gh` token lacks the workflow scope).
- Pages: build_type=workflow, https://hermescenter.github.io/eu-reuse-software-catalogue/ (currently a landing page pointing to the views still served by opensource1st).
- Commit author: Fabio Pietrosanti <fpietrosanti@users.noreply.github.com>.

## Rules carried over (see opensource1st memory and AGENTS.md)
Verify every fact against an opened official source; failures are data (access index); polite crawling (≥5 s/host, Retry-After, no CAPTCHA, no login); organisation-level data only, private data in ~/outreach-private never in git; private vendors only in the private basket; every agent/stage change updates AGENTS.md + PIPELINE.md; multi-LLM review with all available models; nothing is sent to third parties without Fabio's OK.
