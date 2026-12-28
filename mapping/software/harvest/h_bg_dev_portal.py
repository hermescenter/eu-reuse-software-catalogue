"""dev.egov.bg (BG): developers portal of the Bulgarian e-government ministry, register of software developments
('Софтуерни разработки', https://dev.egov.bg/PDev/softwareDevelopmentsList.jsf?idDev=1).

JSF/PrimeFaces application, but no headless browser is needed:
  1. GET the list page (session cookie + javax.faces.ViewState; the table is empty until a search is made);
  2. POST the empty search as a PrimeFaces partial/ajax request -> first 15 rows and rowCount;
  3. POST the DataTable pagination requests (15 rows each; a larger page size is refused by the server);
  4. GET each detail page softwareDevelopment.jsf?idObj=<id>&idDev=1 (stateless): annotation, licence,
     'Линк към проект от GitLab' (repository on git.egov.bg, the join key with bg-git-egov), environment, DBMS.
The sub-list 'Разработки на ДАЕУ' (idDev=2) is read once to flag the agency's own developments
(idDev=3 'Други разработки' is the complement).

Read-only, public pages, no login; >= 5 s between requests; raw responses cached in raw/bg-dev-portal/ (resumable).
Not recorded: the contractors' names (private companies: neutrality rule, only their number is kept; the names stay
in the git-ignored raw cache) and the 'user who set the status' field (personal data, blanked before caching).
"""
import sys, os, re, html, http.cookiejar
sys.path.insert(0, os.path.dirname(__file__))
from common import *

CID = "bg-dev-portal"
BASE = "https://dev.egov.bg/PDev/"
LIST = BASE + "softwareDevelopmentsList.jsf"
LIST_URL = LIST + "?idDev=1"
DAEU_URL = BASE + "softwareDevListDaeu.jsf?idDev=2"
DETAIL = BASE + "softwareDevelopment.jsf?idObj=%s&idDev=1"
HOST = "dev.egov.bg"
MAX_REQUESTS = 600
ROWS = 15
_n = [0]

STATUS = {"в разработка": "in development", "завършена": "completed", "прекратена": "terminated"}
KIND = {"АИС": "information system (АИС)", "web-услуга": "web service", "библиотека": "library", "интерфейс": "interface"}
LICENCE = {"EUPL (European Union Public License)": "EUPL", "GPL (General Public License) 3.0": "GPL-3.0",
           "AGPL (Affero General Public License)": "AGPL", "LGPL (Lesser General Public License)": "LGPL",
           "Apache License 2.0": "Apache-2.0", "MIT License": "MIT", "Mozilla Public License 2.0": "MPL-2.0",
           "New BSD license": "BSD-3-Clause"}

_cj = http.cookiejar.CookieJar()
_op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(_cj))

def req(url, data=None, ajax=False, referer=None):
    """Paced request with the session cookie jar. Returns (status, text)."""
    for attempt in range(3):
        if _n[0] >= MAX_REQUESTS: raise RuntimeError("request cap reached (%d)" % MAX_REQUESTS)
        wait(HOST); _n[0] += 1
        h = {"User-Agent": UA, "Accept": "application/xml, text/xml, */*; q=0.01" if ajax else "text/html"}
        if referer: h["Referer"] = referer
        if data is not None: h["Content-Type"] = "application/x-www-form-urlencoded; charset=UTF-8"
        if ajax: h.update({"Faces-Request": "partial/ajax", "X-Requested-With": "XMLHttpRequest"})
        r = urllib.request.Request(url, data=urllib.parse.urlencode(data).encode() if data is not None else None, headers=h)
        try:
            with _op.open(r, timeout=90) as f: st, body, ra = f.status, f.read(), None
        except urllib.error.HTTPError as e:
            st, body, ra = e.code, e.read(), e.headers.get("Retry-After")
        except Exception as e:
            st, body, ra = 0, str(e).encode(), None
        if st in (0, 429, 502, 503, 504) and attempt < 2:
            time.sleep(int(ra) if ra and ra.isdigit() else 30 * (attempt + 1)); continue
        return st, body.decode("utf-8", "replace")
    return st, body.decode("utf-8", "replace")

def scrub(t):
    """Blank the personal field and the session ids before caching."""
    t = re.sub(r'(<input id="stUsr"[^>]*?value=")[^"]*"', r'\1"', t)
    return re.sub(r";jsessionid=[\w.\-]+", "", t)

def rd(p):
    try:
        with open(p, encoding="utf-8") as f: return f.read()
    except FileNotFoundError: return None

def wr(p, t):
    with open(p + ".tmp", "w", encoding="utf-8") as f: f.write(t)
    os.replace(p + ".tmp", p)

def txt(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()

def iso(d):
    m = re.match(r"^(\d{2})\.(\d{2})\.(\d{4})$", (d or "").strip())
    return "%s-%s-%s" % (m.group(3), m.group(2), m.group(1)) if m else None

# ------------------------------------------------------------------ list
def form_fields(page):
    """Every field of form 'formSDList' with its default value (ids of unnamed fields change between releases)."""
    m = re.search(r'<form id="formSDList".*?</form>', page, re.S)
    f = m.group(0)
    d = {}
    for tag in re.findall(r"<input[^>]*>", f):
        n = re.search(r'name="([^"]+)"', tag); t = re.search(r'type="([^"]+)"', tag); v = re.search(r'value="([^"]*)"', tag)
        if not n or n.group(1).endswith("_focus"): continue
        if t and t.group(1) == "radio":
            if "checked=" in tag: d[n.group(1)] = v.group(1) if v else ""
            continue
        d[n.group(1)] = html.unescape(v.group(1)) if v else ""
    for n in re.findall(r'<select[^>]*name="([^"]+)"(?![^>]*multiple)', f):
        if not n.endswith("reflowDD"): d[n] = ""
    return d

def parse_rows(t):
    out = []
    for tr in re.findall(r'<tr data-ri="\d+".*?</tr>', t, re.S):
        td = re.findall(r'<td role="gridcell"[^>]*>(.*?)</td>', tr, re.S)
        if len(td) < 8: continue
        cl = re.search(r'responseSubjectsView\.jsf\?idObj=(\d+)', td[4])
        dates = dict(re.findall(r'(Начална дата на разработка|Крайна дата на разработка|Дата на статуса):\s*([\d.]*)', td[6]))
        st = re.search(r'<span id="[^"]*:st">([^<]*)</span>', td[6])
        out.append(dict(id=txt(td[1]), name=txt(td[2]), kind=txt(td[3]),
                        client=txt(td[4]), client_id=cl.group(1) if cl else None,
                        contractors_count=len(re.findall(r'responseSubjectsView\.jsf', td[5])),
                        status=txt(st.group(1)) if st else None,
                        start=iso(dates.get("Начална дата на разработка")), end=iso(dates.get("Крайна дата на разработка")),
                        status_date=iso(dates.get("Дата на статуса")), licence=txt(td[7])))
    return out

def harvest_list(d, refresh):
    """-> (rows, declared row count). Pages cached as list-<first>.xml; a missing page restarts the session."""
    meta = load_json(os.path.join(d, "list-meta.json"))
    def cached():
        if not meta: return None
        rows = []
        for first in range(0, meta["rowCount"], ROWS):
            t = rd(os.path.join(d, "list-%d.xml" % first))
            if t is None: return None
            rows += parse_rows(t)
        return rows
    if not refresh:
        rows = cached()
        if rows is not None: return rows, meta["rowCount"]
    st, page = req(LIST_URL)
    if st != 200: raise RuntimeError("HTTP %s %s" % (st, LIST_URL))
    vs = re.search(r'name="javax.faces.ViewState"[^>]*value="([^"]+)"', page).group(1)
    base = form_fields(page); base["javax.faces.ViewState"] = vs
    s = dict(base); s.update({"javax.faces.partial.ajax": "true", "javax.faces.source": "formSDList:btnSearch",
                              "javax.faces.partial.execute": "@all", "javax.faces.partial.render": "formSDList:panelTable",
                              "formSDList:btnSearch": "formSDList:btnSearch", "fromBtnSearch": "1"})
    st, t = req(LIST, s, ajax=True, referer=LIST_URL)
    m = re.search(r"rowCount:(\d+)", t)
    if st != 200 or not m: raise RuntimeError("search failed: HTTP %s, %d bytes" % (st, len(t)))
    total = int(m.group(1))
    wr(os.path.join(d, "list-0.xml"), scrub(t))
    for first in range(ROWS, total, ROWS):
        p = dict(base); p.update({"javax.faces.partial.ajax": "true", "javax.faces.source": "formSDList:tbl",
                                  "javax.faces.partial.execute": "formSDList:tbl", "javax.faces.partial.render": "formSDList:tbl",
                                  "formSDList:tbl": "formSDList:tbl", "formSDList:tbl_pagination": "true",
                                  "formSDList:tbl_first": str(first), "formSDList:tbl_rows": str(ROWS),
                                  "formSDList:tbl_encodeFeature": "true"})
        st, t = req(LIST, p, ajax=True, referer=LIST_URL)
        if st != 200 or "<tr data-ri" not in t: raise RuntimeError("page first=%d failed: HTTP %s" % (first, st))
        wr(os.path.join(d, "list-%d.xml" % first), scrub(t))
    meta = {"rowCount": total, "retrieved": DATE, "url": LIST_URL}
    save_json(os.path.join(d, "list-meta.json"), meta)
    return cached(), total

# ------------------------------------------------------------------ detail
def inp(h, id_):
    m = re.search(r'<input id="%s"[^>]*?\svalue="([^"]*)"' % re.escape(id_), h)
    return html.unescape(m.group(1)).strip() if m else None

def sel(h, id_):
    m = re.search(r'<select id="%s".*?</select>' % re.escape(id_), h, re.S)
    if not m: return None
    o = re.search(r'<option value="[^"]*" selected="selected"[^>]*>([^<]*)</option>', m.group(0))
    return html.unescape(o.group(1)).strip() or None if o else None

def panel(h, title):
    m = re.search(r'<span class="ui-panel-title">%s</span>(.*?)(?=<span class="ui-panel-title">|<footer|$)' % re.escape(title), h, re.S)
    return m.group(1) if m else ""

def kind_ver(block):
    """Repeated '<select> + ver. <input>' groups of the environment / DBMS / application-server panels."""
    out = []
    for g in re.split(r'(?=<select id="\w+:\d+:\w+_input")', block)[1:]:
        o = re.search(r'<option value="[^"]*" selected="selected"[^>]*>([^<]*)</option>', g)
        v = re.search(r'<input id="\w+:\d+:\w+"[^>]*type="text"[^>]*?\svalue="([^"]*)"', g)
        name = html.unescape(o.group(1)).strip() if o else ""
        ver = html.unescape(v.group(1)).strip() if v else ""
        if name: out.append((name + " " + ver).strip())
    return out

def parse_detail(h):
    d = {}
    d["name"] = inp(h, "softTitle")
    m = re.search(r'<textarea id="anot"[^>]*>(.*?)</textarea>', h, re.S)
    d["annotation"] = html.unescape(m.group(1)).strip() if m else None
    m = re.search(r'<input id="compVzl:[^"]*_input"[^>]*?\svalue="([^"]*)"', h)
    d["client"] = html.unescape(m.group(1)).strip() if m else None
    m = re.search(r'<select id="compIzp:autoComplM_hinput".*?</select>', h, re.S)
    d["contractors_count"] = len(re.findall(r"<option ", m.group(0))) if m else None
    d["kind"] = sel(h, "typeSoft_input")
    d["budget"] = inp(h, "budjet_input")
    d["project"] = sel(h, "projectSoft_input")
    m = re.search(r'<a href="([^"]+)"[^>]*>\s*\(линк към профил', h)
    d["project_url"] = html.unescape(m.group(1)) if m and m.group(1).startswith("http") else None   # 'pageNotFound.jsf' when not set
    d["start"] = iso(inp(h, "dateFrom_input")); d["end"] = iso(inp(h, "endDate_input"))
    m = re.search(r'<input id="(j_idt\d+)_input"[^>]*type="checkbox"([^>]*)>', panel(h, "Софтуерна разработка"))
    d["certified"] = ("checked=" in m.group(2)) if m else None
    d["protocol_no"] = inp(h, "protNom"); d["protocol_date"] = iso(inp(h, "ocenkaDate_input"))
    d["licence"] = sel(h, "slicense_input")
    d["gitlab_name"] = inp(h, "mnemonics")
    m = re.search(r'<a href="([^"]+)"[^>]*>\s*Линк към проект от GitLab', h)
    d["gitlab_url"] = html.unescape(m.group(1)).strip() if m else None
    d["status"] = sel(h, "vidStatus_input"); d["status_date"] = iso(inp(h, "statusDate_input"))
    d["status_reason"] = txt(re.search(r'<span id="vidReason">(.*?)</span>', h, re.S).group(1)) if '<span id="vidReason">' in h else None
    d["environments"] = kind_ver(panel(h, "Среда, в която е реализирана разработката"))
    d["dbms"] = kind_ver(panel(h, "Система за управление на базата данни (СУБД)"))
    d["app_servers"] = kind_ver(panel(h, "Приложен сървер"))
    vers = []
    for tr in re.findall(r'<tr data-ri="\d+".*?</tr>', panel(h, "Версии на софтуера"), re.S):
        # columns: no., view button, semantic name, date added, status (+ 'Дата на статуса: ...')
        td = [txt(re.sub(r"<script.*?</script>", "", x, flags=re.S)) for x in re.findall(r'<td role="gridcell"[^>]*>(.*?)</td>', tr, re.S)]
        if len(td) >= 5 and td[2]:
            vers.append({"version": td[2], "date": iso(td[3]) or td[3], "status": re.sub(r"\s*Дата на статуса.*$", "", td[4])})
    d["versions"] = vers
    return d

def main(refresh=False):
    d = cache_path("bg-dev-portal", "x")[:-2]
    quiet = bool(os.environ.get("HARVEST_NO_UNREADABLE"))   # do not touch unreadable.json (parallel runs)
    try:
        lrows, total = harvest_list(d, refresh)
    except Exception as e:
        if not quiet: add_unreadable(LIST_URL, "JSF search/pagination failed: %s" % str(e)[:200], "register of software developments (list)", "BG")
        raise
    if len(lrows) != total: print("!! list rows %d != rowCount %d" % (len(lrows), total))
    # the agency's own developments (one page, <= 15 rows; if it grows, the flag is only set for the first page)
    p = os.path.join(d, "daeu.html")
    if refresh or rd(p) is None:
        st, t = req(DAEU_URL)
        wr(p, scrub(t) if st == 200 else "")
    daeu = {r["id"] for r in parse_rows(rd(p))}
    rows, missing = [], []
    for lr in lrows:
        p = os.path.join(d, "detail-%s.html" % lr["id"])
        h = None if refresh else rd(p)
        if not h:
            try:
                st, h = req(DETAIL % lr["id"])
            except RuntimeError as e:
                print("!!", e); st, h = 0, ""
            if st == 200 and 'id="softTitle"' in h: wr(p, scrub(h))
            else: h = ""; missing.append(lr["id"])
        dt = parse_detail(h) if h else {}
        url = DETAIL % lr["id"]
        g = dt.get("gitlab_url")
        if g and not re.match(r"^https?://", g): g = None
        licence = dt.get("licence") or lr["licence"]
        status = dt.get("status") or lr["status"]
        kind = dt.get("kind") or lr["kind"]
        name = dt.get("name") or lr["name"]
        vers = dt.get("versions") or []
        rows.append(dict(
            catalogue_entry_id=lr["id"], catalogue_entry_url=url, name_as_listed=name,
            description_as_listed={"bg": dt.get("annotation")} if dt.get("annotation") else None,
            repo_url=g if g and looks_like_repo(g) else None,
            homepage=g if g and not looks_like_repo(g) else None,
            version_as_listed=vers[-1]["version"] if vers else None,
            licence_as_listed=LICENCE.get(licence, licence) if licence else None,
            publisher_as_listed={"name": dt.get("client") or lr["client"], "id": lr["client_id"], "role": "contracting body (Възложител)"},
            maintainer_as_listed={"type": "contract", "contractors_count": dt.get("contractors_count") if dt.get("contractors_count") is not None else lr["contractors_count"]},
            categories_as_listed=[kind] if kind else None,
            metadata_format="own (dev.egov.bg register, HTML)",
            status_as_listed=STATUS.get(status, status),
            last_update_as_listed=dt.get("status_date") or lr["status_date"],
            release_date=dt.get("end") or lr["end"],
            software_type=KIND.get(kind, kind),
            platforms=dt.get("environments"),
            country="BG",
            raw_hash=sha({"list": lr, "detail": dt}),
            licence_label=licence, status_label=status, start_date=dt.get("start") or lr["start"],
            budget_as_listed=dt.get("budget"), project_as_listed=dt.get("project"), project_url=dt.get("project_url"),
            certified_by_agency=dt.get("certified"), protocol_number=dt.get("protocol_no"), protocol_date=dt.get("protocol_date"),
            gitlab_project_name=dt.get("gitlab_name"), status_reason=dt.get("status_reason"),
            dbms=dt.get("dbms"), application_servers=dt.get("app_servers"), versions=vers,
            sublist="daeu" if lr["id"] in daeu else "other",
            detail_read=bool(h),
        ))
    write_listings(CID, rows)
    with_repo = sum(1 for r in rows if r.get("repo_url"))
    print("rows %d (declared %d), details missing %d %s, with repository %d, requests %d" % (len(rows), total, len(missing), missing[:20], with_repo, _n[0]))
    if quiet: return
    if missing:
        add_unreadable(BASE + "softwareDevelopment.jsf", "%d detail pages not read: ids %s" % (len(missing), ",".join(missing[:50])), "annotation, licence and repository link per development", "BG")
    else:
        clear_unreadable(LIST_URL); clear_unreadable(BASE + "softwareDevelopment.jsf")

if __name__ == "__main__":
    main("--refresh" in sys.argv)
