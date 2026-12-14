"""Stage `eu-oss-coverage` (offline): how much of what we harvested is in the EU OSS Catalogue, and what is lost on the way.

Reads (all in the repo):
  mapping/software/listings-*.jsonl      catalogue entries as published (latest file per catalogue)
  mapping/software/software.jsonl        canonical software (listing ids, countries, status, repository health)
  mapping/software/diffs.jsonl           typed differences between listings of the same software
  mapping/software/repo-health.jsonl     reachability / archived flag per repository
  mapping/eu-oss/federation.json         EU OSS providers and the catalogues they correspond to (curated, with evidence)
  mapping/eu-oss/sources-*.json          the providers' own source lists (fetch_sources.py; latest file)
  mapping/catalogue-audit/audit.json     catalogue names, kinds, countries
Writes:
  mapping/eu-oss/coverage.json           all numbers below, machine-readable
  mapping/eu-oss/GAPS.md                 the same, for people

Definitions (see GAPS.md "Method"): a software record is "in the EU OSS Catalogue" when one of its listings is an
EU OSS listing (matching by normalised repository URL, mapping/SOFTWARE-IDENTITY.md). "Not listed" is a research gap,
not proof of absence (e.g. a repository listed under another URL).
"""
import collections, datetime, glob, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SW = os.path.join(ROOT, "mapping", "software")
EU = "eu-oss-catalogue"
CURATED_KINDS = {"catalogue", "registry", "aggregator"}
NOT_CURATED = {"fr-code-gouv", "nl-oss-register"}   # repository-level dumps/registers, kept with the forges
PUBLICCODE_FIELDS_MAPPED = ["name", "url", "landingURL", "logo", "categories", "developmentStatus", "softwareType", "platforms",
                            "releaseDate", "softwareVersion", "legal.license", "legal.mainCopyrightOwner", "maintenance.type",
                            "maintenance.contacts", "maintenance.contractors", "localisation.availableLanguages",
                            "intendedAudience.scope", "usedBy", "publiccodeYmlVersion",
                            "description.<lang>.shortDescription", "description.<lang>.longDescription",
                            "description.<lang>.features", "description.<lang>.documentation", "description.<lang>.screenshots"]
PUBLICCODE_FIELDS_NOT_MAPPED = ["applicationSuite", "isBasedOn", "dependsOn (open/proprietary/hardware)", "roadmap", "inputTypes", "outputTypes",
                                "intendedAudience.countries", "intendedAudience.unsupportedCountries", "localisation.localisationReady",
                                "legal.repoOwner", "legal.authorsFile", "description.<lang>.apiDocumentation", "description.<lang>.videos",
                                "description.<lang>.awards", "organisation (uri, v0.4+)", "fundedBy", "maintenance.contractors.until/website (partly kept in contractor node)",
                                "it.* country section (accessibility conformance, interoperability, riuso codiceIPA, SPID/CIE/pagoPA/ANPR)",
                                "other country sections and extension keys"]
MODULE_FIELDS = ("https://gitlab.dhs.tech.ec.europa.eu/ec-europa/digit-joinup-reference/-/tree/"
                 "592e197317c563a2afa0348878fecda3de6e94b9/web/modules/custom/eu_oss_catalogue/config/install")
SUPPORTED_HOSTS = {"github.com": "GitHub", "gitlab.com": "gitlab.com", "bitbucket.org": "Bitbucket"}
UNSUPPORTED_HINT = re.compile(r"codeberg|forgejo|gitea|code\.overheid\.nl|sourceforge|sr\.ht|savannah|framagit-ce-no", re.I)


def jl(path):
    with open(path, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                yield json.loads(line)


def latest_listing_files():
    by = {}
    for p in glob.glob(os.path.join(SW, "listings-*-????-??-??.jsonl")):
        m = re.match(r"listings-(.+)-(\d{4}-\d{2}-\d{2})\.jsonl$", os.path.basename(p))
        if m and (m[1] not in by or m[2] > by[m[1]][0]):
            by[m[1]] = (m[2], p)
    return by


def pct(a, b):
    return round(100.0 * a / b, 1) if b else None


def host_family(key):
    if not key:
        return "not a repository URL"
    host = key.split("/", 1)[0]
    if host in SUPPORTED_HOSTS:
        return SUPPORTED_HOSTS[host]
    if UNSUPPORTED_HINT.search(host):
        return "forge without a plugin (Forgejo/Gitea/other)"
    if "gitlab" in host or host in {"code.europa.eu", "koodivaramu.eesti.ee", "code.gov.cz"}:
        return "self-hosted GitLab"
    return "other host"


def is_curated(cid, audit):
    return cid != EU and cid not in NOT_CURATED and audit.get(cid, {}).get("kind") in CURATED_KINDS


ACTIVE = ("active", "maintained-by-community")
# forges and GitHub organisations that EU OSS providers scan as a whole (federation.json, mechanism hosting-platform-scan)
SCANNED = {"gitlab.opencode.de/": "Open Code", "code.europa.eu/": "Code Europa EU", "github.com/gov-cy/": "Dept. of IT Services",
           "github.com/amagovpt/": "ARTE", "github.com/ogcio/": "OGCIO Building Blocks", "github.com/stadgent/": "City of Ghent"}
STATUS_DEFS = {
    "covered": "in the EU OSS Catalogue through a provider that corresponds to one of the catalogues listing it (or listed only by the EU OSS Catalogue)",
    "indirect": "in the EU OSS Catalogue, but reached through another provider than the catalogues listing it (e.g. a French SILL entry that is in the catalogue only because its repository is in the manual 'Other' list)",
    "missing": "not in the EU OSS Catalogue; 'reason' is the first blocker on the path provider list -> supported forge -> publiccode.yml -> validation -> catalogue, 'blockers' lists all that apply",
}
FLAGS = {"repository archived on the forge": "archived", "inactive in Developers Italia": "di-inactive",
         "publiccode.yml not shown as valid (entry frozen)": "frozen"}
REASONS = {  # missing reasons, in the order they are tested
    "nofed": "not federated (no provider lists it)",
    "selection": "not in the provider's selection (only part of the source is federated)",
    "norepo": "no repository URL in any catalogue",
    "gone": "repository gone or private",
    "forge": "unsupported forge (no hosting-platform plugin: Forgejo/Gitea/other)",
    "org": "organisation or web URL, not a repository",
    "dropped": "dropped by the provider (inactive in the source catalogue)",
    "nopc": "no publiccode.yml in the repository (checked, or the provider passes only entries with one)",
    "nopc_scan": "no publiccode.yml on the default branch (inferred: the forge scan takes only repositories with one)",
    "invalid": "publiccode.yml present but not in the catalogue (invalid file or sync failure)",
    "unexplained": "unexplained (in a provider's reach; publiccode.yml not checked)",
}


def classify(software, listings, eu_by_sw, eu_sw, prov_of_cat, sources, health, pc_sw, audit):
    """One row per software record with its EU OSS status and the reason it is missing (see STATUS_DEFS / REASONS)."""
    src_key = {}                                    # repo_key -> (provider label, publiccode check) from the providers' own lists
    labels = {}
    fed = json.load(open(os.path.join(HERE, "federation.json"), encoding="utf-8"))
    for s in fed["sources"]:
        labels[s["provider_id"]] = s["label"]
    for pid, s in sources.get("sources", {}).items():
        for u in s.get("urls") or []:
            if u.get("repo_key"):
                src_key.setdefault(u["repo_key"], (labels.get(pid, pid), u.get("publiccode_yml")))
    rows = []
    by_cat = collections.defaultdict(collections.Counter)
    by_cc = collections.defaultdict(collections.Counter)
    for x, s in software.items():
        cats_ = [c for c in (s["catalogues"] or []) if c != EU]
        lids = s["listing_ids"] or []
        repo = s["upstream_repo"]
        key = None
        for l in lids:
            k = (listings.get(l) or {}).get("repo_key")
            if k and l.split(":")[0] != EU:
                key = key or k
        if not key and repo:
            key = repo.split("://")[-1].lower().rstrip("/").removesuffix(".git")
        own_provs = {p["label"] for c in cats_ for p in prov_of_cat.get(c, [])}
        eu = eu_by_sw.get(x, [])
        eu_src = sorted({lab for el in eu for lab in (el.get("extra") or {}).get("source_catalogue") or []})
        h = health.get(key) or {}
        flags = []
        if h.get("archived"):
            flags.append("repository archived on the forge")
        if any((listings.get(l) or {}).get("status_as_listed", "").startswith("inactive") for l in lids if l.startswith("it-developers-italia:")):
            flags.append("inactive in Developers Italia")
        frozen = any((el.get("extra") or {}).get("publiccode_valid") is False for el in eu)
        if frozen:
            flags.append("publiccode.yml not shown as valid (entry frozen)")
        pc_evidence = "yes" if x in pc_sw or (src_key.get(key) or (None, None))[1] == "present" or eu else (
            "no" if (src_key.get(key) or (None, None))[1] == "absent" else "unknown")
        blockers = []
        if eu:
            status = "covered" if (own_provs & set(eu_src)) or not cats_ else "indirect"
            reason = None
        else:
            status = "missing"
            scanned = next((lab for pre, lab in SCANNED.items() if key and key.startswith(pre)), None)
            in_list = src_key.get(key)
            reach = []                              # providers that could bring it in
            for c in cats_:
                for p in prov_of_cat.get(c, []):
                    if p["mechanism"] == "url-list" and not in_list:
                        continue                    # e.g. code.gouv.fr: only the Awesome selection is read
                    if p["provider_id"] == "developer_overheid" and x not in pc_sw:
                        blockers.append("nopc")     # the provider asks the register for publiccode=true entries only
                    reach.append(p["label"])
            if scanned:
                reach.append(scanned)
            if in_list:
                reach.append(in_list[0])
            partial = any(p["mechanism"] == "url-list" for c in cats_ for p in prov_of_cat.get(c, []))
            if not reach:
                blockers.append("selection" if partial else "nofed")
            if not repo and not key:
                blockers.append("norepo")
            if h.get("scope") in ("gone", "auth-required"):
                blockers.append("gone")
            fam = host_family(key) if key else None
            if key and key.count("/") == 1:
                blockers.append("org")
            elif fam and fam.startswith("forge without"):
                blockers.append("forge")
            elif fam in ("not a repository URL",):
                blockers.append("org")
            if "inactive in Developers Italia" in flags and any(c == "it-developers-italia" for c in cats_):
                blockers.append("dropped")
            if pc_evidence == "no":
                blockers.append("nopc")
            elif reach and pc_evidence == "unknown" and (scanned or any(p["mechanism"] == "hosting-platform-scan" for c in cats_ for p in prov_of_cat.get(c, []))):
                blockers.append("nopc_scan")
            if reach and pc_evidence == "yes":
                blockers.append("invalid")
            blockers = list(dict.fromkeys(blockers))
            order = list(REASONS)
            blockers.sort(key=order.index)
            if not blockers:
                blockers = ["unexplained"]
            reason = blockers[0]
        curated = any(is_curated(c, audit) for c in cats_)
        row = dict(sw=x, n=s["canonical_name"], r=repo, c=s["countries"] or [], k=cats_, status=status, reason=reason,
                   blockers=blockers if status == "missing" else [], eu=[el.get("catalogue_entry_id") for el in eu], via=eu_src, frozen=frozen,
                   flags=[FLAGS[f] for f in flags], pc=pc_evidence, curated=curated, active=s["status"] in ACTIVE)
        rows.append(row)
        for c in cats_:
            ps = {p["label"] for p in prov_of_cat.get(c, [])}
            by_cat[c]["covered" if eu and (ps & set(eu_src)) else "indirect" if eu else "missing"] += 1
        for cc in s["countries"] or []:
            by_cc[cc][status] += 1
    rows.sort(key=lambda r: ({"missing": 0, "indirect": 1, "covered": 2}[r["status"]], not r["curated"], not r["active"], (r["n"] or "").lower()))
    return rows, {k: dict(v) for k, v in by_cat.items()}, {k: dict(v) for k, v in by_cc.items()}


def main():
    files = latest_listing_files()
    fed = json.load(open(os.path.join(HERE, "federation.json"), encoding="utf-8"))
    src_files = sorted(glob.glob(os.path.join(HERE, "sources-*.json")))
    sources = json.load(open(src_files[-1], encoding="utf-8")) if src_files else {"sources": {}}
    audit = {c["id"]: c for c in json.load(open(os.path.join(ROOT, "mapping", "catalogue-audit", "audit.json"), encoding="utf-8"))["catalogues"]}

    listings = {}                       # listing_id -> listing
    by_cat = collections.defaultdict(list)
    for cid, (date, p) in sorted(files.items()):
        for r in jl(p):
            listings[r["listing_id"]] = r
            by_cat[cid].append(r["listing_id"])
    software, l2s = {}, {}
    for s in jl(os.path.join(SW, "software.jsonl")):
        software[s["sw_id"]] = {k: s.get(k) for k in ("canonical_name", "upstream_repo", "countries", "catalogues", "n_catalogues",
                                                       "status", "last_activity", "repo_health", "listing_ids", "licence_families")}
        for lid in s.get("listing_ids") or []:
            l2s[lid] = s["sw_id"]
    health = {h["key"]: h for h in jl(os.path.join(SW, "repo-health.jsonl"))}

    eu_lids = by_cat.get(EU, [])
    eu_sw = {l2s[l] for l in eu_lids if l in l2s}
    eu_keys = {listings[l].get("repo_key") for l in eu_lids if listings[l].get("repo_key")}
    eu_by_sw = collections.defaultdict(list)
    for l in eu_lids:
        if l in l2s:
            eu_by_sw[l2s[l]].append(listings[l])

    # provider <-> our catalogue
    prov_of_cat = collections.defaultdict(list)
    for s in fed["sources"]:
        for c in s["our_catalogues"]:
            prov_of_cat[c].append(s)
    label2prov = {s["label"]: s for s in fed["sources"]}

    # ---------------- per catalogue
    cats = []
    for cid, lids in sorted(by_cat.items()):
        if cid == EU:
            continue
        sws = {l2s[l] for l in lids if l in l2s}
        live = {x for x in sws if software[x]["status"] in ("active", "maintained-by-community")}
        a = audit.get(cid, {})
        provs = prov_of_cat.get(cid, [])
        if provs:
            p = provs[0]
            fstat = "federated (whole source)" if p["mechanism"] in ("catalogue-api", "hosting-platform-scan") or p["provider_id"] == "offentligkod_se" else "federated (selection only)"
        elif sws & eu_sw:
            fstat = "indirect (entries reach it through other providers)"
        else:
            fstat = "not federated"
        pcl = [l for l in lids if "publiccode" in (listings[l].get("metadata_format") or "")]
        pcs = {l2s[l] for l in pcl if l in l2s}
        via = collections.Counter()
        for x in sws & eu_sw:
            for el in eu_by_sw[x]:
                for lab in el.get("extra", {}).get("source_catalogue") or []:
                    via[lab] += 1
        cats.append(dict(
            id=cid, name=a.get("name", cid), country=a.get("country") or (listings[lids[0]].get("country") if lids else None),
            kind=a.get("kind"), listings=len(lids), software=len(sws), in_eu_oss=len(sws & eu_sw), share_pct=pct(len(sws & eu_sw), len(sws)),
            software_active=len(live), in_eu_oss_active=len(live & eu_sw), share_active_pct=pct(len(live & eu_sw), len(live)),
            federation=fstat, providers=[p["label"] for p in provs],
            publiccode_software=len(pcs) if pcl else None, publiccode_in_eu_oss=len(pcs & eu_sw) if pcl else None,
            reached_via=dict(sorted(via.items(), key=lambda kv: (-kv[1], kv[0]))),
        ))

    # ---------------- per country
    by_country = collections.defaultdict(set)
    for x, s in software.items():
        for c in s["countries"] or []:
            by_country[c].add(x)
    cat_country = collections.defaultdict(list)
    for c in cats:
        if c["country"]:
            cat_country[c["country"]].append(c["id"])
    prov_country = collections.defaultdict(list)
    for s in fed["sources"]:
        if s["country"]:
            prov_country[s["country"]].append(s["label"])
    countries = []
    for c, sws in sorted(by_country.items(), key=lambda kv: -len(kv[1])):
        live = {x for x in sws if software[x]["status"] in ("active", "maintained-by-community")}
        curated = {x for x in sws if any(is_curated(k, audit) for k in software[x]["catalogues"] or [])}
        countries.append(dict(country=c, software=len(sws), in_eu_oss=len(sws & eu_sw), share_pct=pct(len(sws & eu_sw), len(sws)),
                              software_active=len(live), share_active_pct=pct(len(live & eu_sw), len(live)),
                              software_in_curated_catalogues=len(curated), share_curated_pct=pct(len(curated & eu_sw), len(curated)),
                              our_catalogues=sorted(cat_country.get(c, [])), eu_oss_providers=sorted(prov_country.get(c, []))))

    # ---------------- sync loss: provider source list -> EU OSS
    key2sw = {}
    for lid, l in listings.items():
        if l.get("repo_key") and lid in l2s:
            key2sw.setdefault(l["repo_key"], l2s[lid])
    sync = []
    for pid, s in sources.get("sources", {}).items():
        prov = next((p for p in fed["sources"] if p["provider_id"] == pid), None)
        row = dict(provider_id=pid, label=prov["label"] if prov else pid, source_list_size=s.get("n"), fetched=s.get("fetched"),
                   in_eu_oss=None, missing=None, missing_reasons={}, missing_examples=[], note="; ".join(s.get("notes") or []))
        if s.get("n"):
            seen, present, missing = set(), 0, []
            for u in s["urls"]:
                k = u.get("repo_key")
                if k in seen:
                    continue
                seen.add(k)
                if k and (k in eu_keys or key2sw.get(k) in eu_sw):
                    present += 1
                    continue
                fam = host_family(k)
                if k and k.count("/") == 1 and k.split("/")[0] in ("github.com", "gitlab.com"):
                    reason = "organisation URL, not a repository"
                elif fam in ("not a repository URL", "other host"):
                    reason = "not a repository URL / unknown host" if fam == "other host" else fam
                elif fam.startswith("forge without"):
                    reason = "forge without a hosting-platform plugin"
                else:
                    h = health.get(k) or {}
                    pcy = u.get("publiccode_yml")
                    if pcy == "absent":
                        reason = "no publiccode.yml in the repository (checked)"
                    elif h.get("scope") in ("gone", "auth-required"):
                        reason = "repository gone or private (repo-health)"
                    elif h.get("archived"):
                        reason = "repository archived"
                    elif pcy == "present":
                        reason = "publiccode.yml present but not in the catalogue (invalid file or sync failure)"
                    else:
                        reason = "unexplained (publiccode.yml not checked: invalid file, missing file or fetch failure)"
                missing.append((u["url"], reason))
            rc = collections.Counter(r for _, r in missing)
            row.update(unique_urls=len(seen), in_eu_oss=present, missing=len(missing), share_pct=pct(present, len(seen)),
                       missing_reasons=dict(rc.most_common()), missing_examples=[{"url": u, "reason": r} for u, r in missing[:40]])
        sync.append(row)

    # ---------------- important projects missing
    def curated_cats(s):
        return sorted(c for c in s["catalogues"] or [] if is_curated(c, audit))
    publiccode_lids = {lid for lid, l in listings.items() if l["catalogue_id"] != EU and "publiccode" in (l.get("metadata_format") or "")}
    pc_sw = {l2s[l] for l in publiccode_lids if l in l2s}
    cand = []
    for x, s in software.items():
        if x in eu_sw or s["status"] not in ("active", "maintained-by-community"):
            continue
        cc = curated_cats(s)
        if not cc:
            continue
        rh = (s.get("repo_health") or {}).get("scope")
        cand.append(dict(sw_id=x, name=s["canonical_name"], repo=s["upstream_repo"], countries=s["countries"], curated_catalogues=cc,
                         n_catalogues=s["n_catalogues"], has_publiccode_listing=x in pc_sw, repo_health=rh,
                         inactive_in_source=any((listings.get(l) or {}).get("status_as_listed", "").startswith("inactive") for l in s["listing_ids"] or []),
                         host=host_family((s["upstream_repo"] or "").split("://")[-1].lower()) if s["upstream_repo"] else "no repository"))
    cand.sort(key=lambda r: (-len(r["curated_catalogues"]), -r["n_catalogues"], not r["has_publiccode_listing"], r["name"] or ""))
    pc_missing = [r for r in cand if r["has_publiccode_listing"]]

    # ---------------- staleness of EU OSS entries
    eul = [listings[l] for l in eu_lids]
    invalid = [l for l in eul if l.get("extra", {}).get("publiccode_valid") is False]
    gone, archived_forge, obsolete = [], [], []
    for l in eul:
        h = health.get(l.get("repo_key")) or {}
        if h.get("scope") in ("gone", "auth-required"):
            gone.append({"listing": l["listing_id"], "repo": l.get("repo_url"), "scope": h.get("scope")})
        elif h.get("archived"):
            archived_forge.append({"listing": l["listing_id"], "repo": l.get("repo_url")})
        if (l.get("status_as_listed") or "").lower() == "obsolete":
            obsolete.append(l["listing_id"])
    di_inactive = []
    for lid in by_cat.get("it-developers-italia", []):
        l = listings[lid]
        if (l.get("status_as_listed") or "").startswith("inactive") and l2s.get(lid) in eu_sw:
            di_inactive.append({"di_listing": lid, "name": l.get("name_as_listed"), "repo": l.get("repo_url")})
    stale_diffs = collections.Counter()
    behind = []
    for d in jl(os.path.join(SW, "diffs.jsonl")):
        a, b = d.get("a") or "", d.get("b") or ""
        if not (a.startswith(EU + ":") or b.startswith(EU + ":")) or d.get("type") not in ("stale", "error"):
            continue
        stale_diffs[f"{d['field']}/{d['type']}"] += 1
        if d["field"] == "version" and len(behind) < 30:
            behind.append({k: d.get(k) for k in ("a", "b", "a_value", "b_value", "comparison")})
    rel_age = collections.Counter()
    today = datetime.date.fromisoformat(max(v[0] for v in files.values()))
    generated = max(today.isoformat(), sources.get("generated") or "")
    for l in eul:
        m = re.match(r"(\d{2})/(\d{2})/(\d{4})", l.get("release_date") or "")
        if not m:
            rel_age["no release date"] += 1
            continue
        age = (today - datetime.date(int(m[3]), int(m[2]), int(m[1]))).days / 365.25
        rel_age["< 1 year" if age < 1 else "1-3 years" if age < 3 else "3-5 years" if age < 5 else "> 5 years"] += 1

    # ---------------- metadata loss: source listing (publiccode-based) vs EU OSS listing of the same software
    def has(l, f):
        v = l.get(f)
        return bool(v) and v != {} and v != []
    loss = collections.defaultdict(lambda: collections.Counter())
    pairs = collections.Counter()
    desc_langs_src = collections.Counter()
    for x in eu_sw:
        for lid in software[x]["listing_ids"] or []:
            src = listings.get(lid)
            if not src or src["catalogue_id"] == EU or "publiccode" not in (src.get("metadata_format") or ""):
                continue
            cid = src["catalogue_id"]
            pairs[cid] += 1
            e = eu_by_sw[x][0]
            ef = set(e.get("extra", {}).get("other_fields") or [])
            checks = {
                "homepage": (has(src, "homepage"), has(e, "homepage")),
                "version": (has(src, "version_as_listed"), has(e, "version_as_listed")),
                "categories": (has(src, "categories_as_listed"), has(e, "categories_as_listed")),
                "used_by": (has(src, "used_by"), "oss-used-by" in ef),
                "maintenance contractors": (bool((src.get("maintainer_as_listed") or {}).get("contractors")) if isinstance(src.get("maintainer_as_listed"), dict) else False, "oss-maintenance-contractors" in ef),
                "platforms": (has(src, "platforms"), has(e, "platforms")),
                "available languages": (has(src, "languages"), has(e, "languages")),
                "licence": (has(src, "licence_as_listed"), has(e, "licence_as_listed")),
                "organisation identifier (publiccode organisation.uri / IPA code)": (bool((src.get("publisher_as_listed") or {}).get("id")) or bool((src.get("extra") or {}).get("organisation_uri")), False),
                "is_based_on (variant of)": (has(src, "is_based_on"), False),
                "depends_on": (has(src, "depends_on"), False),
            }
            for f, (s_has, e_has) in checks.items():
                if s_has:
                    loss[f]["source_has"] += 1
                    if not e_has:
                        loss[f]["lost"] += 1
            dl = [k for k in (src.get("description_as_listed") or {}) if k != "und"]
            desc_langs_src[len(dl)] += 1
    loss_rows = [dict(field=f, source_has=c["source_has"], missing_in_eu_oss=c["lost"], loss_pct=pct(c["lost"], c["source_has"]))
                 for f, c in sorted(loss.items(), key=lambda kv: -(kv[1]["lost"] / max(kv[1]["source_has"], 1)))]

    # ---------------- languages
    lang_n = collections.Counter(len(l.get("languages") or []) for l in eul)
    lang_v = collections.Counter(v for l in eul for v in (l.get("languages") or []))

    # ---------------- per-software status (issue #9): covered / indirect / missing, with the reason
    status_rows, by_cat_status, by_country_status = classify(software, listings, eu_by_sw, eu_sw, prov_of_cat, sources, health, pc_sw, audit)
    with open(os.path.join(HERE, "software-status.jsonl"), "w", encoding="utf-8") as f:
        for r in status_rows:
            f.write(json.dumps({k: v for k, v in r.items() if v not in (None, [], False, "")}, ensure_ascii=False, separators=(",", ":")) + "\n")
    st_summary = dict(
        definitions=STATUS_DEFS,
        by_status=dict(collections.Counter(r["status"] for r in status_rows).most_common()),
        reasons=REASONS, flags={v: k for k, v in FLAGS.items()}, eu_url="https://interoperable-europe.ec.europa.eu/eu-oss-catalogue/solutions/<eu>",
        missing_by_reason=dict(collections.Counter(r["reason"] for r in status_rows if r["status"] == "missing").most_common()),
        curated_active=dict(collections.Counter(r["status"] for r in status_rows if r["curated"] and r["active"]).most_common()),
        curated_active_missing_by_reason=dict(collections.Counter(r["reason"] for r in status_rows if r["curated"] and r["active"] and r["status"] == "missing").most_common()),
        frozen=sum(1 for r in status_rows if r["frozen"]),
        archived_on_forge_but_listed=sum(1 for r in status_rows if r["status"] != "missing" and "archived" in r["flags"]),
        file="mapping/eu-oss/software-status.jsonl")
    for c in cats:
        c["status_counts"] = by_cat_status.get(c["id"], {})
    for c in countries:
        c["status_counts"] = by_country_status.get(c["country"], {})

    summary = dict(eu_oss_listings=len(eu_lids), eu_oss_software=len(eu_sw),
                   eu_oss_software_also_elsewhere=sum(1 for x in eu_sw if software[x]["n_catalogues"] > 1),
                   our_software_total=len(software), our_software_in_eu_oss_pct=pct(len(eu_sw), len(software)),
                   our_active_software=sum(1 for s in software.values() if s["status"] in ("active", "maintained-by-community")),
                   our_curated_active_software=len(cand) + sum(1 for x in eu_sw if curated_cats(software[x]) and software[x]["status"] in ("active", "maintained-by-community")),
                   curated_active_missing=len(cand), curated_active_missing_with_publiccode=len(pc_missing),
                   catalogues_harvested=len(cats), catalogues_federated=sum(1 for c in cats if c["federation"].startswith("federated")), catalogues_indirect=sum(1 for c in cats if c["federation"].startswith("indirect")),
                   providers=len(fed["sources"]), providers_matching_our_catalogues=sum(1 for s in fed["sources"] if s["our_catalogues"]))

    out = dict(
        generated=generated, stage="eu-oss-coverage", script="mapping/eu-oss/coverage.py",
        inputs=dict(listings={k: os.path.relpath(v[1], ROOT) for k, v in files.items() if k in (EU,)}, software="mapping/software/software.jsonl",
                    federation="mapping/eu-oss/federation.json", sources=os.path.relpath(src_files[-1], ROOT) if src_files else None),
        about="Coverage of the EU OSS Catalogue measured on our harvest (51 catalogues/forges + the EU OSS Catalogue). 'Not listed' is a research gap, not proof of absence.",
        summary=summary, software_status=st_summary, catalogues=sorted(cats, key=lambda c: -c["software"]), countries=countries, sync_loss=sync,
        missing_important=dict(rule="active software listed in at least one curated catalogue (kind catalogue/registry/aggregator) and not in the EU OSS Catalogue; ranked by number of curated catalogues, then all catalogues, then publiccode.yml evidence",
                               total=len(cand), with_publiccode_listing=len(pc_missing), top=cand[:100], top_with_publiccode=pc_missing[:60],
                               by_country=dict(collections.Counter(c for r in cand for c in (r["countries"] or ["?"])).most_common())),
        stale=dict(publiccode_invalid=len(invalid), publiccode_invalid_pct=pct(len(invalid), len(eul)),
                   publiccode_invalid_note="the module does not update a solution whose publiccode.yml became invalid (data frozen); new invalid ones are rejected",
                   repo_gone_or_private=len(gone), repo_gone_examples=gone[:30], repo_archived_on_forge=len(archived_forge), repo_archived_examples=archived_forge[:30],
                   development_status_obsolete=len(obsolete), still_listed_but_inactive_in_developers_italia=di_inactive,
                   stale_or_error_diffs_with_other_listings=dict(stale_diffs.most_common()), version_diffs_examples=behind,
                   latest_release_age=dict(rel_age)),
        metadata_loss=dict(pairs_compared=dict(sorted(pairs.items(), key=lambda kv: (-kv[1], kv[0]))), fields=loss_rows,
                           source_description_languages=dict(sorted(desc_langs_src.items())),
                           structural=dict(mapped=PUBLICCODE_FIELDS_MAPPED, not_mapped=PUBLICCODE_FIELDS_NOT_MAPPED, evidence=MODULE_FIELDS, consulted="2026-12-14")),
        languages=dict(available_languages_count=dict(sorted(lang_n.items())), top_languages=dict(lang_v.most_common(25)),
                       note="localisation.availableLanguages as shown on the English solution page. Descriptions are stored per language as Drupal translations (one per publiccode.yml description language); our harvest read only the English page, so description-language counts on the EU side are not measured."),
    )
    with open(os.path.join(HERE, "coverage.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    write_gaps(out)
    print(f"eu-oss-coverage: {summary}")


def write_gaps(o):
    s = o["summary"]
    L = [f"# EU OSS Catalogue: coverage and gaps\n",
         f"Generated {o['generated']} by `mapping/eu-oss/coverage.py` (pipeline stage `eu-oss-coverage`) from our harvest of {s['catalogues_harvested']} catalogues/forges "
         f"and the EU OSS Catalogue ({s['eu_oss_listings']:,} listings, harvest of 2026-12-13). Machine-readable: [`coverage.json`](coverage.json). "
         "How the catalogue works: [`HOW-IT-WORKS.md`](HOW-IT-WORKS.md); its sources: [`federation.json`](federation.json).\n",
         "\"Not listed\" is a research gap, not proof of absence. Shares are on *software records* (one per upstream repository), not on catalogue entries.\n",
         "## Headline\n",
         f"- {s['eu_oss_listings']:,} EU OSS listings resolve to {s['eu_oss_software']:,} software records; {s['eu_oss_software_also_elsewhere']:,} of them are also in another catalogue we read.",
         f"- Of our {s['our_software_total']:,} software records, {s['our_software_in_eu_oss_pct']} % are in the EU OSS Catalogue (most of ours are plain forge repositories).",
         f"- **{s['curated_active_missing']:,}** active software records listed in a curated catalogue (SILL, Comptoir du Libre, Developers Italia, OpenCatalogi, offentligkod, OS2, DPG; not the repository-level code.gouv.fr dump and NL OSS register) are **not** in the EU OSS Catalogue; {s['curated_active_missing_with_publiccode']:,} of them already have a publiccode.yml-based listing.",
         f"- {s['catalogues_federated']} of the {s['catalogues_harvested']} catalogues/forges we read are federated (wholly or a selection), {s['catalogues_indirect']} more are reached indirectly; the EU OSS Catalogue has {s['providers']} providers, {s['providers_matching_our_catalogues']} of which match a catalogue we harvest.",
         f"- {o['stale']['publiccode_invalid']:,} EU OSS entries ({o['stale']['publiccode_invalid_pct']} %) do not show 'publiccode.yml is valid': per the module's code such entries are no longer updated.\n",
         "## Per catalogue\n",
         "| Catalogue | Country | Kind | Federation | Software | In EU OSS | Share | Active software share |", "|---|---|---|---|---:|---:|---:|---:|"]
    for c in o["catalogues"]:
        L.append(f"| `{c['id']}` {c['name']} | {c['country'] or ''} | {c['kind'] or ''} | {c['federation']}{(' (' + ', '.join(c['providers']) + ')') if c['providers'] else ''} | {c['software']:,} | {c['in_eu_oss']:,} | {c['share_pct'] if c['share_pct'] is not None else '–'} % | {c['share_active_pct'] if c['share_active_pct'] is not None else '–'} % |")
    pcs = [c for c in o["catalogues"] if c.get("publiccode_software")]
    if pcs:
        L.append("\nEntries that already carry publiccode.yml in the source catalogue: " + "; ".join(f"`{c['id']}` {c['publiccode_in_eu_oss']} of {c['publiccode_software']} in EU OSS" for c in pcs) + ".")
    L += ["\n## Per country\n", "Software records by the country of their publisher/catalogue. *Curated* = listed in at least one curated catalogue (not only a forge).\n",
          "| Country | Software | In EU OSS | Share | Curated software | Curated share | Our catalogues | EU OSS providers |", "|---|---:|---:|---:|---:|---:|---:|---|"]
    for c in o["countries"]:
        if c["software"] < 5 and not c["in_eu_oss"]:
            continue
        L.append(f"| {c['country']} | {c['software']:,} | {c['in_eu_oss']:,} | {c['share_pct']} % | {c['software_in_curated_catalogues']:,} | {c['share_curated_pct'] if c['share_curated_pct'] is not None else '–'} % | {len(c['our_catalogues'])} | {', '.join(c['eu_oss_providers']) or '**none**'} |")
    ss = o["software_status"]
    L += ["\n## Status of every software record\n",
          f"Per record in [`software-status.jsonl`](software-status.jsonl) (one line per software; browsable at https://hermescenter.github.io/eu-reuse-software-catalogue/en/eu-oss/). "
          + " ".join(f"*{k}*: {v}." for k, v in ss["definitions"].items()) + "\n",
          "| Status | All records | Active records in a curated catalogue |", "|---|---:|---:|"]
    for k in ("covered", "indirect", "missing"):
        L.append(f"| {k} | {ss['by_status'].get(k, 0):,} | {ss['curated_active'].get(k, 0):,} |")
    L += ["\nWhy records are missing (first blocker):\n", "| Reason | All records | Active, curated |", "|---|---:|---:|"]
    for k, v in ss["missing_by_reason"].items():
        L.append(f"| {ss['reasons'][k]} | {v:,} | {ss['curated_active_missing_by_reason'].get(k, 0):,} |")
    L += ["\n## Catalogues not federated\n"]
    nf = [c for c in o["catalogues"] if c["federation"] == "not federated" or c["federation"].startswith("indirect")]
    L.append(", ".join(f"`{c['id']}` ({c['software']:,} sw, {c['share_pct']} % reached through other providers)" for c in sorted(nf, key=lambda c: -c["software"])) + ".\n")
    L += ["Indirect = not a provider, but some of its entries reach the EU catalogue because the same repository is also in a provider (mostly Developers Italia, which aggregates Italian forges, or openCoDE).\n",
          "Notably: the French SILL and Comptoir du Libre (only the 20-project *Awesome* selection of code.gouv.fr is federated), the Dutch OpenCatalogi, "
          "Estonia's Koodivaramu, the Danish OS2 portfolio, the DPG registry, and every Greek, Bulgarian, Czech, Slovak, Croatian, Polish, Maltese and Spanish source we read.\n",
          "## Sync loss: provider source list → EU OSS Catalogue\n",
          "Each provider's own list (read 2026-12-14 at the endpoint configured in the module) compared with what the EU catalogue shows (2026-12-13).\n",
          "| Provider | Source list | Unique URLs | In EU OSS | Share | Main reasons for missing entries |", "|---|---:|---:|---:|---:|---|"]
    for r in o["sync_loss"]:
        if r.get("unique_urls") is None:
            L.append(f"| {r['label']} | – | – | – | – | {r['note']} |"); continue
        L.append(f"| {r['label']} | {r['source_list_size']} | {r['unique_urls']} | {r['in_eu_oss']} | {r['share_pct']} % | " + "; ".join(f"{k}: {v}" for k, v in r["missing_reasons"].items()) + " |")
    m = o["missing_important"]
    L += ["\n## Important projects missing\n", m["rule"] + ".\n", "### With a publiccode.yml-based listing already (easiest to add)\n",
          "| Software | Repository | Curated catalogues | Host |", "|---|---|---|---|"]
    for r in m["top_with_publiccode"][:30]:
        L.append(f"| {r['name']}{' (inactive in the source catalogue)' if r.get('inactive_in_source') else ''} | {r['repo'] or ''} | {', '.join(r['curated_catalogues'])} | {r['host']} |")
    L += ["\n### Listed in the most curated catalogues\n", "| Software | Repository | Curated catalogues | publiccode listing | Countries |", "|---|---|---|---|---|"]
    for r in m["top"][:40]:
        L.append(f"| {r['name']} | {r['repo'] or ''} | {', '.join(r['curated_catalogues'])} | {'yes' if r['has_publiccode_listing'] else 'no'} | {', '.join(r['countries'] or [])} |")
    L.append("\nMissing curated software by country: " + ", ".join(f"{k} {v:,}" for k, v in list(m["by_country"].items())[:15]) + ".\n")
    st = o["stale"]
    L += ["## Stale entries\n",
          f"- publiccode.yml not shown as valid: **{st['publiccode_invalid']}** ({st['publiccode_invalid_pct']} %). {st['publiccode_invalid_note']}.",
          f"- Repository gone or private (our repo-health check, 2026-12-13): **{st['repo_gone_or_private']}**; archived on the forge but listed: **{st['repo_archived_on_forge']}**.",
          f"- Development status 'obsolete': {st['development_status_obsolete']}. Still listed although inactive in Developers Italia: {len(st['still_listed_but_inactive_in_developers_italia'])}.",
          "- Typed differences with other listings of the same software (stale/error): " + ", ".join(f"{k} {v}" for k, v in st["stale_or_error_diffs_with_other_listings"].items()) + ".",
          "- Age of the latest release shown: " + ", ".join(f"{k} {v}" for k, v in st["latest_release_age"].items()) + ".\n",
          "## Metadata loss\n",
          "Fields present in the source listing (publiccode.yml-based catalogues: " + ", ".join(f"{k} {v}" for k, v in o["metadata_loss"]["pairs_compared"].items()) + " pairs) but not shown by the EU OSS Catalogue for the same software:\n",
          "| Field | Source has it | Missing in EU OSS | Loss |", "|---|---:|---:|---:|"]
    for r in o["metadata_loss"]["fields"]:
        L.append(f"| {r['field']} | {r['source_has']} | {r['missing_in_eu_oss']} | {r['loss_pct']} % |")
    sl = o["metadata_loss"]["structural"]
    L += ["\nStructural loss (by design, from the module's field configuration): publiccode.yml keys **not mapped** to any EU OSS field: " + "; ".join(sl["not_mapped"]) + f". Source: {sl['evidence']} (consulted {sl['consulted']}). The raw publiccode.yml is stored (`oss_publiccode_yml_content`) but not displayed or exported.\n",
          "Some 'missing' rows are display choices rather than data loss (e.g. the catalogue shows the latest forge release tag as version, and hides empty fields).\n",
          "## Languages\n",
          "Number of `localisation.availableLanguages` per EU OSS entry: " + ", ".join(f"{k}: {v}" for k, v in o["languages"]["available_languages_count"].items()) + ".",
          "Most frequent: " + ", ".join(f"{k} {v}" for k, v in list(o["languages"]["top_languages"].items())[:12]) + ".\n",
          o["languages"]["note"] + "\n",
          "## Method and limits\n",
          "- Matching by normalised repository URL and the identity rules of `mapping/SOFTWARE-IDENTITY.md`; a project listed in the EU catalogue under a different repository (mirror, monorepo, homepage) counts as missing.",
          "- Forge catalogues list repositories, not products: low shares for forges (code.gouv.fr, openCoDE, code.europa.eu) are expected; look at the *curated* columns.",
          "- The EU OSS harvest is from 2026-12-13 and our provider source lists from 2026-12-14; the catalogue syncs daily, so one-day differences are possible.",
          "- Reasons for sync loss are inferred from the module's code (supported forges) and our repository checks; 'unexplained' usually means no or an invalid publiccode.yml, which we did not fetch."]
    with open(os.path.join(HERE, "GAPS.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
