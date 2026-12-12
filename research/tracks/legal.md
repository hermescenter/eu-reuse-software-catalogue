# Track L — Legal research

Scope: rules on pre-market evaluation of software in public procurement (comparative assessment, open-source priority, reuse obligations, exit/lock-in clauses), per jurisdiction (27 EU states, EU institutions, and sub-national rules such as German Länder, Spanish autonomous communities, Italian regions).

- Schema: `research/COUNTRY-SCHEMA.md`; validator: `python3 scripts/check_countries.py`. Prompt: `research/prompts/country-agent.md`.
- Sources: only official legal databases (EUR-Lex, Normattiva, Légifrance, gesetze-im-internet.de, BOE, DRE, e-Sbírka, etc.), quoted with article number, version/date in force and the URL you opened. Case law: court or official database URL.
- Never change the comparison matrix (`i18n/en.json` rows) directly: put proposals in `research/REVIEW-QUEUE.md`. A human lawyer reviews.
- Sub-national rules go into the country file under `instruments` with `level: region|city`.
- Record: legal force (binding law / regulation / guideline / policy), in-force date, repealed or amended status, open questions.
- If an official site blocks you, record the URL in the task output under `unreadable` (it enters `mapping/ACCESS-FAILURES.md`); do not cite a secondary copy as if it were the official text.
