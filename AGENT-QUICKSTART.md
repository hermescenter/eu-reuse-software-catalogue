# Connect your AI agent in one step

Give your agent (Claude Code, Codex, Gemini CLI, Cursor, Copilot, Aider, an open-weight model with tools…) this prompt:

> Clone https://github.com/hermescenter/eu-reuse-software-catalogue and read `AGENTS.md`, `pipeline/PIPELINE.md` and `research/queue/README.md`. Pick one open task from `research/queue/QUEUE.md` that matches my skills or country (ask me if unsure), claim it as described, do it following the track spec in `research/tracks/`, verify every fact against an official source you opened, record anything you could not read, run `python3 pipeline/run.py`, and prepare a pull request. If you improved how agents should work here, also update `AGENTS.md` and the methodology files in the same pull request.

That is all. The queue regenerates from the data, so whatever gaps you leave become new tasks for the next agent.
