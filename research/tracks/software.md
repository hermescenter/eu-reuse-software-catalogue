# Track S — Software identity, duplicates and variants across catalogues

Spec: `mapping/SOFTWARE-IDENTITY.md`. Tasks: harvest each catalogue into `listings-<catalogue>-<date>.jsonl` (full entries, as published), match listings to canonical `software` records with the matching rules, type the relations (`same`, `mirror`, `fork`, `variant`, `distribution`, `deployment`, `successor-of`, `same-name-different-software`) and compute typed differences (`stale`, `conflict`, `enrichment`, `scope`, `error`). Never merge on name alone; record the method and evidence of every link.
