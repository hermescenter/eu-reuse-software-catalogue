"""Find the public functional e-mail address of every in-house IT body (#30, #41), for the mailing.

No LLM. Reads each body's home page and up to 4 contact / imprint / legal pages linked from it on the same domain.
Keeps an address only if it is on the body's own domain and its local part is a known functional word
(info, contact, segreteria, protocollo, ...). Anything else is only counted: it may be a person.
Writes OUTSIDE git: ~/outreach-private/in-house-addresses.jsonl (chmod 600), append-only and resumable.
Polite: >= 5 s per host, Retry-After honoured, robots and block pages respected, no login.
Usage: python3 functional_addresses.py [--limit N]
"""
import datetime, html, json, os, re, sys, urllib.parse, urllib.robotparser
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import forge_discovery as fd
OUT = os.path.expanduser("~/outreach-private/in-house-addresses.jsonl")
LINK = re.compile(r"conta[ck]t|kontak|contatt|contacto|imprint|impressum|mentions|legal|note-legali|yhteys|kapcsolat|kontaktai|kontakti|epikoinonia|about|chi-siamo|urp|pec", re.I)
WORDS = ("info|informacion|informacje|contact|contacto|contatti|contato|kontakt|kontakti|office|mail|post|postmaster|posta|poststelle|"
         "secretariat|secretaria|secretariaat|segreteria|sekretariat|sekretariatas|sekretar|protocollo|pec|urp|direzione|accueil|"
         "registratur|registrator|registry|zentrale|service|servicedesk|geral|general|kancelaria|kancelar|podatelna|kirjaamo|asiakaspalvelu|"
         "communication|comunicazione|kommunikation|presse|press|opensource|open-source|oss|ospo|hello|bonjour|hallo|titkarsag|enquiries|admin")
FUNC = re.compile(r"^(%s)([._-]?(%s|it|en|[a-z]{2}))?$" % (WORDS, WORDS), re.I)
ADDR = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+")
RANK = ["opensource", "open-source", "ospo", "oss", "info", "contact", "kontakt"]

def allowed(base):
    st, _, txt = fd.http(base + "/robots.txt")
    rp = urllib.robotparser.RobotFileParser(); rp.parse(txt.splitlines() if st == 200 else [])
    return lambda u: rp.can_fetch("eureuse", u)

def scan(body):
    dom, site = fd.host_of(body["website"]), body["website"]
    p = urllib.parse.urlparse(site); ok = allowed("%s://%s" % (p.scheme or "https", p.netloc))
    queue, seen, found, other, pages = [site], set(), {}, 0, []
    while queue and len(pages) < 5:
        u = queue.pop(0)
        if u in seen or not ok(u): continue
        seen.add(u); st, _, txt = fd.http(u); pages.append([u, st if st else txt])
        if st != 200: continue
        t = urllib.parse.unquote(html.unescape(txt))
        for a in set(ADDR.findall(t)):
            lp, d = a.lower().rsplit("@", 1)
            if not (fd.same_domain(d, dom) or re.search(r"(^|\.)(pec|legalmail|postacert|cert)\.", "." + d)): continue
            if FUNC.match(lp) or (lp.startswith("protocollo") and "pec" in d): found.setdefault(a.lower(), u)
            else: other += 1
        if len(pages) == 1:
            for h in re.findall(r'href=["\']([^"\'#]+)', t):
                v = urllib.parse.urljoin(u, h)
                if v.startswith("http") and LINK.search(v) and fd.same_domain(v, dom) and v not in queue: queue.append(v)
            queue.sort(key=lambda v: (not re.search(r"conta[ck]t|kontak|contatt|contacto|impressum", v, re.I), len(v)))
    key = lambda a: next((i for i, w in enumerate(RANK) if a.startswith(w)), 99)
    addrs = [{"address": a, "found_on": found[a]} for a in sorted(found, key=key)]
    return {"id": body["id"], "country": body["country"], "status": "found" if addrs else "none-found", "addresses": addrs,
            "other_addresses_not_kept": other, "pages": pages, "checked": datetime.date.today().isoformat()}

def main():
    lim = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else None
    os.umask(0o077)
    done = {json.loads(l)["id"] for l in open(OUT)} if os.path.exists(OUT) else set()
    todo = [b for b in map(json.loads, open(fd.BODIES)) if b.get("website") and b["id"] not in done][:lim]
    print("to read:", len(todo), flush=True); n = 0
    with open(OUT, "a") as f:
        for i, b in enumerate(todo, 1):
            try: r = scan(b)
            except Exception as e: r = {"id": b["id"], "country": b["country"], "status": "error: " + type(e).__name__, "addresses": []}
            n += bool(r["addresses"]); f.write(json.dumps(r, ensure_ascii=False) + "\n"); f.flush()
            if i % 10 == 0: print(i, "found", n, flush=True)
    print("done", len(todo), "found", n, flush=True)
if __name__ == "__main__": main()
