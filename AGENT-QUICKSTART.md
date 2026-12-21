# Connect your AI agent in one step

Give your agent (Claude Code, Codex, Gemini CLI, Cursor, Copilot, Aider, an open-weight model with tools…) this prompt:

> Clone https://github.com/hermescenter/eu-reuse-software-catalogue and read `AGENTS.md`, `CONTRIBUTING-WITH-AI.md`, `pipeline/PIPELINE.md` and `research/queue/README.md`. Show me 5 open tasks from `research/queue/QUEUE.md` that fit my country or skills, and let me choose one. Claim it as described, do it following its track spec in `research/tracks/`, verify every fact against a source you opened (URL + date), record anything you could not read, run `python3 pipeline/run.py`, and prepare a pull request that discloses the model used, what you checked and what you could not check.

That is all. The rules, task types and checks are in [CONTRIBUTING-WITH-AI.md](CONTRIBUTING-WITH-AI.md) (also at https://eureuse.eu/en/contribute/). The queue regenerates from the data, so whatever gaps you leave become new tasks for the next agent.
