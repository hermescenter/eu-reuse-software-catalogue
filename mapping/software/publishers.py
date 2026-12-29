"""Who publishes what (#45): link every software record to its publisher, and the publisher to a registered body.

No network, no LLM. Reads the current listings, origin.jsonl, software.jsonl, the raw organisation answers and the
registries (entities-*.jsonl, cost-sharing-bodies.jsonl, verified discovery leads). Only listings admitted because of
their publisher or forge count: a curated catalogue entry says who uses or recommends a software, not who publishes it.

A publisher is a forge owner (host/namespace) or, without a repository, the name declared in the catalogue.
Evidence of the link to a registered body, strongest first:
  forge     the owner (or the whole host) is recorded as the body's forge
  website   the organisation's declared website is on the body's own domain
  host      the self-hosted forge is on the body's own domain
  name      the declared name equals the body's name, same country
Without a registered body, publishers of one self-hosted forge or one declared website are grouped by domain
(`level: domain`); the others stay `level: owner`. A domain shared by several registered bodies links to none.
Writes publishers.jsonl and software-publishers.jsonl.
"""
import collections, glob, json, os, re, sys, unicodedata, urllib.parse
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
ROOT = os.path.dirname(os.path.dirname(HERE))
from build_software import latest_listings, norm_name

SHARED = {"github.com", "gitlab.com", "codeberg.org", "bitbucket.org", "framagit.org", "gitlab.opencode.de", "code.europa.eu",
          "koodivaramu.eesti.ee", "gitlab.adullact.net", "gitlab.mim-libre.fr", "gitlab.huma-num.fr", "git.opencode.swiss",
          "gitlab.ow2.org", "gitlab.gnome.org", "invent.kde.org", "salsa.debian.org", "sourceforge.net", "gitlab.freedesktop.org",
          "git.nic.cz", "code.overheid.nl", "forge.apps.education.fr", "sourcesup.renater.fr", "gitlab.softwareheritage.org", "source.puri.sm"}
NOT_OWN_SITE = {"github.com", "github.io", "gitlab.com", "gitlab.io", "twitter.com", "x.com", "linkedin.com", "facebook.com",
                "wikipedia.org", "google.com", "youtube.com", "medium.com", "readthedocs.io", "wordpress.com", "europa.eu", "bit.ly",
                "mastodon.social", "hypotheses.org", "netlify.app", "gitbook.io", "gouv.fr", "beta.gouv.fr", "discord.gg", "t.me"}
SECOND = {"gov", "gouv", "gob", "gv", "co", "org", "com", "edu", "ac", "net", "govt", "gub", "nhs", "admin", "go", "overheid", "fed", "bund"}

def host(u):
    if not u: return ""
    try: h = (urllib.parse.urlparse(u if "//" in u else "https://" + u.strip()).hostname or "").lower()
    except ValueError: return ""
    return h[4:] if h.startswith("www.") else h

def regdom(h):
    """Registrable domain, keeping one more label under public second levels (gouv.fr, gov.it, europa.eu)."""
    p = h.split(".")
    if len(p) < 2: return ""
    if len(p) >= 3 and (p[-2] in SECOND or p[-2:] == ["europa", "eu"]): return ".".join(p[-3:])
    return ".".join(p[-2:])

def own(d): return bool(d) and d not in NOT_OWN_SITE and d.split(".")[0] not in SECOND

def owner(url):
    if not url: return None
    u = urllib.parse.urlparse(url if "//" in url else "https://" + url)
    s = [x for x in u.path.split("/") if x and x not in ("groups", "orgs", "-", "explore", "projects", "public", "repositories")]
    h = (u.hostname or "").lower()
    if h == "labs.onb.ac.at" and s[:1] == ["gitlab"]: s = s[1:]
    return (h + "/" + s[0].lower()) if h and s else (h or None)

def jl(p): return [json.loads(l) for l in open(p, encoding="utf-8")] if os.path.exists(p) else []
def slug(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:60]

def registry():
    B, by_forge, dom, by_name = {}, {}, collections.defaultdict(set), collections.defaultdict(set)
    def add(b, forges, kind):
        if b["id"] in B and B[b["id"]]["name"].casefold() != b["name"].casefold() and norm_name(B[b["id"]]["name"]) != norm_name(b["name"]):
            sys.exit("two bodies share the id %s: %s / %s" % (b["id"], B[b["id"]]["name"], b["name"]))
        B[b["id"]] = {"id": b["id"], "name": b["name"], "country": b.get("country"), "kind": kind, "website": b.get("website")}
        for f in forges or []:
            k = owner(f)
            # a single repository or subgroup says nothing about who owns the whole account (a city may cite the software it reuses)
            if len([x for x in urllib.parse.urlparse(f if "//" in f else "https://" + f).path.split("/") if x and x not in ("groups", "orgs", "-", "explore", "projects", "public", "repositories", "gitlab", "users", "sign_in")]) > 1: continue
            # a whole host only if it is not a forge shared by several bodies
            if k and ("/" in k or k not in SHARED): by_forge.setdefault(k, b["id"])
        d = regdom(host(b.get("website")))
        if own(d): dom[d].add(b["id"])
        for n in {b["name"], b.get("name_local"), re.sub(r"\s*\(.*?\)", "", b["name"])}:
            if n and len(norm_name(n) or "") > 3: by_name[(b.get("country"), norm_name(n))].add(b["id"])
    for b in jl(os.path.join(ROOT, "mapping/data/cost-sharing-bodies.jsonl")): add(b, b.get("forges"), "in-house")
    for p in sorted(glob.glob(os.path.join(ROOT, "mapping/data/entities-*.jsonl"))):
        for e in jl(p): add(e, e.get("forge_urls"), "body")
    # verified leads: the owner body named by the discovery run, one registry entry per body
    for p in sorted(glob.glob(os.path.join(ROOT, "mapping/discovery/leads-*.jsonl"))):
        for x in jl(p):
            if x.get("theme") != "forges" or not x.get("owner_body") or not x.get("verified"): continue
            k = owner(x["url"])
            if not k or k in by_forge or k in SHARED: continue
            same = by_name.get((x["country"], norm_name(x["owner_body"])))
            if same: by_forge[k] = sorted(same)[0]; continue
            i = "lead-%s-%s" % (x["country"].lower(), slug(x["owner_body"]))
            add({"id": i, "name": x["owner_body"], "country": x["country"]}, [x["url"]], "discovered")
    return B, by_forge, dom, by_name

def sites():
    """Declared website of forge owners: GitHub API answers and the code.gouv.fr organisations file."""
    S = {}
    for p in glob.glob(os.path.join(HERE, "raw/github/*.json")):
        try: o = json.load(open(p, encoding="utf-8")).get("org") or {}
        except (ValueError, AttributeError): continue
        if o.get("blog") and o.get("type") == "Organization": S["github.com/" + o["login"].lower()] = o["blog"]
    p = os.path.join(HERE, "raw/codegouv-orgs.json")
    for o in json.load(open(p, encoding="utf-8")) if os.path.exists(p) else []:
        if o.get("website"): S.setdefault(owner(o["organization_url"]), o["website"])
    return S

def main():
    L, _ = latest_listings()
    basis = {o["listing_id"]: o["admission_basis"] for o in jl(os.path.join(HERE, "origin.jsonl"))}
    LI = {l["listing_id"]: l for l in L}
    B, by_forge, dom, by_name = registry(); S = sites()
    ROR = {x["domain"]: x for x in jl(os.path.join(HERE, "publisher-names.jsonl")) if x["status"] == "found"}
    same_name = collections.defaultdict(set)
    for l in L:
        n = (l.get("publisher_as_listed") or {}).get("name"); k = owner(l.get("repo_url"))
        if n and k and "/" in k: same_name[(l.get("country"), norm_name(n))].add(k)
    P, links, how = {}, [], collections.Counter()
    for r in jl(os.path.join(HERE, "software.jsonl")):
        got = {}
        for lid in r["listing_ids"]:
            l = LI.get(lid)
            if not l or basis.get(lid) not in ("publisher", "forge"): continue
            pub = (l.get("publisher_as_listed") or {}).get("name"); c = l.get("country")
            # a mirror's address says who copies, the declared or original address says who publishes
            src = r.get("upstream_repo") if l["catalogue_id"] == "ch-opencode-swiss" else (l.get("repo_url") or r.get("upstream_repo"))
            k = owner(src); h = (k or "").split("/")[0]
            if k and "/" not in k: k = None
            bid = ev = None
            if k: bid = by_forge.get(k) or (by_forge.get(h) if h not in SHARED else None); ev = "forge" if bid else None
            site = regdom(host(S.get(k))) if k else ""
            if not bid and own(site) and len(dom.get(site, ())) == 1: bid, ev = next(iter(dom[site])), "website"
            hd = regdom(h) if h and h not in SHARED else ""
            if not bid and own(hd) and len(dom.get(hd, ())) == 1: bid, ev = next(iter(dom[hd])), "host"
            if not bid and pub:
                m = by_name.get((c, norm_name(pub)), ())
                if len(m) == 1: bid, ev = next(iter(m)), "name"
            if bid: pid, lev, name, c = bid, "body", B[bid]["name"], B[bid]["country"]
            elif own(site): pid, lev, ev, name = "dom-" + site, "domain", "website", None
            elif own(hd): pid, lev, ev, name = "dom-" + hd, "domain", "host", None
            elif k and pub and len(pub) >= 12 and " " in pub and len(same_name[(c, norm_name(pub))]) > 1:
                pid, lev, ev, name = "nam-%s-%s" % ((c or "xx").lower(), slug(pub) or norm_name(pub)), "owner", "declared name", pub   # one name, several forge accounts
            elif k: pid, lev, ev, name = "own-" + k, "owner", "owner", pub
            elif pub: pid, lev, ev, name = "nam-%s-%s" % ((c or "xx").lower(), slug(pub) or norm_name(pub)), "owner", "declared name", pub
            else: continue
            got.setdefault(pid, ev)
            p = P.setdefault(pid, {"id": pid, "level": lev, "name": name, "names": collections.Counter(), "countries": collections.Counter(),
                                   "owners": set(), "evidence": collections.Counter(), "sw": set(), "nolic": set(), "arch": set(), "cats": set()})
            if pub: p["names"][pub] += 1
            if c: p["countries"][c] += 1
            if k: p["owners"].add(h if ev == "host" or (ev == "forge" and k not in by_forge) else k)
            p["evidence"][ev] += 1; p["cats"].add(l["catalogue_id"]); p["sw"].add(r["sw_id"])
            if not r.get("licence_spdx"): p["nolic"].add(r["sw_id"])
            if r.get("status") == "archived": p["arch"].add(r["sw_id"])
        lv = {P[i]["level"] for i in got}
        how["body" if "body" in lv else "domain" if "domain" in lv else "owner" if lv else "none"] += 1
        if got: links.append({"sw_id": r["sw_id"], "publishers": [{"id": i, "evidence": e} for i, e in sorted(got.items())]})
    with open(os.path.join(HERE, "publishers.jsonl"), "w", encoding="utf-8") as f:
        for p in sorted(P.values(), key=lambda x: (-len(x["sw"]), x["id"])):
            ror = ROR.get(p["id"][4:]) if p["level"] == "domain" else None
            f.write(json.dumps({"id": p["id"], "level": p["level"], "body_id": p["id"] if p["level"] == "body" else None,
                "kind": B[p["id"]]["kind"] if p["level"] == "body" else None,
                "name": p["name"] or (ror or {}).get("name") or (p["names"].most_common(1)[0][0] if set(p["evidence"]) == {"website"} and len(p["owners"]) == 1 and p["names"] else p["id"][4:]),
                "ror": (ror or {}).get("ror"), "wikidata": (ror or {}).get("wikidata"), "types": (ror or {}).get("types"),
                "country": p["countries"].most_common(1)[0][0] if p["countries"] else None, "owners": sorted(p["owners"]),
                "evidence": dict(p["evidence"].most_common()), "catalogues": sorted(p["cats"]), "software": len(p["sw"]),
                "no_licence_in_our_data": len(p["nolic"]), "archived": len(p["arch"])}, ensure_ascii=False) + "\n")
    with open(os.path.join(HERE, "software-publishers.jsonl"), "w", encoding="utf-8") as f:
        for x in links: f.write(json.dumps(x, ensure_ascii=False) + "\n")
    print("software:", dict(how), "publishers:", collections.Counter(p["level"] for p in P.values()), "bodies known:", len(B))

if __name__ == "__main__": main()
