#!/usr/bin/env python3
"""Machine translation of i18n/en.json into the other 23 EU languages (#23).

Writes i18n/<lang>.json with the same keys plus "_meta" (source hash, model, date, machine_translated: true).
A language is re-translated only when en.json changed. Placeholders like {software} are kept.
Run: python3 scripts/translate_i18n.py [--only it,de] [--force]
"""
import argparse, hashlib, json, os, re, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
I18N = ROOT / "i18n"
MODEL = os.environ.get("TRANSLATE_MODEL", "claude-sonnet-5-5")
CWD = Path.home() / ".cache" / "eu-reuse-claude-cwd"      # empty dir (claude -p in /tmp used GBs of RAM)
LANGS = {"bg": "Bulgarian", "cs": "Czech", "da": "Danish", "de": "German", "el": "Greek", "es": "Spanish", "et": "Estonian",
         "fi": "Finnish", "fr": "French", "ga": "Irish", "hr": "Croatian", "hu": "Hungarian", "it": "Italian", "lt": "Lithuanian",
         "lv": "Latvian", "mt": "Maltese", "nl": "Dutch", "pl": "Polish", "pt": "Portuguese (European)", "ro": "Romanian",
         "sk": "Slovak", "sl": "Slovenian", "sv": "Swedish"}
KEEP = ("EU Reuse Software Catalogue", "Open Source First", "GitHub", "Telegram", "CC BY 4.0", "AGPL-3.0", "EU OSS Catalogue")


def leaves(o, path=()):
    if isinstance(o, dict):
        for k, v in o.items(): yield from leaves(v, path + (k,))
    elif isinstance(o, list):
        for i, v in enumerate(o): yield from leaves(v, path + (i,))
    else:
        yield path, o


def same_shape(a, b):
    return [p for p, _ in leaves(a)] == [p for p, _ in leaves(b)]


def translate(en, lang, name):
    prompt = (f"Translate the values of this JSON object from English into {name} for the website of the EU Reuse Software Catalogue, "
              "an open index of reusable open-source software published by European public administrations. Audience: public officers, "
              "procurement and IT staff. Use the official terminology of public administration in that language, natural and concise. "
              f"Keep unchanged: the keys, placeholders in braces such as {{software}}, numbers, and these names: {', '.join(KEEP)}. "
              "Return ONLY the translated JSON object with exactly the same structure.\n\n" + json.dumps(en, ensure_ascii=False, indent=1))
    CWD.mkdir(parents=True, exist_ok=True)
    for attempt in range(3):
        r = subprocess.run(["claude", "-p", "--output-format", "json", "--model", MODEL, "--tools", ""], input=prompt,
                           capture_output=True, text=True, timeout=900, cwd=CWD)
        try:
            txt = json.loads(r.stdout)["result"]
            out = json.loads(txt[txt.find("{"): txt.rfind("}") + 1])
            phs_ok = all(set(re.findall(r"\{\w+\}", str(v))) == set(re.findall(r"\{\w+\}", str(dict(leaves(en))[p])))
                         for p, v in leaves(out))
            if same_shape(en, out) and phs_ok:
                return out
            print(lang, "shape/placeholder mismatch, retry", flush=True)
        except Exception as ex:
            print(lang, "error", str(ex)[:200], flush=True)
        time.sleep(20)
    raise RuntimeError(f"translation failed for {lang}")


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--only"); ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    en = json.loads((I18N / "en.json").read_text("utf-8"))
    h = hashlib.sha1(json.dumps(en, sort_keys=True).encode()).hexdigest()[:12]
    for lang, name in LANGS.items():
        if a.only and lang not in a.only.split(","): continue
        p = I18N / f"{lang}.json"
        if p.exists() and not a.force and json.loads(p.read_text("utf-8")).get("_meta", {}).get("source_hash") == h:
            continue
        out = translate(en, lang, name)
        out["_meta"] = {"source_hash": h, "model": MODEL, "date": time.strftime("%Y-%m-%d"), "machine_translated": True}
        p.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", "utf-8")
        print(lang, "ok", flush=True)


if __name__ == "__main__":
    sys.exit(main())
