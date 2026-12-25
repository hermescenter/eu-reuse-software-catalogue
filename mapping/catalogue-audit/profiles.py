"""Curated profile of every catalogue/source measured in track S (mapping/software/), used by audit.py.

Only facts we observed while harvesting (harvester docstrings and logs in mapping/software/harvest/ and raw/,
mapping/software/unreadable.json, mapping/data/access-checks/) or in the light checks of audit.py --probe.
Each curated fact: (score, evidence, url, date, source). Scores: 2 = good, 1 = partial, 0 = missing/blocking,
None = not applicable. Facts that can be computed from the data (repository URLs, licences, maintainers,
categories, languages, identifiers, freshness fields, federation) are computed in audit.py and are not set here.

Organisation level only: `maintainer` is an organisation, `site` its public website (contact-page discovery).
"""

H = "mapping/software/harvest/"
D13, D12 = "2026-12-13", "2026-12-12"

# (catalogue_id, GitHub organisation, maintainer, country, native languages, maintainer website)
GITHUB_ORGS = [
    ("bg-egov", "governmentbg", "Ministry of e-Government (BG)", "BG", ["bg"], "https://egov.government.bg"),
    ("ee-egov", "e-gov", "Information System Authority (RIA)", "EE", ["et"], "https://www.ria.ee"),
    ("be-vlaanderen", "Informatievlaanderen", "Digitaal Vlaanderen (Flemish Government)", "BE", ["nl"], "https://www.vlaanderen.be/digitaal-vlaanderen"),
    ("be-belgif", "belgif", "FPS BOSA (Belgian Interoperability Framework)", "BE", ["fr", "nl"], "https://www.belgif.be"),
    ("se-digg", "diggsweden", "Digg - Agency for Digital Government", "SE", ["sv"], "https://www.digg.se/"),
    ("it-italia-github", "italia", "Dipartimento per la trasformazione digitale / AgID (Developers Italia)", "IT", ["it"], "https://developers.italia.it"),
    ("fi-dvv", "vrk-kpa", "Digital and Population Data Services Agency (DVV)", "FI", ["fi"], "https://dvv.fi/en/"),
    ("pt-ama", "amagovpt", "ARTE - Agência para a Reforma Tecnológica do Estado", "PT", ["pt"], "https://www.arte.gov.pt/"),
    ("se-helsingborg", "helsingborg-stad", "City of Helsingborg", "SE", ["sv"], "https://helsingborg.se"),
    ("pl-mc-github", "Ministerstwo-Cyfryzacji", "Ministry of Digital Affairs (PL)", "PL", ["pl"], "https://mc.gov.pl"),
    ("ch-swiss", "swiss", "Swiss Federal Chancellery", "CH", ["de"], "https://www.bk.admin.ch"),
    ("uk-gchq", "gchq", "GCHQ", "GB", [], "https://gchq.gov.uk"),
    ("it-italia-software", "italia-software", "Dipartimento per la trasformazione digitale (Developers Italia)", "IT", ["it"], "https://developers.italia.it"),
    ("it-umbria-rcb", "RegioneUmbria-RCB", "Regione Umbria", "IT", ["it"], "https://www.regione.umbria.it"),
    ("es-ctt-github", "ctt-gob-es", "Secretaría General de Administración Digital (CTT)", "ES", ["es"], "https://administracionelectronica.gob.es/ctt"),
    ("pt-fccn", "fccn", "FCCN - digital services of FCT", "PT", ["pt"], "https://www.fccn.pt"),
    ("pt-dgt", "dgterritorio", "Direção-Geral do Território", "PT", ["pt"], "https://www.dgterritorio.gov.pt/"),
    ("pt-tml", "tmlmobilidade", "Transportes Metropolitanos de Lisboa", "PT", ["pt"], "https://www.tmlmobilidade.pt"),
    ("pt-azores", "GovernoRegionalAcores", "Governo Regional dos Açores", "PT", ["pt"], "https://portal.azores.gov.pt"),
    ("gr-grnet", "grnet", "GRNET - National Infrastructures for Research and Technology", "GR", ["el"], "https://grnet.gr"),
    ("gr-govgr", "govgr", "Hellenic Republic Digital Service (gov.gr)", "GR", ["el"], "https://www.gov.gr"),
    ("gr-eellak", "eellak", "GFOSS - Open Technologies Alliance (EELLAK)", "GR", ["el"], "https://gfoss.eu"),
    ("gr-ellak-ma", "ellak-monades-aristeias", "GFOSS - Open Source Excellence Units", "GR", ["el"], "https://ma.ellak.gr"),
    ("mt-govmt-mita", "GOVMT-MITA", "Malta Information Technology Agency (MITA)", "MT", [], "https://mita.gov.mt"),
    ("cy-gov-cy", "gov-cy", "Deputy Ministry of Research, Innovation and Digital Policy (DSF)", "CY", ["el"], "https://www.gov.cy/dmrid/"),
    ("dk-digst-github", "digst", "Danish Agency for Digital Government (Digitaliseringsstyrelsen)", "DK", ["da"], "https://digst.dk"),
    ("sk-slovak-egov", "slovak-egov", "Ministry of Investments, Regional Development and Informatisation (MIRRI)", "SK", ["sk"], "https://mirri.gov.sk"),
    ("hr-codeforcroatia", "codeforcroatia", "Code for Croatia (civic tech association)", "HR", ["hr"], "https://codeforcroatia.org"),
    ("fr-lasuite", "suitenumerique", "DINUM (La Suite numérique)", "FR", ["fr"], "https://lasuite.numerique.gouv.fr"),
    ("be-imio", "IMIO", "iMio (intercommunale for Walloon local authorities)", "BE", ["fr"], "https://www.imio.be"),
    ("de-muenchen-opensource", "it-at-m", "City of Munich - it@M / OSPO", "DE", ["de"], "https://opensource.muenchen.de"),
    ("nl-open-webconcept", "OpenWebconcept", "Open Webconcept (municipal community)", "NL", ["nl"], "https://openwebconcept.nl/"),
    ("nl-design-system", "nl-design-system", "NL Design System (BZK-funded community)", "NL", ["nl"], "https://nldesignsystem.nl/"),
]

# (catalogue_id, base URL, maintainer, country, native languages, maintainer website)
GITLAB_FORGES = [
    ("code-europa-eu", "https://code.europa.eu", "European Commission (DG DIGIT)", "EU", [], "https://code.europa.eu"),
    ("ee-koodivaramu", "https://koodivaramu.eesti.ee", "Information System Authority (RIA)", "EE", ["et"], "https://www.ria.ee"),
    ("cz-code-gov-cz", "https://code.gov.cz", "Digital and Information Agency (DIA)", "CZ", ["cs"], "https://dia.gov.cz"),
    ("fr-adullact-forge", "https://gitlab.adullact.net", "ADULLACT", "FR", ["fr"], "https://adullact.org"),
    ("bg-git-egov", "https://git.egov.bg", "Ministry of e-Government (BG) / IAIEU", "BG", ["bg"], "https://egov.government.bg"),
    ("it-puglia-oros-git", "https://oros-git.regione.puglia.it", "Regione Puglia / InnovaPuglia", "IT", ["it"], "https://www.regione.puglia.it"),
    ("it-bz-fuss-gitlab", "https://gitlab.fuss.bz.it", "Autonomous Province of Bolzano (FUSS project)", "IT", ["it"], "https://fuss.bz.it"),
    ("it-salerno-riuso", "https://riuso.comune.salerno.it", "Comune di Salerno", "IT", ["it"], "https://www.comune.salerno.it"),
    ("it-consiglio-puglia-gitlab", "https://gitlab.consiglio.puglia.it", "Consiglio regionale della Puglia", "IT", ["it"], "https://www.consiglio.puglia.it"),
    ("gr-grnet-gitlab", "https://gitlab.grnet.gr", "GRNET - National Infrastructures for Research and Technology", "GR", ["el"], "https://grnet.gr"),
    ("de-opencode", "https://gitlab.opencode.de", "ZenDiS (Zentrum für Digitale Souveränität) for Bund and Länder", "DE", ["de"], "https://opencode.de"),
]

FORGE_NOTES = {
    "fr-adullact-forge": {"bot_access": (1, "The web UI serves an anti-bot page (Anubis) to browser user-agents; the API answers a plain bot user-agent, which the harvester therefore uses.", "https://gitlab.adullact.net/explore", D12, H + "common.py (UA_BY_HOST) and mapping/data/deep-catalogues-FR-BE-NL.json")},
    "bg-git-egov": {"api": (0, "Anonymous GitLab API /api/v4/projects answered HTTP 403 (nginx) from datacenter and residential IP on 2026-12-13 (one earlier request the same morning returned 200 with X-Total 170).", "https://git.egov.bg/api/v4/projects", D13, "mapping/software/unreadable.json"),
                    "bot_access": (0, "HTTP 403 from every route (curl datacenter and residential, headless Chrome datacenter and residential).", "https://git.egov.bg/", D12, "mapping/data/access-checks/2026-12-12-chrome-pass.json")},
    "de-opencode": {"rate_limits": (1, "openCoDE throttles bursts: the harvesters use 6 s between requests and up to 6 retries.", "https://gitlab.opencode.de/api/v4/projects", D13, H + "h_opencode_directory.py, h_gitlab_forges.py")},
}

# Dedicated catalogues / registries / aggregators: curated facts per criterion.
CATALOGUES = {
    "it-developers-italia": dict(
        name="Developers Italia - Catalogo del software open source", maintainer="AgID / Dipartimento per la trasformazione digitale",
        country="IT", langs=["it"], kind="catalogue", url="https://catalogo-software.developers.italia.it/", site="https://developers.italia.it",
        probe_hosts=["https://catalogo-software.developers.italia.it", "https://developers.italia.it"],
        api_doc="https://github.com/italia/developers-italia-api",
        facts=dict(
            api=(2, "Public REST API (api.developers.italia.it/v1: software, publishers), no key; read in full on 2026-12-13 (648 records with ?all=true).", "https://api.developers.italia.it/v1/software", D13, H + "h_developers_italia.py"),
            bulk=(1, "No single-file export found; the full list needs keyset paging (pages of 100).", "https://api.developers.italia.it/v1/software", D13, H + "h_developers_italia.py"),
            std_metadata=(2, "publiccode.yml is mandatory and the API returns the raw publiccode.yml of every entry.", "https://api.developers.italia.it/v1/software", D13, H + "h_developers_italia.py"),
            pagination=(2, "Keyset paging with links.next and page[size].", "https://api.developers.italia.it/v1/software", D13, H + "h_developers_italia.py"),
            rate_limits=(1, "No throttling observed at one request every 2 s; no rate-limit headers or documented limits seen.", "https://api.developers.italia.it/v1/software", D13, H + "h_developers_italia.py"),
            bot_access=(2, "Readable from a datacenter IP with a plain HTTP client.", "https://api.developers.italia.it/v1/software", D13, H + "h_developers_italia.py"),
            server_rendered=(2, "JSON API; no browser needed.", "https://api.developers.italia.it/v1/software", D13, H + "h_developers_italia.py"),
        )),
    "ch-oss-catalog": dict(
        name="OSS-Katalog (opensource.admin.ch)", maintainer="Swiss Federal Chancellery",
        country="CH", langs=["de", "fr", "it"], kind="catalogue", url="https://www.opensource.admin.ch", site="https://www.bk.admin.ch",
        probe_hosts=["https://www.opensource.admin.ch"],
        api_doc="https://github.com/italia/developers-italia-api",
        facts=dict(
            api=(2, "Public REST API (developers-italia-api: /v1/software, /v1/publishers), no key; read in full on 2026-12-25 (187 records with ?all=true).", "https://oss-catalog-api.ocp.cloudscale.puzzle.ch/v1/software", "2026-12-25", H + "h_ch_oss_catalog.py"),
            bulk=(1, "No single-file export found; the full list needs keyset paging.", "https://oss-catalog-api.ocp.cloudscale.puzzle.ch/v1/software", "2026-12-25", H + "h_ch_oss_catalog.py"),
            std_metadata=(2, "publiccode.yml: the API returns the raw publiccode.yml of every entry.", "https://oss-catalog-api.ocp.cloudscale.puzzle.ch/v1/software", "2026-12-25", H + "h_ch_oss_catalog.py"),
            pagination=(2, "Keyset paging with links.next and page[size].", "https://oss-catalog-api.ocp.cloudscale.puzzle.ch/v1/software", "2026-12-25", H + "h_ch_oss_catalog.py"),
            rate_limits=(1, "No throttling observed at one request every 5 s; no documented limits seen.", "https://oss-catalog-api.ocp.cloudscale.puzzle.ch/v1/software", "2026-12-25", H + "h_ch_oss_catalog.py"),
            bot_access=(2, "Readable from a datacenter IP with a plain HTTP client.", "https://oss-catalog-api.ocp.cloudscale.puzzle.ch/v1/software", "2026-12-25", H + "h_ch_oss_catalog.py"),
            server_rendered=(1, "The site is a static build that redirects by browser language with JavaScript; the data is in the JSON API.", "https://www.opensource.admin.ch/", "2026-12-25", H + "h_ch_oss_catalog.py"),
        )),
    "ch-opencode-swiss": dict(
        name="opencode.swiss discovery mirror", maintainer="opencode.swiss (Swiss public-sector forge initiative)",
        country="CH", langs=["de", "fr", "it"], kind="aggregator", url="https://git.opencode.swiss", site="https://git.opencode.swiss/meta/about",
        probe_hosts=["https://git.opencode.swiss"],
        api_doc="https://git.opencode.swiss/api/swagger",
        facts=dict(
            api=(2, "Keyless Forgejo API /api/v1/repos/search with X-Total-Count; read in full on 2026-12-25 (2,441 repositories).", "https://git.opencode.swiss/api/v1/repos/search", "2026-12-25", H + "h_opencode_swiss.py"),
            bulk=(1, "No single-file export; pages of 50.", "https://git.opencode.swiss/api/v1/repos/search", "2026-12-25", H + "h_opencode_swiss.py"),
            std_metadata=(1, "Forgejo repository metadata with topics for sector and metadata gaps (publiccode, no-publiccode, no-license); publiccode.yml only where the upstream has one.", "https://git.opencode.swiss/meta/about", "2026-12-25", H + "h_opencode_swiss.py"),
            pagination=(2, "page/limit with X-Total-Count.", "https://git.opencode.swiss/api/v1/repos/search", "2026-12-25", H + "h_opencode_swiss.py"),
            rate_limits=(1, "No throttling observed at one request every 5 s; limits not documented.", "https://git.opencode.swiss/api/v1/repos/search", "2026-12-25", H + "h_opencode_swiss.py"),
            bot_access=(2, "Readable from a datacenter IP with a plain HTTP client.", "https://git.opencode.swiss/api/v1/repos/search", "2026-12-25", H + "h_opencode_swiss.py"),
            server_rendered=(2, "JSON API; the web UI is server-rendered Forgejo.", "https://git.opencode.swiss/meta/about", "2026-12-25", H + "h_opencode_swiss.py"),
        ),
        extra_findings=[("metadata_licence", "Each mirror keeps the upstream licence; the instance's selection rules and run reports are published (meta/about, meta/reports).", "https://git.opencode.swiss/meta/about", "2026-12-25", H + "h_opencode_swiss.py")]),
    "fr-sill": dict(
        name="SILL - Socle interministériel de logiciels libres", maintainer="DINUM (Pôle Open Source et Communs Numériques)",
        country="FR", langs=["fr"], kind="catalogue", url="https://code.gouv.fr/sill/", site="https://code.gouv.fr",
        probe_hosts=["https://code.gouv.fr"],
        facts=dict(
            api=(2, "Public JSON file sill.json (whole catalogue incl. dereferenced entries), no key.", "https://code.gouv.fr/sill/api/sill.json", D13, H + "h_sill.py"),
            bulk=(2, "The whole catalogue is one JSON download.", "https://code.gouv.fr/sill/api/sill.json", D13, H + "h_sill.py"),
            std_metadata=(1, "Own JSON with schema.org-like external data and Wikidata/Comptoir identifiers; not publiccode.yml, DCAT-AP/ADMS-AP or DOAP.", "https://code.gouv.fr/sill/api/sill.json", D13, H + "h_sill.py"),
            pagination=(None, "Not needed: single file.", None, D13, H + "h_sill.py"),
            rate_limits=(1, "No throttling observed; limits not documented on the pages we read.", "https://code.gouv.fr/sill/api/sill.json", D13, H + "h_sill.py"),
            bot_access=(2, "Readable from a datacenter IP with a plain HTTP client.", "https://code.gouv.fr/sill/api/sill.json", D13, H + "h_sill.py"),
            server_rendered=(2, "Data available as JSON; no browser needed.", "https://code.gouv.fr/sill/api/sill.json", D13, H + "h_sill.py"),
        )),
    "fr-code-gouv": dict(
        name="code.gouv.fr - public-sector source code repositories", maintainer="DINUM (Pôle Open Source et Communs Numériques)",
        country="FR", langs=["fr"], kind="aggregator", url="https://code.gouv.fr/sources/", site="https://code.gouv.fr",
        probe_hosts=["https://code.gouv.fr"],
        facts=dict(
            api=(1, "Static open-data dumps (repositories.json, organizations/json/all.json), no query API; some keys are undocumented single letters with flags such as 'c?' and 'p?'.", "https://code.gouv.fr/data/repositories.json", D13, H + "h_code_gouv_fr.py"),
            bulk=(2, "Full dump of 17,851 repositories in one JSON file.", "https://code.gouv.fr/data/repositories.json", D13, H + "h_code_gouv_fr.py"),
            std_metadata=(0, "Own compact JSON keys (fn, o, n, li, l, d, u, p, f?, t?, c?, p?); no publiccode.yml, DOAP or schema.org fields.", "https://code.gouv.fr/data/repositories.json", D13, H + "h_code_gouv_fr.py"),
            pagination=(None, "Not needed: single file.", None, D13, H + "h_code_gouv_fr.py"),
            rate_limits=(2, "No throttling observed downloading the dumps.", "https://code.gouv.fr/data/repositories.json", D13, H + "h_code_gouv_fr.py"),
            bot_access=(2, "Readable from a datacenter IP with a plain HTTP client.", "https://code.gouv.fr/data/repositories.json", D13, H + "h_code_gouv_fr.py"),
            server_rendered=(2, "Data available as JSON; no browser needed.", "https://code.gouv.fr/data/repositories.json", D13, H + "h_code_gouv_fr.py"),
        ),
        extra_findings=[("maintainer", "The forge inventory YAML behind code.gouv.fr/sources says it is 'temporarily not maintained anymore by DINUM' (header comment).", "https://github.com/codegouvfr/codegouvfr-data/blob/main/comptes-organismes-publics.yml", D12, "mapping/data/deep-catalogues-FR-BE-NL.json")]),
    "fr-comptoir": dict(
        name="Comptoir du Libre", maintainer="ADULLACT", country="FR", langs=["fr"], kind="catalogue",
        url="https://comptoir-du-libre.org/", site="https://adullact.org", probe_hosts=["https://comptoir-du-libre.org"],
        facts=dict(
            api=(2, "Public JSON API /api/v1/softwares.json and per-software /api/v1/softwares/<id>.json, no key.", "https://comptoir-du-libre.org/api/v1/softwares.json", D13, H + "h_comptoir.py"),
            bulk=(1, "The list endpoint lacks tags and 'works well with'; 816 per-software requests are needed for a complete copy.", "https://comptoir-du-libre.org/api/v1/softwares.json", D13, H + "h_comptoir.py"),
            std_metadata=(0, "Own JSON schema; licence names from /api/v1/licenses.json (e.g. 'GNU LGPL'), not SPDX; no publiccode.yml/ADMS-AP/DOAP export found.", "https://comptoir-du-libre.org/api/v1/licenses.json", D13, H + "h_comptoir.py"),
            pagination=(None, "Not needed: the list is one response.", None, D13, H + "h_comptoir.py"),
            rate_limits=(1, "No throttling observed at one request every 5 s; limits not documented.", "https://comptoir-du-libre.org/api/v1/softwares.json", D13, H + "h_comptoir.py"),
            bot_access=(2, "Readable from a datacenter IP with a plain HTTP client.", "https://comptoir-du-libre.org/api/v1/softwares.json", D13, H + "h_comptoir.py"),
            server_rendered=(2, "Data available as JSON.", "https://comptoir-du-libre.org/api/v1/softwares.json", D13, H + "h_comptoir.py"),
        ),
        extra_findings=[("categories", "The Comptoir 'cartographie' (usage areas) is published only as web pages and lists software by name, so categories had to be matched by exact name.", "https://comptoir-du-libre.org/fr/cartographie", D12, H + "h_comptoir.py")]),
    "nl-oss-register": dict(
        name="Open Source Register (developer.overheid.nl)", maintainer="Developer Overheid (Dutch government, Ministry of the Interior / Logius)",
        country="NL", langs=["nl"], kind="registry", url="https://oss.developer.overheid.nl/", site="https://developer.overheid.nl",
        probe_hosts=["https://oss.developer.overheid.nl"],
        facts=dict(
            api=(1, "A JSON API exists but answers HTTP 401 'Missing credentials (Authorization or x-api-key)' without a registered key; the listing was read from server-rendered pages instead.", "https://api.developer.overheid.nl/oss-register/v1/repositories", D13, "mapping/software/unreadable.json; " + H + "h_nl_oss_register.py"),
            bulk=(0, "No open bulk export found.", "https://oss.developer.overheid.nl/", D13, H + "h_nl_oss_register.py"),
            std_metadata=(1, "The register shows whether a repository has a publiccode.yml (130 of 3,238 listings) and a completeness score; organisations carry TOOI identifiers.", "https://oss.developer.overheid.nl/repositories", D13, H + "h_nl_oss_register.py"),
            pagination=(2, "Server-rendered pages /repositories/pagina/N, with a ?publiccode=false view.", "https://oss.developer.overheid.nl/repositories/pagina/1", D13, H + "h_nl_oss_register.py"),
            rate_limits=(2, "No throttling observed at one request every 5 s.", "https://oss.developer.overheid.nl/repositories/pagina/1", D13, H + "h_nl_oss_register.py"),
            bot_access=(2, "Pages readable from a datacenter IP with a plain HTTP client.", "https://oss.developer.overheid.nl/repositories/pagina/1", D13, H + "h_nl_oss_register.py"),
            server_rendered=(2, "Listing pages are server-rendered HTML.", "https://oss.developer.overheid.nl/repositories/pagina/1", D13, H + "h_nl_oss_register.py"),
        )),
    "nl-opencatalogi": dict(
        name="OpenCatalogi", maintainer="OpenCatalogi (Gemeente Rotterdam and participating municipalities; built by Conduction)",
        country="NL", langs=["nl"], kind="aggregator", url="https://opencatalogi.nl/", site="https://opencatalogi.nl", probe_hosts=["https://opencatalogi.nl"],
        facts=dict(
            api=(2, "Public JSON API /api/components without key; the API entry point advertises Hydra documentation (docs.jsonld).", "https://api.opencatalogi.nl/api/components", D13, H + "h_opencatalogi.py"),
            bulk=(0, "No export; pages embed every linked object (about 95 MB per 200 components) and there is no field selection.", "https://api.opencatalogi.nl/api/components", D13, H + "h_opencatalogi.py"),
            std_metadata=(1, "Component schema derived from publiccode.yml; 103 of 1,611 components carried a full publiccode.yml.", "https://api.opencatalogi.nl/api/components", D13, H + "h_opencatalogi.py"),
            pagination=(2, "Paged API.", "https://api.opencatalogi.nl/api/components", D13, H + "h_opencatalogi.py"),
            rate_limits=(1, "No throttling observed; the payload size, not the request rate, is the bottleneck.", "https://api.opencatalogi.nl/api/components", D13, H + "h_opencatalogi.py"),
            bot_access=(2, "Readable from a datacenter IP with a plain HTTP client.", "https://api.opencatalogi.nl/api/components", D13, H + "h_opencatalogi.py"),
            server_rendered=(2, "JSON API.", "https://api.opencatalogi.nl/api/components", D13, H + "h_opencatalogi.py"),
        ),
        extra_findings=[("maintainer", "Aggregator: it also lists non-Dutch repositories (e.g. Italian, Taiwanese), so listings carry no country.", "https://api.opencatalogi.nl/api/components", D13, H + "h_opencatalogi.py")]),
    "se-offentligkod": dict(
        name="offentligkod.se", maintainer="NOSAD network (Swedish public-sector open-source community)", country="SE", langs=["sv"], kind="catalogue",
        url="https://offentligkod.se", site="https://offentligkod.se", probe_hosts=["https://offentligkod.se"],
        facts=dict(
            api=(2, "Public JSON at /api/ ('katalog' array), no key.", "https://offentligkod.se/api/", D13, H + "h_offentligkod.py"),
            bulk=(2, "Whole catalogue in one JSON response.", "https://offentligkod.se/api/", D13, H + "h_offentligkod.py"),
            std_metadata=(0, "Own fields only (name, description, url, keyword, user organisations); no publiccode.yml link, licence or repository field.", "https://offentligkod.se/api/", D13, H + "h_offentligkod.py"),
            pagination=(None, "Not needed: single response.", None, D13, H + "h_offentligkod.py"),
            rate_limits=(2, "Single request; no throttling.", "https://offentligkod.se/api/", D13, H + "h_offentligkod.py"),
            bot_access=(2, "Readable from a datacenter IP.", "https://offentligkod.se/api/", D13, H + "h_offentligkod.py"),
            server_rendered=(2, "JSON available.", "https://offentligkod.se/api/", D13, H + "h_offentligkod.py"),
        )),
    "dk-os2": dict(
        name="OS2 product portfolio (OS2 IT-løsninger)", maintainer="OS2 - Offentligt digitaliseringsfællesskab", country="DK", langs=["da"], kind="catalogue",
        url="https://www.os2.eu/os2-it-loesninger", site="https://www.os2.eu", probe_hosts=["https://www.os2.eu"],
        facts=dict(
            api=(0, "No API or JSON export found; 36 product pages were read as HTML and repository links extracted from them.", "https://www.os2.eu/os2-it-loesninger", D13, H + "h_os2.py"),
            bulk=(0, "No export found.", "https://www.os2.eu/os2-it-loesninger", D13, H + "h_os2.py"),
            std_metadata=(0, "Product pages without machine-readable software metadata; repository links sometimes wrapped in Outlook 'safelinks'.", "https://www.os2.eu/os2-it-loesninger", D13, H + "h_os2.py"),
            pagination=(None, "36 products on one page.", None, D13, H + "h_os2.py"),
            rate_limits=(2, "No throttling observed at one request every 5 s.", "https://www.os2.eu/os2-it-loesninger", D13, H + "h_os2.py"),
            bot_access=(2, "Readable from a datacenter IP.", "https://www.os2.eu/os2-it-loesninger", D13, H + "h_os2.py"),
            server_rendered=(2, "Server-rendered HTML.", "https://www.os2.eu/os2-it-loesninger", D13, H + "h_os2.py"),
        )),
    "dpga": dict(
        name="Digital Public Goods Registry", maintainer="Digital Public Goods Alliance", country="INT", langs=[], kind="registry",
        url="https://www.digitalpublicgoods.net/registry", site="https://www.digitalpublicgoods.net", probe_hosts=["https://www.digitalpublicgoods.net", "https://app.digitalpublicgoods.net"],
        facts=dict(
            api=(2, "Public JSON API /api/dpgs, no key.", "https://app.digitalpublicgoods.net/api/dpgs", D13, H + "h_dpg.py"),
            bulk=(2, "All DPGs in one JSON response (about 2.6 MB).", "https://app.digitalpublicgoods.net/api/dpgs", D13, H + "h_dpg.py"),
            std_metadata=(1, "Own DPG Standard JSON (licences, organisations, SDGs, sectors); no publiccode.yml/DOAP/schema.org.", "https://app.digitalpublicgoods.net/api/dpgs", D13, H + "h_dpg.py"),
            pagination=(None, "Not needed: single response.", None, D13, H + "h_dpg.py"),
            rate_limits=(2, "Single request; no throttling.", "https://app.digitalpublicgoods.net/api/dpgs", D13, H + "h_dpg.py"),
            bot_access=(2, "Readable from a datacenter IP.", "https://app.digitalpublicgoods.net/api/dpgs", D13, H + "h_dpg.py"),
            server_rendered=(2, "JSON API.", "https://app.digitalpublicgoods.net/api/dpgs", D13, H + "h_dpg.py"),
        ),
        extra_findings=[("maintainer", "The public API also returns contact names and e-mail addresses of people (dropped by our harvester); separating personal contacts from the open dataset would make reuse simpler under the GDPR.", "https://app.digitalpublicgoods.net/api/dpgs", D13, H + "h_dpg.py")]),
    "eu-oss-catalogue": dict(
        name="EU Open Source Solutions Catalogue", maintainer="European Commission (DG DIGIT, Interoperable Europe / OSOR)", country="EU", langs=[], kind="catalogue",
        url="https://interoperable-europe.ec.europa.eu/eu-oss-catalogue", site="https://interoperable-europe.ec.europa.eu",
        probe_hosts=[], wayback_only=True,
        contact_page="https://interoperable-europe.ec.europa.eu/contact",
        facts=dict(
            api=(0, "No public JSON API or RSS reachable: feed.xml and plain requests receive an HTTP 429 'Sorry' WAF page (datacenter and residential); /jsonapi returned 404.", "https://interoperable-europe.ec.europa.eu/eu-oss-catalogue/feed.xml", D13, "mapping/software/unreadable.json; " + H + "h_eu_oss.py"),
            bulk=(0, "No export found; each solution page must be rendered.", "https://interoperable-europe.ec.europa.eu/eu-oss-catalogue/solutions", D13, H + "h_eu_oss.py"),
            std_metadata=(1, "Solutions are harvested from publiccode.yml (validity shown on each page) and described as ADMS-AP, but neither is exposed in machine-readable form to clients.", "https://interoperable-europe.ec.europa.eu/eu-oss-catalogue/solutions", D13, H + "h_eu_oss.py"),
            pagination=(1, "HTML result pages of 20 solutions (?page=N, 67 pages); filters exist only as HTML facets.", "https://interoperable-europe.ec.europa.eu/eu-oss-catalogue/solutions", D13, H + "h_eu_oss.py"),
            rate_limits=(0, "The WAF answers bursts with HTTP 429; the harvest had to wait 10 s between requests plus 45-60 s back-offs and render pages in headless Chrome.", "https://interoperable-europe.ec.europa.eu/eu-oss-catalogue/solutions", D13, H + "h_eu_oss.py"),
            bot_access=(0, "Plain HTTP clients (and user-agents carrying a bot/contact token) get a 429 'Sorry' page with a JavaScript challenge from datacenter and residential IPs; only a headless browser passes (no CAPTCHA).", "https://interoperable-europe.ec.europa.eu/eu-oss-catalogue/solutions", D13, H + "h_eu_oss.py; mapping/software/unreadable.json"),
            server_rendered=(1, "Pages are server-rendered, but the JavaScript challenge in front of them means only a browser can read them.", "https://interoperable-europe.ec.europa.eu/eu-oss-catalogue/solutions", D13, H + "h_eu_oss.py"),
            federation=(None, "This is the EU-level federation hub (12 source catalogues in its facet on 2026-12-12).", "https://interoperable-europe.ec.europa.eu/eu-oss-catalogue/solutions", D12, "mapping/taxonomy/sources/eu-oss-catalogue-facets-2026-12-12.json"),
        )),
    "de-opencode-softwareverzeichnis": dict(
        name="openCoDE Softwareverzeichnis", maintainer="ZenDiS (Zentrum für Digitale Souveränität) for Bund and Länder", country="DE", langs=["de"], kind="catalogue",
        url="https://software.opencode.de/de/verzeichnis", site="https://opencode.de", probe_hosts=["https://software.opencode.de"],
        facts=dict(
            api=(0, "No API for the curated directory found; entries were enumerated from about 50 HTML result pages, then each GitLab project and its publiccode.yml read from gitlab.opencode.de.", "https://software.opencode.de/de/verzeichnis", D13, H + "h_opencode_directory.py"),
            bulk=(0, "No export of the directory found.", "https://software.opencode.de/de/verzeichnis", D13, H + "h_opencode_directory.py"),
            pagination=(2, "Result pages ?page=N; entry slugs carry the GitLab project id.", "https://software.opencode.de/de/verzeichnis?page=1", D13, H + "h_opencode_directory.py"),
            rate_limits=(1, "openCoDE throttles bursts; the harvest used 5-6 s between requests and up to 6 retries.", "https://software.opencode.de/de/verzeichnis", D13, H + "h_opencode_directory.py"),
            bot_access=(2, "Readable from a datacenter IP with a plain HTTP client.", "https://software.opencode.de/de/verzeichnis", D13, H + "h_opencode_directory.py"),
            server_rendered=(2, "Server-rendered HTML.", "https://software.opencode.de/de/verzeichnis", D13, H + "h_opencode_directory.py"),
        )),
}
