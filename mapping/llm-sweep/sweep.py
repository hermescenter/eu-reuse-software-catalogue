"""LLM sweep: one prompt per country per LLM; raw answers saved to repo llm-log."""
import json, sys, time, os, re
sys.path.insert(0, ".")
import cdp
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # repository root
REPO = os.path.join(ROOT, "mapping", "data", "llm-log")
CFG = {
 "chatgpt": {"url": "https://chatgpt.com/", "input": "div.ProseMirror[contenteditable='true'], textarea#mobile-composer-prompt, textarea",
   "send": None, "busy": "button[data-testid='stop-button'], button[aria-label*='Stop']",
   "answer": "div[data-response-annotation-target], [data-message-author-role='assistant']"},
 "gemini": {"url": "https://gemini.google.com/app", "input": "rich-textarea div[contenteditable='true'], div.ql-editor[contenteditable='true']",
   "send": "button.send-button, button[aria-label*='Invia'], button[aria-label*='Send']", "busy": "button[aria-label*='Interrompi'], button[aria-label*='Stop'], button.stop",
   "answer": "message-content"},
 "deepseek": {"url": "https://chat.deepseek.com/", "input": "textarea", "send": None, "busy": "div.ds-icon-button--stop, [class*='stop']", "answer": "div.ds-markdown"},
 "mistral": {"url": "https://chat.mistral.ai/chat", "input": "div.ProseMirror[contenteditable='true'], textarea", "send": None,
   "busy": "button[aria-label*='Stop'], button[aria-label*='stop']", "answer": "[data-message-author-role='assistant'], .prose, [class*='markdown']"},
 "qwen": {"url": "https://chat.qwen.ai/", "input": "textarea", "send": None, "busy": "button[class*='stop'], [class*='stop-button']", "answer": ".response-message-content"},
 "kimi": {"url": "https://www.kimi.ai/", "input": "div.chat-input-editor[contenteditable='true'], .chat-input-editor", "send": None, "busy": "[class*='stop']", "answer": ".segment-assistant .markdown, .segment-assistant, [class*='markdown']"},
 "grok": {"url": "https://grok.com/", "input": "div.tiptap.ProseMirror[contenteditable='true'], textarea", "send": None, "busy": "button[aria-label*='Stop']", "answer": "[data-response-markdown]", "join": True},
 "zai": {"url": "https://chat.z.ai/", "input": "textarea", "send": None, "busy": "button[class*='stop'], [aria-label*='Stop']", "answer": ".chat-assistant"},
}
class Chat:
    def __init__(s, name):
        s.name, s.c = name, CFG[name]; t = cdp.new_tab("about:blank"); s.tid = t["id"]; s.tab = cdp.Tab(t)
    def close(s):
        try: s.tab.close()
        except Exception: pass
        try: cdp.close_tab(s.tid)
        except Exception: pass
    def wait(s, expr, timeout=60):
        end = time.time() + timeout
        while time.time() < end:
            if s.tab.js(expr): return True
            time.sleep(1)
        return False
    def ask(s, prompt, timeout=1200):
        t, c = s.tab, s.c
        t.call("Page.navigate", url=c["url"])
        ok = s.wait(f"!!document.querySelector({json.dumps(c['input'])})", 60)
        if re.search(r"sign[_-]?in|login|log-in|auth", t.js("location.href") or "", re.I):
            raise RuntimeError("LOGGED OUT: sign-in page, owner must log in again")  # stop at once, never hammer a login wall
        if re.search(r"^\s*Sign in\s*$[\s\S]{0,40}^\s*Sign up\s*$", t.js("document.body.innerText") or "", re.M):
            raise RuntimeError("LOGGED OUT: anonymous session (Sign in / Sign up shown), owner must log in again")  # e.g. grok.com keeps its URL
        if re.search(r"suspended|violation of (user|usage) polic|account (has been )?(banned|restricted)", t.js("document.body.innerText") or "", re.I):
            raise RuntimeError("SUSPENDED: account warning on the page, stop and tell the owner")
        if not ok: raise RuntimeError("input not found")
        time.sleep(4)
        t.js("(()=>{const b=[...document.querySelectorAll('[role=dialog] button, dialog button')].find(x=>/^(continue|continua|ok|got it|accept|accetta)$/i.test(x.innerText.trim()));if(b)b.click()})()")
        time.sleep(2)
        t.js(f"document.querySelector({json.dumps(c['input'])}).focus()")
        t.call("Input.insertText", text=prompt); time.sleep(3)
        if c["send"]:
            if not s.wait(f"(()=>{{const b=document.querySelector({json.dumps(c['send'])});return !!b&&!b.disabled}})()", 30): raise RuntimeError("send not ready")
            t.js(f"document.querySelector({json.dumps(c['send'])}).click()")
        else:
            u0 = t.js("location.href")
            for attempt in range(3):
                for typ in ("keyDown", "keyUp"):
                    t.call("Input.dispatchKeyEvent", type=typ, key="Enter", code="Enter", windowsVirtualKeyCode=13, text="\r" if typ == "keyDown" else "")
                time.sleep(8)
                left = t.js(f"(()=>{{const e=document.querySelector({json.dumps(c['input'])});return e?((e.value||e.innerText||'').length):0}})()") or 0
                if left < 50 or t.js("location.href") != u0: break
                t.js("(()=>{const b=[...document.querySelectorAll('button')].find(x=>/send|submit|invia|发送/i.test((x.getAttribute('aria-label')||'')+' '+(x.id||'')+' '+(x.getAttribute('type')||'')+' '+(x.className||''))&&!x.disabled);if(b)b.click()})()")
                time.sleep(6)
                left = t.js(f"(()=>{{const e=document.querySelector({json.dumps(c['input'])});return e?((e.value||e.innerText||'').length):0}})()") or 0
                if left < 50 or t.js("location.href") != u0: break
                t.js(f"document.querySelector({json.dumps(c['input'])}).focus()")
            else:
                raise RuntimeError("could not send")
        time.sleep(10)
        ans = (f"(()=>{{const n=[...document.querySelectorAll({json.dumps(c['answer'])})];return n.map(x=>x.innerText).join('\\n')}})()" if c.get("join")
               else f"(()=>{{const n=document.querySelectorAll({json.dumps(c['answer'])});return n.length?n[n.length-1].innerText:''}})()")
        busy = f"!!document.querySelector({json.dumps(c['busy'])})"
        last, stable, end = "", 0, time.time() + timeout; s._stalled = 0
        while time.time() < end:
            time.sleep(6)
            txt, b = t.js(ans) or "", t.js(busy)
            complete = ('[' not in txt) or txt.rstrip().rstrip('`').rstrip().endswith(']')
            if txt and txt == last and not b and not complete and len(txt) <= 10:
                stalled = getattr(s, "_stalled", 0) + 1; s._stalled = stalled
                if stalled >= 10: s._stalled = 0; return txt  # answer stopped after a few chars (e.g. ChatGPT '['): let main retry
            if txt and txt == last and len(txt) > 10 and (not b or stable >= 5):
                stable += 1
                if (stable >= 3 and complete) or (stable >= 20 and len(txt) > 300): return txt
            elif txt and txt == last and b: stable += 1
            else: stable = 0
            last = txt
        if len(last) > 200: return last
        raise TimeoutError(f"no stable answer len={len(last)}")

def prompt_for(cc, known):
    k = known.get(cc, {})
    def L(kind): return "; ".join(k.get(kind, [])) or "(none)"
    where = "the European Union institutions and pan-European networks" if cc == "EU" else f"country code {cc}"
    return (f"Research on open-source software publication and reuse by public administrations in {where}. "
     "We ALREADY know the items listed below (names only). Your task: list ADDITIONAL items we are MISSING, with official URLs. "
     "Only real items you are confident exist; prefer official sites, GitHub/GitLab org URLs, legal texts. No personal names, no e-mail addresses.\n\n"
     f"KNOWN catalogues/repositories: {L('catalogue')}\n"
     f"KNOWN in-house public IT companies: {L('inhouse')}\n"
     f"KNOWN public bodies: {L('body')}\n"
     f"KNOWN cities: {L('city')}\n"
     f"KNOWN initiatives/laws: {L('initiative')}\n"
     f"KNOWN associations: {L('association')}\n\n"
     "Return ONLY a JSON array (no prose) of objects {\"kind\": one of \"catalogue\" (software reuse catalogue or public code repository at national/regional/city level), "
     "\"initiative\" (open-source law, policy, strategy, OSPO, programme), \"inhouse\" (publicly owned IT company or agency serving public administrations; add \"term_local\"), "
     "\"city\" (one of the 10 largest cities: its forge, catalogue or open-source initiative), \"association\" (association or network serving public administrations' digital services); "
     "\"name\", \"url\", \"level\" (national/regional/city/EU), \"note\" (max 15 words)}. Aim for 20-60 items.")

if __name__ == "__main__":
    import signal; signal.signal(signal.SIGTERM, lambda *a: sys.exit(1))
    llms = sys.argv[1].split(","); ccs = sys.argv[2].split(",")
    known = json.load(open(os.path.join(ROOT, "mapping", "llm-sweep", "known_by_cc.json")))
    for llm in llms:
        ch = Chat(llm)
        try:
            for cc in ccs:
                out = f"{REPO}/sweep-{llm}-{cc}.json"
                if os.path.exists(out): continue
                try:
                    txt = ch.ask(prompt_for(cc, known))
                    if "[" in txt and not txt.rstrip().rstrip("`").rstrip().endswith("]"):
                        print(llm, cc, "incomplete, retry", len(txt), flush=True); time.sleep(30)
                        txt2 = ch.ask(prompt_for(cc, known))
                        if len(txt2) > len(txt): txt = txt2
                    if len(txt) < 600 and re.search(r"limit (has been )?reached|try again later|rate limit|too many (requests|messages)|upgrade your plan|usage cap", txt, re.I):
                        print(llm, cc, "RATE-LIMIT, sleep 15 min", flush=True); time.sleep(900)
                        txt = ch.ask(prompt_for(cc, known))
                        if len(txt) < 600 and re.search(r"limit|try again later|upgrade", txt, re.I):
                            print(llm, cc, "ERR rate-limited twice, skip", flush=True); continue
                    json.dump({"llm": llm, "country": cc, "date": time.strftime("%Y-%m-%d"), "raw": txt}, open(out, "w"), ensure_ascii=False, indent=1)
                    print(llm, cc, "ok", len(txt), flush=True)
                except Exception as e:
                    print(llm, cc, "ERR", e, flush=True)
                    if "input not found" in str(e):
                        fails = getattr(ch, "fails", 0) + 1; ch.fails = fails
                        if fails >= 3: break
                        time.sleep(90)
                time.sleep(20)
        finally:
            ch.close()
