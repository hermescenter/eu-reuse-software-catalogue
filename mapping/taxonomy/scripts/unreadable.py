import json, os
OUT = "/home/ubuntu/progetti/opensource-1st/mapping/taxonomy/unreadable.json"
D = "2026-12-12"
U = [
 {"url": "https://www.softwarecatalogus.nl/", "country": "NL", "reason": "HTTP 403 from datacenter IP (also /api/)", "wanted": "GEMMA Softwarecatalogus: products per referentiecomponent, suppliers and municipal users (counts per unified category; product->component crosswalk)"},
 {"url": "https://componentencatalogus.commonground.nl/", "country": "NL", "reason": "no response (connection failed, curl 000)", "wanted": "Common Ground componentencatalogus: components per Common Ground layer and GEMMA referentiecomponent"},
 {"url": "https://componentencatalogus.commonground.nl/api/components", "country": "NL", "reason": "no response (connection failed, curl 000)", "wanted": "Common Ground components API (layer/category vocabulary)"},
 {"url": "https://administracionelectronica.gob.es/soluciones-ctt/listado-de-todas-las-soluciones/soluciones-por-area-funcional", "country": "ES", "reason": "solution list rendered client-side (only navigation in HTML)", "wanted": "CTT 'área funcional' vocabulary and solutions per area"},
 {"url": "https://administracionelectronica.gob.es/soluciones-ctt/listado-de-todas-las-soluciones/soluciones-por-area-tecnica", "country": "ES", "reason": "solution list rendered client-side (only navigation in HTML)", "wanted": "CTT 'área técnica' vocabulary and solutions per area"},
 {"url": "https://git.egov.bg/api/v4/topics", "country": "BG", "reason": "HTTP 403", "wanted": "topics of the Bulgarian state GitLab"},
 {"url": "https://api.digitalpublicgoods.net/dpgs", "country": "EU", "reason": "no response (curl 000); the registry data were read from https://app.digitalpublicgoods.net/api/dpgs instead", "wanted": "documented DPG API endpoint"},
 {"url": "https://metais.slovensko.sk/", "country": "SK", "reason": "JavaScript application shell only (1.2 KB HTML), no data without a browser", "wanted": "MetaIS register: information-system/project classification vocabulary"},
 {"url": "https://joinup.ec.europa.eu/svn/eia/taxonomy/EIRA_SKOS.rdf", "country": "EU", "reason": "HTTP 301 (legacy Joinup SVN URL still referenced by ADMS-AP 2.01 dct:type); EIRA v7.0.0 SKOS read from https://github.com/CarTool-EC/EIRA instead", "wanted": "official resolvable location of the EIRA SKOS vocabulary referenced by ADMS-AP"},
 {"url": "https://www.zendis.de/opendesk", "country": "DE", "reason": "HTTP 404", "wanted": "ZenDiS product page for openDesk (component list, operating model)"},
 {"url": "https://gitlab.opencode.de/bmi/opendesk/deployment/opendesk/-/raw/main/README.md", "country": "DE", "reason": "web raw URL returned an HTML page (bot check) instead of the file; README read through the GitLab API instead", "wanted": "openDesk README"},
 {"url": "https://gitlab.opencode.de/api/v4/projects", "country": "DE", "reason": "HTTP 429 (unauthenticated API throttle, 60 requests per period) while reading publiccode.yml of openCoDE directory entries; categories of these entries were read from the directory detail pages instead", "wanted": "publiccode.yml (maintenance, isBasedOn, namespace) of every openCoDE directory entry"},
 {"url": "https://gitlab.opencode.de/api/v4/groups?top_level_only=true", "country": "DE", "reason": "HTTP 429 (throttle_unauthenticated_api, ratelimit-observed above 2,000 in the window, shared egress); web UI pages return a bot-check page ('One moment, please')", "wanted": "confirm which openCoDE top-level namespaces are organisation groups (offers.jsonl 'openCoDE group' entries are inferred from names)"},
 {"url": "https://avoinkoodi.fi/", "country": "FI", "reason": "readable, but lists are by government level (valtionhallinto, kunnat, opetusala) without functional categories", "wanted": "a Finnish functional category vocabulary (none found)"},
]
for u in U: u["checked"] = D; u["record"] = "mapping/taxonomy (taxonomy pass)"
json.dump(U, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
open(OUT, "a").write("\n")
print(len(U))
