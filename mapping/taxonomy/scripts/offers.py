import json, re, os, sys, collections, glob, unicodedata
sys.path.insert(0, os.path.dirname(__file__))
import taxdef as T
S = os.path.dirname(__file__); R = os.path.join(S, "raw")
REPO = "/home/ubuntu/progetti/opensource-1st"; OUT = os.path.join(REPO, "mapping/taxonomy"); DATE = "2026-12-12"
EMAIL = re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+")
def J(p): return json.load(open(os.path.join(R, p), encoding="utf-8"))
def norm(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "", s)
def resolve(code):
    if not code: return None
    return None if code.startswith("domain:") else code

# ---- entity index from mapping data
ents = []
for f in sorted(glob.glob(os.path.join(REPO, "mapping/data/*.jsonl"))):
    if "access" in f: continue
    for l in open(f, encoding="utf-8"):
        r = json.loads(l); r["_file"] = os.path.basename(f)
        if r.get("id"): ents.append(r)
byname = collections.defaultdict(set)
for r in ents:
    for k in ("name", "name_local", "acronym"):
        v = r.get(k)
        if v and len(norm(v)) >= 3: byname[norm(v)].add(r["id"])
    io = r.get("inhouse_operator") or {}
    if isinstance(io, dict) and io.get("name"): byname[norm(io["name"])].add(r["id"])
ALIAS = {  # normalised alias -> ids (checked by hand against mapping/data)
 "consorzioperilsistemainformativocsipiemonte": ["D-IT-015", "B-IT-036"], "csipiemonte": ["D-IT-015", "B-IT-036"],
 "pagopaspa": ["D-IT-002", "B-IT-048"], "lepidascpa": ["D-IT-020", "B-IT-037"], "insielspa": ["D-IT-017", "B-IT-038"],
 "dinum": ["fr-national-dinum", "fr-inhouse-dinum-pole-open-source-et-communs-numeriques"], "dinumetalab": ["fr-national-dinum", "fr-inhouse-dinum-pole-open-source-et-communs-numeriques"],
 "adullact": ["fr-inhouse-adullact", "assoc-fr-adullact"], "megalisbretagne": ["fr-inhouse-megalis-bretagne"], "alpilandespublic": ["fr-inhouse-alpi"], "agedi": ["fr-inhouse-agedi"],
 "silpc": ["fr-inhouse-okantis-ex-gip-silpc"], "giprecia": ["fr-inhouse-gip-recia"],
 "zendis": ["de-inhouse-zendis", "assoc-de-zendis"], "govdigital": ["de-inhouse-govdigital-eg", "assoc-de-govdigital"], "dimpact": ["nl-inhouse-dimpact", "assoc-nl-dimpact"],
 "imio": ["be-inhouse-imio", "assoc-be-imio"], "os2": ["dk-inhouse-os2", "assoc-dk-os2"], "kombit": ["dk-inhouse-kombit", "assoc-dk-kombit"],
}
def match(name):
    n = norm(name)
    if n in ALIAS: return ALIAS[n]
    return sorted(byname.get(n, []))

ORGLIKE = re.compile(r"\b(s\.?p\.?a|s\.?r\.?l|s\.?c\.?p\.?a|s\.?c\.?a\.?r\.?l|scrl|consorzio|cooperativa|coop|gmbh|ag|s\.?a\.?|ltd|inc|b\.?v|onlus|aps|fondazione|foundation|associazione|universit|comune|regione|provincia|azienda|agenzia|istituto|ente|societ|community|istat|sogei|laziocrea|invitalia|rti|engineering|accenture|almaviva|maggioli|redturtle|reply|dedalus|gpi|corvallis|leonardo|fastweb)\b", re.I)

entities = {}
def add(name, kind, country, offer, sources=None):
    name = re.sub(r"\s*\(\s*\)", "", EMAIL.sub("", name or "")).strip()
    if not norm(name): return
    key = (norm(name), country)
    e = entities.setdefault(key, {"entity_name": name, "entity_ids": match(name), "entity_kinds": [], "country": country, "offers": []})
    if kind not in e["entity_kinds"]: e["entity_kinds"].append(kind)
    if offer not in e["offers"]: e["offers"].append(offer)
def off(cat, role, product, url, source, confidence="high", note=None):
    o = {"category": cat, "role": role, "product": product, "evidence_url": url, "source": source, "date": DATE, "confidence": confidence}
    if note: o["note"] = note
    return o

# ---- 1. Developers Italia
di = J("di_rows.json"); raw = {s["url"]: s["id"] for s in J("di.json")["software"]}
for r in di:
    cats = sorted({resolve(T.PC_MAP.get(c)) for c in r["categories"]} - {None})
    if not cats: continue
    url = "https://api.developers.italia.it/v1/software/%s" % raw.get(r["url"], "")
    pub = r["publisher"]
    if pub and pub != "_":
        pub = re.sub(r"\s*\([^)]*@[^)]*\)", "", pub)
        role = "maintains" if r["maintenance"] == "internal" else "develops"
        for c in cats: add(pub, "publisher (Developers Italia)", "IT", off(c, role, r["name"], url, "Developers Italia API: publisher of the publiccode.yml entry; role=maintains when maintenance.type=internal, else develops (owner/commissioner)"))
    for k in r["contractors"]:
        k = (k or "").strip()
        if k and ORGLIKE.search(k):
            for c in cats: add(k, "contractor (publiccode.yml maintenance.contractors)", "IT", off(c, "maintains", r["name"], url, "Developers Italia API: maintenance.contractors"))

# ---- 2. SILL referents / instances / legacy services (organisation level only)
sill = [s for s in J("sill_api.json") if not s.get("dereferencing")]
cls = json.load(open(os.path.join(S, "sill_cls.json")))["sill_cls"]
SU = "https://code.gouv.fr/sill/fr/software?id=%s"
for s in sill:
    cats = [c for c in cls[str(s["id"])] if not c.startswith("domain:")]
    if not cats: continue
    for o, v in (s.get("userAndReferentCountByOrganization") or {}).items():
        if v.get("referentCount", 0) > 0 and o.strip().lower() not in ("other", "test", ""):
            for c in cats: add(o.strip(), "SILL referent organisation", "FR", off(c, "deploys/hosts", s["name"], SU % s["id"], "SILL: organisation with a declared referent for this software (persons not recorded)", "medium"))
    for i in s.get("instances") or []:
        o = (i.get("organization") or "").strip()
        if o and o.lower() not in ("test", "other"):
            for c in cats: add(o, "SILL instance operator", "FR", off(c, "operates-as-service", s["name"], SU % s["id"], "SILL: public instance declared for this software", "high", note=("public URL: " + i["publicUrl"]) if i.get("publicUrl") else None))
leg = J("sill_data2.json"); legname = {x["id"]: x["name"] for x in leg["catalog"]}
sbyid = {s["id"]: s for s in sill}
for sv in leg["services"]:
    sid = sv.get("softwareSillId"); s = sbyid.get(sid)
    cats = [c for c in cls.get(str(sid), []) if not c.startswith("domain:")] if s else []
    for c in cats:
        add(sv["agencyName"].strip(), "SILL service operator (legacy export)", "FR", off(c, "operates-as-service", s["name"], "https://code.gouv.fr/data/sill-data.json", "code.gouv.fr legacy SILL export 'services' (agency operating a public service based on the software)", "medium", note="service: %s %s" % (sv.get("serviceName"), sv.get("serviceUrl"))))

# ---- 3. openCoDE groups (top-level namespace verified as a group)
oc = J("opencode_dir.json"); grp = json.load(open(os.path.join(R, "opencode_groupcheck.json"))) if os.path.exists(os.path.join(R, "opencode_groupcheck.json")) else {}
for x in oc:
    cats_pc = x.get("categories") or x.get("categories_web") or []
    cats = sorted({resolve(T.PC_MAP.get(c)) for c in cats_pc} - {None})
    ns = (x.get("namespace") or "").split("/")[0]
    if not ns or not cats or grp.get(ns, {}).get("kind") != "group": continue
    gname = grp[ns].get("name") or ns
    for c in cats: add(gname, "openCoDE group", "DE", off(c, "develops", x["name"], "https://software.opencode.de/de/" + x["slug"], "openCoDE Softwareverzeichnis entry; group = top-level GitLab namespace of the repository (group status inferred from the name: GitLab API throttled; user-like namespaces excluded)", "medium"))

# ---- 4. offentligkod users
OKM = T.OFFKOD_MAP
for e in J("offkod.json")["katalog"]:
    kws = [w.strip() for w in (e.get("keyword") or "").split(",") if w.strip()]
    cats = sorted({resolve(OKM.get(k)) for k in kws} - {None})
    for u in e.get("user") or []:
        for c in cats: add(u.get("name"), "offentligkod user organisation", "SE", off(c, "deploys/hosts", e["name"], "https://offentligkod.se/api/", "offentligkod.se: 'Används av' organisation", "medium"))

# ---- 5. hand-derived from official pages
OS2CAT = {"os2adgang": "iam.sso", "os2agora": "gov.participation", "os2ai": "ai.assistants", "os2aiheatcontrol": "smart.energy-climate", "os2autoproces": "case.bpm", "os2borgerpc": "infra.desktop-os",
 "os2compliance": "sec.privacy-compliance", "os2cprbroker": "data.registries", "os2dagsorden": "gov.decisions", "os2display": "web.outreach", "os2faktor": "iam.sso", "os2fleetoptimiser": "erp.assets",
 "os2flytjord": "lob.public-space", "os2forms": "front.eforms", "os2fri": "collab.workspace", "os2indberetning": "erp.hr", "os2iot": "smart.iot", "os2kitos": "itsm.servicedesk", "os2kle": "data.registries",
 "os2korrespondance": "trust.edelivery", "os2kravmotor": "proc.eprocurement", "os2loop": "collab.intranet", "os2mo": "erp.hr", "os2opendatadk": "data.opendata", "os2planco2": "smart.energy-climate",
 "os2rollekatalog": "iam.sso", "os2skadesokonomi": "lob.safety-justice", "os2skole": "edu.school", "os2skoledata": "edu.school", "os2sofd": "data.registries", "os2sync": "iam.sso",
 "os2template": "docs.output", "os2udoglaer": "edu.school", "os2valghalla": "gov.elections"}
for p in J("os2_products.json"):
    c = OS2CAT.get(p["product"])
    if c: add("OS2 – Offentligt digitaliseringsfællesskab", "public-sector open-source community (association)", "DK", off(c, "maintains", p.get("title", p["product"]).split(" | ")[0].split(" - ")[0], p["url"], "OS2 product page (product community governed by OS2; 'Vedligeholdes' = maintenance only)", "high"))
add("KOMBIT", "municipal IT company", "DK", off("data.registries", "operates-as-service", "Fælleskommunale Støttesystem Organisation", "https://www.os2.eu/os2sync", "OS2sync page: 'Synkroniser lokale organisationsdata til KOMBITs Fælleskommunale Støttesystem Organisation'", "medium"))
OD = [("mail.chat", "Element ft. Nordeck widgets"), ("office.online", "Notes (aka Docs)"), ("office.diagram", "CryptPad ft. diagrams.net"), ("collab.files", "Nextcloud"), ("mail.groupware", "OX App Suite"),
      ("collab.wiki", "XWiki"), ("iam.sso", "Nubus"), ("collab.projects", "OpenProject"), ("conf.video", "Jitsi"), ("office.online", "Collabora")]
GD = "https://govdigital.de/opendesk-von-zendis-ueber-govdigital-flaechendeckend-als-saas-beziehbar/"
RD = "https://gitlab.opencode.de/bmi/opendesk/deployment/opendesk/-/blob/develop/README.md"
add("ZenDiS – Zentrum für Digitale Souveränität der Öffentlichen Verwaltung", "federal in-house company", "DE", off("collab.workspace", "develops", "openDesk", GD, "govdigital press release: 'Das ZenDiS entwickelt openDesk im Auftrag des Bundesministeriums für Digitales und Staatsmodernisierung'"))
for c, comp in OD:
    add("ZenDiS – Zentrum für Digitale Souveränität der Öffentlichen Verwaltung", "federal in-house company", "DE", off(c, "distributes", "openDesk: " + comp, RD, "openDesk README functional components (integrated and shipped in openDesk, which ZenDiS develops: see govdigital release)", "high"))
add("govdigital eG", "cooperative of public IT service providers", "DE", off("collab.workspace", "procures-framework", "openDesk SaaS (Marktplatz Deutschland Digital)", GD, "govdigital press release: openDesk bookable as SaaS on the Marktplatz Deutschland Digital ('rechtssicherer Bezugsweg')"))
LS = "https://lasuite.numerique.gouv.fr/"
for c, p in [("mail.chat", "Tchap"), ("conf.video", "Visio"), ("collab.files", "FranceTransfert"), ("mail.groupware", "Messagerie"), ("collab.files", "Fichiers"), ("office.online", "Docs"), ("office.online", "Grist"), ("ai.assistants", "Assistant IA"), ("collab.workspace", "LaSuite")]:
    add("DINUM", "national digital directorate", "FR", off(c, "operates-as-service", p, LS, "LaSuite page: 'LaSuite est opérée par la DINUM à partir de briques open-source'"))
DP = "https://www.dimpact.nl/podiumd"
for c, p in [("front.crm", "PodiumD contact"), ("front.eforms", "PodiumD formulier"), ("front.portal", "PodiumD portaal"), ("case.case-management", "PodiumD zaak")]:
    add("Dimpact", "cooperative association of municipalities", "NL", off(c, "distributes", p, DP, "Dimpact PodiumD page: open source service platform offered to member municipalities (hosting/operation model not stated on the page)", "medium"))
IM = "https://www.imio.be/apps-et-services/nos-apps"
IMC = {"iA·AES": "edu.school", "iA·Bibliotheca": "edu.library-heritage", "iA·Citizen": "front.portal", "iA·Délib & Délibérations.be": "gov.decisions", "iA·Docs": "docs.mail-registry", "iA·Ideabox": "gov.participation",
       "iA·Quaive": "collab.intranet", "iA·SmartWeb": "web.cms", "iA·Tech": "lob.public-space", "iA·Téléservices": "front.eforms", "iA·Urban": "lob.permits", "iA·Vision": "collab.projects", "Paraphéo": "trust.esignature", "Omnia": "ai.assistants"}
for p, c in IMC.items():
    add("iMio", "intercommunal (in-house) of Walloon local authorities", "BE", off(c, "operates-as-service", p, IM, "iMio 'Apps et services' page (apps offered to member local authorities; licence of each app not stated on this page)", "medium"))
PAE = "https://administracionelectronica.gob.es/soluciones-ctt/listado-de-todas-las-soluciones/soluciones-por-area-funcional"
for c in T.C:
    for svc in c.get("es", []):
        add("Agencia Estatal de Administración Digital (AEAD) – Kit Subsecretaría shared services", "national digital agency", "ES", off(c["id"], "operates-as-service", svc, PAE, "PAe portal navigation 'Racionaliza y Comparte > Kit Subsecretaría' (servicios declarados como compartidos); open-source status of each service not stated", "medium"))

SRC_CODES = {}
def code_of(s):
    for k, v in SRC_LEGEND.items():
        if v == s: return k
    k = "src%02d" % (len(SRC_LEGEND) + 1); SRC_LEGEND[k] = s; return k
SRC_LEGEND = {}
for e in entities.values():
    for o in e["offers"]: o["source"] = code_of(o["source"])
json.dump(SRC_LEGEND, open(os.path.join(S, "offers_legend.json"), "w"), ensure_ascii=False, indent=1)
rows = sorted(entities.values(), key=lambda e: (e["country"], e["entity_name"]))
with open(os.path.join(OUT, "offers.jsonl"), "w", encoding="utf-8") as f:
    for e in rows:
        e["offers"].sort(key=lambda o: (o["category"], o["role"], o["product"] or ""))
        f.write(json.dumps(e, ensure_ascii=False) + "\n")
st = collections.Counter(k for e in rows for k in e["entity_kinds"])
print(len(rows), sum(len(e["offers"]) for e in rows), st.most_common(), sum(1 for e in rows if e["entity_ids"]))
print(collections.Counter(o["role"] for e in rows for o in e["offers"]))
