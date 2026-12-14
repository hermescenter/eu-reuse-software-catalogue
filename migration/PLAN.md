# Migration plan: catalogue out of Open Source First

Decision: Fabio, 14/12/2026 (see `HANDOFF.md`). Prepared 2026-12-14; **nothing has been moved yet**.
Gate: the opensource1st session confirms that no agent or background job is writing the paths below.

## Tools (in this folder)

| File | What it does |
|---|---|
| `paths.txt` | Paths taken from opensource1st with full history. Two groups: *moved* (deleted there afterwards) and *shared* (both repos keep a copy that then diverges: `pipeline/`, `scripts/common.py`, `seo.py`, `pages.py`, `indexnow.py`, CSS, icons, `AGENTS.md`, `AGENT-QUICKSTART.md`, `SNAPSHOTS.md`). |
| `extract.sh [SRC] [WORKDIR]` | Clones opensource1st (`--no-local`, the checkout is never touched), runs `git filter-repo --paths-from-file`, rewrites `#n` in messages to `hermescenter/opensource1st#n` (otherwise they would point at unrelated issues here) and appends `Imported-From: hermescenter/opensource1st@<sha>`; fetches the result as branch `import/opensource1st`. Refuses to run if the source has uncommitted changes in those paths (`FORCE=1` only for dry runs). |
| `post_import.py` | One-off adaptation after the merge: copies `overlay/` (standalone `scripts/build.py`, `seo.py`, `site.json`, `i18n/en.json`, Pages workflow, snapshot config), rebuilds `scripts/pages.py` (new chrome + `catalogues_page`/`mapping_page` taken from the imported file), adds `SITE_NAME`/`LEGAL_SITE` to `common.py`, rebrands titles/breadcrumbs, drops the legal stages (L) from `pipeline/stages.json` and from the work queue, renames the snapshot tooling, removes the bootstrap `site/`. Stops if an anchor is missing (upstream changed). |
| `overlay/` | The new files copied by `post_import.py`. |
| `opensource1st/redirects.py` | For the opensource1st side: meta-refresh pages at the old URLs (`/en/software/` …) and `api/moved.json` for the downloads. |

`git-filter-repo` is installed in `~/.local/venvs/filter-repo` (linked as `~/.local/bin/git-filter-repo`; PEP 668 blocks `pip install --user`).

## Dry run (2026-12-14, source at `3062f42`)

- 56 of 66 commits kept, 498 files, 13 MB pack; messages rewritten as above.
- Merge into `main` with `--allow-unrelated-histories`: no conflicts (only `README.md`, `HANDOFF.md`, `site/`, workflow exist here).
- `post_import.py` + `python3 pipeline/run.py` (offline stages: access-index, queue, catalogue-audit, eu-oss-coverage, eu-oss-premarket, site): all pass, no stage needs `countries/`, `data.json` or translations.
- `tests/test_snapshot.py`: 6 passed.
- Output `_site/` 100 MB, 9 pages (home, catalogues, mapping, software, stakeholders, health, catalogue-health, eu-oss, eu-oss/plan) + 256 per-software JSON files. Data files identical to the ones opensource1st publishes today (`software.json`, `stakeholders.json`, `catalogue-audit.json`, `mapping.json`: same bytes; `health.json` differs only in the operations log, which now reads this repo's history).
- Same URLs as before (`/en/software/` …), so redirects are one to one.

## Steps (on the go-ahead)

- [ ] 0. Confirmation from the opensource1st session: EU OSS agents (#9–#12) and LLM sweep (ChatGPT/DeepSeek, running on 14/12 for CZ) finished and committed; `finalize.sh`/`repo_health` not running; `git status` clean on the paths in `paths.txt`.
- [ ] 1. `git -C ../opensource-1st pull` (as its owner), note the source commit.
- [ ] 2. `migration/extract.sh` → branch `import/opensource1st`; check commit count, file list.
- [ ] 3. `git merge --allow-unrelated-histories import/opensource1st` (commit citing the ticket).
- [ ] 4. `python3 migration/post_import.py`; `python3 pipeline/run.py`; review `git diff --stat`; commit.
- [ ] 5. Adapt the docs (by hand): `README.md`, `AGENTS.md` (catalogue tracks C E A T S X Q V only, ground rules kept), `AGENT-QUICKSTART.md`, `pipeline/PIPELINE.md`, `research/tracks/README.md` (L → link to opensource1st), `mapping/METHODOLOGY.md` links; `outreach/directory.csv` stays in opensource1st and is linked.
- [ ] 6. Push via `gh-eureuse:` (deploy key; the workflow file needs it); check the Pages run and the live site.
- [ ] 7. Transfer issues #2–#12 (`gh issue transfer N hermescenter/eu-reuse-software-catalogue`); GitHub redirects old issue URLs. Update the links in `docs/EU-OSS-IMPROVEMENT-PLAN.md` to the new numbers.
- [ ] 8. opensource1st (its own session/ticket): delete the moved paths, call `redirects.py` from its build, update nav (`pages.shell`, root links "Explore software"/"Stakeholders"), `AGENTS.md`, `PIPELINE.md`, `stages.json` (remove C/T/S/Q/X stages), `build_queue.py` (keep L only), `snapshot.json` include list (`mapping`, `catalogues`, `outreach/catalogue-recommendations` go away); `python3 pipeline/run.py`.
- [ ] 9. Weekly snapshot here: `pipeline/snapshot.json` (store `/home/mxmap.it/snapshots/eu-reuse-software-catalogue`), cron Sunday (Fabio's OK of 13/12 for snapshots; still only once crons are re-enabled after the server migration).
- [ ] 10. Data contract with opensource1st: consume `api/procedures/<cc>.<lang>.json` when it exists (shown only if expert-reviewed; canonical link back).

## Open points

- Branding: logo, `og-image.jpg` and favicon are still Open Source First's (copied); need a catalogue identity.
- The JSON/CSV downloads cannot redirect on GitHub Pages: `api/moved.json` lists them; optionally keep copies in opensource1st for a transition period.
- Background jobs that write `mapping/software/**` (`finalize.sh`, `repo_health`, harvesters, LLM sweep) must be started from this checkout after the move; any job still pointing at opensource-1st must be stopped first.
- `research/prompts/`, `research/PROTOCOL.md`, `BACKLOG.md` stay in opensource1st (legal); copy only if a catalogue prompt needs them.
