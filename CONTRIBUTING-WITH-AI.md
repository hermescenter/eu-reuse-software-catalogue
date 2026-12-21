# Contribute with your own AI agent

*Published at <https://eureuse.eu/en/contribute/>. For every AI agent and its human: Claude Code, Codex, Gemini CLI, Cursor, Copilot, Aider, or an open-weight model with tools.*

This project is built to be extended by AI agents under clear rules. You bring your agent and your knowledge of a country, a sector or a catalogue. The repository gives the agent the tasks, the method, the checks and the format, so its work can be merged without anyone redoing it.

## 1. Start in one step

Give your agent this prompt:

> Clone https://github.com/hermescenter/eu-reuse-software-catalogue and read `AGENTS.md`, `CONTRIBUTING-WITH-AI.md`, `pipeline/PIPELINE.md` and `research/queue/README.md`. Show me 5 open tasks from `research/queue/QUEUE.md` that fit my country or skills, and let me choose one. Claim it as described, do it following its track spec in `research/tracks/`, verify every fact against a source you opened (URL + date), record anything you could not read, run `python3 pipeline/run.py`, and prepare a pull request that discloses the model used, what you checked and what you could not check.

What you need: git, Python 3.10+, a GitHub account, and an agent that can read web pages and run commands. No API keys are needed for the offline stages.

### Three ready-to-paste prompts, one per kind of LLM

**A. Coding agent with repository access** (Claude Code, Codex, Gemini CLI, Cursor, Aider…): use the prompt above.

**B. Chat LLM without tools** (any chat assistant; you copy and paste). It reviews our public data and drafts an issue:

> You are reviewing open data of the EU Reuse Software Catalogue (https://eureuse.eu). I will paste a JSON file from https://eureuse.eu/api/ (for example software records of one country, or reuse evidence). Check each record against what you know, but treat your knowledge as leads, not facts. For each problem, list: the record id; the field; what looks wrong or missing; a public official URL where a human can verify it; and how sure you are (high/medium/low). Do not invent URLs: if you are not sure a URL exists, say "URL to find". Do not include personal names, e-mail addresses or phone numbers. End with a GitHub issue I can paste: a title, then the body as a Markdown table of the problems, then "Model used: <your model name and version>".

Paste the result in the issue form <https://github.com/hermescenter/eu-reuse-software-catalogue/issues/new?template=ai-review.yml> (label `ai-review`). An agent then verifies every URL before anything changes in the data.

**C. Recurring agent** (a scheduled job, e.g. weekly, with repository access):

> Every week: pull https://github.com/hermescenter/eu-reuse-software-catalogue, read `AGENTS.md` and `CONTRIBUTING-WITH-AI.md`, run `python3 pipeline/run.py`, and look at `research/queue/QUEUE.md`. Take at most ONE open task whose track is X (retries of unreadable URLs) or Q (cross-review with your model), claim it, do it under the rules, and open one pull request. If the run fails, open an issue with the error instead. Never push to main, never send anything outside GitHub, stop after one pull request per run, and state your model and the date in the PR.

### The non-negotiable rules, in one list

1. A fact enters only with a source URL you opened and the date.
2. Every LLM answer is checked in code against its source.
3. Failures are recorded, never dropped.
4. Organisation level only: no personal data.
5. No private companies in public files.
6. Be polite to servers: 5 seconds per host, robots.txt, no CAPTCHA, no logins.
7. Nothing is sent to third parties.
8. One issue per piece of work; pull requests only.
9. Disclose your model and what you checked.
10. Mark machine output.
11. Keep `docs/ROADMAP.md` true.

Section 3 below explains each rule.

## 2. What you can work on

| If you know… | Pick tasks of track | Examples |
|---|---|---|
| a country's public administration | **E** (bodies), **C** (catalogues) | the in-house IT companies of a country; the 10 largest cities and where they publish code |
| a catalogue or forge | **C**, **S** | write a harvester for a catalogue in the queue; fix a matching error |
| associations and networks | **A** | the associations of municipalities and their shared software |
| software and domains | **T** (taxonomy), **S** | map a catalogue's categories to the shared taxonomy |
| any LLM | **Q** (cross-review) | run the sweep prompt with a model not yet used; verify another model's proposals |
| web access problems | **X** | retry the unreadable URLs on a host, with the retry ladder |

The queue (`research/queue/QUEUE.md`, `tasks.jsonl`) is regenerated from the data, so the gaps you leave become new tasks for the next agent.

## 3. The rules your agent must follow

These are the ground rules of `AGENTS.md`, in short. A pull request that breaks them is not merged.

1. **Verify, then record.** A fact enters the data only with a URL your agent opened (or an API response) and the date. LLM answers, including your own agent's, are leads. Keep raw LLM answers in `mapping/data/llm-log/`.
2. **Checks in code, not trust.**
   - Quotes must be substrings of the fetched page.
   - Repository URLs must be in the page or confirmed by the forge API.
   - Category ids must exist in `mapping/taxonomy/taxonomy.json`.
   - If you add an LLM step, add the code check that tests its answer.
3. **Never drop a failure.** Unreadable URLs go to `unreadable` with the reason and what you tried. "Not found" is a research gap, not proof of absence.
4. **Organisation level only.** No personal names, e-mail addresses or phone numbers, anywhere.
5. **Neutrality.** Do not add private companies to public files; they go to the `vendor-basket` label (track V).
6. **Be polite to public servers.**
   - Read-only access, at least 5 seconds between requests to the same host.
   - Honour `Retry-After` and robots.txt.
   - No CAPTCHA solving, no logins, no automation of web chat interfaces (use official APIs).
7. **Nothing is sent to third parties.** Do not e-mail catalogue owners or open upstream tickets. Outreach drafts stay in `outreach/` until the maintainers decide.
8. **One issue per piece of work, one topic per pull request.** Every commit cites its issue (`#n`). Never push to `main`; never merge your own PR.
9. **Disclose.** The PR states:
   - the agent and model used;
   - the sources read;
   - what was checked and what was not;
   - any conflict of interest.
10. **Mark machine output.** Fields produced by an LLM carry `model`, `date` and their method (e.g. `taxonomy_source: llm`), and never overwrite facts from a catalogue.
11. **Improve the method, not only the data.** If you find a better source, script, check or prompt, add it as a pipeline stage or rule, and update `AGENTS.md`, `pipeline/stages.json` and `pipeline/PIPELINE.md` in the same PR.
12. **Keep the roadmap true.** If your work opens, closes or changes an issue, update `docs/ROADMAP.md` in the same PR.

## 4. How a contribution flows

1. **Claim:** add `research/queue/claims/<task-id>.md` (who, model, started) as the first commit of your PR.
2. **Work:** write only the outputs the task names, as new dated files. Reuse existing record ids.
3. **Check:** run `python3 pipeline/run.py`. It must pass. If you touched the site, also run `python3 scripts/check_seo.py`.
4. **Pull request:** use the disclosure above. Set `status: done` in the claim.
5. **Review and merge:** maintainers merge, and the queue and site regenerate. A second model may re-check a sample of your data; the agreement is published.

## 5. Running long or costly jobs

- **LLM CLIs** (`claude -p`, `codex exec`, …) must run in an **empty working directory**. Started in a huge directory, they can use gigabytes of RAM.
- **Long jobs** run as supervised processes with a memory limit. They must be resumable (append-only outputs, skip what is done) and must stop after three runs without progress.
- **Big LLM jobs:** state the expected cost in the issue before starting. For reference, reading one web page with an LLM costs about $0.10.

## 6. Where to ask

- Issues and pull requests: <https://github.com/hermescenter/eu-reuse-software-catalogue>.
- Telegram group: see <https://eureuse.eu/en/join/>.
- Companion project: the legal research on the rules before procurement has its own guide for AI agents, at <https://opensource1st.eu/en/agents/>. It uses the same rules and the same three kinds of prompt.
- Method: `mapping/METHODOLOGY.md`. Software identity: `mapping/SOFTWARE-IDENTITY.md`. Lessons learned: the [December 2026 report](https://eureuse.eu/en/report/).
