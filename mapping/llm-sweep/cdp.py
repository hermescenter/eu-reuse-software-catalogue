"""Tiny Chrome DevTools Protocol helper for the shared Chrome (127.0.0.1:9223)."""
import base64, json, time, urllib.request
import websocket

BASE = "http://127.0.0.1:9223"


def tabs():
    return [t for t in json.load(urllib.request.urlopen(f"{BASE}/json/list")) if t["type"] == "page"]


def new_tab(url="about:blank"):
    req = urllib.request.Request(f"{BASE}/json/new?{url}", method="PUT")
    return json.load(urllib.request.urlopen(req))


def close_tab(tid):
    urllib.request.urlopen(f"{BASE}/json/close/{tid}").read()


class Tab:
    def __init__(self, tab):
        self.id = tab["id"]
        self.ws = websocket.create_connection(tab["webSocketDebuggerUrl"], timeout=60, suppress_origin=True)
        self.n = 0

    def call(self, method, **params):
        self.n += 1
        self.ws.send(json.dumps({"id": self.n, "method": method, "params": params}))
        while True:
            m = json.loads(self.ws.recv())
            if m.get("id") == self.n:
                if "error" in m:
                    raise RuntimeError(m["error"])
                return m.get("result", {})

    def js(self, expr, await_promise=True):
        r = self.call("Runtime.evaluate", expression=expr, returnByValue=True, awaitPromise=await_promise)
        if "exceptionDetails" in r:
            raise RuntimeError(r["exceptionDetails"])
        return r["result"].get("value")

    def shot(self, path, w=1200, h=800):
        d = self.call("Page.captureScreenshot", format="png")["data"]
        open(path, "wb").write(base64.b64decode(d))

    def close(self):
        self.ws.close()
