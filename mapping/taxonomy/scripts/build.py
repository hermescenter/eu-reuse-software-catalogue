import json, re, os, sys, collections, unicodedata, glob, html
sys.path.insert(0, os.path.dirname(__file__))
import taxdef as T

S = os.path.dirname(__file__)
R = os.path.join(S, "raw")
REPO = "/home/ubuntu/progetti/opensource-1st"
OUT = os.path.join(REPO, "mapping/taxonomy")
SRC = os.path.join(OUT, "sources")
DATE = "2026-12-12"
EMAIL = re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+")

def J(p): return json.load(open(os.path.join(R, p), encoding="utf-8"))
def W(name, obj):
    with open(os.path.join(SRC, name), "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1); f.write("\n")
def norm(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "", s)
def noemail(s): return EMAIL.sub("[email removed]", s or "")

CATS = {c["id"]: c for c in T.C}
DOM = {d[0]: d for d in T.DOMAINS}
def resolve(code):
    """returns (category_id or None, domain_id or None)"""
    if not code: return (None, None)
    if code.startswith("domain:"): return (None, code[7:])
    return (code, code.split(".")[0])

# ------------------------------------------------------------------ load raw data
di = J("di_rows.json")
di_raw = J("di.json")
sill = J("sill_api.json")
sill_legacy = J("sill_data2.json")
cdl_export = J("cdl_export.json")
cdl_carto = J("cdl_carto.json")
euoss = json.load(open(os.path.join(SRC, "eu-oss-catalogue-facets-2026-12-12.json")))
ocdir = J("opencode_dir.json")
opencat = J("opencat_components.json")
offkod = J("offkod.json")["katalog"]
gemma = J("gemma_rc.json")
os2 = J("os2_products.json")
dstack = J("dstack_full.json")["items"]
dpgs = J("dpgs.json")

SILL_URL = "https://code.gouv.fr/sill/fr/software?id=%s"
SILL_API = "https://code.gouv.fr/sill/api/sill.json"
DI_API = "https://api.developers.italia.it/v1/software"
OC_DIR = "https://software.opencode.de/de/"
OPENDESK_README = "https://gitlab.opencode.de/bmi/opendesk/deployment/opendesk/-/blob/develop/README.md"
LASUITE = "https://lasuite.numerique.gouv.fr/"
IMIO = "https://www.imio.be/apps-et-services/nos-apps"
PAE = "https://administracionelectronica.gob.es/soluciones-ctt/listado-de-todas-las-soluciones/soluciones-por-area-funcional"
DIMPACT = "https://www.dimpact.nl/podiumd"
GOVDIGITAL = "https://govdigital.de/opendesk-von-zendis-ueber-govdigital-flaechendeckend-als-saas-beziehbar/"
OFFKOD = "https://offentligkod.se/api/"
DKCAT = "https://digitaliseringskataloget.dk/"
BEREUSE = "https://www.ict-reuse.be/fr"

# ------------------------------------------------------------------ write source vocabularies
GRP0 = json.load(open(os.path.join(R, "opencode_groupcheck.json"))) if os.path.exists(os.path.join(R, "opencode_groupcheck.json")) else {}
sill_live = [s for s in sill if not s.get("dereferencing")]
def sname(x):
    n = x.get("name")
    if isinstance(n, dict): n = n.get("en") if n.get("en") not in (None, "No label") else n.get("fr")
    if n in (None, "No label"): n = None
    return n
W("sill-categories-and-similar-2026-12-12.json", {
  "source_url": SILL_API, "fetched": DATE,
  "note": "SILL (Socle interministériel de logiciels libres) API export. 'categories' is the SILL category vocabulary (sparsely filled). 'similar' = similarExternalSoftwares (Wikidata items the SILL declares similar to the free software; isLibreSoftware is the SILL flag, found unreliable: e.g. QGIS, BigBlueButton, SOGo flagged false). Dereferenced entries excluded. Referents/users are not copied (personal data).",
  "n_software": len(sill_live),
  "categories": dict(collections.Counter(c for s in sill_live for c in s["categories"]).most_common()),
  "software": [{"id": s["id"], "name": s["name"], "url": SILL_URL % s["id"], "categories": s["categories"], "runtimePlatforms": s["runtimePlatforms"],
                "similar": [{"wikidata": x.get("externalId"), "name": sname(x), "isLibreSoftware": x.get("isLibreSoftware")} for x in s["similarExternalSoftwares"]]}
               for s in sill_live if s["categories"] or s["similarExternalSoftwares"]]})
W("comptoir-du-libre-cartographie-2026-12-12.json", {"source_url": "https://comptoir-du-libre.org/fr/cartographie/", "fetched": DATE,
  "note": "Comptoir du Libre (ADULLACT) 'Cartographie des logiciels métiers pour les collectivités': 3 groups (Métiers, Outillage, Générique) and 21 categories; each category lists software with the number of declared use cases. User names are not copied.",
  "categories": cdl_carto})
dicats = collections.Counter(c for r in di for c in r["categories"])
W("developers-italia-catalogue-2026-12-12.json", {"source_url": DI_API, "publishers_url": "https://api.developers.italia.it/v1/publishers", "fetched": DATE,
  "note": "Developers Italia catalogue (publiccode.yml harvested). Active software entries; publisher = organisation description from /v1/publishers (e-mail addresses removed).",
  "n_software": len(di), "categories": dict(dicats.most_common()),
  "softwareType": dict(collections.Counter(r["softwareType"] for r in di).most_common()),
  "maintenance_type": dict(collections.Counter(r["maintenance"] for r in di).most_common()),
  "software": [{"name": r["name"], "url": r["url"], "categories": r["categories"], "softwareType": r["softwareType"], "maintenance": r["maintenance"],
                "publisher": noemail(r["publisher"]) if r["publisher"] else None} for r in di]})
W("gemma-referentiecomponenten-2026-11-10.json", {"source_url": "https://github.com/VNG-Realisatie/GEMMA-Archi-repository", "commit": "9f7b939b521d56964d56f2ce3443ba048822b3e4", "commit_date": "2026-11-10", "fetched": DATE,
  "note": "ApplicationComponent elements in folder 'Applicatiecomponenten' of the GEMMA ArchiMate model (coArchi format): GEMMA type 'Referentiecomponent' (164) and 'Buitengemeentelijke voorziening' (53). The Softwarecatalogus (softwarecatalogus.nl) that maps products to these components returned HTTP 403.",
  "components": [{"name": g["name"], "folder": g["folder"], "gemma_type": g["gemma_type"], "status": g["status"]} for g in gemma]})
W("opencode-softwareverzeichnis-2026-12-12.json", {"source_url": "https://software.opencode.de/de/verzeichnis", "gitlab_api": "https://gitlab.opencode.de/api/v4/projects/{id}", "fetched": DATE,
  "note": "openCoDE software directory: filter vocabulary (region: Bund/Land/Kommune; categories: categories-citizen-services=Bürgerdienste, categories-smart-city=Smart City Anwendungen, categories-service-consolidation=Dienstekonsolidierung). Counts with no filter 450; per category 4 / 22 / 2 (2026-12-12). Entries were enumerated from the 50 result pages (unique project ids found: %d) and their publiccode.yml read through the GitLab API or, when the API was throttled (HTTP 429), their category tags read from the detail page. Repository paths are omitted for user-like (personal) namespaces." % len(ocdir),
  "facets": {"region": ["Bund", "Land", "Kommune"], "categories": {"categories-citizen-services": {"label": "Bürgerdienste", "count": 4}, "categories-smart-city": {"label": "Smart City Anwendungen", "count": 22}, "categories-service-consolidation": {"label": "Dienstekonsolidierung", "count": 2}}, "total": 450},
  "entries": [{"url": OC_DIR + x["slug"], "path": (x["path"] or ("/".join((x.get("gitlab_url_web") or "").split("gitlab.opencode.de/")[1:]) or None)) if GRP0.get((x.get("namespace") or (x["path"] or "")).split("/")[0], {}).get("kind") == "group" else None, "name": x["name"], "publiccode_categories": x["categories"] or x.get("categories_web"), "categories_source": ("publiccode.yml via GitLab API" if x["categories"] else ("directory detail page tags" if x.get("categories_web") else None)), "softwareType": x["softwareType"], "maintenance": x["maintenance"], "has_publiccode": x["has_publiccode"]} for x in ocdir]})
t1 = J("oc_topics1.json") + J("oc_topics2.json")
W("forge-topics-2026-12-12.json", {"fetched": DATE, "note": "GitLab 'topics' (free tags, no controlled vocabulary) of public-sector forges, via /api/v4/topics. Top entries only.",
  "gitlab.opencode.de": {"url": "https://gitlab.opencode.de/api/v4/topics", "total_topics": 746, "total_projects": 4211, "top": [[t["name"], t["total_projects_count"]] for t in sorted(t1, key=lambda t: -t["total_projects_count"])[:120]]},
  "code.europa.eu": {"url": "https://code.europa.eu/api/v4/topics", "total_topics": 160, "total_projects": 2345, "top": J("ceu_topics.json")[:120]},
  "koodivaramu.eesti.ee": {"url": "https://koodivaramu.eesti.ee/api/v4/topics", "total_topics": 41, "total_projects": 567, "top": [[t["name"], t["total_projects_count"]] for t in J("topics_koodivaramu.eesti.ee.json")]},
  "code.gov.cz": {"url": "https://code.gov.cz/api/v4/topics", "total_topics": 10, "total_projects": 32, "top": [[t["name"], t["total_projects_count"]] for t in J("topics_code.gov.cz.json")]},
  "git.egov.bg": {"url": "https://git.egov.bg/api/v4/topics", "status": "HTTP 403"}})
okc = collections.Counter()
for x in offkod:
    kw = x.get("keyword") or ""
    for k in [w.strip() for w in kw.split(",") if w.strip()] or ["(none)"]: okc[k] += 1
W("offentligkod-2026-12-12.json", {"source_url": OFFKOD, "fetched": DATE, "note": "offentligkod.se catalogue API: one free keyword per entry; 'user' = organisations using the software (organisation ids/names).",
  "n_entries": len(offkod), "keywords": dict(okc.most_common()),
  "entries": [{"name": x["name"], "url": x.get("url"), "keyword": x.get("keyword"), "users": [u.get("name") for u in (x.get("user") or [])]} for x in offkod]})
occ = collections.Counter(c for x in opencat for c in (x.get("categories") or []))
W("opencatalogi-2026-12-12.json", {"source_url": "https://api.opencatalogi.nl/api/components", "fetched": DATE, "n_components": len(opencat),
  "note": "OpenCatalogi (NL, Conduction/Common Gateway) components API; 'categories' = publiccode.yml categories (free values allowed). The 'nl' extension (Common Ground layer, GEMMA referentiecomponenten) is stored as references and was not resolved.",
  "categories": dict(occ.most_common())})
dsc = collections.defaultdict(list)
for x in dstack: dsc[x["category"].strip() + "/" + x["subcategory"].strip()].append({"name": x["name"], "dstype": (x.get("annotations") or {}).get("dstype")})
W("deutschland-stack-landkarte-2026-12-12.json", {"source_url": "https://technologie.deutschland-stack.gov.de/data/full.json", "page": "https://technologie.deutschland-stack.gov.de/", "fetched": DATE,
  "note": "Deutschland-Stack Tech-Stack Landkarte (CNCF landscape instrument): layers Zugang / Plattform / Betrieb / Infrastruktur with subcategories; items are standards and technologies, not functional applications.",
  "layers": dsc})
W("govstack-building-blocks-26Q1.3.json", {"source_url": "https://specs.govstack.global/technical-specifications/building-blocks.md", "release": "26Q1.3", "fetched": DATE,
  "building_blocks": ["Cloud Infrastructure", "Consent", "Digital Registries", "E-Marketplace", "E-Signature", "Geographic Information System (GIS)", "Identity", "Information Mediator", "Messaging", "Payments", "Registration", "Scheduler", "Wallet", "Workflow"],
  "other_repos_not_in_release_list": {"source_url": "https://github.com/orgs/GovStackWorkingGroup/repositories", "names": ["bb-analytics", "bb-cms", "bb-file-management", "bb-ux", "bb-adapter", "bb-im-connector"]}})
W("dpga-2026-12-12.json", {"registry_api": "https://app.digitalpublicgoods.net/api/dpgs", "dpi_collection": "https://github.com/DPGAlliance/dpg-standard/blob/main/collections/dpgs-for-dpi/README.md", "fetched": DATE,
  "note": "Digital Public Goods registry: 'categories' is the DPG type; functional classification only through SDGs (field 'sectors' empty for all records). The DPGs-for-DPI collection defines five DPI domains.",
  "n_dpgs": len(dpgs), "types": dict(collections.Counter(c for g in dpgs for c in (g.get("categories") or []) if c).most_common()),
  "sdgs": dict(collections.Counter(s.split(":")[0] for g in dpgs for s in ((g.get("sdgs") or {}).get("sdg") or [])).most_common()),
  "dpi_domains": ["Digital Identity", "Digital Payments", "Data Exchange", "Foundational Registries", "Trust Infrastructure"]})
W("adms-ap-2.01-vocabularies.json", {"source_url": "https://github.com/SEMICeu/ADMS-AP/tree/HEAD/releases/2.01", "skos": "https://raw.githubusercontent.com/SEMICeu/ADMS-AP/HEAD/purl.org/ADMS_SKOS_v2.00.ttl", "fetched": DATE,
  "note": "ADMS-AP 2.01 has no functional software-category vocabulary: Asset type (dct:type) refers to the EIRA vocabulary, Asset theme (dcat:theme) to the EU Data Theme authority table; ADMS v2 SKOS schemes listed below.",
  "dct_type_comment": "Type of the Asset, using a controlled vocabulary - EIRA vocabulary >> https://joinup.ec.europa.eu/svn/eia/taxonomy/EIRA_SKOS.rdf",
  "dcat_theme_comment": "Theme or sector to which the Asset applies, using a controlled vocabulary - Dataset Theme Vocabulary >> http://publications.europa.eu/resource/authority/data-theme",
  "adms_v2_schemes": {"assettype": ["Code List", "Core Component", "Domain Model", "Information Exchange Package Description", "Mapping", "Name Authority List", "Ontology", "Schema", "Service Description", "Syntax Encoding Scheme", "Taxonomy", "Thesaurus"],
     "interoperabilitylevel": ["Legal", "Organisational", "Political", "Semantic", "Technical"],
     "publishertype": ["Academia/Scientific organisation", "Company", "Industry consortium", "Local Authority", "National authority", "Non-Governmental Organisation", "Non-Profit Organisation", "Private Individual(s)", "Regional authority", "Standardisation body", "Supra-national authority"],
     "status": ["Completed", "Deprecated", "Under development", "Withdrawn"]},
  "eu_data_theme": {"source_url": "http://publications.europa.eu/resource/authority/data-theme", "version": "20241211-0", "concepts": {"AGRI": "Agriculture, fisheries, forestry and food", "ECON": "Economy and finance", "EDUC": "Education, culture and sport", "ENER": "Energy", "ENVI": "Environment", "GOVE": "Government and public sector", "HEAL": "Health", "INTR": "International issues", "JUST": "Justice, legal system and public safety", "OP_DATPRO": "Provisional data", "REGI": "Regions and cities", "SOCI": "Population and society", "TECH": "Science and technology", "TRAN": "Transport"}}})
eira = json.load(open(os.path.join(SRC, "eira-v7.0.0-abbs.json")))
def lab(i): return re.sub(r"(?<=[a-z])(?=[A-Z])", " ", i)
W("eira-v7.0.0-abbs.json", {"source_url": "https://github.com/CarTool-EC/EIRA/blob/main/EIRA%20v7.0.0_SKOS.rdf", "publisher": "EIRA Team [DG DIGIT] (GitHub org CarTool-EC)", "version": "EIRA v7.0.0 (dcterms:modified 2026-02-28)", "fetched": DATE,
  "note": "Architecture building blocks (top concepts of http://data.europa.eu/dr8) whose identifier ends in ApplicationComponent, ApplicationService, TechnologyService, Node or SystemSoftware. Labels derived from the CamelCase identifiers.",
  "abbs": {k: [{"id": i, "label": lab(i[:-len(k)])} for i in v] for k, v in eira.items() if v}})
W("opendesk-components-2026-12.json", {"source_url": OPENDESK_README, "api_url": "https://gitlab.opencode.de/api/v4/projects/1317/repository/files/README.md/raw?ref=main", "fetched": DATE,
  "components": [{"function": "Chat & collaboration", "component": "Element ft. Nordeck widgets"}, {"function": "Collaborative notes", "component": "Notes (aka Docs)"},
     {"function": "Diagram editor", "component": "CryptPad ft. diagrams.net"}, {"function": "File management", "component": "Nextcloud"}, {"function": "Groupware", "component": "OX App Suite"},
     {"function": "Knowledge management", "component": "XWiki"}, {"function": "Portal & IAM", "component": "Nubus"}, {"function": "Project management", "component": "OpenProject"},
     {"function": "Videoconferencing", "component": "Jitsi"}, {"function": "Weboffice", "component": "Collabora"}]})
W("lasuite-numerique-2026-12-12.json", {"source_url": LASUITE, "fetched": DATE, "operator_statement": "LaSuite est opérée par la DINUM à partir de briques open-source",
  "products": {"Tchap": "messagerie instantanée sécurisée de l'État", "Visio": "réunions en ligne (visioconférence)", "FranceTransfert": "envoi de fichiers volumineux", "Messagerie": "adresse mail pro", "Fichiers": "centraliser et partager des fichiers", "Docs": "éditeur de texte collaboratif", "Grist": "tableur collaboratif / bases de données", "Assistant IA": "IA intégrée (transcription, résumé, reformulation)"}})
W("os2-products-2026-12-12.json", {"source_url": "https://www.os2.eu/os2-it-loesninger", "fetched": DATE,
  "note": "OS2 product portfolio (Aktive produkter, OS2-projekter, Vedligeholdes); excerpt = first characters of each product page (e-mail addresses removed). Card labels shown on the portfolio page for projects: os2adgang=Identitets- og adgangsstyring, os2ai=AI-platform, os2aiheatcontrol=Varmestyring, os2agora=Høringsportal, os2planco2=Beregningsværktøj, os2samtale=Kommunikationsplatform, os2skole=Alternativt digitalt set-up, os2fri=Samlet program for digital handlefrihed, os2template=Skabelonløsning på tværs af kontorpakker.",
  "products": [{"product": x["product"], "url": x["url"], "title": x.get("title"), "excerpt": noemail(x.get("excerpt", ""))[:400]} for x in os2]})
W("national-service-lists-2026-12-12.json", {"fetched": DATE,
  "dk_digitaliseringskataloget": {"source_url": DKCAT, "infrastrukturloesninger": ["Adgangsstyring for brugere", "Administrationsmodul", "Organisationssystem", "Postkomponent", "Sags- og Dokumentindeks", "Ydelsesindeks", "Adgangsstyring for systemer", "Beskedfordeler", "Filudveksling", "Fordelingskomponent", "Klassifikationssystem", "Organisationssynkronisering", "Personoplysninger", "Økonomiintegrationer"]},
  "es_pae_kit_subsecretaria": {"source_url": PAE, "note": "Navigation list 'Racionaliza y Comparte > Kit Subsecretaría' (servicios declarados como compartidos). The CTT 'Soluciones por área funcional/técnica' lists themselves are rendered client-side and could not be read.",
     "services": ["Portafirmas – Firma Electrónica del empleado público", "Nedaes – Gestión de las nóminas de los empleados públicos", "Servinómina – Servicio de Visualización de Nóminas en el Portal Funciona", "SIGP - Sistema Integrado de Gestión de Personal", "TRAMA - Tramitación de permisos e incidencias y control de presencia", "RCP y Portal RPT - Registro Central de Personal y Espacio de trabajo para tramitación de las Relaciones de Puestos de Trabajo", "IPS - Incripción en pruebas selectivas", "Funciona - Publicación de puestos en el Portal del empleado", "Almacén – envío y recepción de ficheros de gran tamaño", "Acceda2 - Sede electrónica y tramitación electrónica de procedimientos", "Geiser – Servicio de Registro electrónico", "NOTIFICA · Gestión de notificaciones", "INSIDE · Infraestructura y Sistemas de Documentación Electrónica", "ARCHIVE - Archivo definitivo de expedientes y documentos", "Cliente ligero de la Plataforma de Intermediación de Datos", "Canal de denuncias (Ley 2/2023)", "Cita previa – Gestión de citas presenciales y virtuales", "Correo electrónico multidominio", "WorkSpace One – Gestión de puesto de trabajo", "Reúnete – Servicio común de reuniones virtuales", "Comunicaciones/Red SARA", "Contrato Unificado de Comunicaciones", "Nube SARA", "COCS – Centro de Operaciones de Ciberseguridad", "Canal 060"]},
  "be_ict_reuse": {"source_url": BEREUSE, "areas": {"Communication externe": ["Canaux", "Sécurité"], "Services métiers des institutions": ["Carrière d'un travailleur", "Cycle de vie d'une entreprise", "Données personnelles légales", "Finances", "Inspection et suivi", "Santé", "Système de référence et terminologie"], "Services de support": ["Gestion du personnel", "Support aux entreprises", "Gestion de projets"], "Services IT génériques": ["As a Service", "Software factory - lié à la sécurité", "Software factory - non lié à la sécurité"]}},
  "be_imio_apps": {"source_url": IMIO, "apps": {"iA·AES": "Gestion des activités extrascolaires", "iA·Bibliotheca": "Valorisation du patrimoine local", "iA·Citizen": "Lien numérique entre les citoyens et l'administration", "iA·Consult": "Expertise IT au service des Pouvoirs locaux", "iA·Délib & Délibérations.be": "Gestion des délibérations et décisions", "iA·Docs": "Numérisation du courrier entrant et sortant", "iA·Ideabox": "Participation citoyenne", "iA·Quaive": "Intranet collaboratif", "iA·SmartWeb": "Création de sites web publics", "iA·Tech": "Gestion des activités des services techniques", "iA·Téléservices": "Centralisation des demandes administratives des citoyens", "iA·Urban": "Traitement des dossiers urbanistiques et environnementaux", "iA·Vision": "Gestion opérationnelle et stratégique des projets", "Paraphéo": "Signature électronique et signataire intégré", "Omnia": "Intelligence artificielle"}},
  "nl_dimpact_podiumd": {"source_url": DIMPACT, "statement": "PodiumD is een open source dienstverleningsplatform waarmee gemeenten vragen, aanvragen en zaken van inwoners en ondernemers kunnen afhandelen.", "modules": ["PodiumD contact", "PodiumD formulier", "PodiumD portaal", "PodiumD zaak"]},
  "fi_avoinkoodi": {"source_url": "https://avoinkoodi.fi/", "note": "Three lists (Valtionhallinto, Kunnat, Opetusala) by government level, no functional categories."}})

# ------------------------------------------------------------------ example verification
idx = collections.defaultdict(list)   # norm(name) -> refs
for s in sill_live: idx[norm(s["name"])].append({"catalogue": "SILL", "id": s["id"], "url": SILL_URL % s["id"]})
for s in cdl_export["softwares"]: idx[norm(s["name"])].append({"catalogue": "Comptoir du Libre", "id": s["id"], "url": s["url"]})
DI_ID = {s["url"]: s["id"] for s in di_raw["software"]}
for r in di:
    if r["name"]: idx[norm(r["name"])].append({"catalogue": "Developers Italia", "url": DI_API + "/" + DI_ID.get(r["url"], ""), "repo": r["url"]})
for x in ocdir:
    if x["name"]: idx[norm(x["name"])].append({"catalogue": "openCoDE Softwareverzeichnis", "url": OC_DIR + x["slug"]})
for x in offkod: idx[norm(x["name"])].append({"catalogue": "offentligkod.se", "url": OFFKOD})
for x in opencat:
    if x.get("name"): idx[norm(x["name"])].append({"catalogue": "OpenCatalogi", "url": "https://api.opencatalogi.nl/api/components/%s" % x["id"]})
EXTRA = {  # named in a fetched official page
 "openDesk": GOVDIGITAL, "Collabora Online": OPENDESK_README, "CryptPad": OPENDESK_README, "Nubus": OPENDESK_README, "Element": OPENDESK_README,
 "Tchap": LASUITE, "Docs": LASUITE, "Grist": LASUITE, "Fichiers": LASUITE, "Visio": LASUITE, "FranceTransfert": LASUITE, "La Suite Meet": LASUITE,
 "iA·Quaive": IMIO, "iA·Citizen": IMIO, "iA·Docs": IMIO, "iA·Téléservices": IMIO, "iA·Délib": IMIO, "iA·Ideabox": IMIO, "iA·SmartWeb": IMIO, "iA·Urban": IMIO, "iA·Tech": IMIO, "iA·Bibliotheca": IMIO, "Paraphéo": IMIO,
 "OS2forms": "https://www.os2.eu/os2forms", "OS2mo": "https://www.os2.eu/os2mo", "OS2sofd": "https://www.os2.eu/os2sofd", "OS2fleetoptimiser": "https://www.os2.eu/os2fleetoptimiser",
 "OS2kravmotor": "https://www.os2.eu/os2kravmotor", "OS2dagsorden": "https://www.os2.eu/os2dagsorden", "OS2agora": "https://www.os2.eu/os2agora", "OS2valghalla": "https://www.os2.eu/os2valghalla",
 "OS2display": "https://www.os2.eu/os2display", "OS2iot": "https://www.os2.eu/os2iot", "OS2planCo2": "https://www.os2.eu/os2planco2", "OS2borgerPC": "https://www.os2.eu/os2borgerpc",
 "OS2compliance": "https://www.os2.eu/os2compliance", "OS2flytjord": "https://www.os2.eu/os2flytjord", "OS2-SkadesØkonomi": "https://www.os2.eu/os2skadesokonomi",
 "Nivola": "https://api.developers.italia.it/v1/publishers",
}
PROBE = json.load(open(os.path.join(R, "euoss_probe.json"))) if os.path.exists(os.path.join(R, "euoss_probe.json")) else {}
for n, v in PROBE.items():
    if v.get("title") and norm(n) in norm(v["title"]):
        idx[norm(n)].append({"catalogue": "EU OSS Catalogue", "url": v["url"]})
for u, n in (json.load(open(os.path.join(R, "euoss_listing.json"))) if os.path.exists(os.path.join(R, "euoss_listing.json")) else {}).items():
    idx[norm(n)].append({"catalogue": "EU OSS Catalogue", "url": u})
def refs_for(name):
    r = list(idx.get(norm(name), []))
    if name in EXTRA: r.append({"catalogue": "official page", "url": EXTRA[name]})
    seen = set(); out = []
    for x in r:
        k = (x["catalogue"], x["url"])
        if k not in seen: seen.add(k); out.append(x)
    return out

# ------------------------------------------------------------------ substitutes (SILL)
PROP_CAT = {}
def pc_(names, cats):
    for n in names: PROP_CAT[n] = cats
pc_(["1Password", "Dashlane", "Enpass"], ["sec.secrets"]); pc_(["ABBYY FineReader", "Tungsten Automation (Kofax)"], ["ai.document-ai"])
pc_(["ACDSee", "Adobe After Effects", "Adobe Illustrator", "Adobe Photoshop Elements", "Adobe Lightroom", "Adobe Premiere Elements", "Adobe Premiere Pro", "Adobe XD", "Affinity Photo", "Adobe Photoshop", "Corel AfterShot Pro", "CorelDRAW", "Microsoft Clipchamp", "Google Photos", "InVision", "PaintShop Pro", "Sibelius", "Windows Movie Maker", "FastStone Image Viewer", "Figma"], ["office.graphics", "web.design-system"])
pc_(["Acronis"], ["itsm.backup"]); pc_(["Adobe Dreamweaver", "Contentful", "Squarespace", "Webflow"], ["web.cms"])
pc_(["Airtable", "FileMaker Pro"], ["office.online", "case.lowcode"]); pc_(["Algolia", "Azure AI Search"], ["web.search"]); pc_(["AnyDesk", "Microsoft Remote Desktop Services", "MobaXterm"], ["itsm.remote"])
pc_(["Esri ArcGIS", "Esri ArcGIS Server", "GeoConcept", "Google My Maps"], ["gis.desktop", "gis.server-webmap"]); pc_(["Autodesk AutoCAD", "Autodesk Revit", "SOLIDWORKS"], ["office.cad"])
pc_(["Axiell", "Axiell Collections", "The Museum System"], ["edu.library-heritage"]); pc_(["Calendly"], ["front.appointments", "mail.scheduling"]); pc_(["ChatGPT"], ["ai.assistants"])
pc_(["JetBrains DataGrip", "JetBrains PyCharm Professional", "JetBrains WebStorm", "Sublime Text", "Postman"], ["dev.tools"]); pc_(["Dataiku"], ["ai.ml", "data.analytics", "data.etl-quality"])
pc_(["DocuSign"], ["trust.esignature"]); pc_(["Dropbox", "WeTransfer", "SwissTransfer", "Google Drive"], ["collab.files"]); pc_(["Evernote", "Notion", "Microsoft OneNote"], ["collab.wiki"])
pc_(["Fortinet FortiGate", "Stormshield", "WatchGuard"], ["sec.network"]); pc_(["GitHub"], ["dev.forge"]); pc_(["Google Chrome"], ["infra.browsers"])
pc_(["Google Docs", "Google Sheets", "Microsoft Whiteboard"], ["office.online"]); pc_(["Google Forms"], ["front.eforms", "front.survey"])
pc_(["Google Hangouts", "Google Meet", "Zoom", "Cisco Webex", "Skype for Business"], ["conf.video"]); pc_(["Google Talk", "Slack", "Threema", "WhatsApp", "Viber", "Facebook Messenger"], ["mail.chat"])
pc_(["GraphPad Prism", "LabVIEW", "MATLAB", "Maple", "SAS", "SAS Viya", "Stata", "Tableau"], ["data.analytics"]); pc_(["HubSpot", "Microsoft Dynamics 365", "Salesforce", "Zendesk"], ["front.crm", "itsm.servicedesk"])
pc_(["Microsoft Hyper-V", "Nutanix", "VMware", "VMware ESXi", "VMware vSphere", "VMware Workstation Player"], ["infra.cloud"]); pc_(["IBM Db2", "Oracle Database"], ["infra.databases"])
pc_(["IBM InfoSphere DataStage", "Informatica"], ["data.etl-quality", "data.exchange"]); pc_(["Atlassian Jira", "monday.com", "Microsoft Project"], ["collab.projects", "itsm.servicedesk"])
pc_(["Microsoft Access"], ["office.suite", "case.lowcode", "office.online"]); pc_(["Microsoft Excel", "Microsoft Word", "Microsoft PowerPoint", "Microsoft Office", "Microsoft WordPad"], ["office.suite", "office.online"])
pc_(["Microsoft Outlook"], ["mail.client", "mail.groupware"]); pc_(["Microsoft SharePoint"], ["collab.files", "collab.intranet", "docs.dms", "collab.wiki"]); pc_(["Microsoft Teams"], ["conf.video", "mail.chat", "collab.workspace", "collab.files"])
pc_(["Microsoft Windows", "Apple macOS"], ["infra.desktop-os", "infra.server-os"]); pc_(["NetApp", "Dell EMC Isilon", "Dell EMC Unity", "DataCore", "Synology DSM"], ["infra.storage"])
pc_(["Opendatasoft"], ["data.opendata"]); pc_(["PowerArchiver", "WinRAR", "WinZip", "Adobe Acrobat"], ["office.utilities"]); pc_(["Pronote"], ["edu.school"]); pc_(["BMC Remedy"], ["itsm.servicedesk"])
pc_(["SolarWinds", "Splunk"], ["itsm.monitoring", "sec.siem-vuln"]); pc_(["XMind"], ["office.diagram"]); pc_(["Sketch Engine", "WordSmith Tools"], ["ai.language", "edu.research"])
pc_(["Twilio"], ["front.notifications"]); pc_(["Google Firebase", "Sencha Ext JS"], ["dev.frameworks"]); pc_(["Docaposte (vendor services)"], ["trust.esignature", "docs.archiving"]); pc_(["YouTube"], ["conf.events-video"])

SILL_CLS = {}
sill_by_norm = {}
for s in sill_live: sill_by_norm.setdefault(norm(s["name"]), s)
noise = []
def canon(x):
    q = x.get("externalId"); n = sname(x)
    if q in T.PROPRIETARY: return T.PROPRIETARY[q]
    if n in T.PROPRIETARY: return T.PROPRIETARY[n]
    return None
def substitutes(cat):
    out = {}
    cands = [sill_by_norm.get(norm(ex)) for ex in cat.get("examples", [])] + [s for s in sill_live if cat["id"] in SILL_CLS.get(s["id"], [])]
    seen_ids = set()
    for s in cands:
        if not s or s["id"] in seen_ids: continue
        seen_ids.add(s["id"])
        for x in s["similarExternalSoftwares"]:
            p = canon(x)
            if not p: continue
            pcs = PROP_CAT.get(p, [])
            if cat["id"] in pcs:
                e = out.setdefault(p, {"product": p, "wikidata": x.get("externalId"), "evidence": []})
                ev = {"source": "SILL similarExternalSoftwares", "free_software": s["name"], "url": SILL_URL % s["id"]}
                if ev not in e["evidence"]: e["evidence"].append(ev)
            else:
                noise.append((s["name"], p, cat["id"]))
    return sorted(out.values(), key=lambda e: (-len(e["evidence"]), e["product"]))
OFFICIAL_SUBS = {
 "office.suite": [{"product": "Microsoft 365 / Microsoft Office (kontorpakke)", "evidence": [{"source": "OS2template project page", "quote": "Flere kommuner undersøger i dag alternativer til Microsofts kontorpakke", "url": "https://www.os2.eu/os2template"}]}],
 "docs.output": [{"product": "Microsoft 365 / Microsoft Office (templates)", "evidence": [{"source": "OS2template project page", "quote": "en fælles åben skabelonløsning på tværs af kontorpakker", "url": "https://www.os2.eu/os2template"}]}],
}

# ------------------------------------------------------------------ catalogue counts
counts = {"generated": DATE, "method": "Each catalogue entry is placed in unified categories through the crosswalk of the catalogue's own vocabulary (taxonomy.json -> crosswalk). An entry with several codes counts once per category and once per domain. 'domain_only' = entries whose code maps only to a domain (ambiguous code). EU OSS figures are facet hits (an entry with 3 categories is counted 3 times), not distinct entries.", "catalogues": {}}
def tally(entries, codes_fn, mapper):
    cat_c = collections.Counter(); dom_c = collections.Counter(); unc = 0; dom_only = collections.Counter()
    for e in entries:
        cs, ds = set(), set()
        for code in codes_fn(e):
            c, d = resolve(mapper.get(code)) if code in mapper else (None, None)
            if c: cs.add(c)
            if d: ds.add(d)
            if not c and d: dom_only[d] += 0
        for c in cs: cat_c[c] += 1
        for d in ds: dom_c[d] += 1
        for d in ds - {c.split(".")[0] for c in cs}: dom_only[d] += 1
        if not ds: unc += 1
    return {"n_entries": len(entries), "unclassified": unc, "by_domain": dict(dom_c.most_common()), "by_category": dict(cat_c.most_common()), "domain_only": {k: v for k, v in dom_only.items() if v}}
PCM = dict(T.PC_MAP)
counts["catalogues"]["developers_italia"] = dict(source=DI_API, vocabulary="publiccode.yml categories", **tally(di, lambda e: e["categories"], PCM))
for x in ocdir: x["cats_any"] = x["categories"] or x.get("categories_web") or []
oc_pc = [x for x in ocdir if x["cats_any"]]
counts["catalogues"]["opencode_softwareverzeichnis"] = dict(source="https://software.opencode.de/de/verzeichnis", vocabulary="publiccode.yml categories (read from each project's publiccode.yml)", note="Entries enumerated from the 50 directory pages (%d of 450 listed); categories from publiccode.yml (GitLab API) or, when the API was throttled, from the tags on the directory detail page; %d entries have categories." % (len(ocdir), len(oc_pc)), **tally(oc_pc, lambda e: e["cats_any"], PCM))
facp = os.path.join(R, "opencode_facets.json")
if os.path.exists(facp):
    facs = json.load(open(facp)); fc = collections.Counter(); fd = collections.Counter()
    for k, v in facs.items():
        c, d = resolve(PCM.get(k))
        if v and c: fc[c] += v
        if v and d: fd[d] += v
    counts["catalogues"]["opencode_directory_filter"] = {"source": "https://software.opencode.de/de/verzeichnis?categories=categories-<publiccode code>", "vocabulary": "publiccode.yml categories (server-side filter, all 450 entries)", "note": "Facet hits: number of results per publiccode.yml code; an entry with several codes counts several times.", "per_code": facs, "facet_hits_by_domain": dict(fd.most_common()), "facet_hits_by_category": dict(fc.most_common())}
counts["catalogues"]["opencatalogi_nl"] = dict(source="https://api.opencatalogi.nl/api/components", vocabulary="publiccode.yml categories", **tally(opencat, lambda e: e.get("categories") or [], PCM))
# EU OSS facets (case-insensitive + non-standard values)
EXTRA_PC = {"cms": "web.cms", "communication": "front.notifications", "conference-management": "conf.events-video", "conferencing": "conf.video", "contacts-management": "front.crm",
 "customer service and support": "front.crm", "data-visualisation": "data.analytics", "digital citizenship": "front.portal", "financial reporting": "erp.finance", "email": "mail.groupware",
 "authentication": "iam.sso", "authorization": "iam.sso", "iam": "iam.sso", "idm": "iam.sso", "identity- und access-management": "iam.sso", "single-sign-on": "iam.sso", "single sign-on": "iam.sso", "eid": "iam.eid-wallet",
 "artificial-intelligence": "domain:ai", "chatbot": "ai.assistants", "smart-city": "domain:smart", "smart-cities": "domain:smart", "monitoring": "itsm.monitoring", "accessibility": "web.accessibility",
 "data-integration": "data.exchange", "data-management": "domain:data", "data-quality-tools": "data.etl-quality", "metadata-management": "data.etl-quality", "metadata-validation": "data.etl-quality",
 "dashboard": "data.analytics", "apache-superset": "data.analytics", "geospatial": "domain:gis", "security": "domain:sec", "kubernetes": "infra.cloud", "web-components": "web.design-system",
 "web-publishing": "web.cms", "web-development": "dev.frameworks", "software-quality": "dev.cicd-testing", "calendar-management": "mail.scheduling", "feedback": "front.survey", "healthcare": "domain:health",
 "education": "domain:edu", "transport": "smart.mobility", "urban-development": "gis.planning-3d", "portal": "front.portal"}
fac = euoss["facets"]["Category"]
ecat = collections.Counter(); edom = collections.Counter(); eunm = {}
for k, v in fac.items():
    code = PCM.get(k) if k in PCM else EXTRA_PC.get(k.lower())
    c, d = resolve(code)
    if c: ecat[c] += v
    if d: edom[d] += v
    if not d: eunm[k] = v
counts["catalogues"]["eu_oss_catalogue"] = {"source": euoss["source_url"], "vocabulary": "publiccode.yml categories as harvested (facet hits)", "n_entries": euoss["total_results"], "facet_hits_by_domain": dict(edom.most_common()), "facet_hits_by_category": dict(ecat.most_common()), "unmapped_facet_values": eunm, "by_source_catalogue": euoss["facets"]["Source catalogues"]}
# SILL: classify by explicit example names, then SILL categories, then keyword rules
EX_INDEX = {}
for c in T.C:
    for ex in c.get("examples", []): EX_INDEX.setdefault(norm(ex), []).append(c["id"])
KW = [(r"visio|webconf|conférence", "conf.video"), (r"messagerie instantan|chat\b|clavardage", "mail.chat"), (r"courriel|webmail|mail\b", "mail.groupware"),
 (r"bureautique|traitement de texte|tableur", "office.suite"), (r"\bpdf\b", "office.utilities"), (r"image|photo|dessin|vectoriel|retouche", "office.graphics"), (r"vid[ée]o|audio|son\b|musique", "office.graphics"),
 (r"\bcao\b|\bcad\b|3d", "office.cad"), (r"diagram|carte mentale|mind ?map|uml", "office.diagram"), (r"wiki|prise de notes|notes", "collab.wiki"), (r"gestion de projet|kanban|ticket|bug", "collab.projects"),
 (r"partage de fichiers|synchronisation de fichiers|transfert de fichiers", "collab.files"), (r"forum", "collab.intranet"), (r"sig\b|géograph|carto|geo", "domain:gis"),
 (r"sauvegarde|backup", "itsm.backup"), (r"supervision|monitoring|métriques|logs?\b|journalisation", "itsm.monitoring"), (r"inventaire|parc informatique|helpdesk|itsm", "itsm.servicedesk"),
 (r"déploiement|configuration", "itsm.config-deploy"), (r"prise en main à distance|bureau à distance|ssh|terminal", "itsm.remote"), (r"pare-feu|firewall|vpn|waf", "sec.network"),
 (r"antivirus|spam", "sec.antimalware"), (r"mot de passe|password|chiffrement|coffre", "sec.secrets"), (r"rgpd|données personnelles|vie privée|risque", "sec.privacy-compliance"), (r"vulnérab|sécurité|pentest|forensi", "sec.siem-vuln"),
 (r"authentification|sso|identit", "iam.sso"), (r"annuaire|ldap", "iam.directory"), (r"signature", "trust.esignature"), (r"archiv", "docs.archiving"), (r"\bged\b|gestion électronique de documents|courrier", "docs.dms"),
 (r"formulaire|démarche|téléservice", "front.eforms"), (r"sondage|questionnaire|enquête", "front.survey"), (r"rendez-vous|agenda partag|calendrier", "mail.scheduling"), (r"crm|relation", "front.crm"),
 (r"site web|cms|blog|publication web", "web.cms"), (r"accessibilit|rgaa", "web.accessibility"), (r"statisti|visualisation|tableau de bord|dashboard|analyse de données|data ?science", "data.analytics"),
 (r"open ?data|données ouvertes|catalogue de données", "data.opendata"), (r"etl|qualité des données|thésaurus|vocabulaire", "data.etl-quality"), (r"api", "data.exchange"),
 (r"base de données|sgbd|sql", "infra.databases"), (r"virtualis|conteneur|container|kubernetes|cloud", "infra.cloud"), (r"stockage|storage|nas\b", "infra.storage"),
 (r"serveur web|proxy|reverse|load ?balanc|cache", "infra.web-servers"), (r"navigateur|browser", "infra.browsers"), (r"système d'exploitation|distribution linux|linux|bsd", "domain:infra"),
 (r"réseau|dns|dhcp|ipam|radius", "infra.network"), (r"éditeur de code|ide\b|éditeur de texte", "dev.tools"), (r"test|intégration continue|qualité du code", "dev.cicd-testing"),
 (r"git|forge|gestion de version", "dev.forge"), (r"framework|bibliothèque|langage|librairie|sdk", "dev.frameworks"), (r"intelligence artificielle|\bia\b|llm|ia générative", "ai.assistants"),
 (r"traduction|transcription|orthograph|grammaire", "ai.language"), (r"apprentissage automatique|machine learning", "ai.ml"), (r"ocr", "ai.document-ai"),
 (r"e-learning|formation en ligne|plateforme pédagogique|lms|élève|école|enseignement|éducati", "domain:edu"), (r"bibliographi|recherche scientifique|publication scientifique", "edu.research"),
 (r"bibliothèque|musée|patrimoine|collection", "edu.library-heritage"), (r"comptab|finance|budget|facturation", "erp.finance"), (r"ressources humaines|paie|congés", "erp.hr"),
 (r"élection", "gov.elections"), (r"participation|consultation citoyenne|budget participatif", "gov.participation"), (r"cimeti", "lob.cemeteries"), (r"urbanisme|permis", "lob.permits")]
def sill_class(s):
    cs = set()
    cs.update(EX_INDEX.get(norm(s["name"]), []))
    for c in s["categories"]:
        m = T.SILL_MAP.get(c)
        if m: cs.add(m)
    if not cs:
        txt = (s["name"] + " " + (s.get("description") or "") + " " + " ".join(str(k) for k in (s.get("keywords") or []))).lower()
        for rx, c in KW:
            if re.search(rx, txt): cs.add(c); break
    return list(cs)
sill_cls = {s["id"]: sill_class(s) for s in sill_live}
SILL_CLS.update(sill_cls)
SILLM = {c: c for c in {x for v in sill_cls.values() for x in v}}
counts["catalogues"]["sill"] = dict(source=SILL_API, vocabulary="SILL categories + example-name crosswalk + keyword rules on name/description (editorial)", **tally(sill_live, lambda e: sill_cls[e["id"]], SILLM))
cdl_entries = []
for k, v in cdl_carto.items():
    slug = v["group"] + "/" + v["label_slug"]
    cdl_entries.append((slug, v["n_software"]))
cdom = collections.Counter(); ccat = collections.Counter()
for slug, n in cdl_entries:
    c, d = resolve(T.CDL_MAP.get(slug))
    if c: ccat[c] += n
    if d: cdom[d] += n
counts["catalogues"]["comptoir_du_libre"] = {"source": "https://comptoir-du-libre.org/fr/cartographie/", "vocabulary": "Comptoir cartographie (21 categories)", "n_entries": cdl_export["number_of_software"], "note": "Sum of software listed per cartography category (a software appears in several categories; tags are set by users).", "by_cartography_category": {s: n for s, n in cdl_entries}, "by_domain": dict(cdom.most_common()), "by_category": dict(ccat.most_common())}
def okw(e): return [w.strip() for w in (e.get("keyword") or "").split(",") if w.strip()]
counts["catalogues"]["offentligkod"] = dict(source=OFFKOD, vocabulary="offentligkod keyword", **tally(offkod, okw, T.OFFKOD_MAP))

# ------------------------------------------------------------------ publishers / maintainers per category
def DIpub(r): return noemail(re.sub(r"\s*\([^)]*@[^)]*\)", "", r["publisher"])).strip() if r["publisher"] and r["publisher"] != "_" else None
GRP = json.load(open(os.path.join(R, "opencode_groupcheck.json"))) if os.path.exists(os.path.join(R, "opencode_groupcheck.json")) else {}
pubs = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
def cats_of(codes, mapper):
    cs = set()
    for code in codes:
        c, d = resolve(mapper.get(code))
        cs.add(c or ("domain:" + d if d else None))
    cs.discard(None); return cs
for r in di:
    p = DIpub(r)
    if not p: continue
    for c in cats_of(r["categories"], PCM): pubs[c]["developers_italia_publishers"][p] += 1
    for k in r["contractors"]:
        pass
for x in oc_pc:
    g = (x["namespace"] or "").split("/")[0]
    if not g: continue
    if GRP.get(g, {}).get("kind") != "group": continue
    for c in cats_of(x["cats_any"], PCM): pubs[c]["opencode_groups"][GRP[g].get("name") or g] += 1
for s in sill_live:
    orgs = [o for o, v in (s.get("userAndReferentCountByOrganization") or {}).items() if v.get("referentCount", 0) > 0 and o.lower() not in ("other", "test", "")]
    for c in sill_cls[s["id"]]:
        c2 = c if not c.startswith("domain:") else c
        for o in orgs: pubs[c2]["sill_referent_organisations"][o] += 1
for e in offkod:
    for c in cats_of(okw(e), T.OFFKOD_MAP):
        for u in e.get("user") or []: pubs[c]["offentligkod_user_organisations"][u.get("name")] += 1
counts["publishers_by_category"] = {c: {src: dict(cnt.most_common(15)) for src, cnt in v.items()} for c, v in sorted(pubs.items())}
counts["publishers_note"] = "Organisation level only. Developers Italia = publisher organisations of catalogue entries; openCoDE = top-level GitLab group of the project; SILL = organisations with at least one declared referent (counts of software, persons not recorded); offentligkod = 'Används av' organisations."

# ------------------------------------------------------------------ taxonomy.json
XW_KEYS = ["pc", "sill", "cdl", "gemma", "eira", "govstack", "dstack", "opendesk", "lasuite", "os2", "dk", "es", "bereuse", "dpi", "offkod", "opencode", "theme"]
XW_NAMES = {"pc": "publiccode.yml categories (v0.8.0)", "sill": "SILL categories", "cdl": "Comptoir du Libre cartographie", "gemma": "GEMMA referentiecomponenten", "eira": "EIRA v7.0.0 ABB",
 "govstack": "GovStack building blocks 26Q1.3", "dstack": "Deutschland-Stack Landkarte", "opendesk": "openDesk functional components", "lasuite": "La Suite numérique", "os2": "OS2 products",
 "dk": "DK fælleskommunal infrastruktur", "es": "ES Kit Subsecretaría shared services", "bereuse": "BE ICT ReUse areas", "dpi": "DPGA DPI domains", "offkod": "offentligkod.se keywords", "opencode": "openCoDE directory categories", "theme": "EU data theme"}
# validate crosswalk codes against source vocabularies
pc_vocab = set(re.findall(r"^- ([a-z-]+)", open(os.path.join(SRC, "publiccode-v0.8.0-categories-list.rst")).read(), re.M))
gemma_names = {g["name"] for g in gemma}
sill_vocab = set(collections.Counter(c for s in sill_live for c in s["categories"]))
problems = []
for c in T.C:
    for v in c.get("pc", []):
        if v not in pc_vocab: problems.append((c["id"], "pc", v))
    for v in c.get("gemma", []):
        if v not in gemma_names: problems.append((c["id"], "gemma", v))
    for v in c.get("sill", []):
        if v not in sill_vocab: problems.append((c["id"], "sill", v))
    for v in c.get("cdl", []):
        if v not in T.CDL_MAP: problems.append((c["id"], "cdl", v))
print("crosswalk problems:", problems)
LEG = json.load(open(os.path.join(S, "offers_legend.json"))) if os.path.exists(os.path.join(S, "offers_legend.json")) else {}
tax = {"offers_source_legend": LEG, "name": "Open Source First unified taxonomy of public-sector software", "version": "0.1.0", "date": DATE, "levels": ["domain", "category"],
  "sources": {k: XW_NAMES[k] for k in XW_KEYS}, "domains": [], "mappings": {"publiccode_categories": T.PC_MAP, "publiccode_ambiguous": T.PC_AMBIGUOUS, "publiccode_scope_to_domains": T.SCOPE_MAP,
  "sill_categories": T.SILL_MAP, "sill_keyword_rules_fr": [[rx, c] for rx, c in KW], "proprietary_products": {"canonical_names": T.PROPRIETARY, "category_of_product": PROP_CAT, "note": "Editorial list: licence status from vendor knowledge; used to filter SILL similarExternalSoftwares."}, "comptoir_cartographie": T.CDL_MAP, "offentligkod_keywords": T.OFFKOD_MAP, "eu_oss_nonstandard_values": EXTRA_PC}}
# crosswalk to Valutazione Comparativa purchase categories (#20): one shared table, validated here
_xw = os.path.join(OUT, "crosswalk-valutazionecomparativa.json")
if os.path.exists(_xw):
    XW_VC = json.load(open(_xw, encoding="utf-8"))
    _ids = {c["id"] for c in T.C}
    _bad = [(k, x) for k, v in XW_VC["categories"].items() for x in v.get("taxonomy", []) + v.get("typical", []) if x not in _ids]
    assert not _bad, f"crosswalk-valutazionecomparativa: unknown taxonomy ids {_bad}"
    tax["mappings"]["valutazionecomparativa"] = XW_VC
unverified_total = 0
for did, dl, dd in T.DOMAINS:
    dom = {"id": did, "label": dl, "definition": dd, "categories": []}
    for c in T.C:
        if c["id"].split(".")[0] != did: continue
        ex_v, ex_u = [], []
        for ex in c.get("examples", []):
            r = refs_for(ex)
            (ex_v if r else ex_u).append({"name": ex, "refs": r} if r else ex)
        unverified_total += len(ex_u)
        subs = substitutes(c) + OFFICIAL_SUBS.get(c["id"], [])
        dom["categories"].append({"id": c["id"], "label": c["label"], "definition": c["definition"],
            "crosswalk": {k: c.get(k, []) for k in XW_KEYS if c.get(k)},
            "examples": ex_v, "examples_unverified": ex_u, "substitutes": subs})
    tax["domains"].append(dom)
with open(os.path.join(OUT, "taxonomy.json"), "w", encoding="utf-8") as f: json.dump(tax, f, ensure_ascii=False, indent=1); f.write("\n")
counts["sill_similar_noise"] = {"note": "Proprietary products listed in SILL similarExternalSoftwares of an example whose own category is unrelated to the example's category (dropped as substitutes; data-quality signal).", "n": len(set(noise)), "examples": sorted(set(noise))[:40]}
with open(os.path.join(OUT, "catalogue-counts.json"), "w", encoding="utf-8") as f: json.dump(counts, f, ensure_ascii=False, indent=1); f.write("\n")
print("unverified examples:", unverified_total, "noise:", len(set(noise)))
json.dump({"sill_cls": sill_cls}, open(os.path.join(S, "sill_cls.json"), "w"))
