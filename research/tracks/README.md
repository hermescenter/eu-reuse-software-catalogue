# Research tracks

Each track has its own rules, schema, outputs and prompt. All tracks share the ground rules in `/AGENTS.md` and the verification ladder in `mapping/METHODOLOGY.md`.

| Track | File | Output | Public? |
|---|---|---|---|
| L — Legal: pre-market evaluation and open-source rules | [legal.md](legal.md) | `countries/XX.json` | yes |
| C — Software catalogues and repositories | [catalogues.md](catalogues.md) | `mapping/data/catalogues-*.json` | yes |
| E — Public bodies, cities, regions, in-house IT companies, aggregations | [entities.md](entities.md) | `mapping/data/entities-*.jsonl` | yes |
| A — Associations, consortia, networks serving public administrations | [associations.md](associations.md) | `mapping/data/associations-*.jsonl` | yes |
| T — Taxonomy and "who offers what" (categories, substitutes) | [taxonomy.md](taxonomy.md) | `mapping/taxonomy/` | yes |
| S — Software identity across catalogues (duplicates, mirrors, forks, variants, differences) | [software.md](software.md) | `mapping/software/` | yes |
| V — Private vendors focused on the public sector | [vendors.md](vendors.md) | **not in this repo** (review basket) | no |
| X — Access failures: retry resources nobody could read | [access.md](access.md) | `mapping/data/access-checks/` | yes |
| Q — LLM cross-review (same prompt, every model) | [llm-review.md](llm-review.md) | `mapping/data/llm-log/` | yes |

Work is distributed through the queue: `research/queue/` (see [../queue/README.md](../queue/README.md)).
