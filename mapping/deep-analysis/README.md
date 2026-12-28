# Deep analysis from a local mirror: pilot (#35)

Pilot of the EPIC in issue #35: clone a small sample of published software on the
secondary server and measure, offline, what the code says (licences in the files,
SBOM, known vulnerabilities, stack, practice, who commits). The aim is to size the
full job and to find what breaks before building the mirror.

Run on 2026-12-27. No LLM is involved in any measure: everything is deterministic
code (`pilot.py`, standard library only; drafted with claude-fable-5-2).

## Files

| File | What |
|---|---|
| `pilot.py` | Driver: `sample`, `setup`, `run` (resumable), `vulns`, `summarise` |
| `pilot-sample.jsonl` | The 60 repositories, deterministic (seed `eureuse-35-pilot-2026-12-27`) |
| `pilot-population.json` | The population the sample was drawn from and the caps used |
| `pilot-results.jsonl` | One row per repository (no vulnerability data, no e-mail, no domain) |
| `pilot-summary.json` | Aggregates, cost, extrapolation, failures |

Not in git (stay on the secondary server, `~/eureuse-mirror-pilot`): the SBOMs
(6.7 MB for 53 repositories), the merged SBOM and the vulnerability matches.

## Method

**Sample.** From `mapping/software/software.jsonl` (45,369 records, 20,032 active):
records with status `active` or `maintained-by-community`, an https `upstream_repo`
on github.com or a GitLab host, `repo_health` ok and not archived: **12,683 eligible**
on 23 hosts. Records are ordered by `sha256(seed:sw_id)` inside each country, and
countries are visited round-robin with caps (28 for github.com, 4 for any other host,
7 per primary catalogue, 6 per country). Result: 60 repositories, 23 countries,
12 hosts, 29 catalogues.

**Per repository** (2 workers, operations on one host serialised with 5 s between them,
anonymous read-only clones, every command with a timeout, clones removed after analysis):

1. Size check: GitHub API `size` when on github.com; otherwise size on disk after the
   shallow clone. Above 100 MB the repository is recorded as `skipped-too-large`.
2. `git clone --depth 1 --no-tags` (working tree for all file measures).
3. **Licences**: licence files (`LICENSE*`, `COPYING*`, `LICENCE*`, `UNLICENSE`, `LICENSES/`
   of REUSE) down to depth 2, identified by a keyword fingerprint of about 30 common
   licence texts; `SPDX-License-Identifier` in the first 4 kB of every text file
   (≤ 1 MB, ≤ 30,000 files). Compared, by licence family (`-only`/`-or-later` dropped),
   with the licence declared in our record → `match`, `mismatch`, `found-but-not-declared`,
   `declared-but-not-found`, `no-licence-anywhere`.
4. **Practice**: README, licence file, CONTRIBUTING, code of conduct, changelog,
   SECURITY policy, CI configuration (GitHub workflows, GitLab CI, Jenkins, …), tests
   (directory or test files), `publiccode.yml`, codemeta/CITATION, Docker, Helm, Ansible,
   OpenAPI file, Dependabot/Renovate, release tags.
5. **Stack**: `scc` → files, code lines, top languages, main programming language.
6. **SBOM**: `syft dir:` → CycloneDX JSON; in git only component counts and ecosystems.
7. **History**: a second, *treeless* bare clone (`--filter=tree:0 --single-branch`):
   commits only, no file contents. From it: commits in total and in the last 12 months,
   tags, first/last commit date, and **who commits**: each author e-mail is reduced in
   memory to a domain class (`public-body`, `academic-research`, `company-or-other`,
   `free-mail`, `noreply`, `invalid-or-local`); only class counts are stored. No name,
   address or domain is ever written to disk.

**Vulnerabilities** (`vulns`): the components of all SBOMs are merged into **one**
anonymous SBOM, deduplicated by purl, and matched once with `grype`. A per-repository
vulnerability figure therefore never exists, not even on the analysis host; only the
counts by severity over the whole sample are published (target-list risk).

## Tools and versions

| Tool | Version | Use | Source |
|---|---|---|---|
| git | 2.53.0 | clones, log | system |
| Python | 3.14.4 | driver | system |
| syft | 1.58.0 | SBOM (CycloneDX JSON) | GitHub release, sha256 verified against the release checksums |
| grype | 0.124.0, DB schema v6.1.11 built 2026-12-27 | vulnerability match | same |
| scc | 4.1.0 | languages | same |

All three are static binaries in `~/eureuse-mirror-pilot/bin`; nothing was installed
system-wide. Host: 4 cores, 7 GB RAM, spinning disk, everything at `nice -n 15`.

## Results (53 repositories analysed of 60)

**Outcome.** 53 ok, 7 skipped as larger than 100 MB (5 from the GitHub API size,
109–1,080 MB; 2 after a shallow clone of 332 and 382 MB). No clone failed; all 12 hosts
honoured the treeless filter.

**Licences.** Only 22 of the 53 have a licence declared in our record. 21 match the
licence file, 0 mismatch, 1 has no licence file. In 21 more the files carry a licence
that our record lacks (20 of them on GitLab hosts, where the harvested catalogues give
no licence): the mirror would fill the licence of roughly 40 % of the records. 10 (19 %)
have no licence anywhere. SPDX headers appear in 4 repositories, a REUSE `LICENSES/`
directory in 1. One record carries a malformed declared value (`GPL-3.0-`), which the
first version of the comparison read as a mismatch: the family normaliser now tolerates
it, and the value should be fixed at the source (see integration notes in the PR).

**SBOM.** 53 of 53 produced; 17 (32 %) have zero components (documentation, images,
configuration, or languages without a lock file). Components: median 4, mean 93,
maximum 1,657; 4,952 in total, 87 % npm. 299 packages are used by 3 or more
repositories of the sample (`actions/checkout` in 13).

**Known vulnerabilities, whole sample.** 3,878 distinct package versions → 779
(vulnerability, package version) matches: critical 43, high 370, medium 298, low 67,
unknown 1. A fix exists for 771. This counts development dependencies and lock-file
pins and says nothing about exploitability.

**Stack.** Main programming language: Python 11, TypeScript 6, Java 6, JavaScript 5,
none 5, Shell 4, then 12 others. Code lines: median 3,981, 2.57 million in total.

**Practice** (share of 53): README 89 %, licence file 77 %, tests 57 %, release tags
55 %, CI 45 %, changelog 38 %, Docker 34 %, CONTRIBUTING 19 %, Dependabot/Renovate 13 %,
`publiccode.yml` 11 %, OpenAPI file 9 %, SECURITY policy 8 %, code of conduct 6 %,
Helm 6 %.

**Who commits.** 41 of 53 have commits in the last 12 months (3,327 commits, median 8).
By author domain class: company or other organisation 57 %, free mail 20 %, public
body 15 %, noreply 6 %, academic 1 %, invalid 1 %. Leading class per repository:
company or other 21, no commits 15, public body 9, free mail 8.

## Time and disk per repository

| Measure | Median | Mean | p90 | Max |
|---|---|---|---|---|
| Shallow clone on disk (MB, ≤ 100 MB only) | 1.5 | 12.3 | 42.9 | 89.9 |
| Treeless history on disk (MB) | 0.14 | 0.62 | 0.75 | 13.4 |
| SBOM (kB) | 6.5 | 130 | 259 | 2,248 |
| Seconds per repository, with politeness waits | 9.0 | 13.9 | 23.3 | 31.8 |

Mean seconds of real work: shallow clone 1.2, syft 1.6, history clone 0.8, licences +
practice + scc under 0.1. The whole run of 60 took 386 s with 2 workers (6.4 s per
repository); waiting 5 s per host is most of it. grype: 89 s for the single batch.

## Extrapolation

To the 12,683 eligible records (linear from the sample; for the 17,768 active records
of the issue multiply by 1.4):

| Item | 12,683 eligible | ×1.4 (17,768) |
|---|---|---|
| Repositories ≤ 100 MB (88 %) | ≈ 11,200 | ≈ 15,700 |
| Shallow clones kept, ≤ 100 MB only | ≈ 138 GB | ≈ 193 GB |
| Treeless history kept | ≈ 7 GB | ≈ 10 GB |
| SBOMs kept | ≈ 1.5 GB | ≈ 2 GB |
| Wall time, 2 workers, observed rate | ≈ 23 h | ≈ 32 h |
| Wall time, 1 worker | ≈ 43 h | ≈ 61 h |

What the numbers say about the plan of #35:

- **The large tail decides the disk.** 7 of 60 (12 %, with n = 60 the true share is
  somewhere between 5 % and 22 %) exceed 100 MB, with shallow clones of 330–380 MB
  where measured. About 1,500 such repositories at 300 MB are ≈ 450 GB: more than the
  proposed 200 GB budget on their own, and more than the rest of the mirror.
- **Do not keep working trees.** Keeping only the treeless history (≈ 7–10 GB), the
  SBOMs (≈ 2 GB) and the results, and cloning the head shallow → analyse → delete,
  gives the same measures with a peak of two clones on disk. A persistent full or
  blobless mirror is needed only for the identity work (shared commits and file hashes).
- **Time is bounded by politeness, not by CPU.** github.com holds 6,284 of the eligible
  records: at 3 operations each (API size, shallow clone, history clone) and 5 s apart
  that is 26 h whatever the hardware; taking the size from phase 0 brings it to 17.5 h.
  gitlab.opencode.de (3,171) needs about 9 h. More workers help only across hosts.
- **Run grype in batch.** One call takes 55–160 s on this host just to open its 4.2 GB
  database; per repository that would be 200–500 h. One merged SBOM took 89 s, and is
  also the safer design.

## What failed or is weak

- 7 repositories skipped for size (recorded in `pilot-summary.json` → `failures`); their
  measures are missing, so the sample under-represents large products.
- The eligible set leaves out about 7,300 active records: repositories without an `ok`
  health check, and forges that are neither GitHub nor GitLab.
- Licence identification is a keyword fingerprint, not ScanCode or `licensee`: it does
  not see licences embedded in README or source files, dual licensing, or exotic texts.
  No licence file went unidentified in this sample. ScanCode was not tried (heavy
  install, slow); it is the next thing to measure.
- The domain classifier is a suffix list written for this pilot: public bodies and
  universities outside the list fall into `company-or-other`, so the public-body share
  (15 %) is a floor and `company-or-other` is not validated as "vendor". A proper
  mapping should use the organisation domains of the entity records.
- Tags are counted on the default branch history only; submodules and Git LFS objects
  are not fetched; syft reads lock files and manifests as found (no build), so
  repositories without lock files show few or no components.
- 60 repositories, one run: every percentage has a margin of about ±13 points.

## Reproduce

```bash
python3 mapping/deep-analysis/pilot.py sample --date 2026-12-27        # main server
scp mapping/deep-analysis/pilot*.{py,jsonl,json} secondario:eureuse-mirror-pilot/src/
ssh secondario 'cd ~/eureuse-mirror-pilot &&
  nice -n 15 python3 src/pilot.py setup &&
  nice -n 15 python3 src/pilot.py run --sample src/pilot-sample.jsonl --date 2026-12-27 &&
  nice -n 15 python3 src/pilot.py vulns --sample src/pilot-sample.jsonl &&
  mkdir -p out && nice -n 15 python3 src/pilot.py summarise --sample src/pilot-sample.jsonl --out out'
scp secondario:eureuse-mirror-pilot/out/pilot-{results.jsonl,summary.json} mapping/deep-analysis/
```

`run` skips repositories that already have a result in `raw/`; delete a file there to
redo one. The work directory uses 4.3 GB, almost all of it the grype database.
