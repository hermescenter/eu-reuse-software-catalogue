import json, os, collections, sys
sys.path.insert(0, os.path.dirname(__file__))
import taxdef as T
O = "/home/ubuntu/progetti/opensource-1st/mapping/taxonomy"
tax = json.load(open(os.path.join(O, "taxonomy.json")))
cnt = json.load(open(os.path.join(O, "catalogue-counts.json")))
offers = [json.loads(l) for l in open(os.path.join(O, "offers.jsonl"))]
unr = json.load(open(os.path.join(O, "unreadable.json")))
C = cnt["catalogues"]
L = []
w = L.append
def esc(s): return str(s).replace("|", "/")

w("# Taxonomy of public-sector software categories (v0.1.0, 2026-12-12)")
w("")
w("A source-based, two-level taxonomy (**domain → category**) of the software that European public administrations use, built from the category vocabularies of the publiccode.yml standard, EU architecture frameworks and national open-source catalogues. It is the pivot for the next mapping passes: which catalogues list which kinds of software, which bodies (associations, consortia, in-house companies) maintain, deploy or push each category, and which proprietary products each category substitutes.")
w("")
w("Files: `taxonomy.json` (machine-readable taxonomy, crosswalk, mappings, examples, substitutes) · `catalogue-counts.json` (entries per domain/category per catalogue, publishers per category) · `offers.jsonl` (entity → offers) · `sources/` (raw vocabularies as fetched) · `unreadable.json` (URLs that could not be read, merged into the retry index by `mapping/build_access_index.py`).")
w("")
w("Categories describe *what the software does for the administration*, not a ranking or a recommendation. No vendor endorsement. “Not found” is a research gap, not proof of absence.")
w("")
w("## 1. Method")
w("")
w("1. **Collect vocabularies.** Every list was fetched directly (APIs, raw files from GitHub/GitLab, server-rendered pages) on 2026-12-12; web search was not used. Each source file in `sources/` records the URL, version/commit and fetch date. Personal data (SILL referents, Comptoir users, contact persons, e-mail addresses) were not copied.")
w("2. **Choose the backbone.** The publiccode.yml `categories` list (v0.8.0, 103 values) is the only functional vocabulary shared by several national catalogues (Developers Italia, openCoDE, OpenCatalogi, EU OSS Catalogue). It is horizontal (no sector codes) and has ambiguous codes, so the domains were built by merging it with the GEMMA referentiecomponenten (the richest municipal functional model, 164 components), the Comptoir du Libre cartography (French local-authority usage areas), EIRA v7.0.0 ABBs and GovStack building blocks (architecture), the SILL categories (State software base) and the Deutschland-Stack (technology layers).")
w("3. **Define domains and categories.** 25 domains and %d categories. A category is kept when at least one official vocabulary names it or when a catalogue lists several products for it; each has a one-line definition." % sum(len(d["categories"]) for d in tax["domains"]))
w("4. **Crosswalk.** For each category the matching codes of each source vocabulary are recorded verbatim (`crosswalk` in `taxonomy.json`); the build checks that every publiccode.yml, SILL, Comptoir and GEMMA code used exists in the fetched vocabulary (0 mismatches). Many-to-many relations are allowed; publiccode.yml codes additionally have one *primary* mapping (`mappings.publiccode_categories`), with `domain:` placement when the code is too ambiguous (e.g. `geographic-information-systems`, `identity-management`, `workflow-management`).")
w("5. **Examples.** Open-source products per category are listed only when the name was found in at least one fetched catalogue (SILL, Comptoir du Libre, Developers Italia, openCoDE directory, offentligkod, OpenCatalogi, EU OSS Catalogue solution page) or official page (openDesk README, La Suite, OS2, iMio); each carries its catalogue URL(s). Names not found are kept separately as `examples_unverified` (%d) for the next pass." % sum(len(c["examples_unverified"]) for d in tax["domains"] for c in d["categories"]))
w("6. **Substitutes.** Proprietary products a category replaces come from the SILL field `similarExternalSoftwares` (Wikidata items the SILL declares similar to a free software). Because that field mixes unrelated items and its `isLibreSoftware` flag is unreliable, a substitute is accepted only when (a) the product is in a curated list of proprietary products (licence status = editorial knowledge, Wikidata ID kept), and (b) the product's own category equals the category of the free software that cites it. %d links were rejected by rule (b) (listed in `catalogue-counts.json → sill_similar_noise`). One further official statement (OS2template: “alternativer til Microsofts kontorpakke”) is added with its quote." % cnt["sill_similar_noise"]["n"])
w("7. **Counts.** Catalogue entries were placed in categories through the catalogue's own vocabulary and the crosswalk (Developers Italia, openCoDE and OpenCatalogi via publiccode.yml categories; EU OSS Catalogue via its server-rendered category facet; SILL via example names, SILL categories and transparent keyword rules; Comptoir via its cartography; offentligkod via its keyword). An entry with several codes counts in each category.")
w("8. **Offers.** `offers.jsonl` holds, per organisation, the offers that are *directly derivable* from catalogue data or an official page (see §8). Matching to existing mapping records (`entity_ids`) is by exact normalised name plus a short hand-checked alias list.")
w("")
w("## 2. Vocabularies collected")
w("")
w("| Vocabulary | Owner | Version / date | Size | Nature | Source file |")
w("|---|---|---|---|---|---|")
V = [
 ("publiccode.yml `categories`, `softwareType`, `maintenance/type`, `platforms`, `intendedAudience/scope`, `usedBy` (deprecated), `isBasedOn`, `dependsOn` (`open` deprecated, `proprietary`, `hardware`), `supports` aliases; Italian extension `it` (all keys deprecated)", "publiccode.yml community / Developers Italia", "v0.8.0 (2026-10-19)", "103 categories, 9 softwareType, 4 maintenance types, 6 platforms, 24 scope tags", "functional (horizontal)", "publiccode-v0.8.0-*.rst"),
 ("EU OSS Solutions Catalogue category / audience / software-type facets", "European Commission, Interoperable Europe", "portal 2.18.1, 1,286 solutions", "159 category values (incl. ~55 non-standard)", "publiccode.yml as harvested", "eu-oss-catalogue-facets-2026-12-12.json"),
 ("ADMS-AP: asset type, publisher type, status, interoperability level; dcat:theme = EU Data Theme", "SEMIC (European Commission)", "ADMS-AP 2.01; data-theme 20241211-0", "no functional software list; 14 data themes", "metadata", "adms-ap-2.01-vocabularies.json"),
 ("EIRA architecture building blocks (application components/services, technology services)", "EIRA Team, DG DIGIT", "EIRA v7.0.0 (2026-02-28)", "41 AC, 66 AS, 98 TS, 2 nodes, 1 system software", "architecture", "eira-v7.0.0-abbs.json"),
 ("GovStack building blocks", "GovStack initiative", "spec 26Q1.3", "14 BBs (+6 repos outside the release list)", "architecture", "govstack-building-blocks-26Q1.3.json"),
 ("Digital Public Goods: DPG types, SDGs, DPI domains", "DPG Alliance", "2026-12-12; DPI collection draft", "259 DPGs, 5 types, 17 SDGs, 5 DPI domains", "type / sector", "dpga-2026-12-12.json"),
 ("SILL categories and `similarExternalSoftwares`", "DINUM (code.gouv.fr)", "API 2026-12-12", "615 live entries, 24 categories (231 entries categorised)", "functional + substitution", "sill-categories-and-similar-2026-12-12.json"),
 ("Developers Italia catalogue (publiccode.yml)", "AgID / Dipartimento per la trasformazione digitale", "API 2026-12-12", "613 active entries, 163 publishers", "publiccode.yml", "developers-italia-catalogue-2026-12-12.json"),
 ("Comptoir du Libre cartographie (Métiers / Outillage / Générique)", "ADULLACT", "v2.13.2, 2026-12-12", "21 categories, 816 software", "usage areas (local authorities)", "comptoir-du-libre-cartographie-2026-12-12.json"),
 ("openCoDE Softwareverzeichnis filters + entries' publiccode.yml", "ZenDiS", "2026-12-12", "3 categories, 3 levels, 450 entries", "publiccode.yml + own facets", "opencode-softwareverzeichnis-2026-12-12.json"),
 ("Deutschland-Stack Tech-Stack Landkarte", "German federal government (D-Stack)", "data/full.json 2026-12-12", "4 layers, 11 subcategories, 128 items", "technology / standards", "deutschland-stack-landkarte-2026-12-12.json"),
 ("openDesk functional components", "ZenDiS / BMI (openCoDE)", "README develop, 2026-12", "10 functions", "product suite", "opendesk-components-2026-12.json"),
 ("La Suite numérique products", "DINUM", "2026-12-12", "8 products", "product suite", "lasuite-numerique-2026-12-12.json"),
 ("GEMMA referentiecomponenten + buitengemeentelijke voorzieningen", "VNG Realisatie", "GEMMA-Archi-repository @9f7b939 (2026-11-10)", "164 + 53", "functional (municipal reference architecture)", "gemma-referentiecomponenten-2026-11-10.json"),
 ("OpenCatalogi components (Common Ground ecosystem)", "Conduction / OpenCatalogi", "API 2026-12-12", "1,611 components, 63 category values", "publiccode.yml", "opencatalogi-2026-12-12.json"),
 ("OS2 product portfolio", "OS2 (DK)", "2026-12-12", "36 products", "product portfolio", "os2-products-2026-12-12.json"),
 ("offentligkod.se keywords", "NOSAD network (SE)", "API 2026-12-12", "166 entries, 30 keywords", "free keyword", "offentligkod-2026-12-12.json"),
 ("Forge topics: openCoDE GitLab, code.europa.eu, Koodivaramu (EE), code.gov.cz", "ZenDiS, EC, RIA, DIA", "2026-12-12", "746 / 160 / 41 / 10 topics", "free tags", "forge-topics-2026-12-12.json"),
 ("DK fælleskommunal infrastruktur; ES Kit Subsecretaría; BE ICT ReUse areas; BE iMio apps; NL Dimpact PodiumD; FI avoinkoodi", "KOMBIT/Digitaliseringskataloget, AEAD, Smals, iMio, Dimpact, COSS", "2026-12-12", "14 / 25 / 4 areas + 16 sub-areas / 15 / 4 / 3 lists", "service lists", "national-service-lists-2026-12-12.json"),
]
for v in V: w("| " + " | ".join(esc(x) for x in v) + " |")
w("")
w("Not readable (see `unreadable.json`): GEMMA **Softwarecatalogus** (HTTP 403), **Common Ground componentencatalogus** (no response), Spanish **CTT** functional/technical area lists (client-side rendering), Slovak **MetaIS** (JavaScript shell), Bulgarian git.egov.bg API (403). No functional vocabulary exists for Koodivaramu, code.europa.eu or code.gov.cz (free GitLab topics only) or avoinkoodi.fi (lists by government level).")
w("")
w("## 3. Domains")
w("")
w("Counts = catalogue entries placed in the domain (an entry with codes in two domains counts in both). EU OSS = facet hits, not distinct entries.")
w("")
w("| # | Domain | Categories | Developers Italia | SILL | openCoDE dir.* | EU OSS (hits) | Comptoir (listings) | offentligkod |")
w("|---|---|---|---|---|---|---|---|---|")
ocv = C.get("opencode_softwareverzeichnis", {})
for i, d in enumerate(tax["domains"], 1):
    g = lambda k, key="by_domain": C[k].get(key, {}).get(d["id"], 0)
    w("| %d | **%s** `%s` | %d | %s | %s | %s | %s | %s | %s |" % (i, d["label"], d["id"], len(d["categories"]), g("developers_italia"), g("sill"), ocv.get("by_domain", {}).get(d["id"], 0),
      C["eu_oss_catalogue"]["facet_hits_by_domain"].get(d["id"], 0), C["comptoir_du_libre"]["by_domain"].get(d["id"], 0), g("offentligkod")))
w("")
w("\\* openCoDE: %s" % ocv.get("note", ""))
w("")
w("## 4. Categories, examples and substitutes")
w("")
w("Examples: open-source products verified in at least one catalogue (first 8 shown; all with URLs in `taxonomy.json`). Substitutes: proprietary products from SILL `similarExternalSoftwares` filtered as in §1.6 (number of SILL records in brackets), plus official statements.")
for d in tax["domains"]:
    w("")
    w("### %s (`%s`)" % (d["label"], d["id"]))
    w("")
    w("%s" % d["definition"])
    w("")
    w("| Category | Definition | OSS examples (verified) | Proprietary products substituted |")
    w("|---|---|---|---|")
    for c in d["categories"]:
        ex = ", ".join(e["name"] for e in c["examples"][:8]) or "—"
        if c["examples_unverified"]: ex += " · *unverified:* " + ", ".join(c["examples_unverified"][:4])
        su = ", ".join("%s (%d)" % (s["product"], len(s["evidence"])) for s in c["substitutes"][:8]) or "— (no source)"
        w("| **%s** `%s` | %s | %s | %s |" % (esc(c["label"]), c["id"], esc(c["definition"]), esc(ex), esc(su)))
w("")
w("## 5. Crosswalk to source vocabularies")
w("")
w("Codes are verbatim. Columns: publiccode.yml (pc) · SILL / Comptoir (cdl) · GEMMA referentiecomponent · EIRA v7 ABB · GovStack BB / DPGA DPI domain · national suites and lists (openDesk, La Suite, OS2, DK, ES, BE, D-Stack, openCoDE, offentligkod). Full lists in `taxonomy.json`.")
w("")
w("| Category | pc | SILL / cdl | GEMMA | EIRA | GovStack / DPI | National |")
w("|---|---|---|---|---|---|---|")
def j(xs, n=4):
    xs = list(xs)
    return ", ".join(xs[:n]) + (" +%d" % (len(xs) - n) if len(xs) > n else "") if xs else ""
for d in tax["domains"]:
    for c in d["categories"]:
        x = c["crosswalk"]
        nat = []
        for k, lab in [("opendesk", "openDesk"), ("lasuite", "LaSuite"), ("os2", "OS2"), ("dk", "DK"), ("es", "ES"), ("bereuse", "BE"), ("dstack", "D-Stack"), ("opencode", "openCoDE"), ("offkod", "offkod")]:
            if x.get(k): nat.append("%s: %s" % (lab, j(x[k], 2)))
        w("| `%s` | %s | %s | %s | %s | %s | %s |" % (c["id"], esc(j(x.get("pc", []))), esc(j(x.get("sill", []) + x.get("cdl", []), 3)), esc(j(x.get("gemma", []), 3)), esc(j(x.get("eira", []), 3)),
          esc(j(x.get("govstack", []) + x.get("dpi", []), 3)), esc("; ".join(nat))))
w("")
w("## 6. Top substitutions")
w("")
agg = collections.defaultdict(lambda: {"cats": set(), "recs": set()})
for d in tax["domains"]:
    for c in d["categories"]:
        for s in c["substitutes"]:
            for e in s["evidence"]:
                agg[s["product"]]["cats"].add(c["id"]); agg[s["product"]]["recs"].add(e.get("free_software") or e.get("source"))
top = sorted(agg.items(), key=lambda kv: (-len(kv[1]["recs"]), kv[0]))
w("| Proprietary product | Free software cited as equivalent (SILL / official) | Unified categories |")
w("|---|---|---|")
for p, v in top[:40]:
    w("| %s | %s | %s |" % (esc(p), esc(", ".join(sorted(v["recs"]))), ", ".join("`%s`" % c for c in sorted(v["cats"]))))
w("")
KEY = ["Microsoft Office", "Microsoft Word", "Microsoft Excel", "Microsoft PowerPoint", "Microsoft 365 / Microsoft Office (kontorpakke)", "Microsoft Teams", "Microsoft SharePoint", "Microsoft Outlook", "Google Docs", "Google Sheets", "Google Drive", "Dropbox", "WeTransfer", "Zoom", "Cisco Webex", "Google Meet", "Slack", "WhatsApp", "Esri ArcGIS", "VMware vSphere", "Microsoft Hyper-V", "Oracle Database", "IBM Db2", "Microsoft Windows", "SAS", "Stata", "Tableau", "Salesforce", "DocuSign", "GitHub", "Atlassian Jira", "ChatGPT", "Google Forms", "Calendly", "Splunk", "Fortinet FortiGate"]
w("Key substitutions (proprietary ← free software that the source cites as equivalent):")
w("")
for p in KEY:
    if p in agg: w("- **%s** ← %s" % (p, ", ".join(sorted(agg[p]["recs"]))))
w("")
w("Categories with **no sourced substitute** are where the next pass needs other evidence (procurement notices, migration reports, official comparisons): see §10.")
w("")
w("## 7. Catalogue counts")
w("")
for k, v in C.items():
    if k == "eu_oss_catalogue":
        w("- **EU OSS Catalogue**: %d solutions; top category facets: %s. Source catalogues: %s. Unmapped facet values: %d." % (v["n_entries"], ", ".join("`%s` %d" % kv for kv in list(v["facet_hits_by_category"].items())[:12]), ", ".join("%s %d" % kv for kv in v["by_source_catalogue"].items()), len(v["unmapped_facet_values"])))
    elif k == "comptoir_du_libre":
        w("- **Comptoir du Libre**: %d software; listings per cartography category: %s." % (v["n_entries"], ", ".join("%s %d" % (s.split("/")[-1], n) for s, n in v["by_cartography_category"].items())))
    elif k == "opencode_directory_filter":
        w("- **openCoDE directory filter** (server-side, all 450 entries; facet hits): top categories: %s." % ", ".join("`%s` %d" % kv for kv in list(v["facet_hits_by_category"].items())[:12]))
    else:
        w("- **%s**: %d entries, %d unclassified; top categories: %s." % (k, v["n_entries"], v["unclassified"], ", ".join("`%s` %d" % kv for kv in list(v["by_category"].items())[:12])))
w("")
fac = json.load(open("<WORKDIR>/raw/opencode_facets.json")) if os.path.exists("<WORKDIR>/raw/opencode_facets.json") else {}
if fac:
    nz = sorted(((k, v) for k, v in fac.items() if v), key=lambda kv: -kv[1])
    w("- **openCoDE directory, server-side filter per publiccode.yml category** (`?categories=categories-<code>`, all 450 entries): %s; %d of 103 codes have zero entries." % (", ".join("`%s` %d" % kv for kv in nz[:20]), sum(1 for v in fac.values() if v == 0)))
w("")
w("Publishers/maintainers per category (organisation level) are in `catalogue-counts.json → publishers_by_category` (Developers Italia publishers, openCoDE groups, SILL organisations with a referent, offentligkod user organisations). Examples:")
w("")
P = cnt["publishers_by_category"]
for c in ["office.suite", "collab.workspace", "conf.video", "docs.dms", "front.portal", "front.eforms", "data.analytics", "domain:gis", "web.cms", "pay.epayment", "erp.finance", "trust.esignature"]:
    if c in P:
        parts = []
        for src, v in P[c].items():
            parts.append("%s: %s" % (src.replace("_", " "), ", ".join("%s (%d)" % kv for kv in list(v.items())[:5])))
        w("- `%s` — %s" % (c, esc(" · ".join(parts))))
w("")
w("## 8. Offers schema and first fill")
w("")
w("One JSON object per organisation in `offers.jsonl`:")
w("")
w("```json")
w('{"entity_name": "…", "entity_ids": ["ids in mapping/data/*.jsonl, if matched"], "entity_kinds": ["…"], "country": "XX",')
w(' "offers": [{"category": "<taxonomy category id>", "role": "maintains|develops|deploys/hosts|operates-as-service|distributes|promotes|procures-framework",')
w('             "product": "…", "evidence_url": "…", "source": "how the role was derived", "date": "YYYY-MM-DD", "confidence": "high|medium|low", "note": "optional"}]}')
w("```")
w("")
w("`source` holds a short code; the legend (full derivation rule per code) is in `taxonomy.json → offers_source_legend`.")
w("")
w("Role rules used in this pass: Developers Italia publisher → `maintains` when `maintenance.type: internal`, otherwise `develops` (owner/commissioner); publiccode.yml contractor (organisation names only) → `maintains`; SILL organisation with a declared referent → `deploys/hosts` (medium); SILL public instance or legacy `services` entry → `operates-as-service`; openCoDE top-level GitLab namespace → `develops` (medium; group status inferred from the namespace name because the GitLab groups API and web UI were throttled/bot-checked; 35 user-like namespaces such as `OC000…` ids and personal names excluded); offentligkod 'Används av' → `deploys/hosts`; OS2 → `maintains` its products; ZenDiS → `develops` openDesk and `distributes` its components; govdigital → `procures-framework` (openDesk SaaS on the Marktplatz); DINUM → `operates-as-service` La Suite; Dimpact → `distributes` PodiumD modules; iMio → `operates-as-service` its apps (medium); AEAD → `operates-as-service` Kit Subsecretaría shared services (open-source status not stated).")
w("")
kinds = collections.Counter(k for e in offers for k in e["entity_kinds"])
roles = collections.Counter(o["role"] for e in offers for o in e["offers"])
w("Filled: **%d organisations, %d offers**; %d organisations matched to existing mapping records. By source: %s. By role: %s." % (len(offers), sum(len(e["offers"]) for e in offers), sum(1 for e in offers if e["entity_ids"]),
  ", ".join("%s %d" % kv for kv in kinds.most_common()), ", ".join("%s %d" % kv for kv in roles.most_common())))
w("")
w("Not filled yet (next pass): associations and consortia without catalogue data (Déclic members beyond SILL, Assinter members, VNG Realisatie, Komm.ONE, Dataport, AKDB, Smals, Digitaal Vlaanderen, KOMBIT's own portfolio, Kuntaliitto, Sambruk, Inera…), and `promotes` roles (OSOR, Foundation for Public Code, APELL, CNLL, OW2), which need reading their pages against the taxonomy.")
w("")
w("## 9. Conflicts between vocabularies")
w("")
for k, v in T.PC_AMBIGUOUS.items():
    w("- publiccode.yml `%s`: %s" % (k, v))
w("- **Granularity**: GEMMA has 164 municipal components (e.g. separate Zaakregistratie-, Zaaktypecatalogus- and Generiek zaakafhandelcomponent), publiccode.yml has none for case management, civil registry, permits, elections or local taxes; Comptoir groups the same space into 9 broad 'métiers'. Sector domains (`lob`, `health`, `edu`) therefore rest on GEMMA and Comptoir, not on publiccode.yml.")
w("- **Architecture vs product**: EIRA and GovStack describe building blocks (Identity, Payments, Information Mediator, Registration, Workflow…), not end-user products; EIRA's 'Digital Workplace' covers the whole office/collaboration space that SILL, openDesk and La Suite split into 10+ products. GovStack 'Messaging' means notifications to citizens, while openDesk/SILL 'chat' means staff instant messaging (mapped to `front.notifications` vs `mail.chat`).")
w("- **Technology vs function**: the Deutschland-Stack Landkarte classifies standards and technologies (protocols, languages, databases, AI frameworks) in layers Zugang/Plattform/Betrieb/Infrastruktur; it maps only to `infra`, `dev`, `data.exchange`, `case.lowcode` and `ai`, never to business functions.")
w("- **Type vs function**: ADMS-AP's `dct:type` points to EIRA and `dcat:theme` to the EU data-theme table (sector), so no ADMS-AP field carries a functional software category; the DPG registry classifies by DPG type and SDG only (its `sectors` field is empty).")
w("- **SILL**: SILL categories are developer-oriented (Testing & CI/CD, Web Frameworks…) and fill only 231 of 615 entries; the business categories of the French ecosystem live in the Comptoir cartography instead. SILL `isLibreSoftware` is wrong for several items (QGIS, BigBlueButton, SOGo flagged non-free), and `similarExternalSoftwares` mixes unrelated products (e.g. Esri, Stata and SAS listed as similar to LibreOffice).")
w("- **openCoDE**: the directory exposes only 3 own categories (Bürgerdienste 4, Smart City 22, Dienstekonsolidierung 2 of 450) but its filter also accepts every publiccode.yml code; the 'Empfohlene Kategorien' (Content-Management, Anwendung, Kommunikation) are not in either list.")
w("- **EU OSS Catalogue**: harvests free-text category values (e.g. `IAM`, `Single Sign-On`, `artificial-intelligence`, `smart-city`, `communication` vs `communications`), %d values outside the publiccode.yml list; mapped in `mappings.eu_oss_nonstandard_values`." % len([k for k in json.load(open(os.path.join(O, "sources/eu-oss-catalogue-facets-2026-12-12.json")))["facets"]["Category"] if k not in T.PC_MAP]))
w("- **Missing codes in publiccode.yml** that several sources need: artificial intelligence (EIRA, D-Stack, OS2, offentligkod, EU OSS free values), IoT/smart city (openCoDE, EU OSS free values), accessibility testing, archiving/records preservation, data exchange/API management, case management, open-data portal, e-delivery, eID/wallet. Candidates for a proposal to the publiccode.yml maintainers.")
w("")
w("## 10. Gaps")
w("")
w("- %d example names could not be verified in any fetched catalogue (`examples_unverified`), concentrated in health, mobility, payments/e-invoicing, eID/wallets, low-code and legislation: these domains are thinly covered by the national catalogues read." % sum(len(c["examples_unverified"]) for d in tax["domains"] for c in d["categories"]))
w("- No sourced proprietary substitute for: %s." % ", ".join("`%s`" % c["id"] for d in tax["domains"] for c in d["categories"] if not c["substitutes"]))
w("- Not read: %s." % "; ".join("%s (%s)" % (u["url"], u["reason"].split(";")[0]) for u in unr))
w("- Not attempted in this pass: Danish/Finnish municipal application catalogues beyond KOMBIT infrastructure and OS2, Polish/Czech/Slovak registers beyond topic lists, FIT-Store/Marktplatz service categories, Joinup solution 'type' facets.")
w("- Counts for SILL rely partly on keyword rules (documented in the build) and for Comptoir on user-declared usage areas; both are indicative.")
w("")
w("## 11. Reproduce")
w("")
w("Re-fetch the URLs recorded in each `sources/*.json` (`source_url`), map entries with `taxonomy.json → mappings`, and recompute. Paths and rules are deterministic except the SILL keyword rules and the curated proprietary list, which are editorial and listed in this document's method. Run `python3 mapping/build_access_index.py` after editing `unreadable.json`.")
open(os.path.join(O, "TAXONOMY.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
print(len(L))
