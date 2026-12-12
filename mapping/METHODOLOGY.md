# Methodology: mapping public-sector open-source publication in Europe

Goal: for every EU member state, its regions/Länder and its 10 largest cities, find (A) whether the administration publishes open-source software for reuse, and (B) which **in-house / publicly owned IT companies** serve it and whether they publish open source. Output must be repeatable by other people with other LLMs.

## 1. Scope and units
- 27 EU states (+ EU institutions). Per state: national level; regions (NUTS-1/2 equivalents, German Länder, Spanish comunidades autónomas, Italian regioni, Belgian regions/communities, etc.); the **10 largest cities** by population (Eurostat/national statistics; record the source and year).
- Entity record = one administrative body. Findings are about the body, never about individuals. No personal data, no e-mail addresses.

## 2. In-house companies: terms to search per country
Italy *società in house (providing)*; Germany *kommunaler IT-Dienstleister, Anstalt öffentlichen Rechts (AöR), Rechenzentrum, Dataport, ITDZ, AKDB*; France *syndicat mixte numérique, SPL, opérateur public (ex. Mégalis, e-Mage)*; Spain *empresa pública / medio propio (ex. Tragsatec, CTTI, EJIE, Ayuntamiento IT empresas)*; Netherlands *gemeenschappelijke regeling, shared service center (ex. Dimpact, Roxit)*; Nordics *kommunalt IT-bolag, KOMBIT, Kuntaliitto/Vitec*; Poland *spółka komunalna, centra usług wspólnych*; Portugal *empresa municipal, SPMS, AMA, ESPAP*; etc. The agent must extend the term list per language and write the term used into the record.

## 3. Evidence ladder (stop at first confirmed level, record all)
1. Official catalogue / forge listing (code.gouv.fr, Developers Italia, OpenCoDE…): see `catalogues/`.
2. Organisation's GitHub/GitLab/Codeberg/Bitbucket account; confirm ownership by link from the official site (or official site linking to it).
3. Official page stating an open-source policy or publication practice.
4. Third-party evidence (press, OSOR, PSTW, academic): lower confidence.
Each claim stores `evidence_url`, `evidence_type`, `date_consulted`, `confidence` (high = official page or verified account; medium = third party; low = LLM only, unverified).

## 4. Multi-tool search protocol (reproducible)
Run for every entity, with the same query templates (`mapping/queries.md`):
1. Web search (2+ engines/queries, local-language terms).
2. Forge search: GitHub org search, GitLab/Codeberg, `site:` queries.
3. At least **two independent LLMs** queried with the identical prompt (`mapping/prompt-entity.md`), asked for URLs only. Record model name, date, and raw answer in `mapping/data/llm-log/`.
4. **Verification step (mandatory):** every URL an LLM proposes must be opened by a human or a tool. LLM-only claims are `low` and never published as fact. Hallucinated URLs are counted and recorded (quality metric).
5. Disagreement between tools → keep both, flag `conflict`.

## 5. Record schema (`mapping/data/entities.jsonl`, one JSON per line)
`id, country, level (national|region|city|inhouse), name, name_local, population_or_rank, parent_id, website, oss_status (publishes|policy-only|none-found|unknown), forge_urls[], catalogue_refs[], inhouse_operator{name,legal_form,term_local,url,owners[]}, evidence[{url,type,date,confidence}], llm_runs[{model,date,agreed}], notes`.
`none-found` = research gap, **not** proof of absence.

## 6. Quality rules
Cite only opened URLs; record negatives with the queries tried; no vendor endorsement; no legal advice; date every observation; re-run yearly. Reviewers: spot-check ≥10% per country.

## 7. Re-running with other LLMs
Use the prompts in `mapping/prompt-entity.md`; replace the model; append to `llm-log`; run `python3 mapping/summarise.py` to rebuild tables. Differences between models are published, not hidden.

## 8. Resources we could not read (never drop them)
Every URL that fails (HTTP 403/429/5xx, no response, JS-only rendering, login wall, "n/v" counts) is kept, not discarded. `mapping/build_access_index.py` collects them from all data files into `mapping/data/access-failures.jsonl` and `mapping/ACCESS-FAILURES.md`, with the records that depend on each URL, the reason, what we wanted from it, and every access attempt (`mapping/data/access-checks/`).
Retry ladder: (1) datacenter, browser user-agent; (2) residential IP; (3) real browser (headless Chrome, datacenter and residential); (4) Internet Archive copy. Record `access_scope`: `ok`, `datacenter_blocked` (readable only from a residential IP: itself a finding about public-sector accessibility), `blocked_everywhere`. Pace: ≥5 s per host, read-only, no CAPTCHA solving, no login. Open items are handed to a later, slower verification pass.
