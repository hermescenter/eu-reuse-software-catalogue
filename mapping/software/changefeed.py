#!/usr/bin/env python3
"""Change feed of the software index: what changed between two dated versions of the index.

Offline and deterministic. No LLM, no network: every event is a plain comparison of two versions of
``software.jsonl``, ``relations.jsonl``, ``copy-of.jsonl``, ``listings-*.jsonl`` and
``catalogues/catalogues.json`` as stored in git history (read with ``git show``/``git ls-tree``, never
checked out). One version per calendar day (the last commit of that day that touched ``software.jsonl``).

Outputs (``mapping/software/changefeed/``):

* ``changes-<date>.jsonl``  one event per line for the version dated ``<date>`` against the previous one
* ``latest.json``           counts by kind and by source, per date and in total, plus the versions compared
* ``feed.xml``              Atom feed: the latest 200 events, one entry per day and source

Event kinds
    catalogue-new            a catalogue/forge entered the registry (catalogues.json)
    source-first-harvested   first listings of a source appear in the index
    software-new             a software record that did not exist before (none of its listings were known)
    software-removed         a record that is gone and whose listings are gone too
    software-merged          a record whose listings now belong to another, already existing record
    software-reidentified    same listings, new sw_id (the upstream repository was resolved differently)
    software-split           a new record made of listings that belonged to a record that still exists
    source-added             a software is now listed by one more source
    source-removed           a software is no longer listed by a source
    listing-added / -removed one more / one fewer entry of a source already listing that software
    licence-changed, status-changed, name-changed, repo-changed, homepage-changed, archived-changed
                             the canonical record changed (field says which one)
    description-changed, listing-licence-changed, listing-status-changed
                             the entry as published by the source changed
    relation-new / relation-removed / relation-changed
                             typed relation (fork, variant, copy-of, mirror, depends-on, candidate same, ...);
                             changed = same pair with another type or status (e.g. a candidate adjudicated)

"Removed" means "not in this version of the index": it is not proof that the source deleted it.

Usage:
    python3 mapping/software/changefeed.py                # last 5 dated versions (4 comparisons)
    python3 mapping/software/changefeed.py --versions 3
    python3 mapping/software/changefeed.py --worktree-date 2026-12-27   # also compare the uncommitted files

If git history is not available (shallow clone), existing ``changes-*.jsonl`` are kept and only
``latest.json`` and ``feed.xml`` are rebuilt from them.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[2]
SW_DIR = "mapping/software"
OUT = ROOT / SW_DIR / "changefeed"
REPO_WEB = "https://github.com/hermescenter/eu-reuse-software-catalogue"
FEED_EVENTS = 200
TEXT_MAX = 300
METHOD = "git-diff of dated index versions (changefeed.py, no LLM)"

try:
    BASE = json.loads((ROOT / "site.json").read_text(encoding="utf-8"))["base_url"].rstrip("/")
except Exception:  # pragma: no cover - site.json is always there in the repo
    BASE = "https://eureuse.eu"

# order used inside one day (most informative first) and in the Atom entries
KINDS = [
    "catalogue-new", "source-first-harvested",
    "licence-changed", "status-changed", "archived-changed", "name-changed", "repo-changed", "homepage-changed",
    "description-changed", "listing-licence-changed", "listing-status-changed",
    "source-removed", "software-removed", "listing-removed",
    "relation-new", "relation-changed", "relation-removed",
    "software-merged", "software-split", "software-reidentified",
    "source-added", "listing-added", "software-new",
]
KIND_RANK = {k: i for i, k in enumerate(KINDS)}
RECORD_FIELDS = [  # (event kind, event field, key in the reduced record)
    ("licence-changed", "licence_spdx", "licence"),
    ("status-changed", "status", "status"),
    ("archived-changed", "repo_health.archived", "archived"),
    ("name-changed", "canonical_name", "name"),
    ("repo-changed", "upstream_repo", "repo"),
    ("homepage-changed", "homepage", "homepage"),
]


# ---------------------------------------------------------------- git helpers (read-only)
def git(*args: str) -> str:
    return subprocess.run(["git", "-C", str(ROOT), *args], check=True, capture_output=True, text=True).stdout


def git_lines(ref: str | None, path: str):
    """Stream the lines of ``path`` at commit ``ref`` (``None`` = working tree). Missing file -> nothing."""
    if ref is None:
        p = ROOT / path
        if p.exists():
            with p.open(encoding="utf-8") as fh:
                yield from fh
        return
    proc = subprocess.Popen(["git", "-C", str(ROOT), "show", f"{ref}:{path}"], stdout=subprocess.PIPE,
                            stderr=subprocess.DEVNULL, text=True, encoding="utf-8")
    try:
        yield from proc.stdout
    finally:
        proc.stdout.close()
        proc.wait()


def listing_files(ref: str | None) -> list[str]:
    if ref is None:
        return sorted(f"{SW_DIR}/{p.name}" for p in (ROOT / SW_DIR).glob("listings-*.jsonl"))
    names = git("ls-tree", "--name-only", ref, SW_DIR + "/").splitlines()
    return sorted(n for n in names if n.rsplit("/", 1)[-1].startswith("listings-") and n.endswith(".jsonl"))


def versions(n: int) -> list[tuple[str, str]]:
    """[(date, commit)] oldest first: the last commit of each day that touched software.jsonl."""
    try:
        out = git("log", "--format=%H %cs", "--", f"{SW_DIR}/software.jsonl")
    except (subprocess.CalledProcessError, FileNotFoundError):
        return []
    seen: dict[str, str] = {}
    for line in out.splitlines():  # newest first
        commit, date = line.split()
        seen.setdefault(date, commit)
    return sorted(seen.items())[-n:]


# ---------------------------------------------------------------- loading one version (reduced)
def clip(s) -> str | None:
    if s is None:
        return None
    s = " ".join(str(s).split())
    return s if len(s) <= TEXT_MAX else s[: TEXT_MAX - 1] + "…"


def desc_text(d) -> str:
    """Description as listed: a string or a {lang: text} map. English first, then by language code."""
    if not d:
        return ""
    if isinstance(d, str):
        return d
    if isinstance(d, dict):
        keys = sorted(d, key=lambda k: (k != "en", k))
        return " | ".join(f"[{k}] {d[k]}" for k in keys if d[k])
    return json.dumps(d, ensure_ascii=False, sort_keys=True)


def cat_of(listing_id: str | None) -> str | None:
    return listing_id.split(":", 1)[0] if listing_id else None


def load(ref: str | None) -> dict:
    v = {"sw": {}, "l2s": {}, "rel": {}, "lst": {}, "cats": {}, "lst_cats": Counter()}
    for line in git_lines(ref, f"{SW_DIR}/software.jsonl"):
        if not line.strip():
            continue
        r = json.loads(line)
        sid = r["sw_id"]
        lids = r.get("listing_ids") or []
        v["sw"][sid] = {
            "name": r.get("canonical_name"),
            "repo": r.get("upstream_repo"),
            "homepage": r.get("homepage"),
            "licence": sorted(r.get("licence_spdx") or []),
            "status": r.get("status"),
            "archived": (r.get("repo_health") or {}).get("archived"),
            "catalogues": frozenset(r.get("catalogues") or []),
            "primary": cat_of(r.get("primary_listing_id")) or (sorted(r.get("catalogues") or [None])[0]),
            "listings": tuple(lids),
        }
        for lid in lids:
            v["l2s"][lid] = sid
    for fname in ("relations.jsonl", "copy-of.jsonl"):
        for line in git_lines(ref, f"{SW_DIR}/{fname}"):
            if not line.strip():
                continue
            r = json.loads(line)
            frm, typ = r.get("from") or "", r.get("type")
            if not frm.startswith("sw-") and typ == "same":
                continue  # listing -> record membership: reported as source-added / listing-added
            key = (frm, r.get("to") or "", typ, r.get("listing_id") or "")
            v["rel"][key] = (r.get("evidence_url"), r.get("status"), r.get("method"))
    for path in listing_files(ref):
        for line in git_lines(ref, path):
            if not line.strip():
                continue
            r = json.loads(line)
            lid = r.get("listing_id")
            if not lid:
                continue
            d = desc_text(r.get("description_as_listed"))
            v["lst"][lid] = (
                hashlib.sha1(d.encode("utf-8")).hexdigest()[:16],
                clip(d) or None,
                r.get("licence_as_listed"),
                r.get("status_as_listed"),
                r.get("catalogue_entry_url") or r.get("repo_url"),
            )
            v["lst_cats"][r.get("catalogue_id") or cat_of(lid)] += 1
    try:
        cj = json.loads("".join(git_lines(ref, "catalogues/catalogues.json")) or "{}")
        for c in cj.get("catalogues", []):
            v["cats"][c["id"]] = (c.get("name"), c.get("url"))
    except json.JSONDecodeError:
        pass
    return v


# ---------------------------------------------------------------- comparison
def page(sw_id: str | None) -> str | None:
    return f"{BASE}/en/software/#sw={sw_id}" if sw_id else None


def compare(old: dict, new: dict, date: str, since: str) -> list[dict]:
    ev: list[dict] = []

    def add(kind, sw_id, source, field=None, before=None, after=None, evidence=None, name=None):
        if name is None and sw_id:
            rec = new["sw"].get(sw_id) or old["sw"].get(sw_id)
            name = rec["name"] if rec else None
        ev.append({"date": date, "since": since, "kind": kind, "sw_id": sw_id, "name": name, "source": source,
                   "field": field, "before": before, "after": after, "evidence_url": evidence,
                   "page_url": page(sw_id) if sw_id in new["sw"] else None})

    def entry_url(v, rec, cat):
        for lid in rec["listings"]:
            if cat_of(lid) == cat and lid in v["lst"] and v["lst"][lid][4]:
                return v["lst"][lid][4]
        return rec["repo"] or rec["homepage"]

    # catalogues and sources
    for cid in sorted(set(new["cats"]) - set(old["cats"])):
        if old["cats"]:
            add("catalogue-new", None, cid, "catalogue", None, new["cats"][cid][0], new["cats"][cid][1], name=new["cats"][cid][0])
    for cid in sorted(set(new["lst_cats"]) - set(old["lst_cats"])):
        nm, url = new["cats"].get(cid, (None, None))
        add("source-first-harvested", None, cid, "listings", 0, new["lst_cats"][cid], url, name=nm)

    # records that disappeared
    for sid in sorted(set(old["sw"]) - set(new["sw"])):
        o = old["sw"][sid]
        targets = sorted({new["l2s"][l] for l in o["listings"] if l in new["l2s"]})
        if not targets:
            add("software-removed", sid, o["primary"], "sw_id", sid, None, o["repo"] or o["homepage"])
        else:
            kind = "software-merged" if any(t in old["sw"] for t in targets) else "software-reidentified"
            t = targets[0]
            add(kind, t, new["sw"][t]["primary"], "sw_id", sid, t if len(targets) == 1 else targets,
                new["sw"][t]["repo"] or new["sw"][t]["homepage"])

    # records that appeared
    for sid in sorted(set(new["sw"]) - set(old["sw"])):
        n = new["sw"][sid]
        origins = sorted({old["l2s"][l] for l in n["listings"] if l in old["l2s"]})
        if not origins:
            add("software-new", sid, n["primary"], "sw_id", None, sid, entry_url(new, n, n["primary"]))
        elif any(o in new["sw"] for o in origins):
            add("software-split", sid, n["primary"], "sw_id", origins[0] if len(origins) == 1 else origins, sid,
                n["repo"] or n["homepage"])
        # else: reported above as software-reidentified

    # records in both versions
    for sid in sorted(set(new["sw"]) & set(old["sw"])):
        o, n = old["sw"][sid], new["sw"][sid]
        for cat in sorted(n["catalogues"] - o["catalogues"]):
            add("source-added", sid, cat, "catalogues", None, cat, entry_url(new, n, cat))
        for cat in sorted(o["catalogues"] - n["catalogues"]):
            add("source-removed", sid, cat, "catalogues", cat, None, entry_url(old, o, cat))
        for kind, field, key in RECORD_FIELDS:
            if o[key] != n[key]:
                add(kind, sid, n["primary"], field, o[key], n[key], n["repo"] or n["homepage"])
        ol, nl = set(o["listings"]), set(n["listings"])
        for lid in sorted(nl - ol):
            if cat_of(lid) in o["catalogues"]:
                add("listing-added", sid, cat_of(lid), "listing_ids", None, lid, (new["lst"].get(lid) or [None] * 5)[4])
        for lid in sorted(ol - nl):
            if cat_of(lid) in n["catalogues"] and lid not in new["l2s"]:
                add("listing-removed", sid, cat_of(lid), "listing_ids", lid, None, (old["lst"].get(lid) or [None] * 5)[4])

    # entries as published by the source
    for lid in sorted(set(new["lst"]) & set(old["lst"])):
        o, n = old["lst"][lid], new["lst"][lid]
        sid = new["l2s"].get(lid)
        if o[0] != n[0]:
            add("description-changed", sid, cat_of(lid), "description_as_listed", o[1], n[1], n[4])
        if o[2] != n[2]:
            add("listing-licence-changed", sid, cat_of(lid), "licence_as_listed", clip(o[2]), clip(n[2]), n[4])
        if o[3] != n[3]:
            add("listing-status-changed", sid, cat_of(lid), "status_as_listed", clip(o[3]), clip(n[3]), n[4])

    # relations
    def rel_source(v, frm, lid):
        if lid:
            return cat_of(lid)
        if frm.startswith("sw-"):
            return (v["sw"].get(frm) or {}).get("primary")
        return cat_of(frm)

    def rel_sw(frm, to):
        return frm if frm.startswith("sw-") else to

    def rel_val(frm, to, status, lid):
        return {"from": frm, "to": to, "status": status, **({"listing_id": lid} if lid else {})}

    added, gone = set(new["rel"]) - set(old["rel"]), set(old["rel"]) - set(new["rel"])
    # same pair, one type replaced by another (e.g. candidate "same" adjudicated as "same-name-different-software")
    pa, pg = defaultdict(list), defaultdict(list)
    for k in added:
        pa[(k[0], k[1], k[3])].append(k)
    for k in gone:
        pg[(k[0], k[1], k[3])].append(k)
    for pair in sorted(set(pa) & set(pg)):
        if len(pa[pair]) == 1 and len(pg[pair]) == 1:
            kn, ko = pa[pair][0], pg[pair][0]
            frm, to, _, lid = kn
            add("relation-changed", rel_sw(frm, to), rel_source(new, frm, lid), "type",
                {**rel_val(frm, to, old["rel"][ko][1], lid), "type": ko[2]},
                {**rel_val(frm, to, new["rel"][kn][1], lid), "type": kn[2]}, new["rel"][kn][0])
            added.discard(kn)
            gone.discard(ko)
    for key in sorted(added):
        frm, to, typ, lid = key
        evd, status, _ = new["rel"][key]
        add("relation-new", rel_sw(frm, to), rel_source(new, frm, lid), typ, None, rel_val(frm, to, status, lid), evd)
    for key in sorted(gone):
        frm, to, typ, lid = key
        evd, status, _ = old["rel"][key]
        add("relation-removed", rel_sw(frm, to), rel_source(old, frm, lid), typ, rel_val(frm, to, status, lid), None, evd)
    for key in sorted(set(new["rel"]) & set(old["rel"])):
        if old["rel"][key][1] != new["rel"][key][1]:
            frm, to, typ, lid = key
            add("relation-changed", rel_sw(frm, to), rel_source(new, frm, lid), "status",
                {**rel_val(frm, to, old["rel"][key][1], lid), "type": typ},
                {**rel_val(frm, to, new["rel"][key][1], lid), "type": typ}, new["rel"][key][0])

    ev.sort(key=sort_key)
    return ev


def sort_key(e: dict):
    return (KIND_RANK.get(e["kind"], 99), e["source"] or "", e["sw_id"] or "", e["field"] or "",
            json.dumps(e["before"], ensure_ascii=False, sort_keys=True), json.dumps(e["after"], ensure_ascii=False, sort_keys=True))


# ---------------------------------------------------------------- outputs
def read_changes() -> dict[str, list[dict]]:
    out = {}
    for p in sorted(OUT.glob("changes-*.jsonl")):
        with p.open(encoding="utf-8") as fh:
            out[p.stem[len("changes-"):]] = [json.loads(l) for l in fh if l.strip()]
    return out


def write_latest(changes: dict[str, list[dict]], vers: list[dict]) -> dict:
    prev = {}
    try:
        prev = json.loads((OUT / "latest.json").read_text(encoding="utf-8"))
    except Exception:
        pass
    known = {v["date"]: v for v in prev.get("versions", [])}
    known.update({v["date"]: v for v in vers})
    total_kind, total_source = Counter(), Counter()
    per_date = []
    for date in sorted(changes, reverse=True):
        evs = changes[date]
        bk, bs = Counter(e["kind"] for e in evs), Counter(e["source"] or "index" for e in evs)
        bks: dict[str, Counter] = defaultdict(Counter)
        for e in evs:
            bks[e["source"] or "index"][e["kind"]] += 1
        total_kind.update(bk)
        total_source.update(bs)
        per_date.append({
            "date": date, "since": evs[0]["since"] if evs else known.get(date, {}).get("since"),
            "events": len(evs), "file": f"changes-{date}.jsonl",
            "by_kind": {k: bk[k] for k in KINDS if bk[k]},
            "by_source": dict(sorted(bs.items(), key=lambda kv: (-kv[1], kv[0]))),
            "by_source_kind": {s: {k: c[k] for k in KINDS if c[k]} for s, c in sorted(bks.items())},
        })
    latest = {
        "updated": max(changes) if changes else None,
        "method": METHOD,
        "note": "Events compare two dated versions of the index. 'removed' means not in this version of the index, "
                "not proof that the source deleted it. software-merged/-split/-reidentified are changes of our "
                "matching, not of the sources.",
        "kinds": KINDS,
        "events": sum(len(e) for e in changes.values()),
        "by_kind": {k: total_kind[k] for k in KINDS if total_kind[k]},
        "by_source": dict(sorted(total_source.items(), key=lambda kv: (-kv[1], kv[0]))),
        "dates": per_date,
        "versions": [known[d] for d in sorted(known)],
        "feed": f"{BASE}/api/changes/feed.xml",
    }
    (OUT / "latest.json").write_text(json.dumps(latest, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return latest


def pick_feed_events(changes: dict[str, list[dict]]) -> list[tuple[str, str, list[dict], Counter]]:
    """Latest FEED_EVENTS events as [(date, source, events, full counts of the group)].
    Inside a day the events are taken round-robin across sources (each in kind order), so one large
    harvest does not push every other source out of the feed."""
    groups, left = [], FEED_EVENTS
    for date in sorted(changes, reverse=True):
        if left <= 0:
            break
        by_src: dict[str, list[dict]] = defaultdict(list)
        for e in changes[date]:  # already in kind order
            by_src[e["source"] or "index"].append(e)
        srcs = sorted(by_src, key=lambda s: (KIND_RANK.get(by_src[s][0]["kind"], 99), s))
        taken = {s: 0 for s in srcs}
        progress = True
        while left > 0 and progress:
            progress = False
            for s in srcs:
                if left > 0 and taken[s] < len(by_src[s]):
                    taken[s] += 1
                    left -= 1
                    progress = True
        for s in srcs:
            if taken[s]:
                groups.append((date, s, by_src[s][: taken[s]], Counter(e["kind"] for e in by_src[s])))
    return groups


def short(v) -> str:
    if v is None:
        return "–"
    if isinstance(v, dict) and "from" in v and "to" in v:
        return f"{v['from']} → {v['to']}"
    if isinstance(v, (list, dict)):
        v = json.dumps(v, ensure_ascii=False, sort_keys=True)
    return clip(v) or "–"


def write_feed(changes: dict[str, list[dict]]) -> int:
    groups = pick_feed_events(changes)
    updated = (max(changes) if changes else "1970-01-01") + "T00:00:00Z"
    x = ['<?xml version="1.0" encoding="utf-8"?>',
         '<feed xmlns="http://www.w3.org/2005/Atom">',
         "  <title>EU Reuse Software Catalogue: changes in the index</title>",
         "  <subtitle>New software, software no longer listed by a source, changed licence, description or status, "
         "new relations and new catalogues, between two versions of the index. Machine-made by comparison, no LLM.</subtitle>",
         f'  <link rel="self" type="application/atom+xml" href="{BASE}/api/changes/feed.xml"/>',
         f'  <link rel="alternate" type="application/json" href="{BASE}/api/changes/latest.json"/>',
         f'  <link rel="alternate" type="text/html" href="{BASE}/en/software/"/>',
         f"  <id>{BASE}/api/changes/feed.xml</id>",
         f"  <updated>{updated}</updated>",
         "  <author><name>EU Reuse Software Catalogue</name></author>"]
    n = 0
    for date, src, evs, counts in groups:
        total = sum(counts.values())
        summary = ", ".join(f"{counts[k]} {k}" for k in KINDS if counts[k])
        items = []
        for e in evs:
            n += 1
            label = escape(e["name"] or e["sw_id"] or src)
            link = e["page_url"] or e["evidence_url"]
            head = f'<a href="{escape(link, {chr(34): "&quot;"})}">{label}</a>' if link else label
            detail = e["kind"] + (f" ({escape(e['field'])})" if e["kind"].startswith("relation") and e["field"] else "")
            if e["kind"] not in ("software-new", "source-added", "listing-added"):
                detail += f": {escape(short(e['before']))} → {escape(short(e['after']))}"
            items.append(f"<li>{head}: {detail}</li>")
        more = f"<p>Showing {len(evs)} of {total} events. All events: " \
               f'<a href="{BASE}/api/changes/changes-{date}.jsonl">changes-{date}.jsonl</a></p>'
        html = f"<p>{escape(summary)}</p><ul>{''.join(items)}</ul>{more}"
        x += ["  <entry>",
              f"    <title>{escape(src)}: {total} change{'s' if total != 1 else ''} on {date}</title>",
              f"    <id>{BASE}/api/changes/{date}/{escape(src)}</id>",
              f"    <updated>{date}T00:00:00Z</updated>",
              f'    <link rel="alternate" type="application/x-ndjson" href="{BASE}/api/changes/changes-{date}.jsonl"/>',
              f'    <category term="{escape(src)}"/>',
              f"    <summary>{escape(summary)}</summary>",
              f'    <content type="html">{escape(html)}</content>',
              "  </entry>"]
    x.append("</feed>")
    (OUT / "feed.xml").write_text("\n".join(x) + "\n", encoding="utf-8")
    return n


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--versions", type=int, default=5, help="dated versions to compare (default 5 = 4 comparisons)")
    ap.add_argument("--worktree-date", help="also compare the uncommitted working tree, as the version of this date")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)

    vs: list[tuple[str, str | None]] = list(versions(a.versions))
    if a.worktree_date:
        vs = [v for v in vs if v[0] < a.worktree_date] + [(a.worktree_date, None)]
    meta = []
    if len(vs) < 2:
        print("changefeed: fewer than 2 versions in git history (shallow clone?): keeping existing changes files", file=sys.stderr)
    else:
        prev_date, prev_ref = vs[0]
        prev = load(prev_ref)
        meta.append({"date": prev_date, "since": None, "commit": prev_ref[:12] if prev_ref else "worktree",
                     "software": len(prev["sw"]), "listings": len(prev["lst"]), "role": "baseline"})
        for date, ref in vs[1:]:
            cur = load(ref)
            evs = compare(prev, cur, date, prev_date)
            with (OUT / f"changes-{date}.jsonl").open("w", encoding="utf-8") as fh:
                for e in evs:
                    fh.write(json.dumps(e, ensure_ascii=False) + "\n")
            meta.append({"date": date, "since": prev_date, "commit": ref[:12] if ref else "worktree",
                         "commit_url": f"{REPO_WEB}/commit/{ref}" if ref else None,
                         "software": len(cur["sw"]), "listings": len(cur["lst"]), "events": len(evs)})
            print(f"changefeed: {prev_date} -> {date}: {len(evs)} events")
            prev, prev_date = cur, date
    changes = read_changes()
    latest = write_latest(changes, meta)
    n = write_feed(changes)
    print(f"changefeed: {latest['events']} events in {len(changes)} files; feed.xml with {n} events")
    return 0


if __name__ == "__main__":
    sys.exit(main())
