import json, sys, time, os
sys.path.insert(0, ".."); sys.path.insert(0, ".")
import llm_ds as llm, seeds
name = sys.argv[1]
order = sys.argv[2:] or list(seeds.S)
ch = None
for cc in order:
    out = f"raw/{name}-{cc}.json"
    if os.path.exists(out): continue
    s = seeds.S[cc]
    ents = [("national", x) for x in s["national"]] + [("region", x) for x in s["regions"]] + [("city", x) for x in s["cities"]] + [("inhouse-candidate", x) for x in s["inhouse"]]
    lines = "\n".join(f"- [{l}] {n}" for l, n in ents)
    prompt = f"""You are helping map public-sector open-source publication in {cc}. For each entity below ({len(ents)} items; level in brackets):
1. Does this body publish software under an open-source licence for reuse (GitHub/GitLab/Codeberg/own forge/national catalogue)? Give official URLs of the organisation/forge account.
2. Which publicly owned in-house IT company or association (local term: {s['term']}) serves it? Name, legal form, owners, website.
3. Does that company publish open source? URLs.
For [inhouse-candidate] items: confirm what the entity is (legal form, owners, website) and its open-source URLs.
After the list, add up to 10 further publicly owned IT companies of {cc} (national, regional or big-city) that are not in my list, as extra items with level "inhouse-extra".
Rules: give only URLs you are confident exist; use "unknown" rather than guess; no e-mail addresses or personal data. Answer ONLY as a JSON array, one object per item: {{"entity":"","level":"","oss_urls":[],"inhouse":[{{"name":"","legal_form":"","owners":"","url":"","oss_urls":[]}}],"unknown":[]}}.
Entities:
{lines}"""
    for attempt in (1, 2):
        try:
            if ch is None: ch = llm.Chat(name)
            txt = ch.ask(prompt, timeout=1500)
            open(f"raw/{name}-{cc}.txt", "w").write(txt)
            arr = llm.parse_json_array(txt)
            json.dump({"model": name, "date": time.strftime("%Y-%m-%d"), "prompt": prompt, "answer": arr}, open(out, "w"), ensure_ascii=False, indent=1)
            print(cc, name, len(arr), flush=True); break
        except Exception as e:
            print(cc, name, "FAIL", repr(e)[:200], flush=True)
            try: ch.close()
            except Exception: pass
            ch = None; time.sleep(30)
    time.sleep(15)
if ch: ch.close()
