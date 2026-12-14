#!/usr/bin/env python3
"""Publish the project identity outside the repository from one source, site.json (#17).

Sets, from site.json (`base_url`, `repo`, `telegram_url`) and the texts below:
  * GitHub: repository description, homepage, topics (gh CLI);
  * Telegram bot: name, short description, description (Bot API);
  * Telegram group: description and the pinned welcome message (edited in place, id in site.json `telegram_pinned`).
Run it after any change of address (the .eu domain), name or wording:  python3 tools/publish_identity.py [--dry-run]
Not automatable: the GitHub social preview (Settings → Social preview → upload brand/png/preview-github.png) and
the bot/group pictures if the kit changes (`--photos` re-uploads them from brand/png/).
Secrets: ~/.local/share/eu-reuse-bot/env (TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID), never in git.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = json.loads((ROOT / "site.json").read_text("utf-8"))
ENV = Path.home() / ".local/share/eu-reuse-bot/env"

NAME = SITE["name"]
TEMPORARY = not SITE.get("domain")  # GitHub Pages address until the .eu domain is set
B = ("https://" + SITE["domain"]) if SITE.get("domain") else SITE["base_url"].rstrip("/")
G = SITE["repo"].rstrip("/")
HOST = B.removeprefix("https://")
TMP = " (temporary address; own .eu domain coming)" if TEMPORARY else ""

GITHUB_DESCRIPTION = (f"{NAME}: one index of public-sector reusable and open-source software across EU, national, regional "
                      "and local catalogues, with the rules before procurement per country")
TOPICS = ["open-source", "software-reuse", "public-sector", "europe", "publiccode", "software-catalogue",
          "public-procurement", "open-data", "ai-agents"]
BOT_SHORT = f"Reusable public-sector software across European catalogues · {HOST}"
BOT_LONG = (f"{NAME} — one index of public-sector reusable and open-source software across EU, national, regional and local "
            "catalogues, with the rules before procurement in each country. This bot posts project progress in the community "
            f"group. Site: {B}/{TMP}. Code and data: {G}")
GROUP = (f"Community of the {NAME}: reusable public-sector software across European catalogues + rules before procurement "
         f"per country. Site: {HOST}{TMP}")
WELCOME = f"""🔁 <b>Welcome to the {NAME} community</b>

One index of public-sector reusable and open-source software across EU, national, regional and local catalogues, the bodies that publish and use it, and the rules a public buyer must follow before procuring software in each country.

🌐 <a href="{B}/">Site</a> · 🔎 <a href="{B}/en/software/">Explore software</a> · ⚖️ <a href="{B}/en/legal/">Rules per country</a>
🤝 <a href="{B}/en/join/">Join and badges</a> · 📋 <a href="{B}/en/log/">Activity log</a>
💻 <a href="{G}">Code and data on GitHub</a> · 🤖 <a href="{G}/blob/main/AGENT-QUICKSTART.md">Contribute with your AI agent</a>

The bot posts progress here: relevant news live, a daily summary at 8:30 (CET) and a weekly one on Mondays.""" + (
    " The site is on GitHub Pages for now and will move to its own .eu domain." if TEMPORARY else "")


def env() -> dict:
    out = {}
    for line in ENV.read_text().splitlines():
        if "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1)
            out[k.strip()] = v.strip()
    return out


def tg(method: str, dry: bool, **params) -> None:
    if dry:
        print(f"[dry-run] telegram {method}: {str(params)[:160]}")
        return
    e = env()
    data = urllib.parse.urlencode(params).encode()
    try:
        with urllib.request.urlopen(f"https://api.telegram.org/bot{e['TELEGRAM_BOT_TOKEN']}/{method}", data=data, timeout=30) as r:
            res = json.load(r)
    except urllib.error.HTTPError as err:
        res = json.loads(err.read().decode() or "{}")
        if "not modified" in res.get("description", ""):
            res = {"ok": True, "unchanged": True}
    print(f"telegram {method}: {'unchanged' if res.get('unchanged') else 'ok' if res.get('ok') else res}")


def tg_photo(method: str, path: Path, dry: bool, **fields) -> None:
    args = ["curl", "-s", f"https://api.telegram.org/bot{env().get('TELEGRAM_BOT_TOKEN', '')}/{method}"]
    for k, v in fields.items():
        args += ["-F", f"{k}={v}"]
    if dry:
        print(f"[dry-run] telegram {method} {path.name}")
        return
    print(f"telegram {method}:", subprocess.run(args + ["-F", f"p=@{path}"] if method == "setMyProfilePhoto" else args + ["-F", f"photo=@{path}"],
                                                capture_output=True, text=True).stdout[:80])


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--photos", action="store_true", help="also re-upload bot and group pictures from brand/png/")
    a = ap.parse_args()
    repo = G.removeprefix("https://github.com/")
    cmd = ["gh", "repo", "edit", repo, "--description", GITHUB_DESCRIPTION, "--homepage", B + "/"] + [x for t in TOPICS for x in ("--add-topic", t)]
    print(("[dry-run] " if a.dry_run else "") + "github: description, homepage " + B + "/")
    if not a.dry_run:
        subprocess.run(cmd, check=True)
    e = env() if ENV.exists() else {}
    chat = e.get("TELEGRAM_CHAT_ID")
    tg("setMyName", a.dry_run, name=NAME)
    tg("setMyShortDescription", a.dry_run, short_description=BOT_SHORT[:120])
    tg("setMyDescription", a.dry_run, description=BOT_LONG[:512])
    if chat:
        tg("setChatDescription", a.dry_run, chat_id=chat, description=GROUP[:255])
        if SITE.get("telegram_pinned"):
            tg("editMessageText", a.dry_run, chat_id=chat, message_id=SITE["telegram_pinned"], text=WELCOME, parse_mode="HTML",
               link_preview_options=json.dumps({"is_disabled": True}))
        if a.photos:
            tg_photo("setChatPhoto", ROOT / "brand/png/avatar-channel-640.png", a.dry_run, chat_id=chat)
    if a.photos:
        tg_photo("setMyProfilePhoto", ROOT / "brand/png/avatar-bot-640.png", a.dry_run, photo='{"type":"static","photo":"attach://p"}')
    print("Manual: GitHub Settings → Social preview → upload brand/png/preview-github.png (regenerate it first with brand/generate.py).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
