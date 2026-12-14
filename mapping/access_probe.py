"""Multi-route, multi-round probe of unreadable sources; classifies WHAT limits access.
Routes: curl-dc, curl-res (residential SOCKS via `via-casa`), chrome-headless-dc, chrome-headless-res,
chrome-real (shared, headed Chrome over CDP; datacenter IP), wayback (Internet Archive availability).
Usage: python3 mapping/access_probe.py <round-label> [--only-open]
Writes mapping/data/access-checks/<date>-probe-<round>.json; run several rounds hours apart to separate
transient failures and rate limits from stable blocks. Read-only; >=5 s per host; no CAPTCHA solving; no login."""
import json, re, subprocess, sys, time, datetime, urllib.parse, os
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "mapping" / "data"
SP = os.environ.get("PROBE_WORKDIR", "/tmp")
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
CHAL = [("cloudflare-challenge", r"just a moment|cf-chl|challenge-platform|attention required"), ("akamai-denied", r"access denied.*reference|errors\.edgesuite"),
        ("captcha", r"captcha|are you a robot|verify you are human"), ("imperva", r"incapsula|imperva"), ("waf-generic", r"request rejected|web application firewall|forbidden by|blocked by")]

def classify_body(code, body):
    b = (body or "")[:20000].lower()
    for name, pat in CHAL:
        if re.search(pat, b):
            return name
    if code and code.isdigit():
        c = int(code)
        if 200 <= c < 400:
            return "ok" if len(b) > 400 else "ok-empty"
        return f"http-{c}"
    return "no-response"

def curl(u, res):
    cmd = (["via-casa", "curl"] if res else ["curl"]) + ["-sSL", "-m", "40", "-A", UA, "-H", "Accept-Language: en;q=0.9", "-H", "Accept: text/html,application/xhtml+xml,application/pdf,*/*", "-w", "\n__CODE__%{http_code}", u]
    r = subprocess.run(cmd, capture_output=True, text=True, errors="ignore")
    if res and r.returncode == 3:
        return "tunnel-down", ""
    out = r.stdout; m = re.search(r"__CODE__(\d+)$", out); code = m.group(1) if m else "000"
    err = r.stderr.lower()
    if code == "000":
        if "resolve" in err: return "dns-fail", err
        if "timed out" in err or "timeout" in err: return "timeout", err
        if "ssl" in err or "tls" in err or "certificate" in err: return "tls-fail", err
        if "refused" in err or "reset" in err: return "conn-refused", err
        return "no-response", err
    return classify_body(code, out[:m.start()] if m else out), ""

def chrome_headless(u, res):
    cmd = ["timeout", "120", "google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", f"--user-data-dir={SP}/probe-prof-{'res' if res else 'dc'}", "--virtual-time-budget=20000", "--dump-dom", u]
    if res: cmd.insert(6, "--proxy-server=socks5://127.0.0.1:1080")
    s = subprocess.run(cmd, capture_output=True, text=True, errors="ignore").stdout
    return (classify_body("200", s) if s.strip() else "no-response"), ""

def chrome_real(u):
    try:
        sys.path.insert(0, str(ROOT / "mapping" / "llm-sweep")); import cdp
        t = cdp.new_tab("about:blank"); tab = cdp.Tab(t)
        try:
            tab.call("Page.enable"); tab.call("Page.navigate", url=u); time.sleep(20)
            html = tab.js("document.documentElement ? document.documentElement.outerHTML : ''") or ""
            if "application/pdf" in (tab.js("document.contentType") or ""): return "ok", ""
            return classify_body("200", html) if html.strip() else "no-response", ""
        finally:
            tab.close(); cdp.close_tab(t["id"])
    except Exception as e:
        return "route-error", str(e)[:200]

def wayback(u):
    r = subprocess.run(["curl", "-s", "-m", "30", "https://archive.org/wayback/available?url=" + urllib.parse.quote(u, safe="")], capture_output=True, text=True)
    try:
        c = json.loads(r.stdout)["archived_snapshots"].get("closest") or {}
        return ("ok", c.get("timestamp")) if c.get("available") else ("none", "")
    except Exception:
        return "route-error", ""

def diagnose(R):
    ok = lambda k: R.get(k, "").startswith("ok")
    live = [k for k in ("curl-dc", "curl-res", "chrome-headless-dc", "chrome-headless-res", "chrome-real") if ok(k)]
    vals = set(R[k] for k in R if k != "wayback")
    if ok("curl-dc"): return "open", "readable with a plain HTTP client"
    if live:
        if ok("curl-res") and not ok("chrome-real") and not ok("chrome-headless-dc"): return "datacenter-ip-block", "readable only from a residential IP"
        if ok("curl-res") or ok("chrome-headless-res"): return "datacenter-ip-block", "readable from residential IP; datacenter blocked"
        if ok("chrome-real") and not ok("chrome-headless-dc"): return "headless-browser-detection", "readable only in a real (headed) browser"
        if ok("chrome-headless-dc"): return "javascript-required", "needs a JS-capable browser; plain HTTP clients are blocked or get no content"
        return "partial", ",".join(live)
    if vals <= {"dns-fail", "tunnel-down"}: return "dns-dead", "domain does not resolve"
    if any("challenge" in v or v in ("captcha", "imperva", "akamai-denied", "waf-generic") for v in vals): return "bot-challenge-all-routes", "anti-bot challenge from every route including real browser"
    if any(v == "http-429" for v in vals): return "rate-limited", "HTTP 429; retry later, slower"
    if vals & {"http-403", "http-401"}: return "access-denied-all-routes", "403/401 from every route"
    if vals <= {"timeout", "no-response", "conn-refused", "tunnel-down", "route-error"}: return "server-unreachable", "no answer from any route (down, firewall or geo-filter)"
    if any(v.startswith("http-5") for v in vals): return "server-error", "5xx"
    if any(v in ("http-404", "http-410") for v in vals): return "not-found", "URL gone; look for successor"
    return "unclear", ",".join(sorted(vals))

def main():
    label = sys.argv[1] if len(sys.argv) > 1 else "r1"
    if label == "auto":
        label = datetime.datetime.now().strftime("r%H%M")
    rows = [json.loads(l) for l in open(D / "access-failures.jsonl", encoding="utf-8") if l.strip()]
    rows = [r for r in rows if r["status"] != "resolved"]
    out_p = D / "access-checks" / f"{datetime.date.today()}-probe-{label}.json"
    done = {x["url"]: x for x in json.loads(out_p.read_text())} if out_p.exists() else {}
    last = {}
    for r in rows:
        u = r["url"]
        if u in done: continue
        h = urllib.parse.urlparse(u).netloc
        R, E = {}, {}
        for route, fn in (("curl-dc", lambda: curl(u, False)), ("curl-res", lambda: curl(u, True)), ("chrome-headless-dc", lambda: chrome_headless(u, False)),
                          ("chrome-headless-res", lambda: chrome_headless(u, True)), ("chrome-real", lambda: chrome_real(u))):
            w = 5 - (time.time() - last.get(h, 0))
            if w > 0: time.sleep(w)
            R[route], E[route] = fn(); last[h] = time.time()
            if route == "curl-dc" and R[route].startswith("ok"): break
        R["wayback"], wb = wayback(u)
        diag, why = diagnose(R)
        scope = {"open": "ok", "datacenter-ip-block": "datacenter_blocked"}.get(diag, "dead" if diag == "dns-dead" else "blocked_everywhere")
        done[u] = {"url": u, "method": "probe-" + label, "routes": R, "errors": {k: v[:160] for k, v in E.items() if v}, "limit": diag, "limit_note": why,
                   "access_scope": scope, "wayback_ts": wb or None, "checked": str(datetime.date.today())}
        out_p.write_text(json.dumps(list(done.values()), ensure_ascii=False, indent=1))
        print(diag, "|", " ".join(f"{k}={v}" for k, v in R.items()), "|", u, flush=True)

if __name__ == "__main__":
    main()
