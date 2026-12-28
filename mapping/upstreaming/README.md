# Upstreaming: forks, copies and the reuse re-merging bot (#39)

Public bodies fix and extend open-source software in their forks and copies, and most of that work never reaches the
original project. This folder measures it, so that useful changes can be proposed back upstream and tracked on our side,
on the fork and on the original project. Plan and phases: issue #39 and [docs/ROADMAP.md](../../docs/ROADMAP.md).

| File | What it is |
|---|---|
| `divergence.py` → `divergence.jsonl` | Phase 0, first reading: one row per declared GitHub fork (GitHub REST, no LLM) |
| `retry.py` → `retries.jsonl` | Second reading of the rows that failed for a cause we can fix; a retry supersedes the first reading |
| `classify.py` → `classified.jsonl`, `summary.json` | Phase 2 in code: change classes, size, staleness and the `upstream_interest` score of every fork that is ahead |
| `analysis.jsonl` | Written by a separate step (reading of the changes); not produced by the scripts above |

```bash
python3 mapping/upstreaming/divergence.py [--limit N]        # network, >= 5 s per request, resumable
python3 mapping/upstreaming/retry.py [--max-requests 50]     # network, capped, resumable
python3 mapping/upstreaming/classify.py                      # offline, deterministic, a few seconds
```

## Phase 0: divergence of declared forks (`divergence.py`)

For every fork of the index whose repository is on GitHub (relations of type `fork`, 1,932 rows on 25/12/2026):

- `GET /repos/{fork}`: upstream (`parent`), default branches, dates, archived;
- `GET /repos/{upstream}/compare/{upstream_branch}...{fork_owner}:{fork_branch}`: commits ahead and behind, and the
  files touched by the commits ahead (up to 300).

Output `divergence.jsonl`, one line per fork: `status` (`ahead`, `behind`, `diverged`, `identical`, `unreadable`,
`not-a-fork-now`, `compare-failed`), `ahead_by`, `behind_by`, `files`, `last_ahead_commit`, `checked`, `method`.
No LLM. Polite: at least 5 s between requests, resumable (forks already read are skipped), run as a supervised user
service with a memory limit that retries at most three times.

### Numbers (first reading 25/12/2026, 236 retries 27-28/12/2026)

1,932 rows are 1,917 distinct repositories (15 were the same repository declared twice).

| Status | Forks | |
|---|---:|---|
| behind | 675 | no commit of their own on the default branch, upstream moved on |
| diverged | 655 | own commits and upstream moved on |
| ahead | 288 | own commits, upstream did not move |
| identical | 257 | |
| compare-failed | 24 | 17 no common ancestor, 7 compare 404 |
| not-a-fork-now | 15 | GitHub no longer reports a parent |
| unreadable | 3 | not found |

Of the 1,875 forks read, **943 (50%) carry commits that upstream does not have** (median 9 ahead and 15 behind).
Every distribution is in `summary.json`.

### Failures (rule 2: never drop a failure)

`classify.py` names the cause of every failed row (`error_kind`). In the first reading 237 forks failed because of **our
bug**: the declared URL ended in `.git` and the API answered 404. It is fixed in `divergence.py` (`norm`), and `retry.py`
has read them all again. What is left: 17 forks share no history with their parent (rewritten or replaced: a candidate for
phase 1), 7 compare calls and 3 repositories answer 404.

## Phase 2 in code: what changed (`classify.py`)

No LLM and no network: each file touched by the commits ahead gets **one class** from its path, and a fork gets
**every class that has at least one file** (`classes`), plus the class with most files (`primary_class`), the counts
per class (`class_files`, `class_lines`), and:

- **size**: `lines_added`, `lines_deleted`, bucket `size` (xs < 10 lines, s 10-99, m 100-999, l 1,000-9,999, xl 10,000+);
- **`code_share`**: files of class `code` / files touched;
- **staleness**: `last_ahead_commit`, `days_since_last_ahead` (measured against the day the fork was read, so the
  output does not change from one run to the next), `behind_by`;
- **`upstream_interest`** (0-100) with its parts.

File rules, first match wins (lists in `classify.py`):

| # | Class | Rule |
|---|---|---|
| 1 | `dependencies` | any path under `vendor/`, `node_modules/`, `Pods/`, `third_party/`… (vendored code) |
| 2 | `translations` | `.po .pot .mo .xliff .strings .resx`…, `messages_xx.properties`-like names, Transifex/Crowdin files, or a path under `locale/ i18n/ l10n/ lang/ languages/ translations/` (compiled-language sources excepted) |
| 3 | `dependencies` | manifests and lockfiles by name: `package.json`, `yarn.lock`, `composer.*`, `requirements*.txt`, `pyproject.toml`, `setup.py`, `go.mod`, `Cargo.*`, `pom.xml`, `build.gradle`, `*.csproj`, `.gitmodules`… |
| 4 | `tests` | path under `test/ tests/ __tests__/ spec/ e2e/ fixtures/`…, or names like `test_*.py`, `*.spec.ts`, `*Test.java`, `*.feature`, `*.snap` |
| 5 | `config-deploy` | path under `.github/ .gitlab/ docker/ helm/ charts/ k8s/ deploy/ ansible/ terraform/ config/ .vscode/`… |
| 6 | `docs` | path under `docs/ doc/ documentation/ guide/ wiki/`… |
| 7 | `config-deploy` | `Dockerfile*`, `docker-compose*`, `.env*`, `Makefile`, CI files, dotfiles, bundler configs; `.yml .yaml .ini .conf .toml .properties .tf`… |
| 8 | `docs` | `README`, `LICENSE`, `CHANGELOG`, `publiccode.yml`…; `.md .rst .txt .pdf .ipynb`… |
| 9 | `other` | built files: `.min.js`, `.min.css`, source maps |
| 10 | `branding-theme` | images, fonts, stylesheets and templates by extension (`.png .svg .css .scss .html .twig .erb .jsp`…), or a path under `theme/ themes/ skin/ branding/ images/ fonts/`… |
| 11 | `code` | source files by extension (`.py .js .ts .java .php .go .rs .c .cs .kt .rb .sql .sh .vue .patch`…) |
| 12 | `data`, `other` | `.json .csv .xml .ttl .geojson`…; anything else |

### The `upstream_interest` score

A sorting key to decide what to look at first, not a judgement on the fork. It asks: is there code, is it recent, can
the upstream still accept it, and is the fork close enough for a change to apply?

```
score = round(content × recency × upstream_open × distance)        0-100

content (0-100) = code_size_points                       lines added+deleted in code files:
                                                         0 files → 0 · <10 → 25 · 10-99 → 40 · 100-1,999 → 60
                                                         · 2,000-19,999 → 45 · 20,000+ → 25
                + round(25 × code_share)                 only when there is code
                + 5  if code and tests are touched together
                + 10 if translations are touched          (upstreams usually welcome them)
recency         = last commit ahead ≤ 1 year → 1.0 · ≤ 2 → 0.8 · ≤ 3 → 0.6 · ≤ 5 → 0.4 · older → 0.2
upstream_open   = 1.0, or 0.1 when the upstream repository is archived
distance        = commits behind ≤ 100 → 1.0 · ≤ 1,000 → 0.85 · ≤ 5,000 → 0.65 · more → 0.4
```

Reasons: a patch or a feature of 100-2,000 lines is what a maintainer can review, while a diff of tens of thousands of
lines is a product line or a rewrite; a fork without code and without translations scores 0 whatever its age; an
archived upstream cannot merge anything. Every part is stored in `upstream_interest_parts`, so the rule can be changed
and argued with.

### Numbers (943 forks ahead)

| Class (several can apply) | Forks | Only this class | Most files in this class |
|---|---:|---:|---:|
| code | 636 | 71 | 377 |
| config-deploy | 558 | 56 | 164 |
| docs | 484 | 47 | 97 |
| dependencies | 385 | 23 | 48 |
| branding-theme | 286 | 8 | 90 |
| other | 279 | 8 | 34 |
| data | 252 | 24 | 59 |
| tests | 205 | 0 | 27 |
| translations | 87 | 5 | 24 |
| no-file-change | 23 | 23 | 23 |

- **Code:** 636 forks (67%) touch source files, 307 do not.
- **Staleness:** last commit ahead within 1 year in 209 forks, 1-2 years 89, 2-3 years 73, 3-5 years 176, older 396.
  Upstream archived in 111 cases; the fork itself archived in 189.
- **Score:** **152 forks score 40 or more**, 7 score 80 or more; 303 score 0. The top 50 is in `summary.json`.
- **Per upstream:** the forks ahead belong to 885 upstream projects; only 41 have two or more public
  forks ahead (`per_upstream_top`). The CKAN extensions are the clearest cluster.

## Limits

- **Declared GitHub forks only.** A repository counts if the index has a `fork` relation for it and GitHub still
  reports a parent. Copies without fork metadata, forks on GitLab/Gitea/Forgejo and vendored copies are phase 1
  (#35 mirror, #37 `copy-of`).
- **Default branch only**, fork against upstream. Work kept on other branches is not seen; a fork whose default
  branch tracks an old upstream release branch looks far behind and may be compared to the wrong line.
- **Only the immediate parent.** A fork of a fork is compared to its parent, not to the root project.
- **"Ahead" is not "unmerged".** Commits are compared by identity: a change that upstream took as a squash, a
  cherry-pick or a rewrite still counts as ahead. Merge commits of upstream into the fork count as commits ahead too
  and make the fork look recent (23 forks are ahead with no file changed).
- **300 files and 250 commits.** The API returns at most 300 files (70 forks hit the limit: their classes and sizes
  are lower bounds, `files_truncated`) and 250 commits (63 forks: the date of the last commit ahead falls back to the
  fork's last push, `last_ahead_is_lower_bound`).
- **Paths, not content.** The class says where a change is, not what it does: a security fix and a renamed variable
  are both `code`; an HTML template is `branding-theme` even when it carries logic; a `config/` folder with source
  files is `config-deploy`. Binary files count as files but have no lines. What the change is and whether upstream
  wants it is the reading step (`analysis.jsonl`) and then people.
- **The upstream is not always the "original".** Sometimes the fork is the living project and the parent is a
  supplier's or a predecessor's repository; the score does not know.

## Next phases

1. Undeclared forks and copies: shared history from the local mirror (#35) and `copy-of` relations from the origin stage (#37).
2. What changed: done in code here (`classify.py`); the reading of the changes with fixes, features and security told apart follows on the forks with the highest score.
3. Public page and open data per project.
4. One task per candidate change, with draft issues for the fork owner and the upstream project. **Nothing is sent without OK** (AGENTS.md rule 9).
5. The bot opens issues and pull requests itself only with consent rules agreed with maintainers (opt-out, one issue per project).

## Machine reading of the most divergent forks (27/12/2026)

The 240 non-archived forks with the most commits ahead (3 or more) were given to a language model, which read commit messages and some patches through the GitHub API and wrote what the public body changed, whether it could go back upstream, and the single changes worth proposing. `merge_analysis.py` checks the answers in code and writes `analysis.jsonl` and `analysis-summary.json`.

- **A lead, not a verdict.** No second model and no maintainer has checked it yet.
- **Security-related changes are withheld.** A fix that is missing upstream points at a weakness of the original project, so rows only carry `security_changes_withheld`. The details stay outside git, to be reported through each project's private channel once that is agreed.
- **Selection is by number of commits**, so it includes a few mirrors and rewritten histories that hold no local work; they are marked `upstreamable: no`.
