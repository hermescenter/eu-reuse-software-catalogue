"""Build the research work queue from the current state of the data.
Writes research/queue/tasks.jsonl and research/queue/QUEUE.md. Re-run after every merge:
    python3 research/queue/build_queue.py
A task is claimed by adding research/queue/claims/<task-id>.md (one file per claim, no merge conflicts)
and done when its output is merged and the claim file says `status: done`."""
import collections, glob, json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
D = ROOT / "mapping" / "data"
EU27 = "AT BE BG CY CZ DE DK EE ES FI FR GR HR HU IE IT LT LU LV MT NL PL PT RO SE SI SK".split()
LLMS = ["chatgpt", "gemini", "deepseek", "mistral", "claude", "qwen", "kimi", "perplexity", "copilot", "grok", "llama"]

def jl(pattern):
    out = []
    for f in glob.glob(str(D / pattern)):
        out += [json.loads(l) for l in open(f, encoding="utf-8") if l.strip()]
    return out

ents = jl("entities-*.jsonl") + jl("deep-*.jsonl")
assoc = jl("associations-*.jsonl")
cats = json.loads((ROOT / "catalogues" / "catalogues.json").read_text("utf-8"))["catalogues"]
for f in glob.glob(str(D / "deep-catalogues-*.json")):
    d = json.loads(open(f, encoding="utf-8").read())
    cats += d if isinstance(d, list) else d.get("catalogues", [])
llm_done = collections.defaultdict(set)
for f in glob.glob(str(D / "llm-log" / "**" / "*"), recursive=True):
    name = Path(f).name.lower()
    m = re.search(r"(" + "|".join(LLMS) + r")", name)
    c = re.search(r"[-_]([A-Z]{2})[-_.]", Path(f).name)
    if m and c:
        llm_done[c.group(1)].add(m.group(1))
countries_json = {p.stem for p in (ROOT / "countries").glob("*.json")}
access = [json.loads(l) for l in open(D / "access-failures.jsonl", encoding="utf-8")] if (D / "access-failures.jsonl").exists() else []

def stats(cc):
    e = [x for x in ents if x.get("country") == cc]
    lv = collections.Counter(x.get("level") for x in e)
    gaps = sum(1 for x in e if x.get("oss_status") in ("none-found", "unknown", "candidate", "unverified-claim"))
    return e, lv, gaps

tasks = []
def T(tid, track, cc, title, why, prio, outputs):
    tasks.append({"id": tid, "track": track, "country": cc, "title": title, "why": why, "priority": prio,
                  "spec": f"research/tracks/{ {'L':'legal','C':'catalogues','E':'entities','A':'associations','T':'taxonomy','X':'access','Q':'llm-review','S':'software'}[track] }.md", "outputs": outputs})

for cc in EU27 + ["EU"]:
    e, lv, gaps = stats(cc)
    a = [x for x in assoc if x.get("country") == cc]
    acats = collections.Counter(x.get("category") for x in a)
    c = [x for x in cats if x.get("country") == cc]
    unverified_counts = sum(1 for x in c if str(x.get("count")) in ("n/v", "None", ""))
    if cc != "EU":
        T(f"E-{cc}-regions", "E", cc, f"{cc}: every region/Land/county — OSS publication, policy, in-house provider",
          f"{lv.get('region',0)} region records so far", 1 if lv.get("region", 0) < 5 else 3, [f"mapping/data/entities-{cc}-<date>.jsonl"])
        T(f"E-{cc}-cities", "E", cc, f"{cc}: 10 largest cities (official statistics) — forge, catalogue, initiatives, municipal IT company",
          f"{lv.get('city',0)} city records so far", 1 if lv.get("city", 0) < 10 else 3, [f"mapping/data/entities-{cc}-<date>.jsonl"])
        T(f"E-{cc}-inhouse", "E", cc, f"{cc}: complete list of publicly owned IT providers and aggregations (legal form, owners, local term, OSS)",
          f"{lv.get('inhouse',0)} in-house records; {gaps} records with gaps", 1 if lv.get("inhouse", 0) < 10 else 2, [f"mapping/data/entities-{cc}-<date>.jsonl"])
        if gaps:
            T(f"E-{cc}-gaps", "E", cc, f"{cc}: resolve {gaps} records marked none-found/unknown/candidate", "research gaps are not proof of absence", 2, [f"mapping/data/entities-{cc}-<date>.jsonl"])
    missing = [k for k in "abcdef" if not any(str(x).startswith(k) for x in acats)]
    T(f"A-{cc}", "A", cc, f"{cc}: associations serving public administrations" + (f" (missing categories: {', '.join(missing)})" if missing else " (deepen)"),
      f"{len(a)} records", 1 if missing else 3, [f"mapping/data/associations-{cc}-<date>.jsonl"])
    T(f"C-{cc}", "C", cc, f"{cc}: catalogues and repositories at every level" + (f"; count {unverified_counts} unverified" if unverified_counts else ""),
      f"{len(c)} catalogues known", 1 if not c else 2, [f"mapping/data/catalogues-{cc}.json"])
    T(f"T-{cc}-offers", "T", cc, f"{cc}: fill offers[] (category × role) for in-house companies, consortia and associations", "needed to map who maintains/deploys what", 2, ["mapping/taxonomy/offers.jsonl"])
    for m in LLMS:
        if m not in llm_done.get(cc, set()):
            T(f"Q-{cc}-{m}", "Q", cc, f"{cc}: run the sweep prompt on {m} and verify its proposals", "every dataset must pass every LLM", 3, [f"mapping/data/llm-log/sweep-{m}-{cc}.json"])

for c in sorted({x.get("id") for x in cats if x.get("id")}):
    T(f"S-harvest-{c}", "S", None, f"Harvest all entries of catalogue `{c}` into mapping/software/listings-{c}-<date>.jsonl", "needed to detect duplicates, mirrors, variants and differences", 2, [f"mapping/software/listings-{c}-<date>.jsonl"])
T("P-taxonomy-paths", "S", None, "Parametrise taxonomy scripts (remove working-dir paths) so taxonomy-build/offers run from pipeline/run.py", "pipeline reproducibility", 1, ["mapping/taxonomy/scripts/*.py", "pipeline/stages.json"])
T("S-match", "S", None, "Match listings across catalogues into canonical software records, type relations and differences", "see mapping/SOFTWARE-IDENTITY.md", 1, ["mapping/software/software.jsonl", "mapping/software/relations.jsonl", "mapping/software/diffs.jsonl"])

hosts = collections.defaultdict(list)
for r in access:
    if r.get("status") == "open":
        hosts[r["host"]].append(r["url"])
for h, us in sorted(hosts.items()):
    T(f"X-{h}", "X", None, f"Retry {len(us)} unreadable URL(s) on {h}", "see mapping/ACCESS-FAILURES.md", 2, ["mapping/data/access-checks/<date>-<method>-<you>.json"])

# Catalogue candidates found by the automated URL review (#21) that no harvester reads yet (#26): one task each.
_rc = ROOT / "mapping" / "data" / "url-review-catalogues.jsonl"
if _rc.exists():
    import re as _re, urllib.parse as _up
    _known = {(_up.urlsplit(x.get("url") or "").hostname or "") for x in cats}
    for _f in glob.glob(str(ROOT / "mapping" / "software" / "listings-*.jsonl")):   # hosts some harvester already reads
        if "url-review" in _f: continue
        for _l in open(_f, encoding="utf-8"):
            _x = json.loads(_l)
            for _u in (_x.get("catalogue_entry_url"), _x.get("homepage")):
                if _u: _known.add((_up.urlsplit(_u).hostname or "").removeprefix("www."))
    _known |= {"developers.italia.it", "ecosystem.code.gouv.fr", "dev.lutece.paris.fr"}   # read via their APIs/orgs: h_developers_italia, h_code_gouv_fr, lutece-platform (#26)
    _seen = set()
    for x in (json.loads(l) for l in open(_rc, encoding="utf-8") if l.strip()):
        host = _up.urlsplit(x["url"]).hostname or ""
        if host in ("github.com", "gitlab.com", "huggingface.co") or host in _known or host.removeprefix("www.") in _known or host in _seen: continue
        if x.get("page_type") not in ("catalogue", "forge_organisation"): continue
        _seen.add(host)
        T(f"C-{x['country']}-{_re.sub(r'[^a-z0-9]+', '-', host)}", "C", x["country"],
          f"{x['country']}: harvester for {host} ({x.get('operator') or 'operator n/a'}, ~{x.get('approx_items')} items, {x.get('machine_readable')})",
          "catalogue found by the automated URL review (#21, #26); not harvested yet", 2, ["mapping/software/listings-<id>-<date>.jsonl"])


claims = {}
for f in glob.glob(str(ROOT / "research" / "queue" / "claims" / "*.md")):
    t = Path(f).read_text("utf-8")
    m = re.search(r"status:\s*(\w+)", t)
    claims[Path(f).stem] = m.group(1) if m else "claimed"
for t in tasks:
    t["status"] = claims.get(t["id"], "open")


tasks.sort(key=lambda t: (t["status"] != "open", t["priority"], t["track"], str(t["country"])))
(ROOT / "research" / "queue" / "tasks.jsonl").write_text("".join(json.dumps(t, ensure_ascii=False) + "\n" for t in tasks), "utf-8")
by = collections.Counter((t["track"], t["status"]) for t in tasks)
md = ["# Research queue", "", "Generated by `research/queue/build_queue.py` from the current data. How to take a task: [README.md](README.md).", "",
      f"Tasks: {len(tasks)} · open: {sum(t['status']=='open' for t in tasks)}", "", "| Track | open | claimed | done |", "|---|---|---|---|"]
for tr in "LCEATSXQ":
    md.append(f"| {tr} | {by[(tr,'open')]} | {by[(tr,'claimed')]} | {by[(tr,'done')]} |")
md += ["", "## Open tasks (priority 1 first)", "", "| ID | P | Title | Why | Spec |", "|---|---|---|---|---|"]
md += [f"| `{t['id']}` | {t['priority']} | {t['title']} | {t['why']} | [{Path(t['spec']).name}](../tracks/{Path(t['spec']).name}) |" for t in tasks if t["status"] == "open"]
(ROOT / "research" / "queue" / "QUEUE.md").write_text("\n".join(md) + "\n", "utf-8")
print(len(tasks), dict(collections.Counter(t["track"] for t in tasks)))
