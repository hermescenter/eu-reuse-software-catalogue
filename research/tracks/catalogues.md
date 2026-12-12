# Track C — Software catalogues and repositories

Goal: every catalogue, registry, marketplace or forge where an EU public body lists software for reuse, at EU, national, regional and local level, including defunct ones (history matters).

Record (schema of `catalogues/catalogues.json`): `id, name, owner, level, country, url, access[] (web, API, git, dump, RSS), lists, count, count_basis, metadata (publiccode.yml, ADMS-AP, DOAP, own), catalogue_licence, policy (legal basis), status (active|defunct|unclear), consulted, notes`.

Rules
- `count` only from the catalogue's own API or page on the consulted date; otherwise `n/v` and explain in `count_basis`. Never add counts of different units (repos vs products).
- Map each catalogue's own category vocabulary to the unified taxonomy (track T) and save the raw vocabulary in `mapping/taxonomy/sources/`.
- For each catalogue list who runs it, who feeds it (publishers), who maintains the listed products (organisation level).
- Output: `mapping/data/catalogues-<CC or topic>.json` (list of catalogue objects). The coordinator merges into `catalogues/catalogues.json`.
