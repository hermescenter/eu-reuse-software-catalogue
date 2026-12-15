"""Track S: build canonical software records, typed relations and typed differences from the catalogue
listings (mapping/software/listings-<catalogue>-<date>.jsonl). Spec: mapping/SOFTWARE-IDENTITY.md.

Re-run:  python3 mapping/software/harvest/run_all.py   (harvest; cached raw data in raw/, --refresh to re-fetch)
         python3 mapping/software/repo_health.py        (repository health; resumable, hours)
         python3 mapping/software/build_software.py     (offline; reads listings + repo-health.jsonl)
Outputs: software.jsonl, relations.jsonl, diffs.jsonl, build-stats.json (README tables).

Matching (never on name alone):
 1. normalised repo URL (host+path, lower-case, no .git; GitHub renames from the GitHub API; declared mirrors:
    Forgejo 'mirror' original_url, GitHub mirrorUrl) -> same software;
 2. publiccode.yml `url` and Developers Italia aliases (same software); catalogue cross-links SILL <-> Comptoir;
 3. Wikidata QID;
 4. name (+ licence) similarity -> `candidate` relations only (status=candidate), never merged.
"""
import collections, datetime, glob, hashlib, json, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "harvest"))
from common import SW, REPO, DATE, looks_like_repo, norm_repo, norm_name, licence_set, licence_compatible_eq, tax, load_json

CAT_COUNTRY = {}
for f in [os.path.join(REPO, "catalogues/catalogues.json")] + glob.glob(os.path.join(REPO, "mapping/data/deep-catalogues-*.json")):
    d = json.load(open(f, encoding="utf-8"))
    for c in (d["catalogues"] if isinstance(d, dict) and "catalogues" in d else d if isinstance(d, list) else []):
        if isinstance(c, dict) and c.get("id"): CAT_COUNTRY[c["id"]] = c.get("country")
CAT_COUNTRY.update({"nl-opencatalogi": "NL", "nl-oss-register": "NL", "dpga": "INT", "fr-adullact-forge": "FR", "bg-git-egov": "BG",
                    "de-opencode": "DE", "cz-code-gov-cz": "CZ", "gr-grnet-gitlab": "GR", "it-puglia-oros-git": "IT", "it-bz-fuss-gitlab": "IT",
                    "it-salerno-riuso": "IT", "it-consiglio-puglia-gitlab": "IT", "nl-open-webconcept": "NL", "nl-design-system": "NL",
                    "fr-lasuite": "FR", "be-imio": "BE", "de-muenchen-opensource": "DE"})
AGGREGATORS = {"eu-oss-catalogue", "nl-opencatalogi", "dpga"}     # their own country is not the software's country
FORGE_CATALOGUES = {"code-europa-eu", "ee-koodivaramu", "cz-code-gov-cz", "fr-adullact-forge", "bg-git-egov", "it-puglia-oros-git",
                    "it-bz-fuss-gitlab", "it-salerno-riuso", "it-consiglio-puglia-gitlab", "gr-grnet-gitlab", "de-opencode", "nl-code-overheid"}
PUBLICCODE_CATALOGUES = {"it-developers-italia", "de-opencode-softwareverzeichnis"}
CAT_PRIORITY = ["it-developers-italia", "de-opencode-softwareverzeichnis", "fr-sill", "fr-comptoir", "se-offentligkod", "dk-os2",
                "nl-oss-register", "nl-code-overheid", "code-europa-eu", "de-opencode", "ee-koodivaramu", "fr-code-gouv"]

def lid_url(l): return l.get("catalogue_entry_url")

# ------------------------------------------------------------------ load
def latest_listings():
    files = {}
    for f in glob.glob(os.path.join(SW, "listings-*-????-??-??.jsonl")):
        m = re.match(r"listings-(.+)-(\d{4}-\d{2}-\d{2})\.jsonl$", os.path.basename(f))
        cid, d = m.group(1), m.group(2)
        if cid not in files or d > files[cid][0]: files[cid] = (d, f)
    L = []
    for cid, (d, f) in sorted(files.items()):
        for line in open(f, encoding="utf-8"): L.append(json.loads(line))
    return L, {c: d for c, (d, f) in files.items()}

def valid_key(k):
    if not k or "/" not in k: return False
    host, path = k.split("/", 1)
    if host in ("github.com", "gitlab.com", "bitbucket.org", "codeberg.org", "framagit.org") and path.count("/") < 1: return False
    return True

# ------------------------------------------------------------------ union-find
class UF:
    def __init__(self): self.p = {}
    def f(self, x):
        self.p.setdefault(x, x)
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]; x = self.p[x]
        return x
    def u(self, a, b):
        a, b = self.f(a), self.f(b)
        if a != b: self.p[max(a, b)] = min(a, b)

def vtuple(v):
    if not v: return None
    v = str(v).strip().lower().lstrip("v")
    nums = re.findall(r"\d+", v)
    if not nums or not re.match(r"^[\d]", v): return None
    return tuple(int(n) for n in nums[:4])

def parse_date(s):
    if not s: return None
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", str(s))
    if m: return datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    m = re.match(r"(\d{2})/(\d{2})/(\d{4})", str(s))
    if m: return datetime.date(int(m.group(3)), int(m.group(2)), int(m.group(1)))
    return None

def status_norm(l):
    s = (l.get("status_as_listed") or "").lower()
    if not s: return None
    if "archived" in s: return "archived"
    if "dereferenced" in s or "inactive" in s or "hidden" in s or "obsolete" in s: return "withdrawn"
    return "active"

def pub_name(l):
    p = l.get("publisher_as_listed")
    return (p or {}).get("name") if isinstance(p, dict) else None

def pub_similar(a, b):
    na, nb = norm_name(a), norm_name(b)
    if not na or not nb: return None
    if na == nb or na in nb or nb in na: return True
    ta = set(re.findall(r"[a-z0-9]{3,}", (a or "").lower())); tb = set(re.findall(r"[a-z0-9]{3,}", (b or "").lower()))
    if ta and tb and len(ta & tb) / len(ta | tb) >= 0.5: return True
    return False

PLACEHOLDER_VERSIONS = set()

LLM_CLASS = {}
_lc = os.path.join(REPO, "mapping", "taxonomy", "llm-classification.jsonl")
if os.path.exists(_lc):
    for _l in open(_lc, encoding="utf-8"):
        if _l.strip():
            _r = json.loads(_l); LLM_CLASS[_r["sw_id"]] = _r


def main():
    L, cat_dates = latest_listings()
    vc = collections.Counter((l["catalogue_id"], l.get("version_as_listed")) for l in L if l.get("version_as_listed"))
    nc = collections.Counter(l["catalogue_id"] for l in L)
    for (c, v), n in vc.items():
        if n >= 20 and n >= 0.05 * nc[c]: PLACEHOLDER_VERSIONS.add((c, v))   # e.g. OpenCatalogi "0.2" on 212 components
    byid = {l["listing_id"]: l for l in L}
    T = tax()
    health = {}
    hp = os.path.join(SW, "repo-health.jsonl")
    if os.path.exists(hp):
        for line in open(hp, encoding="utf-8"):
            try: r = json.loads(line); health[r["key"]] = r
            except Exception: pass
    from repo_health import derive_scope
    for r in health.values():
        if r.get("method") != "github-graphql" or r.get("result_res"): r["scope"] = derive_scope(r)

    # ---- repo key resolution: renames (GitHub API) + declared mirrors
    alias, mirror_of = {}, {}
    for k, h in health.items():
        if h.get("renamed_to"):
            nk = norm_repo(h["renamed_to"])
            if nk and nk != k: alias[k] = nk
        if h.get("mirror_of"):
            mk = norm_repo(h["mirror_of"])
            if valid_key(mk) and mk != k: mirror_of[k] = (mk, "GitHub API mirrorUrl", "https://" + k)
    for l in L:
        mo = (l.get("extra") or {}).get("mirror_of")
        if mo and l.get("repo_key"):
            mk = norm_repo(mo)
            if valid_key(mk) and mk != l["repo_key"]: mirror_of[l["repo_key"]] = (mk, "Forgejo mirror original_url", lid_url(l))
    def resolve(k):
        seen = set()
        while k in alias and k not in seen: seen.add(k); k = alias[k]
        return k
    for l in L:
        k = l.get("repo_key")
        l["_key"] = resolve(k) if valid_key(k) else None

    uf = UF(); method = collections.defaultdict(set)   # listing id -> methods that joined it
    bykey = collections.defaultdict(list)
    for l in L:
        uf.f(l["listing_id"])
        if l["_key"]: bykey[l["_key"]].append(l["listing_id"])
    def join(a, b, m):
        if uf.f(a) != uf.f(b): method[a].add(m); method[b].add(m)
        uf.u(a, b)
    # 1. same repo
    for k, ids in bykey.items():
        for i in ids[1:]: join(ids[0], i, "repo-url")
        for i in ids: method[i].add("repo-url") if len(ids) > 1 else None
    # 1b. mirrors -> same software, listing relation 'mirror'
    mirror_listing = {}
    for k, (mk, how, ev) in mirror_of.items():
        if k in bykey and resolve(mk) in bykey:
            for i in bykey[k]:
                join(i, bykey[resolve(mk)][0], "declared mirror"); mirror_listing[i] = (how, ev)
    # 2. publiccode url / DI aliases
    for l in L:
        ex = l.get("extra") or {}
        for u in [ex.get("pc_url")] + list(ex.get("aliases") or []):
            k = resolve(norm_repo(u)) if u else None
            if valid_key(k) and k != l["_key"] and k in bykey:
                join(l["listing_id"], bykey[k][0], "publiccode url/alias")
    # 2b. catalogue cross-links SILL <-> Comptoir
    crossed = 0
    for l in L:
        for cid, eid in (l.get("cross_ids") or {}).items():
            t = byid.get("%s:%s" % (cid, eid))
            if t: join(l["listing_id"], t["listing_id"], "catalogue cross-link"); crossed += 1
    # 3. Wikidata
    bywd = collections.defaultdict(list)
    for l in L:
        if l.get("wikidata") and re.match(r"^Q\d+$", str(l["wikidata"])): bywd[l["wikidata"]].append(l["listing_id"])
    for q, ids in bywd.items():
        for i in ids[1:]: join(ids[0], i, "wikidata")

    groups = collections.defaultdict(list)
    for l in L: groups[uf.f(l["listing_id"])].append(l)

    # ---- canonical records
    entities = []
    for f in glob.glob(os.path.join(REPO, "mapping/data/entities-*.jsonl")):
        for line in open(f, encoding="utf-8"):
            try: entities.append(json.loads(line))
            except Exception: pass
    forge_owner_entity = {}
    for e in entities:
        for u in e.get("forge_urls") or []:
            k = norm_repo(u)
            if k: forge_owner_entity.setdefault(k, e["id"])
    ent_by_name = {}
    for e in entities:
        for n in (e.get("name"), e.get("name_local")):
            if n: ent_by_name.setdefault(norm_name(n), e["id"])
    def owner_key(k):
        if not k: return None
        parts = k.split("/")
        return "/".join(parts[:2]) if len(parts) >= 2 else None

    prop = T["prop"]; prop_canon = prop["canonical_names"]; prop_cat = prop["category_of_product"]
    cat_subs = {cid: c.get("substitutes") or [] for cid, c in T["cats"].items()}

    software, rel, diffs = [], [], []
    l2sw = {}
    stats = collections.Counter()
    for root, ls in groups.items():
        keys = collections.Counter(l["_key"] for l in ls if l["_key"] and l["listing_id"] not in mirror_listing)
        pc_keys = {resolve(norm_repo((l.get("extra") or {}).get("pc_url"))) for l in ls if (l.get("extra") or {}).get("pc_url")}
        upstream = None
        if keys:
            upstream = sorted(keys, key=lambda k: (k not in pc_keys, -keys[k], not k.startswith("github.com"), k))[0]
        elif any(l["_key"] for l in ls):
            upstream = resolve(mirror_of.get(next(l["_key"] for l in ls if l["_key"]), (None,))[0] or next(l["_key"] for l in ls if l["_key"]))
        # primary listing
        def prio(l):
            ex = l.get("extra") or {}
            pcmatch = l["catalogue_id"] in PUBLICCODE_CATALOGUES and ex.get("pc_url") and resolve(norm_repo(ex["pc_url"])) == upstream
            hosted = l["catalogue_id"] in FORGE_CATALOGUES and l["_key"] == upstream
            cp = CAT_PRIORITY.index(l["catalogue_id"]) if l["catalogue_id"] in CAT_PRIORITY else 99
            return (not pcmatch, not hosted, l["_key"] != upstream, l["catalogue_id"] in AGGREGATORS, cp, l["listing_id"])
        ls.sort(key=prio)
        primary = ls[0]
        sw_id = "sw-" + hashlib.sha1((upstream or primary["listing_id"]).encode()).hexdigest()[:12]
        for l in ls: l2sw[l["listing_id"]] = sw_id
        h = health.get(upstream) if upstream else None
        lic_fam = sorted(set().union(*[licence_set(l.get("licence_as_listed")) for l in ls])) if ls else []
        SPDX = re.compile(r"^[A-Za-z0-9][A-Za-z0-9.+-]*(\s+(AND|OR|WITH)\s+[A-Za-z0-9][A-Za-z0-9.+-]*)*$")
        lic = sorted({str(l["licence_as_listed"]) for l in ls if l.get("licence_as_listed") and SPDX.match(str(l["licence_as_listed"]))
                      and re.search(r"\d|^(MIT|ISC|Zlib|Unlicense|BSD|MPL|CECILL-[BC]|Vim|PostgreSQL|WTFPL|0BSD|NOASSERTION)", str(l["licence_as_listed"]))} - {"NOASSERTION"})
        if h and h.get("licence_detected") and SPDX.match(h["licence_detected"]) and h["licence_detected"] != "NOASSERTION" and not lic: lic = [h["licence_detected"]]
        cats = sorted({c for l in ls for c in l.get("taxonomy_categories") or []})
        tax_src = "catalogues" if cats else None
        llm_c = LLM_CLASS.get(sw_id)
        if not cats and llm_c and llm_c.get("categories"):
            cats, tax_src = sorted(llm_c["categories"]), "llm"     # only where no catalogue gives a category (#25)
        doms = sorted({d for l in ls for d in l.get("taxonomy_domains") or []} | {c.split(".")[0] for c in cats})
        sectors = sorted({s for l in ls for s in l.get("used_in_sectors") or []})
        # maintainers (organisations)
        maint, seen = [], set()
        ok = owner_key(upstream)
        if ok and ok in forge_owner_entity:
            maint.append({"entity_id": forge_owner_entity[ok], "name": None, "source": "forge owner = entity forge_urls"}); seen.add(forge_owner_entity[ok])
        for l in ls:
            n = pub_name(l)
            if not n or norm_name(n) in seen: continue
            seen.add(norm_name(n))
            maint.append({"name": n, "id": (l.get("publisher_as_listed") or {}).get("id"), "entity_id": ent_by_name.get(norm_name(n)), "source": l["catalogue_id"]})
        # status
        last = [parse_date(l.get("last_update_as_listed")) for l in ls if l["catalogue_id"] in FORGE_CATALOGUES or "GitHub" in (l.get("metadata_format") or "") or l["catalogue_id"] == "fr-code-gouv"]
        last += [parse_date((l.get("extra") or {}).get("repo_last_commit")) for l in ls]
        if h: last.append(parse_date(h.get("pushed_at")))
        last = [d for d in last if d]
        last_activity = max(last) if last else None
        archived = bool(h and h.get("archived")) or (any(status_norm(l) == "archived" for l in ls if l["_key"] == upstream) and not any(status_norm(l) == "active" for l in ls if l["_key"] == upstream and l["catalogue_id"] in FORGE_CATALOGUES))
        mtypes = {(l.get("maintenance_type") or "").lower() for l in ls}
        if archived: status = "archived"
        elif last_activity and (datetime.date(2026, 12, 13) - last_activity).days > 730: status = "unmaintained"
        elif any("community" in m for m in mtypes): status = "maintained-by-community"
        elif h and h.get("scope") == "gone": status = "unmaintained"
        else: status = "active"
        # countries
        countries = set()
        for l in ls:
            if l.get("country") and l["country"] not in ("INT",): countries.add(l["country"])
        if not countries:
            for l in ls:
                c = CAT_COUNTRY.get(l["catalogue_id"])
                if c and c != "INT": countries.add(c)
        # substitutes
        subs = {}
        for l in ls:
            for x in l.get("similar_external") or []:
                if x.get("isLibreSoftware"): continue
                p = prop_canon.get(x.get("wikidata") or "") or prop_canon.get(x.get("name") or "")
                if not p: continue
                pc = set(prop_cat.get(p, []))
                accepted = bool(pc & set(cats))
                e = subs.setdefault(p, {"product": p, "wikidata": x.get("wikidata"), "basis": "sill-similar" if accepted else "sill-similar-unfiltered", "evidence": []})
                if accepted: e["basis"] = "sill-similar"
                e["evidence"].append({"source": "SILL similarExternalSoftwares", "url": lid_url(l)})
        for c in cats:
            for s in cat_subs.get(c, []):
                p = s["product"]
                if p in subs: continue
                subs[p] = {"product": p, "wikidata": s.get("wikidata"), "basis": "taxonomy-category", "category": c}
        subs = sorted(subs.values(), key=lambda s: ({"sill-similar": 0, "taxonomy-category": 1}.get(s["basis"], 2), s["product"]))
        firsts = [parse_date((l.get("extra") or {}).get(k)) for l in ls for k in ("created", "referenced_since")]
        firsts = [d for d in firsts if d]
        dup = collections.Counter(l["catalogue_id"] for l in ls)
        rec = {
            "sw_id": sw_id, "canonical_name": primary.get("name_as_listed") or (upstream or "").rsplit("/", 1)[-1],
            "upstream_repo": ("https://" + upstream) if upstream else None,
            "homepage": next((l.get("homepage") for l in ls if l.get("homepage")), None),
            "licence_spdx": lic, "licence_families": lic_fam, "primary_listing_id": primary["listing_id"],
            "taxonomy_categories": cats, "taxonomy_source": tax_src, "kind": (llm_c or {}).get("kind"), "taxonomy_domains": doms, "used_in_sectors": sectors,
            "substitutes": subs, "maintainers": maint, "status": status,
            "first_seen": min(firsts).isoformat() if firsts else None, "last_checked": DATE,
            "countries": sorted(countries), "listing_ids": [l["listing_id"] for l in ls],
            "catalogues": sorted({l["catalogue_id"] for l in ls}), "n_catalogues": len({l["catalogue_id"] for l in ls}),
            "wikidata": sorted({l["wikidata"] for l in ls if l.get("wikidata")}),
            "last_activity": last_activity.isoformat() if last_activity else None,
            "repo_health": ({"result": h.get("result_dc"), "scope": h.get("scope"), "archived": h.get("archived")} if h else None),
            "duplicate_listings_in": sorted(c for c, n in dup.items() if n > 1),
        }
        software.append(rec)
        # listing -> software relations
        for l in ls:
            if l["listing_id"] in mirror_listing:
                how, ev = mirror_listing[l["listing_id"]]
                rel.append({"from": l["listing_id"], "to": sw_id, "type": "mirror", "evidence_url": ev, "method": "repo-url (" + how + ")", "confidence": "high", "status": "confirmed"})
                continue
            ms = method.get(l["listing_id"]) or {"repo-url"}
            if l["_key"] and l["_key"] == upstream: m, conf = "repo-url", "high"
            elif "catalogue cross-link" in ms: m, conf = "catalogue cross-link", "high"
            elif "wikidata" in ms: m, conf = "wikidata", "medium"
            elif "publiccode url/alias" in ms: m, conf = "publiccode url/alias", "high"
            else: m, conf = sorted(ms)[0], "medium"
            rel.append({"from": l["listing_id"], "to": sw_id, "type": "same", "evidence_url": lid_url(l), "method": m, "confidence": conf, "status": "confirmed",
                        **({"primary": True} if l is primary else {})})
        # ---- typed differences between listings of the same software
        if len(ls) > 1:
            for i in range(len(ls)):
                for j in range(i + 1, len(ls)):
                    diffs.extend(compare(sw_id, ls[i], ls[j], mirror_listing, health))
        # listing vs forge licence + repo errors
        for l in ls:
            hh = health.get(l["_key"]) if l["_key"] else None
            if not hh: continue
            det = hh.get("licence_detected")
            if l.get("licence_as_listed") and det and "NOASSERTION" not in det and l["catalogue_id"] not in ("fr-code-gouv",) and "GitHub repository" not in (l.get("metadata_format") or ""):
                eq = licence_compatible_eq(l["licence_as_listed"], det)
                if eq is False:
                    diffs.append({"sw_id": sw_id, "a": l["listing_id"], "b": "forge:" + l["_key"], "relation": "listing-vs-forge", "field": "licence",
                                  "a_value": l["licence_as_listed"], "b_value": det, "comparison": "different", "type": "conflict",
                                  "evidence_url": "https://" + l["_key"], "note": "licence declared in the catalogue vs licence detected by the forge API"})
            if not looks_like_repo("https://" + l["_key"]): pass   # a homepage given as repository: not a forge URL, no 'error' diff
            elif hh.get("scope") == "auth-required":
                diffs.append({"sw_id": sw_id, "a": l["listing_id"], "b": "repo-health", "relation": "listing-vs-forge", "field": "repo_url",
                              "a_value": l.get("repo_url"), "b_value": "auth-required", "comparison": "not public", "type": "conflict",
                              "evidence_url": "mapping/software/repo-health.jsonl#" + l["_key"],
                              "note": "listed repository requires authentication from both routes (private repository or public project with restricted repository)"})
            elif hh.get("scope") == "gone":
                alt = [o for o in ls if o is not l and o["_key"] and (health.get(o["_key"]) or {}).get("scope") == "ok"]
                diffs.append({"sw_id": sw_id, "a": l["listing_id"], "b": (alt[0]["listing_id"] if alt else "repo-health"), "relation": "listing-vs-forge",
                              "field": "repo_url", "a_value": l.get("repo_url"), "b_value": (alt[0].get("repo_url") if alt else hh.get("result_dc")),
                              "comparison": "unreachable", "type": "error", "evidence_url": "mapping/software/repo-health.jsonl#" + l["_key"],
                              "note": "repository not found (%s / %s)" % (hh.get("result_dc"), hh.get("result_res"))})
            if hh.get("archived") and status_norm(l) == "active" and l["catalogue_id"] not in FORGE_CATALOGUES:
                diffs.append({"sw_id": sw_id, "a": l["listing_id"], "b": "forge:" + l["_key"], "relation": "listing-vs-forge", "field": "status",
                              "a_value": l.get("status_as_listed"), "b_value": "archived", "comparison": "different", "type": "stale",
                              "evidence_url": "https://" + l["_key"], "note": "catalogue lists as active a repository archived on the forge"})

    swmap = {s["sw_id"]: s for s in software}
    key2sw = {}
    for s in software:
        if s["upstream_repo"]: key2sw[norm_repo(s["upstream_repo"])] = s["sw_id"]
    for l in L:
        if l["_key"]: key2sw.setdefault(l["_key"], l2sw[l["listing_id"]])
    def target(url):
        k = resolve(norm_repo(url)) if url else None
        return (key2sw.get(k), k)

    # ---- software -> software relations
    seen_rel = set()
    def addrel(r):
        sig = (r["from"], r["to"], r["type"])
        if sig in seen_rel or r["from"] == r["to"]: return
        seen_rel.add(sig); rel.append(r)
    for l in L:
        sw = l2sw[l["listing_id"]]; ex = l.get("extra") or {}
        # forks
        for fu in [ex.get("forked_from"), ex.get("repo_forked_from")] + ([(health.get(l["_key"]) or {}).get("fork_of")] if l["_key"] else []):
            if not fu: continue
            t, k = target(fu)
            if k and k == l["_key"]: continue
            addrel({"from": sw, "to": t or ("repo:" + k if k else fu), "type": "fork", "evidence_url": l.get("repo_url"),
                    "method": "forge fork flag (%s)" % ("forge API" if fu == (health.get(l["_key"]) or {}).get("fork_of") else l["catalogue_id"]),
                    "confidence": "high", "status": "confirmed"})
        # publiccode isBasedOn -> variant (or fork if the forge also flags a fork)
        for b in l.get("is_based_on") or []:
            t, k = target(b)
            if not k or k == l["_key"]: continue
            addrel({"from": sw, "to": t or "repo:" + k, "type": "variant", "evidence_url": l.get("catalogue_entry_url"),
                    "method": "publiccode isBasedOn", "confidence": "high", "status": "confirmed"})
        # publiccode dependsOn (names only) -> depends-on; target by exact name among software with an identity
        for d in l.get("depends_on") or []:
            if d.get("kind") == "hardware": continue
            addrel({"from": sw, "to": "name:" + d["name"], "type": "depends-on", "evidence_url": l.get("catalogue_entry_url"),
                    "method": "publiccode dependsOn (%s)" % d.get("kind"), "confidence": "medium", "status": "confirmed",
                    "version_min": d.get("versionMin"), "optional": d.get("optional")})
        # OpenCatalogi applicationSuite -> component-of
        if ex.get("application_suite"):
            addrel({"from": sw, "to": "suite:" + ex["application_suite"], "type": "component-of", "evidence_url": l.get("catalogue_entry_url"),
                    "method": "OpenCatalogi applicationSuite", "confidence": "high", "status": "confirmed"})
        # SILL instances -> deployment by a body
        # (instances are in the raw SILL record; see below)
    # resolve depends-on names to software where the name is unambiguous among records with an identity (SILL/Comptoir/Wikidata)
    ident_names = collections.defaultdict(set)
    for s in software:
        if s["wikidata"] or any(c in ("fr-sill", "fr-comptoir", "dpga") for c in s["catalogues"]):
            for lid in s["listing_ids"]:
                if byid[lid]["catalogue_id"] in ("fr-sill", "fr-comptoir", "dpga", "it-developers-italia", "eu-oss-catalogue") or byid[lid].get("wikidata"):
                    ident_names[norm_name(byid[lid].get("name_as_listed"))].add(s["sw_id"])
    for r in rel:
        if r["type"] == "depends-on" and r["to"].startswith("name:"):
            c = ident_names.get(norm_name(r["to"][5:]))
            if c and len(c) == 1: r["to_resolved"] = next(iter(c)); r["note"] = "name resolved to a SILL/Comptoir/Wikidata record (exact normalised name)"
    # SILL instances (deployments)
    sill_raw = load_json(os.path.join(SW, "raw", "sill.json"), [])
    for s in sill_raw:
        sw = l2sw.get("fr-sill:%s" % s["id"])
        for ins in s.get("instances") or []:
            org = ins.get("organization")
            if not org or not sw: continue
            addrel({"from": sw, "to": "org:" + org, "type": "deployment", "evidence_url": "https://code.gouv.fr/sill/fr/software?id=%s" % s["id"],
                    "method": "SILL instances", "confidence": "high", "status": "confirmed", "entity_id": ent_by_name.get(norm_name(org)),
                    "target_audience": ins.get("targetAudience")})
    # openDesk distribution (official component list)
    od = load_json(os.path.join(REPO, "mapping/taxonomy/sources/opendesk-components-2026-12.json"), {})
    od_sw = ident_names.get(norm_name("openDesk")) or {s["sw_id"] for s in software if norm_name(s["canonical_name"]) == "opendesk"}
    od_from = sorted(od_sw)[0] if od_sw else "name:openDesk"
    for c in od.get("components", []):
        for comp in re.split(r",|/| and | ft\. ", c["component"]):
            comp = comp.strip()
            if not comp: continue
            cand = ident_names.get(norm_name(comp))
            addrel({"from": od_from, "to": (sorted(cand)[0] if cand and len(cand) == 1 else "name:" + comp), "type": "distribution",
                    "evidence_url": od.get("source_url"), "method": "openDesk README component list (name)", "confidence": "medium",
                    "status": "confirmed", "function": c["function"]})
    # successor-of from SILL dereferencing reasons that name a replacement present in the SILL
    sill_by_name = {norm_name(s["name"]): s["id"] for s in sill_raw}
    for s in sill_raw:
        d = s.get("dereferencing") or {}
        m = re.search(r"(?:remplac[ée]e? par|replaced by|successeur\s*:?|au profit de)\s+([^\.,;]+)", d.get("reason") or "", re.I)
        if m:
            tgt = sill_by_name.get(norm_name(m.group(1).strip()))
            if tgt and l2sw.get("fr-sill:%s" % tgt):
                addrel({"from": l2sw["fr-sill:%s" % tgt], "to": l2sw["fr-sill:%s" % s["id"]], "type": "successor-of",
                        "evidence_url": "https://code.gouv.fr/sill/fr/software?id=%s" % s["id"], "method": "SILL dereferencing reason", "confidence": "medium", "status": "confirmed"})
    # candidate mirrors: same owner/name path on two different hosts (not merged)
    path_idx = collections.defaultdict(set)
    for s in software:
        k = norm_repo(s["upstream_repo"]) if s["upstream_repo"] else None
        if k and k.count("/") == 2: path_idx[k.split("/", 1)[1]].add(s["sw_id"])
    for p, ids in path_idx.items():
        if 1 < len(ids) <= 4 and len(p.split("/")[1]) >= 4:
            ids = sorted(ids, key=lambda i: (not (swmap[i]["upstream_repo"] or "").startswith("https://github.com"), i))
            for o in ids[1:]:
                addrel({"from": o, "to": ids[0], "type": "mirror", "evidence_url": swmap[o]["upstream_repo"], "method": "repo path match across forges",
                        "confidence": "low", "status": "candidate", "note": "identical owner/name on two forges; confirm (mirror vs fork vs homonym)"})
    # name (+licence) candidates
    STOP = {"api", "app", "web", "website", "docs", "documentation", "frontend", "backend", "core", "server", "client", "github", "test", "tests",
            "demo", "template", "config", "infra", "infrastructure", "terraform", "helm", "charts", "deploy", "deployment", "scripts", "tools",
            "data", "portal", "portail", "site", "homepage", "landing", "ui", "admin", "common", "utils", "library", "sdk", "cli", "mobile",
            "android", "ios", "dashboard", "monitoring", "keycloak", "ansible", "website-v2", "design-system", "designsystem", "profile",
            "handbook", "playground", "sandbox", "workshop", "tutorial", "examples", "example", "presentation", "slides", "wiki", "blog"}
    byname = collections.defaultdict(list)
    for s in software:
        n = norm_name(s["canonical_name"])
        if len(n) >= 5 and n not in STOP: byname[n].append(s)
    related = {(r["from"], r["to"]) for r in rel} | {(r["to"], r["from"]) for r in rel}
    for n, ss in byname.items():
        if len(ss) < 2 or len(ss) > 6: continue
        for i in range(len(ss)):
            for j in range(i + 1, len(ss)):
                a, b = ss[i], ss[j]
                if (a["sw_id"], b["sw_id"]) in related: continue
                eq = licence_compatible_eq(" OR ".join(a["licence_families"]) or None, " OR ".join(b["licence_families"]) or None)
                if eq is False:
                    t, m, c = "same-name-different-software", "name match, licences differ", "medium"
                elif eq:
                    t, m, c = "same", "name+licence match", "low"
                else:
                    t, m, c = "same", "name match (licence unknown)", "very-low"
                addrel({"from": a["sw_id"], "to": b["sw_id"], "type": t, "evidence_url": a["upstream_repo"] or byid[a["primary_listing_id"]].get("catalogue_entry_url"),
                        "evidence_url_to": b["upstream_repo"] or byid[b["primary_listing_id"]].get("catalogue_entry_url"),
                        "method": m, "confidence": c, "status": "candidate", "note": "not merged: needs reviewer confirmation"})

    # ---- automated adjudication of candidates (#24): adjudications.jsonl written by adjudicate.py
    adj = {}
    ap = os.path.join(SW, "adjudications.jsonl")
    if os.path.exists(ap):
        for line in open(ap, encoding="utf-8"):
            if line.strip():
                x = json.loads(line); adj[(x["from"], x["to"])] = x
    DEC = {"mirror": ("mirror", "confirmed"), "fork": ("fork", "confirmed"), "same_software": ("same", "confirmed"),
           "different_software": ("same-name-different-software", "confirmed"), "unclear": (None, "candidate")}
    for r in rel:
        x = adj.get((r["from"], r["to"])) if r.get("status") == "candidate" else None
        if not x or x["decision"] not in DEC: continue
        t, s = DEC[x["decision"]]
        r["candidate_method"] = r["method"]
        if t: r["type"] = t
        r["status"], r["method"] = s, "adjudicated: " + x["method"]
        r["note"] = x.get("reason") or r.get("note")
        if x.get("model"): r["model"] = x["model"]
        r["adjudicated"] = x["date"]

    # ---- write
    def W(name, rows):
        with open(os.path.join(SW, name + ".tmp"), "w", encoding="utf-8") as f:
            for r in rows: f.write(json.dumps(r, ensure_ascii=False) + "\n")
        os.replace(os.path.join(SW, name + ".tmp"), os.path.join(SW, name))
    software.sort(key=lambda s: (-s["n_catalogues"], s["canonical_name"].lower() if s["canonical_name"] else ""))
    W("software.jsonl", software); W("relations.jsonl", rel); W("diffs.jsonl", diffs)

    # ---- stats for README
    st = {"generated": DATE, "listings_per_catalogue": dict(sorted(collections.Counter(l["catalogue_id"] for l in L).items(), key=lambda x: -x[1])),
          "catalogue_dates": cat_dates, "n_listings": len(L), "n_software": len(software),
          "software_by_n_catalogues": dict(sorted(collections.Counter(s["n_catalogues"] for s in software).items())),
          "listings_with_repo": sum(1 for l in L if l["_key"]),
          "merge_methods": dict(collections.Counter(r["method"] for r in rel if r["type"] in ("same", "mirror") and r["from"] in byid)),
          "relation_types": dict(collections.Counter((r["type"], r["status"]) and "%s (%s)" % (r["type"], r["status"]) for r in rel if r["from"] not in byid)),
          "listing_relations": dict(collections.Counter(r["type"] for r in rel if r["from"] in byid)),
          "diff_types": dict(collections.Counter(d["type"] for d in diffs)),
          "diff_fields": dict(collections.Counter("%s/%s" % (d["field"], d["type"]) for d in diffs)),
          "status": dict(collections.Counter(s["status"] for s in software)),
          "countries": dict(collections.Counter(c for s in software for c in s["countries"]).most_common()),
          "with_taxonomy": sum(1 for s in software if s["taxonomy_categories"]),
          "with_sectors": sum(1 for s in software if s["used_in_sectors"]),
          "duplicates_in_catalogue": dict(collections.Counter(c for s in software for c in s["duplicate_listings_in"])),
          "renames": len(alias), "declared_mirrors": len(mirror_of), "cross_links": crossed}
    sub = collections.Counter(); sub_direct = collections.Counter()
    for s in software:
        for x in s["substitutes"]:
            if x["basis"] == "sill-similar": sub_direct[x["product"]] += 1
            if x["basis"] in ("sill-similar", "taxonomy-category"): sub[x["product"]] += 1
    MS365 = re.compile(r"^Microsoft (Office|Word|Excel|PowerPoint|Outlook|Teams|SharePoint|OneNote|Access|Project|365|OneDrive|Exchange|Whiteboard|Clipchamp)")
    st["microsoft_365_by_product"] = {p: {"any_basis": sub[p], "sill_direct": sub_direct[p]} for p in sorted(sub, key=lambda x: -sub[x]) if MS365.match(p)}
    st["substitutes_top"] = dict(sub.most_common(40)); st["substitutes_direct_top"] = dict(sub_direct.most_common(40))
    st["alternatives_to_microsoft_365"] = {"software_any_basis": sum(1 for s in software if any(MS365.match(x["product"]) and x["basis"] != "sill-similar-unfiltered" for x in s["substitutes"])),
                                           "software_direct_sill": sum(1 for s in software if any(MS365.match(x["product"]) and x["basis"] == "sill-similar" for x in s["substitutes"]))}
    hc = collections.Counter(h.get("result_dc") for h in health.values()); hs = collections.Counter(h.get("scope") for h in health.values())
    st["repo_health"] = {"checked": len(health), "result_dc": dict(hc.most_common()), "scope": dict(hs.most_common()),
                         "result_res": dict(collections.Counter(h.get("result_res") for h in health.values() if h.get("result_res")).most_common()),
                         "archived": sum(1 for h in health.values() if h.get("archived")),
                         "licence_detected": sum(1 for h in health.values() if h.get("licence_detected")),
                         "datacenter_blocked_hosts": dict(collections.Counter(h["host"] for h in health.values() if h.get("scope") == "datacenter_blocked").most_common(20)),
                         "blocked_hosts": dict(collections.Counter(h["host"] for h in health.values() if h.get("scope") == "blocked_everywhere").most_common(20))}
    with open(os.path.join(SW, "build-stats.json"), "w", encoding="utf-8") as f: json.dump(st, f, ensure_ascii=False, indent=1); f.write("\n")
    print(json.dumps({k: st[k] for k in ("n_listings", "n_software", "relation_types", "diff_types", "status")}, indent=1))

def is_forge(l):
    return l["catalogue_id"] in FORGE_CATALOGUES or l["catalogue_id"] == "fr-code-gouv" or "GitHub repository" in (l.get("metadata_format") or "")

def compare(sw, a, b, mirror_listing, health):
    out = []
    rtype = "mirror" if a["listing_id"] in mirror_listing or b["listing_id"] in mirror_listing else "same"
    def D(field, av, bv, comp, typ, note=None):
        d = {"sw_id": sw, "a": a["listing_id"], "b": b["listing_id"], "relation": rtype, "field": field, "a_value": av, "b_value": bv, "comparison": comp, "type": typ}
        if note: d["note"] = note
        out.append(d)
    # licence
    la, lb = a.get("licence_as_listed"), b.get("licence_as_listed")
    if la and lb:
        if licence_compatible_eq(la, lb) is False: D("licence", la, lb, "different", "conflict")
    elif la or lb: D("licence", la, lb, "missing", "enrichment")
    # version
    va, vb = a.get("version_as_listed"), b.get("version_as_listed")
    if (a["catalogue_id"], va) in PLACEHOLDER_VERSIONS: va = None
    if (b["catalogue_id"], vb) in PLACEHOLDER_VERSIONS: vb = None
    ta, tb = vtuple(va), vtuple(vb)
    if ta and tb and ta != tb:
        D("version", va, vb, "ahead" if ta > tb else "behind", "stale", "the listing with the lower version is behind")
    elif (va and not vb) or (vb and not va):
        D("version", va, vb, "missing", "enrichment")
    # maintainer / publisher
    pa, pb = pub_name(a), pub_name(b)
    if is_forge(a) or is_forge(b): pa = pb = None    # forge owner logins are not comparable with body names
    if pa and pb:
        if pub_similar(pa, pb) is False: D("maintainer", pa, pb, "different", "scope" if rtype == "mirror" else "conflict")
    elif (pa or pb) and a["catalogue_id"] != "fr-sill" and b["catalogue_id"] != "fr-sill": D("maintainer", pa, pb, "missing", "enrichment")
    # maintenance type
    ma, mb = a.get("maintenance_type"), b.get("maintenance_type")
    if ma and mb and norm_name(ma)[:6] != norm_name(mb)[:6] and not (norm_name(ma) in norm_name(mb) or norm_name(mb) in norm_name(ma)):
        D("maintenance_type", ma, mb, "different", "conflict")
    # categories (after crosswalk)
    ca, cb = set(a.get("taxonomy_categories") or []), set(b.get("taxonomy_categories") or [])
    if ca and cb and ca != cb:
        if ca <= cb or cb <= ca: D("categories", sorted(ca), sorted(cb), "subset", "enrichment")
        elif ca & cb: D("categories", sorted(ca), sorted(cb), "overlap", "enrichment")
        else: D("categories", sorted(ca), sorted(cb), "different", "conflict")
    elif bool(ca) != bool(cb): D("categories", sorted(ca), sorted(cb), "missing", "enrichment")
    # status
    sa, sb = status_norm(a), status_norm(b)
    if sa and sb and sa != sb:
        h = health.get(a.get("_key") or b.get("_key") or "") or {}
        D("status", a.get("status_as_listed"), b.get("status_as_listed"), "different", "stale" if h.get("archived") else "conflict")
    # repo url
    ka, kb = a.get("_key"), b.get("_key")
    if ka and kb and ka != kb:
        pca = norm_repo((a.get("extra") or {}).get("pc_url")) if (a.get("extra") or {}).get("pc_url") else None
        pcb = norm_repo((b.get("extra") or {}).get("pc_url")) if (b.get("extra") or {}).get("pc_url") else None
        if pca == kb or pcb == ka:
            D("repo_url", a.get("repo_url"), b.get("repo_url"), "different", "scope", "metadata-only repository (publiccode.yml url points to the upstream)")
        else:
            D("repo_url", a.get("repo_url"), b.get("repo_url"), "different", "scope" if rtype == "mirror" else "conflict")
    elif bool(ka) != bool(kb): D("repo_url", a.get("repo_url"), b.get("repo_url"), "missing", "enrichment")
    # last update / staleness
    da, db = parse_date(a.get("last_update_as_listed")), parse_date(b.get("last_update_as_listed"))
    if da and db and abs((da - db).days) > 365:
        D("last_update", a.get("last_update_as_listed"), b.get("last_update_as_listed"), "newer" if da > db else "older", "stale",
          "%d days apart" % abs((da - db).days))
    # name
    na, nb = a.get("name_as_listed"), b.get("name_as_listed")
    if na and nb and norm_name(na) != norm_name(nb) and not (norm_name(na) in norm_name(nb) or norm_name(nb) in norm_name(na)):
        D("name", na, nb, "different", "scope", "naming differs (localisation, branding or catalogue convention)")
    # description presence, platforms, languages, metadata format
    if bool(a.get("description_as_listed")) != bool(b.get("description_as_listed")):
        D("description", bool(a.get("description_as_listed")), bool(b.get("description_as_listed")), "missing", "enrichment")
    for fld in ("platforms", "languages"):
        xa, xb = set(map(str, a.get(fld) or [])), set(map(str, b.get(fld) or []))
        if xa and xb and xa != xb: D(fld, sorted(xa), sorted(xb), "different", "enrichment" if (xa <= xb or xb <= xa) else "conflict")
        elif bool(xa) != bool(xb): D(fld, sorted(xa), sorted(xb), "missing", "enrichment")
    fa, fb = a.get("metadata_format"), b.get("metadata_format")
    if fa and fb and ("publiccode" in fa) != ("publiccode" in fb): D("metadata_format", fa, fb, "different", "enrichment")
    return out

if __name__ == "__main__":
    main()
    import make_readme; make_readme.main()
