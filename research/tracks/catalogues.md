# Track C — Software catalogues and repositories

Goal: every catalogue, registry, marketplace or forge where an EU public body lists software for reuse, at EU, national, regional and local level, including defunct ones (history matters).

Record (schema of `catalogues/catalogues.json`): `id, name, owner, level, country, url, access[] (web, API, git, dump, RSS), lists, count, count_basis, metadata (publiccode.yml, ADMS-AP, DOAP, own), catalogue_licence, policy (legal basis), status (active|defunct|unclear), consulted, notes`.

Rules
- `count` only from the catalogue's own API or page on the consulted date; otherwise `n/v` and explain in `count_basis`. Never add counts of different units (repos vs products).
- Map each catalogue's own category vocabulary to the unified taxonomy (track T) and save the raw vocabulary in `mapping/taxonomy/sources/`.
- For each catalogue list who runs it, who feeds it (publishers), who maintains the listed products (organisation level).
- Output: `mapping/data/catalogues-<CC or topic>.json` (list of catalogue objects). The coordinator merges into `catalogues/catalogues.json`.

## Catalogue audit (stage `catalogue-audit`)

For every catalogue/source harvested in track S: how easy is it to crawl and keep up to date? Script `mapping/catalogue-audit/audit.py`; method, rubric and results in `mapping/catalogue-audit/README.md`; dashboard `/en/catalogue-health/`.

- 18 criteria in four groups (access for crawlers, keeping copies up to date, metadata quality, openness and federation), each scored 2/1/0 or not applicable, **always with evidence, date and source file**. Curated facts (how a catalogue had to be read) go in `mapping/catalogue-audit/profiles.py`, citing the harvester or access check that observed them; everything measurable is computed from the data.
- Network checks only through `audit.py --probe` (stage `catalogue-audit-probe`): read only, >= 5 s per host, no load on a host whose harvest is running (use the Wayback Machine), residential route only to diagnose a datacenter refusal.
- Recommendations are generated per criterion below 2 and prioritised (blockers first). They describe machine reusability, never the value of the catalogue; wording stays factual and polite.
- Outreach drafts: `outreach/catalogue-recommendations/<id>.en.md` (a dated snapshot: regenerated only when the audit date changes, or with `drafts.py --refresh-drafts`) and `<id>.<lang>.md` (machine-drafted translation, marked for native review, with `en-draft: <date>` in its header); `INDEX.md` lists them. Organisation level only: addressee = maintaining organisation and its public contact page; functional addresses only in `/home/ubuntu/outreach-private/catalogue-contacts.jsonl` (chmod 600). **Nothing is sent** before the decisions in `docs/OUTREACH-PLAN.md`.
- To audit a new catalogue: add a harvester in track S first, then a profile entry (or a GitHub/GitLab/Forgejo row) in `profiles.py`, run `audit.py --probe` and `audit.py`.

## EU OSS Catalogue: federation, coverage, pre-market capabilities (stages `eu-oss-sources`, `eu-oss-coverage`, `eu-oss-premarket`)

Epic #2. Outputs in `mapping/eu-oss/`: `HOW-IT-WORKS.md` (from the portal's public source code, with sources and dates), `federation.json` (curated: providers, endpoints, evidence), `sources-<date>.json` (`fetch_sources.py`, network), `coverage.json` + `GAPS.md` (`coverage.py`), `premarket-schema.json` (curated) + `premarket-coverage.json` + `PREMARKET-CAPABILITIES.md` (`premarket.py`), `unreadable.json`, `software-status.jsonl` (`coverage.py`: per software record covered / indirect / missing with the first blocker and all blockers; codes in `coverage.json` → `software_status.reasons`), `targets.json` (curated: improvement-plan metrics, recomputed by `scripts/eu_oss.py`). Pages: `/en/eu-oss/` and `/en/eu-oss/plan/` (`scripts/eu_oss.py`). Proposals: `docs/EU-INDEX-PROPOSAL.md`, `docs/EU-OSS-IMPROVEMENT-PLAN.md`; upstream tickets (drafts, not filed): `outreach/upstream-tickets/`; API/export patch design: `proposals/eu-oss-api/`.
- Do **not** re-crawl interoperable-europe.ec.europa.eu (WAF, about 1 page/min). Use the harvest (`mapping/software/listings-eu-oss-catalogue-*.jsonl`), the module source on gitlab.dhs.tech.ec.europa.eu, and the providers' own endpoints.
- `federation.json` is hand-curated: when the portal adds a provider, add it there with the evidence link (provider plugin or `config/sync/eu_oss_catalogue.hosting_platform.*.yml`) and its matching catalogue ids; `coverage.py` picks it up.
- Edit `premarket-schema.json` to add or change capabilities; `premarket.py` regenerates the table between the `coverage:start/end` markers of `PREMARKET-CAPABILITIES.md` (the rest of that file is hand-written).

