# Cost-sharing bodies and public in-house IT companies (#30)

**What.** Every body European public administrations use to **share the cost** of IT development, maintenance and infrastructure: consortia, inter-municipal associations, shared-service companies, co-development communities and joint-procurement bodies. It also covers **every public in-house IT company**, including those with a single owner, and the public IT agencies that play the same role. Italy comes first; then all 27 Member States and EU-level bodies.

**Why.** It maps who already pools IT spending. These bodies are the entry points for later push and outreach actions (#27, drafts only, after the maintainers' OK).

## Data

`mapping/data/cost-sharing-bodies.jsonl` holds one record per body. The site publishes it at `/api/cost-sharing.json` and on `/en/stakeholders/` (kind *Cost-sharing body*, with a count per country). Records of tracks E and A that describe the same body are enriched rather than duplicated (`related_ids`).

| Field | Meaning |
|---|---|
| `id` | `csb-<cc>-<slug>` |
| `type` | `cost_sharing_body` (several public bodies own, fund or govern it, or the subtype is one of the five below) · `in_house_it_company` (single public owner) · `public_it_agency` |
| `subtype` | `consortium` · `inter-municipal-association` · `in-house-shared-service-company` · `co-development-community` · `joint-procurement-body` · `single-owner-in-house-company` · `public-it-agency` |
| `public_basis` | why the body counts as public: `MEF census`, `is a public body or publicly owned` (quote), or `jointly owned or governed by several public bodies` (quote) |
| `legal_form` | as written on the body's site (quote checked); `legal_form_declared` as declared to the MEF (Italy) |
| `members` | `count` and `count_source`. For Italy: the holding administrations in the MEF census, with `bodies[]` (name, category, direct share), `kinds`, `public_direct_share_pct`, `control_types`, `source_url`, `source_file` and `date`. Otherwise: the count and named member bodies stated on the site (`count_on_site`, `named_on_site`). Organisations only. |
| `scope` | `development` · `maintenance` · `hosting-infrastructure` · `network-connectivity` · `procurement` · `consulting-training` · `data-services`. Each comes from a quote. |
| `country`, `region` | ISO country (or `EU`); region from the site, or from the MEF census for Italy |
| `website`, `forges`, `reuse_portals` | official site (read); forge accounts linked from it or found by #41 (`forge_discovery.py`, then LLM research confirmed by a second LLM; `forges-found.jsonl`, unioned by `merge_forges.py`) |
| `forges_evidence` | where each forge of #41 was found: page, quote, method, date |
| `software` | software records in `mapping/software/software.jsonl` linked to the body: maintainer entity id, repository owner = the body's forge, maintainer name, or homepage on the body's domain (`matched_by` gives the counts) |
| `evidence[]` | `field`, verbatim `quote`, `url_any_of` (pages read), `date`, `method` |
| `provenance` | lead id, who proposed it, how the site was found and matched, reader model, date |

## Method (no hand edits)

1. **Leads.**
   - `mef_it.py`: the Italian enumeration comes from the MEF census of public holdings (open data, reference year 2023). It keeps active bodies with ATECO 62/63, or an IT name outside education and research, under public control (direct public shares ≥ 50 % or a declared control type).
   - `leads.py`: adds the in-house IT providers and IT/procurement associations already in `mapping/data` (tracks E and A), plus the agent-proposed leads logged in `mapping/data/llm-log/cost-sharing-seed-*.json`, and removes duplicates by domain or name.
2. **Read** (`bodies.py`).
   - A lead without a website gets a web-search lookup by a small model. The site found is accepted only if its home page shows the tax code or most words of the registered name.
   - The URL-review scraper then reads the home page and up to 5 about, members, owners, statute, transparency or legal-notice (Impressum, mentions légales, aviso legal, colofon) pages: robots.txt, ≥ 5 s per host, residential line only when blocked, e-mails and phone numbers masked.
   - An LLM answers only from that material, with a verbatim quote for each fact.
3. **Check in code.**
   - Every quote must occur in the fetched text. A fact without a found quote is dropped.
   - Forge URLs must be among the fetched links.
   - A body is accepted only if two things have found quotes: that it is public, and that it does IT for public administrations. "Public" means a public body, publicly owned, MEF-controlled, or jointly owned or governed by several public bodies. A body that only represents its members (an association or network) is not accepted.
   - A page that is an anti-robot wall (CAPTCHA, Incapsula, Cloudflare) counts as not read. Servers with an incomplete TLS chain are read once more without chain verification, marked `tls-unverified`.
4. **Second pass** (`--ids … --force`): leads where the reader found IT work but no public control, or hit a wall, are read again with the legal-notice pages.
5. **Second-model check** (`crosscheck.py`, track Q): a different model rereads the cached material of a fixed random sample (seed 30, n 40). Agreement is in `crosscheck.json`, and the second model's answers are in `crosscheck-answers.jsonl`.
6. **Export** (`export.py`) writes the dataset, `summary.json` (counts per country, type and status, and cost) and `GAPS.md` (every lead not accepted, with the reason and the URLs tried).

```bash
python3 mapping/cost-sharing/mef_it.py          # Italian leads from the MEF census (downloads the CSV once, ~35 MB, cached outside git)
python3 mapping/cost-sharing/leads.py           # existing + seed leads, duplicates removed
python3 mapping/cost-sharing/bodies.py --country IT --workers 3   # resumable; network + LLM
python3 mapping/cost-sharing/crosscheck.py --n 40 --seed 30   # second model on a sample
python3 mapping/cost-sharing/export.py          # offline, seconds
```

## Limits

- The MEF census lists **direct** holdings declared by administrations. Indirect owners (through a holding company) are not counted as members, and its ATECO division is self-declared. An IT body declared under another division and without an IT name is missed unless another lead finds it.
- Bodies without their own company form are only covered when a lead names them: unions of municipalities with a shared IT office, Italian health-service support agencies, and the many small inter-municipal IT offices. See `GAPS.md` and the issue.
- The reader may misjudge the subtype. Its quotes are stored, so anyone can re-check.
- Second-model leads (the multi-LLM sweep) were not collected in this run. Leads come from the MEF census, tracks E/A and one model, so a body none of them knows is missed.
