#!/usr/bin/env python3
"""Pinned post and project explainer in the Telegram group, from one source of numbers (numbers/current.json).

UPDATE RULE OF THE PINNED POST (Fabio, 16/12/2026):
  1. The pinned post is ONE message (id in site.json `telegram_pinned`). It is edited in place: never deleted, never re-pinned,
     never replaced by a new pinned message, so members get no extra notification.
  2. Its numbers come only from numbers/current.json, written by scripts/build.py (the same numbers as the home page, the
     social cards and https://eureuse.eu/api/numbers.json). Nobody types numbers by hand.
  3. It is edited when the numbers or the text change, at most once per calendar day (the last state is kept in
     ~/.local/share/eu-reuse-bot/pinned-state.json). --force skips the daily limit, e.g. after a wording change.
  4. It runs every hour in the bot cycle (tools/registro/server.sh ciclo), after `git pull`: a data commit that changes
     the numbers reaches the pinned post within an hour, the next day at the latest.
  5. Wording changes are made here (pinned_text) and reviewed in a pull request like any other change.

The explainer (`--explain`) is a normal post sent once (its id is recorded in the state file so it is never sent twice).

    python3 tools/telegram_pinned.py [--dry-run] [--force]      # update the pinned post if due
    python3 tools/telegram_pinned.py --explain [--dry-run]       # send the explainer once
Secrets: ~/.local/share/eu-reuse-bot/env (TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID), never in git.
"""
from __future__ import annotations

import argparse, hashlib, json, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = json.loads((ROOT / "site.json").read_text("utf-8"))
ENV = Path.home() / ".local/share/eu-reuse-bot/env"
STATE = Path.home() / ".local/share/eu-reuse-bot/pinned-state.json"
B = "https://" + SITE["domain"] if SITE.get("domain") else SITE["base_url"].rstrip("/")
G = SITE["repo"].rstrip("/")
NAME = SITE["name"]


def numbers() -> tuple[dict, str]:
    cur = json.loads((ROOT / "numbers" / "current.json").read_text("utf-8"))
    return cur["numbers"], cur["updated"]


def fmt(n) -> str:
    return f"{n:,}" if isinstance(n, int) else "n/a"


def pinned_text(n: dict, updated: str) -> str:
    d = time.strftime("%d/%m/%Y", time.strptime(updated, "%Y-%m-%d"))
    return f"""🔁 <b>{NAME}</b>

One open index of the software that European public administrations publish and reuse: every catalogue and public forge, the same software matched across them, who publishes it, who reuses it, and the rules a public buyer must follow before buying software in each country.

📊 <b>Today</b> (updated {d})
• <b>{fmt(n.get('software'))}</b> software records
• <b>{fmt(n.get('catalogues'))}</b> catalogues and forges harvested
• <b>{fmt(n.get('countries'))}</b> EU Member States covered
• <b>{fmt(n.get('bodies'))}</b> public bodies and in-house companies
• rules before procurement for <b>{fmt(n.get('legal'))}</b> jurisdictions

🌐 <a href="{B}/">eureuse.eu</a> · 🔎 <a href="{B}/en/software/">Explore software</a> · ♻️ <a href="{B}/en/reuse/">Reuse evidence</a>
⚖️ <a href="{B}/en/legal/">Rules per country</a> · 🩺 <a href="{B}/en/catalogue-health/">Catalogue health</a>
💻 <a href="{G}">Code (AGPL-3.0) and data (CC BY 4.0)</a> · 🤖 <a href="{G}/blob/main/AGENT-QUICKSTART.md">Contribute with your AI agent</a> · 🤝 <a href="{B}/en/join/">Join</a>

The bot posts progress here: news live, a daily summary at 8:30 (CET), a weekly one on Mondays.
<i>Numbers update automatically from the data (<a href="{B}/api/numbers.json">numbers.json</a>).</i>"""


def explainer_text(n: dict, updated: str) -> str:
    return f"""📣 <b>What the {NAME} is, and why</b>

Public administrations in Europe already publish a lot of open-source software, but it is scattered across national, regional and local catalogues and hundreds of forges, each with its own format. A public buyer who wants to check what already exists before buying, as many national laws require, cannot see it all in one place, and the EU-level portal covers only part of it.

<b>What we do</b>
• We harvest every public catalogue and forge we can read, politely and only through open interfaces.
• We match the same software across catalogues, telling apart mirrors, forks and different programs that share a name.
• We record who publishes each program and who reuses it, with the source page and date for every fact.
• We check how easy each catalogue is for machines to reuse, and what it lacks to join a federation.
• We summarise the rules before procurement in each country.

<b>Where we are</b>
<b>{fmt(n.get('software'))}</b> software records from <b>{fmt(n.get('catalogues'))}</b> catalogues and forges in <b>{fmt(n.get('countries'))}</b> Member States.

<b>How</b>
AI agents do the harvesting, reading and matching. Every result must pass checks in code: a quote must be found on the page and a repository must exist. Fields produced by a language model are marked as such, and samples are re-checked by a second model. Everything is open and can be re-run: code under AGPL-3.0, data under CC BY 4.0.

<b>Next</b>
• A replicable dataset with releases and a data dictionary.
• A minimum federation profile (API export, publiccode.yml, DCAT-AP, SPDX licences) and a proposal for how the European portal can federate all these sources.

👉 <a href="{B}/">eureuse.eu</a> · <a href="{G}">GitHub</a> · questions and corrections welcome here."""


def env() -> dict:
    out = {}
    for line in ENV.read_text().splitlines():
        if "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1); out[k.strip()] = v.strip()
    return out


def tg(method: str, **params) -> dict:
    e = env()
    data = urllib.parse.urlencode(params).encode()
    try:
        with urllib.request.urlopen(f"https://api.telegram.org/bot{e['TELEGRAM_BOT_TOKEN']}/{method}", data=data, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as err:
        res = json.loads(err.read().decode() or "{}")
        if "not modified" in res.get("description", ""):
            return {"ok": True, "unchanged": True}
        return res


def main() -> int:
    ap = argparse.ArgumentParser(); ap.add_argument("--dry-run", action="store_true"); ap.add_argument("--force", action="store_true")
    ap.add_argument("--explain", action="store_true")
    a = ap.parse_args()
    n, updated = numbers()
    st = json.loads(STATE.read_text()) if STATE.exists() else {}
    chat = env().get("TELEGRAM_CHAT_ID") if ENV.exists() else None
    today = time.strftime("%Y-%m-%d")
    if a.explain:
        if st.get("explainer_message_id") and not a.force:
            print("explainer already sent:", st["explainer_message_id"]); return 0
        text = explainer_text(n, updated)
        if a.dry_run or not chat: print(text); return 0
        r = tg("sendMessage", chat_id=chat, text=text, parse_mode="HTML")
        if not r.get("ok"): print("send failed:", r); return 1
        st["explainer_message_id"] = r["result"]["message_id"]; st["explainer_sent"] = today
        STATE.write_text(json.dumps(st, indent=1)); print("explainer sent:", st["explainer_message_id"]); return 0
    text = pinned_text(n, updated)
    h = hashlib.sha1(text.encode()).hexdigest()[:12]
    if st.get("pinned_hash") == h:
        print("pinned post up to date"); return 0
    if st.get("pinned_edited") == today and not a.force:
        print("pinned post already edited today; next edit tomorrow"); return 0
    if a.dry_run or not chat: print(text); return 0
    r = tg("editMessageText", chat_id=chat, message_id=SITE["telegram_pinned"], text=text, parse_mode="HTML",
           link_preview_options=json.dumps({"is_disabled": True}))
    if not r.get("ok"): print("edit failed:", r); return 1
    st.update({"pinned_hash": h, "pinned_edited": today, "pinned_numbers": n})
    STATE.write_text(json.dumps(st, indent=1)); print("pinned post updated:", n); return 0


if __name__ == "__main__":
    sys.exit(main())
