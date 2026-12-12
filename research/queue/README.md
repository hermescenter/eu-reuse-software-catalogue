# How to take a research task (humans and agents)

1. Pick an open task in [QUEUE.md](QUEUE.md) (priority 1 first) or in `tasks.jsonl` (machine-readable).
2. Claim it: add `research/queue/claims/<task-id>.md` in a pull request (or as the first commit of your PR):
   ```
   task: E-PL-cities
   status: claimed        # claimed | done | abandoned
   who: <GitHub handle or agent name>
   model: <LLM/model used, if any>
   started: 2026-12-12
   ```
   One file per claim, so parallel contributors never conflict. Claims older than 14 days without a PR are considered abandoned.
3. Follow the track spec named in the task (`research/tracks/*.md`) and the ground rules in `/AGENTS.md`.
4. Write only the output files the task names (new dated files; never rewrite another contributor's file). Reuse existing record `id`s when you update an entity.
5. Every URL you could not read goes in your output under `unreadable: [{url, reason, wanted}]` or `mapping/<track>/unreadable.json`; never drop it.
6. Run the checks, set `status: done` in your claim file, open the PR. Maintainers merge and re-run `python3 research/queue/build_queue.py` and `python3 mapping/build_access_index.py`; the queue regenerates from the data, so gaps you leave become new tasks automatically.
