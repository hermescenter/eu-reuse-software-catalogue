# Taxonomy build scripts (as used on 2026-12-12)

`taxdef.py` is the editorial layer (unified domains/categories, crosswalk codes, substitution rules). `build.py` reads the raw vocabularies (fetched into a working dir `raw/`; copies are in `../sources/`) and writes `taxonomy.json` and `catalogue-counts.json`; `offers.py` writes `offers.jsonl`; `md.py` writes `TAXONOMY.md`; `unreadable.py` writes `unreadable.json`. `oc_*.py` fetch openCoDE groups/directory, `euoss_probe.py` probes the EU OSS Catalogue.
Paths were written for a scratch working directory (`<WORKDIR>`) and the repo at `/home/ubuntu/progetti/opensource-1st`: adjust them before re-running. Pace requests (≥5 s per host on rate-limited APIs).
