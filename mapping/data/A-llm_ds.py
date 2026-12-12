"""Drive logged-in chat UIs in the shared Chrome (CDP 9223). Opens its own tabs only."""
import json, re, sys, time
sys.path.insert(0, ".")
import cdp

CFG = {
    "deepseek": {
        "url": "https://chat.deepseek.com/",
        "input": "textarea",
        "send": None,
        "busy": "div.ds-icon-button--stop, [class*='stop']",
        "answer": "div.ds-markdown",
    },
    "chatgpt": {
        "url": "https://chatgpt.com/?temporary-chat=true",
        "input": "div.ProseMirror[contenteditable='true']",
        "send": "button[data-testid='send-button'], button[aria-label='Send']",
        "busy": "button[data-testid='stop-button'], button[aria-label*='Stop']",
        "answer": "main [class*='prose'], [data-message-author-role='assistant']",
    },
    "gemini": {
        "url": "https://gemini.google.com/app",
        "input": "rich-textarea div[contenteditable='true']",
        "send": "button.send-button, button[aria-label*='Invia'], button[aria-label*='Send']",
        "busy": "button[aria-label*='Interrompi'], button[aria-label*='Stop'], button.stop",
        "answer": "message-content, .model-response-text",
    },
}


class Chat:
    def __init__(self, name):
        self.name, self.c = name, CFG[name]
        t = cdp.new_tab("about:blank")
        self.tid = t["id"]
        self.tab = cdp.Tab(t)

    def close(self):
        try:
            self.tab.close()
        finally:
            cdp.close_tab(self.tid)

    def wait(self, expr, timeout=60, step=1.0):
        end = time.time() + timeout
        while time.time() < end:
            if self.tab.js(expr):
                return True
            time.sleep(step)
        return False

    def ask(self, prompt, timeout=900, shot=None):
        t, c = self.tab, self.c
        t.call("Page.navigate", url=c["url"])
        if not self.wait(f"!!document.querySelector({json.dumps(c['input'])})", 60):
            raise RuntimeError(f"{self.name}: input not found")
        time.sleep(3)
        t.js("(()=>{const b=[...document.querySelectorAll('[role=dialog] button, dialog button')].find(x=>/^(continue|continua|ok|got it)$/i.test(x.innerText.trim()));if(b)b.click()})()")
        time.sleep(2)
        t.js(f"document.querySelector({json.dumps(c['input'])}).focus()")
        t.call("Input.insertText", text=prompt)
        time.sleep(2)
        if c["send"] is None:
            for typ in ("keyDown","keyUp"):
                t.call("Input.dispatchKeyEvent", type=typ, key="Enter", code="Enter", windowsVirtualKeyCode=13, text="\r" if typ=="keyDown" else "")
        else:
            if not self.wait(f"(()=>{{const b=document.querySelector({json.dumps(c['send'])});return !!b&&!b.disabled}})()", 30):
                raise RuntimeError(f"{self.name}: send button not ready")
            t.js(f"document.querySelector({json.dumps(c['send'])}).click()")
        time.sleep(8)
        if shot:
            t.shot(shot)
        last, stable, end = "", 0, time.time() + timeout
        ans = f"(()=>{{const n=document.querySelectorAll({json.dumps(c['answer'])});return n.length?n[n.length-1].innerText:''}})()"
        busy = f"!!document.querySelector({json.dumps(c['busy'])})"
        while time.time() < end:
            time.sleep(6)
            txt, b = t.js(ans) or "", t.js(busy)
            if txt and txt == last and not b:
                stable += 1
                if stable >= 3:
                    return txt
            else:
                stable = 0
            last = txt
        raise TimeoutError(f"{self.name}: no stable answer; last len={len(last)}")


def parse_json_array(text):
    s = text.strip()
    s = re.sub(r"^```(?:json)?|```$", "", s, flags=re.M).strip()
    a, b = s.find("["), s.rfind("]")
    return json.loads(s[a:b + 1])
