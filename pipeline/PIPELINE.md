# Technical methodology: the data pipeline

EU Reuse Software Catalogue (split out of Open Source First on 14/12/2026; legal track L stays there).

The project is a pipeline of small, independent stages. Each stage reads named inputs and writes named outputs (files in this repo), so anyone can (a) re-run everything from scratch, (b) re-run one stage, (c) replace or add a stage with their own script or AI agent. The machine-readable list is `pipeline/stages.json`; the runner is `pipeline/run.py`.

```
           ┌─ Open Source First API ─► legal-sync ─► legal/countries.json ─► site (/legal) ┐
sources ──►├─ catalogues ─► software-harvest ─► software-match ─► repo-health ─┐
           ├─ entities / associations (research agents, track E/A) ──┤          ├─► access-index ─► queue ─► site (/software /stakeholders /health /catalogue-health)
           ├─ taxonomy (vocabularies) ─► offers ─────────────────────┤          │
           └─ llm-sweep ─► llm-verify ───────────────────────────────┘          │
           └─ llm-sweep ─► llm-verify ─► url-review (scraper + LLM) ─► url-review-export ─► listings-url-review ─► software-match
                         access-probe (multi-route retries) ─────────────────────┘
software harvest + repo-health + access checks ─► catalogue-audit-probe (light checks) ─► catalogue-audit
        ─► mapping/catalogue-audit/audit.json, outreach/catalogue-recommendations/ ─► site (/catalogue-health)
EU OSS Catalogue provider lists (eu-oss-sources) + software harvest + audit ─► eu-oss-coverage ─► mapping/eu-oss/coverage.json, software-status.jsonl, GAPS.md ─► site (/eu-oss, /catalogue-health#eu-oss)
mapping/eu-oss/targets.json + docs/EU-OSS-IMPROVEMENT-PLAN.md ─► site (/eu-oss/plan, /eu-oss#targets: plan metrics recomputed on every build)
software listings (+ Developers Italia publiccode.yml cache) ─► eu-oss-premarket ─► mapping/eu-oss/premarket-coverage.json, PREMARKET-CAPABILITIES.md
```

## Run it

```bash
python3 pipeline/run.py --list        # stages, tracks, network needs
python3 pipeline/run.py               # offline: rebuild indexes, audit, EU OSS coverage, queue, site
python3 pipeline/run.py --all         # + harvests and checks that need the network (slow; polite pacing built in)
python3 pipeline/run.py --only software-match access-index queue site
python3 -m http.server -d _site 8000  # look at the result
```
Every run appends to `pipeline/runs.jsonl` (stage, time, duration, exit code, commit); the health dashboard reads it.

## Stage contract (rules for every stage, human or agent written)

1. **Declared I/O.** A stage writes only the outputs listed in `stages.json`. New data goes to new dated files (`*-<yyyy-mm-dd>.jsonl`) or fully regenerated outputs; never hand-edit generated files.
2. **Idempotent and resumable.** Re-running gives the same result for the same inputs; long harvests checkpoint and resume.
3. **Provenance on every record.** `source url`, `retrieved/checked` date, `method`, `confidence`; LLM output only as a lead (`proposed_by`), verified in code before it counts.
4. **Failures are data.** Anything unreadable goes to `unreadable.json` / access checks; the access index and the queue pick it up automatically.
5. **Polite network use.** ≥5 s per host, honour `Retry-After` and rate-limit headers, read-only, no CAPTCHA solving, no login.
6. **No personal data** in public outputs (organisation level only); private data lives outside the repo.
7. **Document as you go.** If you add or change a stage: update `stages.json`, this file, the track spec in `research/tracks/`, and `AGENTS.md` if agents must work differently. A pull request that changes behaviour without updating the methodology is incomplete.

## Status of stages (2026-12-14)

| Stage | Re-runnable today | Note |
|---|---|---|
| catalogue-audit, access-index, queue, site | yes | offline; the site is built by `scripts/build.py` into `_site/` (also by the Pages workflow) |
| legal-sync | yes | network, light (29 requests 1 s apart): imports the Open Source First legal summary into `legal/countries.json` (data contract, #3); the legal research itself (track L) lives in hermescenter/opensource1st |
| eu-oss-coverage, eu-oss-premarket | yes | offline; `mapping/eu-oss/` (how the EU OSS Catalogue works, federation, coverage/gaps, per-software status and reason in `software-status.jsonl`, pre-market capabilities); rendered at `/en/eu-oss/` by `scripts/eu_oss.py`, improvement-plan targets in `targets.json` |
| eu-oss-sources | yes | network, light: reads the EU OSS providers' own source lists and checks publiccode.yml in repositories missing from the catalogue; never touches the rate-limited EU OSS site |
| catalogue-audit-probe | yes | network, light (minutes): robots.txt, sitemap, API headers, contact pages, publiccode.yml per GitHub organisation; see `mapping/catalogue-audit/README.md` |
| catalogues-build, opencode-inventory, repo-health, llm-verify, access-probe | yes | network; slow ones checkpoint |
| software-harvest, software-match, repo-health | yes | `mapping/software/`: harvest/run_all.py, build_software.py, repo_health.py (resumable) |
| declared-url, software-origin | manual / yes | `declared_url.py` (network, resumable) reads the `url` in publiccode.yml where a source does not expose it; `origin.py` (offline) says who wrote each record and why it is listed (#37) |
| root-files, licence-check, publisher-names, software-publishers | manual / manual / manual / yes | `root_files.py` (network, resumable) reads the top-level files at each forge, so that a missing licence is never reported only because our data lacks it; `licence_check.py` then reads README, manifests and usual folders before anything is called missing; `publisher_names.py` (ROR dump, Wikidata) names publishers known by domain; `publishers.py` (offline) links software to publishers and bodies (#45) |
| software-changefeed | manual | offline, after the commit of a new harvest: `mapping/software/changefeed/` (events, summary, Atom), published at `/en/changes/` and `/api/changes/` (#42) |
| fork-divergence, fork-classify | manual / yes | `mapping/upstreaming/`: commits ahead and behind upstream for declared GitHub forks, then kinds of change in code; the LLM reading is merged by `merge_analysis.py`, which withholds security-related changes (#39) |
| deep-analysis-pilot | manual | `mapping/deep-analysis/`, on the secondary server: licences in files, SBOM, practice; vulnerabilities only as totals (#35) |
| cost-sharing-forges | manual | network: forges of the in-house bodies with none recorded, then `merge_forges.py` (#41) |
| taxonomy-build, taxonomy-offers | partly | scripts still contain working-dir paths: queue task P-taxonomy-paths |
| url-review | manual | network + LLM, hours, resumable: reads every reachable sweep URL (robots.txt, ≥5 s/host, headless Chrome for JavaScript pages, forge APIs) and lets an LLM say what is there, which open-source software, what it does, who publishes and who reuses it; quotes and repository URLs are checked in code against the fetched material. **Replaces the human review of sweep leads** (maintainers' decision, 14/12/2026, #21); see `mapping/url-review/README.md` |
| match-adjudicate | manual | network + LLM, resumable: decides every candidate match (same / mirror / homonym) from shared commits and forge fork data, else an LLM judgement with reason; `unclear` stays candidate (#24) |
| classify | manual | LLM, resumable: kind and functional categories of records that no catalogue categorises, only taxonomy ids accepted; `taxonomy_source: llm` (#25) |
| og-cards, check-seo | yes | social preview per language (`brand/og.py`, numbers from `numbers/current.json` + hex map) and SEO checks on `_site/`; both also run in the Pages workflow, so the cards always match the deployed numbers (#23) |
| telegram-pinned | no (network) | pinned post of the Telegram group edited in place from `numbers/current.json`, hourly in the bot cycle, at most once a day; rule in `tools/telegram_pinned.py` (#5) |
| cost-sharing-leads, cost-sharing-review | manual | network (+ LLM for the review), resumable: public in-house IT companies and cost-sharing bodies (consortia, inter-municipal and shared-service IT companies, co-development and joint-procurement bodies). Italian leads from the MEF census of public holdings (ATECO 62/63, public control, members = holding administrations), the rest from tracks E/A and a logged seed list. Each body's own site is read by the URL-review scraper and an LLM, and every quote is checked in code (#30); see `mapping/cost-sharing/README.md` |
| cost-sharing-export | yes | offline: `mapping/data/cost-sharing-bodies.jsonl`, `summary.json` (count per country), `GAPS.md` (every lead not accepted, with the reason); published on `/en/stakeholders/` and `/api/cost-sharing.json` |
| opentechhub-coverage | manual | network, about 30 min: `mapping/opentechhub/hub_index.py` + `crawl.sh` read the OpenTechHub hub (≥7 s per request) into a cache **outside git** (no data licence is published), then `analyse.py` matches each alternative to our records (repo URL, unique homepage host; names only as candidates) and writes **aggregate numbers only** to `mapping/opentechhub/coverage.json`. Category crosswalk in `mapping/taxonomy/crosswalk-opentechhub.json` (#31); see `mapping/opentechhub/README.md` |
| url-review-export | yes | offline: checked items → `mapping/data/url-review-software.jsonl`, `url-review-catalogues.jsonl` (harvest candidates), listings for `software-match` |
| llm-sweep | manual | needs a browser session with LLM web UIs; see `mapping/llm-sweep/README.md` |
| entity/association research | agent tasks | not a script: research agents follow `research/tracks/*.md`; one-off scripts used so far are in `mapping/data/*.py` for transparency |

## Add your own agent or stage

1. Pick a task in `research/queue/QUEUE.md` (or propose a new stage in an issue).
2. Write your script/agent so it obeys the stage contract; add it to `stages.json`.
3. Run `python3 pipeline/run.py` and open a PR with the outputs, the stage entry and the documentation updates (rule 7).
