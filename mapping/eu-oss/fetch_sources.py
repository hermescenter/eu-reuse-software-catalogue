"""Stage `eu-oss-sources` (network, light): read the *source lists* that the EU OSS Catalogue federates.

The EU OSS Catalogue (Interoperable Europe portal, Drupal module `eu_oss_catalogue`) pulls, once a day, a list of
repository URLs from each national "provider" and then reads publiccode.yml from each repository
(see HOW-IT-WORKS.md). This script reads the same provider lists, at the same endpoints the module is configured
with, so that coverage.py can measure what is lost between the source list and the EU catalogue.
It does NOT touch interoperable-europe.ec.europa.eu (rate-limited, see the stage contract).

Endpoints come from the public source of the module (digit-joinup-reference, web/modules/custom/eu_oss_catalogue/
src/Plugin/eu_oss_catalogue/Provider/*.php, commit 592e1973, read 2026-12-14). Polite: >= 6 s per host, read-only.
Output: mapping/eu-oss/sources-<date>.json  (repository URLs only, no persons).
Unreadable endpoints -> mapping/eu-oss/unreadable.json (merged by mapping/build_access_index.py).
"""
import datetime, json, os, sys, urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "mapping", "software", "harvest"))
from common import fetch, norm_repo  # noqa: E402

DATE = os.environ.get("EUOSS_DATE", datetime.date.today().isoformat())
MODULE = "https://gitlab.dhs.tech.ec.europa.eu/ec-europa/digit-joinup-reference/-/tree/master/web/modules/custom/eu_oss_catalogue"

# provider id (as in the module) -> endpoints [(url, root keys, url key)]
URL_LISTS = {
    "awesome_code_gouv_fr": [("https://code.gouv.fr/data/awesome.json", [], "url")],
    "imio": [("https://raw.githubusercontent.com/Fedict/ospo/refs/heads/main/projects.json", ["projects"], "code_url")],
    "avoinkoodi_fi": [("http://avoinkoodi.fi/projects.json", ["projects"], "code_url"),
                      ("http://avoinkoodi.fi/municipalityprojects.json", ["municipalityprojects"], "code_url"),
                      ("http://avoinkoodi.fi/eduprojects.json", ["eduprojects"], "code_url")],
    "offentligkod_se": [("https://offentligkod.se/api/", ["katalog"], "url")],
    # "Other": manual list maintained by merge requests on code.europa.eu (see federation.json for the evidence)
    "custom_other": [("https://code.europa.eu/api/v4/projects/1328/repository/files/projects.json/raw?ref=main", ["projects"], "url")],
}
DI = "https://api.developers.italia.it/v1/software?page[size]=100&all=false"   # same query as the module (all=false: active only)
NL = "https://api.developer.overheid.nl/oss-register/v1/repositories?publiccode=true&perPage=100&page=1"


def dig(obj, keys):
    for k in keys:
        obj = obj.get(k) if isinstance(obj, dict) else None
    return obj


def raw_publiccode_url(key):
    """Same raw-file URLs as the EU OSS conf CI (.gitlab-ci.yml): HEAD/publiccode.yml on GitHub, GitLab, Codeberg."""
    host, _, path = key.partition("/")
    if host == "github.com" and path.count("/") == 1:
        return f"https://raw.githubusercontent.com/{path}/HEAD/publiccode.yml"
    if "gitlab" in host or host in ("code.europa.eu",):
        return f"https://{key}/-/raw/HEAD/publiccode.yml"
    if host == "codeberg.org" and path.count("/") == 1:
        return f"https://{key}/raw/branch/HEAD/publiccode.yml"
    return None


def check_publiccode(out):
    """For source-list URLs that the EU OSS Catalogue does not show, check whether the repository has a publiccode.yml."""
    import glob
    eu = sorted(glob.glob(os.path.join(ROOT, "mapping", "software", "listings-eu-oss-catalogue-*.jsonl")))
    keys = set()
    if eu:
        with open(eu[-1], encoding="utf-8") as f:
            keys = {json.loads(l).get("repo_key") for l in f if l.strip()}
    for pid, s in out["sources"].items():
        if pid == "developers_italia":
            continue          # every record is a publiccode.yml by construction
        for u in s["urls"]:
            k = u.get("repo_key")
            if not k or k in keys:
                continue
            raw = raw_publiccode_url(k)
            if not raw:
                u["publiccode_yml"] = "not checked (host/URL form)"; continue
            st, body = fetch(raw, accept="text/plain", pace=2, retries=2)
            u["publiccode_yml"] = "present" if st == 200 and b"publiccodeYmlVersion" in body[:4000] else ("absent" if st in (404, 401, 403) or st == 200 else f"HTTP {st}")
            u["publiccode_checked"] = DATE
            if st == 200 and b"publiccodeYmlVersion" in body[:4000]:
                m = [ln for ln in body.decode("utf-8", "replace").splitlines() if ln.startswith("publiccodeYmlVersion")]
                u["publiccode_version"] = m[0].split(":", 1)[1].strip().strip("'\"") if m else None


def main():
    out = {"generated": DATE, "method": "read the provider endpoints configured in the EU OSS Catalogue module; >= 6 s per host",
           "module_source": MODULE, "sources": {}}
    unreadable = []
    for pid, eps in URL_LISTS.items():
        urls, notes = [], []
        for url, root, key in eps:
            st, body = fetch(url, pace=6)
            if st != 200:
                notes.append(f"{url}: HTTP {st}")
                unreadable.append({"url": url, "reason": f"HTTP {st}", "wanted": f"source list of EU OSS provider '{pid}' (track S / eu-oss)", "country": None})
                continue
            try:
                data = json.loads(body.decode("utf-8", "replace"))
            except ValueError:
                notes.append(f"{url}: not JSON"); continue
            items = dig(data, root) if root else data
            for it in items or []:
                u = it.get(key) if isinstance(it, dict) else None
                if u: urls.append(u)
        out["sources"][pid] = {"endpoints": [e[0] for e in eps], "fetched": DATE, "n": len(urls),
                               "urls": [{"url": u, "repo_key": norm_repo(u)} for u in urls], "notes": notes}
        print(pid, len(urls), notes, flush=True)
    # Developers Italia: paginated JSON:API, url from the record
    urls, nxt, pages = [], DI, 0
    while nxt and pages < 50:
        st, body = fetch(nxt, pace=6); pages += 1
        if st != 200:
            unreadable.append({"url": nxt, "reason": f"HTTP {st}", "wanted": "Developers Italia active software list (eu-oss)", "country": "IT"}); break
        d = json.loads(body.decode("utf-8", "replace"))
        for it in d.get("data", []):
            if it.get("url"): urls.append(it["url"])
        n = (d.get("links") or {}).get("next")
        nxt = urllib.parse.urljoin("https://api.developers.italia.it/v1/software", n) if n else None
    out["sources"]["developers_italia"] = {"endpoints": [DI], "fetched": DATE, "n": len(urls),
                                           "urls": [{"url": u, "repo_key": norm_repo(u)} for u in urls], "notes": []}
    print("developers_italia", len(urls), flush=True)
    # Developer Overheid: the register API needs a key (the module reads JOINUP_OSS_DEVELOPER_OVERHEID_REPO_KEY)
    st, _ = fetch(NL, pace=6, retries=1)
    out["sources"]["developer_overheid"] = {"endpoints": [NL], "fetched": DATE, "n": None, "urls": [],
                                            "notes": [f"HTTP {st} without API key (key required; not requested)"]}
    if st != 200:
        unreadable.append({"url": NL, "reason": f"HTTP {st}: API key required", "wanted": "NL OSS register entries with publiccode.yml, as read by the EU OSS Catalogue", "country": "NL"})
    check_publiccode(out)
    for pid in ("open_code", "code_europa_eu", "arte", "dmrid_dits", "ogcio", "city_of_ghent"):
        out["sources"][pid] = {"endpoints": [], "fetched": DATE, "n": None, "urls": [],
                               "notes": ["hosting-platform scan (every public project/repository of the instance or organisation with a publiccode.yml on the default branch); not enumerated here"]}
    with open(os.path.join(HERE, f"sources-{DATE}.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    up = os.path.join(HERE, "unreadable.json")
    old = json.load(open(up, encoding="utf-8")) if os.path.exists(up) else []
    keep = [u for u in old if u.get("added_by") != "fetch_sources.py"]
    for u in unreadable:
        u["added_by"] = "fetch_sources.py"; u["checked"] = DATE
    with open(up, "w", encoding="utf-8") as f:
        json.dump(keep + unreadable, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
