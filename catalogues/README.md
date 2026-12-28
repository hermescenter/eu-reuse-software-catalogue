# Catalogues of reusable and open-source software in the public sector (EU)

Consulted 2026-12-10. Status: agent-compiled, pending human review. Data: `catalogues.json`, `catalogues.csv` (CC BY 4.0). Counts are the numbers returned by the cited API or page on the consulted date; `n/v` = not verified. Regenerate with `python3 catalogues/build_catalogues.py`.

**53 catalogues, forges and registries** mapped: EU 9, Global 2, local 4, national 35, regional 3. Sum of the verified entry counts of the national/regional/EU entries: **33,465** (repositories and software entries are different units: see the *count basis* column in the JSON; do not read the sum as a number of distinct programs).

## Summary table

| Catalogue | Country | Level | Entries | API | publiccode.yml | Status | URL |
|---|---|---|---|---|---|---|---|
| EU Open Source Solutions Catalogue | EU | EU | 1286 | yes | yes | active | https://interoperable-europe.ec.europa.eu/eu-oss-catalogue |
| Interoperable Europe Solutions (ex-Joinup) | EU | EU | n/v | no | no | active | https://interoperable-europe.ec.europa.eu/interoperable_solutions |
| code.europa.eu | EU | EU | 2342 | yes | no | active | https://code.europa.eu |
| Public Sector Tech Watch (PSTW) | EU | EU | 1600+ | no | no | active | https://interoperable-europe.ec.europa.eu/collection/public-sector-tech-watch |
| Open Source Observatory (OSOR) | EU | EU | n/v | no | no | active | https://interoperable-europe.ec.europa.eu/collection/open-source-observatory-osor |
| Digital Public Goods Registry | INT | Global | 259 | yes | no | active | https://www.digitalpublicgoods.net/registry |
| Developers Italia / Catalogo del software open source | IT | national | 613 | yes | yes | active | https://catalogo-software.developers.italia.it/ |
| code.gouv.fr (repositories) | FR | national | 17851 | no | no | active | https://code.gouv.fr |
| SILL: Socle interministériel de logiciels libres | FR | national | 672 | yes | no | active | https://code.gouv.fr/sill/ |
| Comptoir du Libre | FR | national | 816 | no | no | active | https://comptoir-du-libre.org/en/ |
| openCode (Open CoDE) | DE | national | 4185 | yes | no | active | https://opencode.de |
| code.overheid.nl | NL | national | 264 | yes | no | active | https://code.overheid.nl |
| developer.overheid.nl | NL | national | n/v | no | no | active | https://developer.overheid.nl |
| Centro de Transferencia de Tecnología (CTT) / Forja CTT | ES | national | n/v | no | no | active | https://administracionelectronica.gob.es/ctt |
| Directorio de aplicaciones de fuentes abiertas (Euskadi) | ES | regional | n/v | no | no | status unclear | https://www.euskadi.eus |
| Koodivaramu (State GitLab) | EE | national | 567 | yes | no | active | https://koodivaramu.eesti.ee |
| E-government building blocks (e-gov) | EE | national | 92 | no | no | active | https://github.com/e-gov |
| OS2 (Danish public-sector open-source community) | DK | national | n/v | no | no | active | https://www.os2.eu/os2-it-loesninger |
| Digitaal Vlaanderen / Informatie Vlaanderen | BE | regional | 335 | no | no | active | https://github.com/Informatievlaanderen |
| BelGIF / FPS BOSA | BE | national | 41 | no | no | active | https://github.com/belgif |
| Digg (Agency for Digital Government) on GitHub | SE | national | 94 | no | no | active | https://github.com/diggsweden |
| e-Government Ministry of Bulgaria (GitHub) | BG | national | 200 | no | no | active | https://github.com/governmentbg |
| Developers Italia GitHub organisation | IT | national | 442 | no | no | active | https://github.com/italia |
| publiccode.yml standard | EU | EU | n/a | no | no | active | https://yml.publiccode.tools |
| Avoinkoodi.fi | FI | national | n/v | no | no | active | http://avoinkoodi.fi |
| Digital and Population Data Services Agency (vrk-kpa) on GitHub | FI | national | 117 | no | no | active | https://github.com/vrk-kpa |
| AMA open-source repository (amagovpt) | PT | national | 94 | no | no | active | https://github.com/amagovpt |
| Forja RedIRIS | ES | national | n/v | no | no | status unclear | https://forja.rediris.es |
| ICT ReUse (Software ReUse Catalogue) | BE | national | n/v | no | no | active | https://www.ict-reuse.be |
| iMio | BE | regional | n/v | no | no | active | https://www.imio.be |
| Helsingborg City repositories | SE | local | 381 | no | no | active | https://github.com/helsingborg-stad |
| Catalogue of open-source software in the public sector (community wiki) | SE | national | n/v | no | no | active | https://gitlab.com/open-data-knowledge-sharing/wiki/-/wikis/Katalog-%C3%B6ver-%C3%B6ppen-programvara-inom-offentlig-sektor |
| Developers portal of the State e-Government Agency | BG | national | 100 | yes | no | active | https://dev.egov.bg/PDev/index.jsf |
| Ministry of Digital Affairs on GitHub | PL | national | 3 | no | no | partial | https://github.com/Ministerstwo-Cyfryzacji |
| Awesome Free Software | EU | EU | n/v | no | no | active | https://afs.one |
| OW2 Open Source Projects | EU | EU | 50+ | no | no | active | https://projects.ow2.org/view/wiki/ |
| Public Code Directory (OpenUK) | INT | Global | n/v | no | no | status unclear | https://publiccode.directory |
| Swiss Federal Chancellery open-source repository | CH | national | 59 | no | no | active | https://github.com/swiss |
| OSS-Katalog (opensource.admin.ch) | CH | national | n/v | yes | yes | active | https://www.opensource.admin.ch |
| opencode.swiss discovery mirror | CH | national | 2441 | yes | no | active | https://git.opencode.swiss |
| A-SIT Plus open-source projects | AT | national | 22 | no | no | active | https://plus.a-sit.at/open-source.html |
| Czech Ministry of Justice open-source repositories | CZ | national | 23 | no | no | active | https://ministryofjusticecz.github.io/ |
| Ayuntamiento de Aranda de Duero GitHub organisation | ES | local | 18 | no | no | active | https://github.com/arandadeduero |
| FLOSS-PSO Network directory of public-sector OSPOs | EU | EU | 19 | no | no | active | https://floss-pso.network/public-sector-ospos/ |
| openMairie application catalogue | FR | national | 37 | no | no | active | http://www.openmairie.org/catalogue |
| Code @ LHC | LU | national | 20 | no | no | active | https://code.lhc.lu/projects/ |
| DELA (shared solutions of Swedish municipalities and regions) | SE | national | 93 | yes | no | active | https://dela.skr.se/losningar/ |
| Portal NIO (Slovenian National Interoperability Portal) asset catalogue | SI | national | 147 | yes | no | active | https://nio.gov.si/ |
| National Institute of Biology (NIB) on GitHub | SI | national | 57 | no | no | active | https://github.com/NIB-SI |
| University of Maribor FERI, Programming Methodologies Laboratory (UM-LPM) on GitHub | SI | local | 19 | no | no | active | https://github.com/UM-LPM |
| GitLab of the Faculty of Mathematics and Physics, University of Ljubljana | SI | local | 15 | yes | no | active | https://git.fmf.uni-lj.si/explore/projects |
| Open Code Moldova | MD | national | n/v | no | no | active | https://opencode.md |
| GCHQ repository | GB | national | n/v | no | no | active | https://github.com/gchq |

## Coverage by country (EU member states)

| Country | Catalogues found |
|---|---|
| AT | 1 |
| BE | 4 |
| BG | 2 |
| HR | **none verified** |
| CY | **none verified** |
| CZ | 1 |
| DK | 1 |
| EE | 2 |
| FI | 2 |
| FR | 4 |
| DE | 1 |
| GR | **none verified** |
| HU | **none verified** |
| IE | **none verified** |
| IT | 2 |
| LV | **none verified** |
| LT | **none verified** |
| LU | 1 |
| MT | **none verified** |
| NL | 2 |
| PL | 1 |
| PT | 1 |
| RO | **none verified** |
| SK | **none verified** |
| SI | 4 |
| ES | 4 |
| SE | 4 |

## Per catalogue

### EU Open Source Solutions Catalogue

- **Owner:** European Commission (DIGIT/Interoperable Europe, OSOR) · **Level:** EU · **Country:** EU · **Status:** active
- **URL:** https://interoperable-europe.ec.europa.eu/eu-oss-catalogue
- **Access points:** web; federation of national catalogues via public API (daily pull by the portal; no public export)
- **Lists:** Open-source solutions for public administrations, federated from Member State catalogues plus selected third-party solutions
- **Entries:** 1286 (Server-rendered search facet total on 2026-12-12 and 1,286 solution pages harvested on 2026-12-13 (mapping/software/listings-eu-oss-catalogue-2026-12-13.jsonl))
- **Metadata:** publiccode.yml (read from each source repository; validated with publiccode-validator-api); see mapping/eu-oss/HOW-IT-WORKS.md · **Catalogue licence:** n/v
- **Legal basis / policy:** Interoperable Europe Act (Reg. (EU) 2024/903); EC open source strategy 2020-23

### Interoperable Europe Solutions (ex-Joinup)

- **Owner:** European Commission (DIGIT) · **Level:** EU · **Country:** EU · **Status:** active
- **URL:** https://interoperable-europe.ec.europa.eu/interoperable_solutions
- **Access points:** web; RDF/SPARQL (legacy Joinup)
- **Lists:** Interoperability solutions incl. open-source assets and collections (OSOR, EUPL, SEMIC)
- **Entries:** n/v (Count rendered client-side)
- **Metadata:** ADMS-AP, DCAT-AP · **Catalogue licence:** n/v
- **Legal basis / policy:** Interoperable Europe Act (Reg. (EU) 2024/903)
- **Notes:** joinup.ec.europa.eu now redirects here (checked).

### code.europa.eu

- **Owner:** European Commission (DIGIT) · **Level:** EU · **Country:** EU · **Status:** active
- **URL:** https://code.europa.eu
- **Access points:** git forge; GitLab REST API v4 (anonymous read)
- **Lists:** Source-code forge for EU institutions and projects
- **Entries:** 2342 (x-total of GET /api/v4/projects (public) on the consulted date)
- **Metadata:** Forge repositories; no publiccode.yml requirement verified · **Catalogue licence:** per repository
- **Legal basis / policy:** EC Open Source Software Strategy 2020-2023 and Decision (EU) 2021/2121 on open source reuse

### Public Sector Tech Watch (PSTW)

- **Owner:** European Commission (DIGIT/JRC) · **Level:** EU · **Country:** EU · **Status:** active
- **URL:** https://interoperable-europe.ec.europa.eu/collection/public-sector-tech-watch
- **Access points:** web; downloadable dataset (JRC data portal: CSV/XLSX/ODS)
- **Lists:** Observatory of public-sector technology cases incl. open-source use (not a software repository)
- **Entries:** 1600+ (Figure reported on the PSTW cases-viewer page (search snippet); not independently counted)
- **Metadata:** PSTW taxonomy · **Catalogue licence:** n/v
- **Legal basis / policy:** Interoperable Europe Act; GovTech monitoring
- **Notes:** Cases, not code; complements catalogues.

### Open Source Observatory (OSOR)

- **Owner:** European Commission (DIGIT) · **Level:** EU · **Country:** EU · **Status:** active
- **URL:** https://interoperable-europe.ec.europa.eu/collection/open-source-observatory-osor
- **Access points:** web
- **Lists:** News, case studies, national OSS policy pages, links to catalogues
- **Entries:** n/v (Not a catalogue of software)
- **Metadata:** n/a · **Catalogue licence:** n/v
- **Legal basis / policy:** EC open source strategy

### Digital Public Goods Registry

- **Owner:** Digital Public Goods Alliance (global) · **Level:** Global · **Country:** INT · **Status:** active
- **URL:** https://www.digitalpublicgoods.net/registry
- **Access points:** web; JSON API https://app.digitalpublicgoods.net/api/v1/dpgs
- **Lists:** Open-source solutions certified as digital public goods (global, not EU-specific)
- **Entries:** 259 (Entries with status DPG in the API response)
- **Metadata:** DPG Standard v1 indicators · **Catalogue licence:** n/v
- **Legal basis / policy:** UN Roadmap for Digital Cooperation; EU is a member
- **Notes:** Non-EU extra.

### Developers Italia / Catalogo del software open source

- **Owner:** AgID / Dipartimento per la trasformazione digitale · **Level:** national · **Country:** IT · **Status:** active
- **URL:** https://catalogo-software.developers.italia.it/
- **Access points:** web; REST API https://api.developers.italia.it/v1/software (keyset paging); GitHub org italia
- **Lists:** Reusable software published by public administrations (national, regional, local)
- **Entries:** 613 (Sum of pages of GET /v1/software, 613 active entries; 163 publishers (21 regions/provinces, 31 municipalities by name match))
- **Metadata:** publiccode.yml (mandatory) · **Catalogue licence:** API data open; per project
- **Legal basis / policy:** CAD Art. 68-69 (reuse, open-source comparative assessment); AgID Guidelines on acquisition and reuse of software for PA
- **Notes:** Includes regional and local publishers (Regione Lombardia, Emilia-Romagna, Piemonte, Puglia, Provincia di Trento ...).

### code.gouv.fr (repositories)

- **Owner:** DINUM / Etalab · **Level:** national · **Country:** FR · **Status:** active
- **URL:** https://code.gouv.fr
- **Access points:** web; open-data dump: https://code.gouv.fr/data/repositories.json
- **Lists:** Public repositories of French public bodies (state, local authorities) aggregated from GitHub/GitLab
- **Entries:** 17851 (Length of repositories.json on the consulted date; licence field empty for 11129)
- **Metadata:** codegouvfr JSON (licence, language, organisation) · **Catalogue licence:** Open data
- **Legal basis / policy:** Loi pour une République numérique (2016) Art. 16; Circulaire 2021 'politique publique de la donnée, des algorithmes et des codes sources'

### SILL: Socle interministériel de logiciels libres

- **Owner:** DINUM · **Level:** national · **Country:** FR · **Status:** active
- **URL:** https://code.gouv.fr/sill/
- **Access points:** web; JSON https://code.gouv.fr/sill/api/sill.json (schema.org-like)
- **Lists:** Recommended free software for the State, with referents and service providers
- **Entries:** 672 (Length of sill.json on the consulted date)
- **Metadata:** schema.org SoftwareApplication, wikidata links · **Catalogue licence:** Open data (Etalab licence, to confirm)
- **Legal basis / policy:** Circulaire du 27 avril 2021 (Premier ministre)

### Comptoir du Libre

- **Owner:** ADULLACT (association of local authorities) · **Level:** national · **Country:** FR · **Status:** active
- **URL:** https://comptoir-du-libre.org/en/
- **Access points:** web; open data (Legal - Open data page)
- **Lists:** Free software for local authorities with user reviews, providers and testimonials
- **Entries:** 816 ('816 business opensource softwares' on the home page; 206 testimonials, 1,843 users)
- **Metadata:** Own schema; SILL cross-references · **Catalogue licence:** per software
- **Legal basis / policy:** ADULLACT mission; CGCT/RGAA context
- **Notes:** Local level.

### openCode (Open CoDE)

- **Owner:** ZenDiS (Zentrum für Digitale Souveränität) on behalf of the federal and Länder governments · **Level:** national · **Country:** DE · **Status:** active
- **URL:** https://opencode.de
- **Access points:** git forge; GitLab API https://gitlab.opencode.de/api/v4/projects; software index
- **Lists:** Shared code of federal, Länder and municipal administrations; OSI-licence check on publication
- **Entries:** 4185 (x-total of public projects via GitLab API; platform text states 2,000+ software projects (differs by definition/date))
- **Metadata:** Software Index; GitLab metadata · **Catalogue licence:** per project
- **Legal basis / policy:** IT-Planungsrat decision on openCode; EGovG federal strategy; ZenDiS founded 2022
- **Notes:** Covers all federal levels (Bund, Länder, Kommunen).

### code.overheid.nl

- **Owner:** Dutch government (Ministry of the Interior) · **Level:** national · **Country:** NL · **Status:** active
- **URL:** https://code.overheid.nl
- **Access points:** git forge; Forgejo API https://code.overheid.nl/api/v1/repos/search
- **Lists:** Government-wide code platform for central, regional and local bodies
- **Entries:** 264 (x-total-count of /api/v1/repos/search)
- **Metadata:** Forgejo repositories · **Catalogue licence:** per repository
- **Legal basis / policy:** Dutch Open Source policy ('Nederlandse digitaliseringsstrategie'); Wet open overheid context

### developer.overheid.nl

- **Owner:** Logius / Dutch government · **Level:** national · **Country:** NL · **Status:** active
- **URL:** https://developer.overheid.nl
- **Access points:** web
- **Lists:** Developer portal: APIs, repositories, standards
- **Entries:** n/v (Portal; no software count verified)
- **Metadata:** API design rules · **Catalogue licence:** n/v
- **Legal basis / policy:** Digitalisation strategy

### Centro de Transferencia de Tecnología (CTT) / Forja CTT

- **Owner:** Ministerio para la Transformación Digital (Secretaría General de Administración Digital) · **Level:** national · **Country:** ES · **Status:** active
- **URL:** https://administracionelectronica.gob.es/ctt
- **Access points:** web; federated search across regional directories
- **Lists:** Reusable solutions of the Spanish public administrations (all levels); federated with regional directories
- **Entries:** n/v (Listing pages are dynamic; count not retrievable)
- **Metadata:** Own schema; not a provider of the EU OSS Catalogue on 2026-12-14 (mapping/eu-oss/federation.json) · **Catalogue licence:** n/v
- **Legal basis / policy:** Ley 40/2015 Art. 157 (reuse of applications between administrations); ENI/ENS
- **Notes:** Registry of solutions incl. regional entries.

### Directorio de aplicaciones de fuentes abiertas (Euskadi)

- **Owner:** Gobierno Vasco · **Level:** regional · **Country:** ES · **Status:** status unclear
- **URL:** https://www.euskadi.eus
- **Access points:** web
- **Lists:** Applications of the Basque administration released as open source
- **Entries:** n/v (Policy found via search; the former URL returned 404, new location not verified)
- **Metadata:** n/v · **Catalogue licence:** n/v
- **Legal basis / policy:** Decreto 2012 on opening and reuse of Basque government applications
- **Notes:** Candidate: verify current location.

### Koodivaramu (State GitLab)

- **Owner:** RIA (Information System Authority) · **Level:** national · **Country:** EE · **Status:** active
- **URL:** https://koodivaramu.eesti.ee
- **Access points:** git forge; GitLab API (anonymous read)
- **Lists:** Estonian government source code forge
- **Entries:** 567 (x-total of public projects via GitLab API)
- **Metadata:** GitLab · **Catalogue licence:** per project
- **Legal basis / policy:** Estonian open-source and 'Digital Estonia' policy

### E-government building blocks (e-gov)

- **Owner:** RIA · **Level:** national · **Country:** EE · **Status:** active
- **URL:** https://github.com/e-gov
- **Access points:** git forge
- **Lists:** Estonian e-government components on GitHub
- **Entries:** 92 (public_repos from the GitHub API)
- **Metadata:** GitHub · **Catalogue licence:** per repository
- **Legal basis / policy:** Same

### OS2 (Danish public-sector open-source community)

- **Owner:** OS2 association of municipalities · **Level:** national · **Country:** DK · **Status:** active
- **URL:** https://www.os2.eu/os2-it-loesninger
- **Access points:** web; GitHub (e.g. OS2Kitos)
- **Lists:** Open-source IT solutions shared among Danish municipalities and regions
- **Entries:** n/v (Product list not counted)
- **Metadata:** Own product pages · **Catalogue licence:** n/v
- **Legal basis / policy:** Municipal cooperation; national 'common public-sector digital architecture'
- **Notes:** Local level.

### Digitaal Vlaanderen / Informatie Vlaanderen

- **Owner:** Flemish Government · **Level:** regional · **Country:** BE · **Status:** active
- **URL:** https://github.com/Informatievlaanderen
- **Access points:** git forge
- **Lists:** Flemish public-sector open-source repositories
- **Entries:** 335 (public_repos from the GitHub API)
- **Metadata:** GitHub · **Catalogue licence:** per repository
- **Legal basis / policy:** Flemish digital-government decrees
- **Notes:** Regional.

### BelGIF / FPS BOSA

- **Owner:** FPS BOSA (federal) · **Level:** national · **Country:** BE · **Status:** active
- **URL:** https://github.com/belgif
- **Access points:** git forge
- **Lists:** Belgian interoperability framework repositories
- **Entries:** 41 (public_repos from the GitHub API)
- **Metadata:** GitHub · **Catalogue licence:** per repository
- **Legal basis / policy:** Belgian interoperability framework

### Digg (Agency for Digital Government) on GitHub

- **Owner:** Digg · **Level:** national · **Country:** SE · **Status:** active
- **URL:** https://github.com/diggsweden
- **Access points:** git forge
- **Lists:** Swedish government open-source repositories
- **Entries:** 94 (public_repos from the GitHub API)
- **Metadata:** GitHub · **Catalogue licence:** per repository
- **Legal basis / policy:** Swedish government open-source policy

### e-Government Ministry of Bulgaria (GitHub)

- **Owner:** Ministry of e-Government · **Level:** national · **Country:** BG · **Status:** active
- **URL:** https://github.com/governmentbg
- **Access points:** git forge
- **Lists:** Bulgarian e-government repositories
- **Entries:** 200 (public_repos from the GitHub API)
- **Metadata:** GitHub · **Catalogue licence:** per repository
- **Legal basis / policy:** Electronic Governance Act (open-source requirement for commissioned software, Art. 58a)

### Developers Italia GitHub organisation

- **Owner:** Developers Italia · **Level:** national · **Country:** IT · **Status:** active
- **URL:** https://github.com/italia
- **Access points:** git forge
- **Lists:** Tooling and projects of the Italian digital team
- **Entries:** 442 (public_repos from the GitHub API)
- **Metadata:** GitHub · **Catalogue licence:** per repository
- **Legal basis / policy:** see Developers Italia

### publiccode.yml standard

- **Owner:** Foundation for Public Code / Developers Italia / community · **Level:** EU · **Country:** EU · **Status:** active
- **URL:** https://yml.publiccode.tools
- **Access points:** web; GitHub publiccodeyml
- **Lists:** Metadata standard for public software (specification, not a catalogue)
- **Entries:** n/a (Specification)
- **Metadata:** publiccode.yml · **Catalogue licence:** CC0
- **Legal basis / policy:** Reuse policy of adopters
- **Notes:** Foundational for federation.

### Avoinkoodi.fi

- **Owner:** COSS (Finnish Centre for Open Systems and Solutions) · **Level:** national · **Country:** FI · **Status:** active
- **URL:** http://avoinkoodi.fi
- **Access points:** web; open contribution (suggest a service)
- **Lists:** Open-source software used in Finnish state administration, municipalities and education
- **Entries:** n/v (Simple listing pages; not counted)
- **Metadata:** Own listing · **Catalogue licence:** n/v
- **Legal basis / policy:** JHS 169 recommendation (2009); national open-source policy
- **Notes:** Sections for state, municipal and education software.

### Digital and Population Data Services Agency (vrk-kpa) on GitHub

- **Owner:** DVV · **Level:** national · **Country:** FI · **Status:** active
- **URL:** https://github.com/vrk-kpa
- **Access points:** git forge
- **Lists:** Suomi.fi and X-Road related repositories
- **Entries:** 117 (public_repos from the GitHub API)
- **Metadata:** GitHub · **Catalogue licence:** per repository
- **Legal basis / policy:** see Avoinkoodi

### AMA open-source repository (amagovpt)

- **Owner:** AMA (Agência para a Modernização Administrativa) · **Level:** national · **Country:** PT · **Status:** active
- **URL:** https://github.com/amagovpt
- **Access points:** git forge; GitHub; OSOR describes a list of OSS alternatives with filtered search
- **Lists:** Portuguese public-sector open-source software and alternatives to proprietary software
- **Entries:** 94 (public_repos from the GitHub API (OSOR also lists an AMA catalogue page whose URL was not verified))
- **Metadata:** GitHub · **Catalogue licence:** per repository
- **Legal basis / policy:** MOSAICO framework; Portuguese open-standards law (Lei 36/2011)
- **Notes:** No stand-alone national reuse catalogue verified; see gaps.

### Forja RedIRIS

- **Owner:** Ministry of Science (RedIRIS) · **Level:** national · **Country:** ES · **Status:** status unclear
- **URL:** https://forja.rediris.es
- **Access points:** web
- **Lists:** Open-source projects of the academic and scientific community
- **Entries:** n/v (URL did not respond on the consulted date)
- **Metadata:** forge · **Catalogue licence:** n/v
- **Legal basis / policy:** RedIRIS mission
- **Notes:** Listed by OSOR; connectivity not confirmed.

### ICT ReUse (Software ReUse Catalogue)

- **Owner:** Belgian social-security institutions (BCSS and partners) · **Level:** national · **Country:** BE · **Status:** active
- **URL:** https://www.ict-reuse.be
- **Access points:** web
- **Lists:** Reusable software components of the Belgian social-security sector
- **Entries:** n/v (Catalogue pages not counted)
- **Metadata:** Own schema · **Catalogue licence:** n/v
- **Legal basis / policy:** Inter-institutional reuse agreement

### iMio

- **Owner:** iMio (intercommunale for local authorities in Wallonia) · **Level:** regional · **Country:** BE · **Status:** active
- **URL:** https://www.imio.be
- **Access points:** web
- **Lists:** OSS solutions produced for Walloon local authorities
- **Entries:** n/v (Not counted)
- **Metadata:** Own listing · **Catalogue licence:** n/v
- **Legal basis / policy:** Local-authority shared services
- **Notes:** Regional / local.

### Helsingborg City repositories

- **Owner:** City of Helsingborg · **Level:** local · **Country:** SE · **Status:** active
- **URL:** https://github.com/helsingborg-stad
- **Access points:** git forge
- **Lists:** Web and app projects of the city
- **Entries:** 381 (public_repos from the GitHub API)
- **Metadata:** GitHub · **Catalogue licence:** per repository
- **Legal basis / policy:** City open-source work
- **Notes:** Municipal.

### Catalogue of open-source software in the public sector (community wiki)

- **Owner:** Community 'Kunskapsnätverket kring öppna data' · **Level:** national · **Country:** SE · **Status:** active
- **URL:** https://gitlab.com/open-data-knowledge-sharing/wiki/-/wikis/Katalog-%C3%B6ver-%C3%B6ppen-programvara-inom-offentlig-sektor
- **Access points:** web; GitLab wiki (open contribution)
- **Lists:** Open-source software used in Swedish public bodies, by category and user authority
- **Entries:** n/v (Wiki not counted)
- **Metadata:** Wiki · **Catalogue licence:** n/v
- **Legal basis / policy:** Community initiative
- **Notes:** Non-official.

### Developers portal of the State e-Government Agency

- **Owner:** State Agency for Electronic Government · **Level:** national · **Country:** BG · **Status:** active
- **URL:** https://dev.egov.bg/PDev/index.jsf
- **Access points:** web; register of software developments https://dev.egov.bg/PDev/softwareDevelopmentsList.jsf?idDev=1 (JSF/PrimeFaces pages, no API or export)
- **Lists:** Register of software developments commissioned by Bulgarian public administrations (information systems, web services, interfaces), with licence and a link to the repository on git.egov.bg
- **Entries:** 100 (rowCount declared by the register on 2026-12-27, all 100 detail pages read (87 completed, 13 in development; 89 with a repository link; mapping/software/listings-bg-dev-portal-2026-12-27.jsonl))
- **Metadata:** Own portal (HTML detail page per development: contracting body, licence, kind, environment, repository link) · **Catalogue licence:** Per development (EUPL on 78 of 100)
- **Legal basis / policy:** Electronic Governance Act (open-source clauses)
- **Notes:** Repository links point to git.egov.bg, whose project API answers HTTP 403 to this host (mapping/ACCESS-FAILURES.md): the join with bg-git-egov is not done. Contractor names are not recorded (track V).

### Ministry of Digital Affairs on GitHub

- **Owner:** Ministerstwo Cyfryzacji · **Level:** national · **Country:** PL · **Status:** partial
- **URL:** https://github.com/Ministerstwo-Cyfryzacji
- **Access points:** git forge
- **Lists:** Small set of repositories; no national code repository yet
- **Entries:** 3 (public_repos from the GitHub API)
- **Metadata:** GitHub · **Catalogue licence:** per repository
- **Legal basis / policy:** Ministry consultations in 2026 on an open-source programme and a national code repository (reported by civil society; not official confirmation)
- **Notes:** Gap: national repository planned, not found.

### Awesome Free Software

- **Owner:** Fonds de Dotation du Libre · **Level:** EU · **Country:** EU · **Status:** active
- **URL:** https://afs.one
- **Access points:** web; open contribution
- **Lists:** European free-software publishers, solutions and success stories
- **Entries:** n/v (Not counted)
- **Metadata:** list · **Catalogue licence:** n/v
- **Legal basis / policy:** n/a
- **Notes:** Non-public body list; third-party.

### OW2 Open Source Projects

- **Owner:** OW2 association · **Level:** EU · **Country:** EU · **Status:** active
- **URL:** https://projects.ow2.org/view/wiki/
- **Access points:** web
- **Lists:** Open-source projects hosted by OW2 (more than 50 per OSOR)
- **Entries:** 50+ (OSOR description; not counted)
- **Metadata:** Marketplace wiki · **Catalogue licence:** per project
- **Legal basis / policy:** n/a
- **Notes:** Third-party; used by public bodies.

### Public Code Directory (OpenUK)

- **Owner:** OpenUK · **Level:** Global · **Country:** INT · **Status:** status unclear
- **URL:** https://publiccode.directory
- **Access points:** web
- **Lists:** Directory of public-sector open-source projects, websites and policies worldwide
- **Entries:** n/v (Site did not respond on the consulted date)
- **Metadata:** list · **Catalogue licence:** n/v
- **Legal basis / policy:** n/a
- **Notes:** Listed by OSOR.

### Swiss Federal Chancellery open-source repository

- **Owner:** Swiss Federal Chancellery · **Level:** national · **Country:** CH · **Status:** active
- **URL:** https://github.com/swiss
- **Access points:** git forge
- **Lists:** Swiss federal open-source code, OSS catalogue and guidelines
- **Entries:** 59 (public_repos from the GitHub API)
- **Metadata:** GitHub · **Catalogue licence:** per repository
- **Legal basis / policy:** EMBAG (Federal Act on the Use of Electronic Means for the Fulfilment of Official Tasks), Art. 9
- **Notes:** Non-EU extra.

### OSS-Katalog (opensource.admin.ch)

- **Owner:** Swiss Federal Chancellery · **Level:** national · **Country:** CH · **Status:** active
- **URL:** https://www.opensource.admin.ch
- **Access points:** web; REST API https://oss-catalog-api.ocp.cloudscale.puzzle.ch/v1/software (developers-italia-api, keyset paging)
- **Lists:** Software that the Confederation, cantons and municipalities developed and published as open source
- **Entries:** n/v (Counted at harvest (#38))
- **Metadata:** publiccode.yml (raw file per entry) · **Catalogue licence:** n/v
- **Legal basis / policy:** EMBAG Art. 9
- **Notes:** Non-EU extra (#38).

### opencode.swiss discovery mirror

- **Owner:** Swiss public-sector forge initiative (opencode.swiss) · **Level:** national · **Country:** CH · **Status:** active
- **URL:** https://git.opencode.swiss
- **Access points:** git forge; Forgejo API https://git.opencode.swiss/api/v1/repos/search
- **Lists:** Read-only mirror of Swiss public-sector code (federal, cantonal, municipal, public enterprises) from opensource.admin.ch, ossbenchmark.com and github.com/swiss/index; topics for sector and metadata gaps
- **Entries:** 2441 (x-total-count of /api/v1/repos/search on 2026-12-25)
- **Metadata:** Forgejo mirrors (original_url) with topics · **Catalogue licence:** per repository
- **Legal basis / policy:** EMBAG Art. 9
- **Notes:** Non-EU extra (#38). Entries keyed on the upstream repository, not on the mirror.

### A-SIT Plus open-source projects

- **Owner:** A-SIT Plus GmbH (wholly owned subsidiary of the non-profit A-SIT association) · **Level:** national · **Country:** AT · **Status:** active
- **URL:** https://plus.a-sit.at/open-source.html
- **Access points:** web; GitHub (organisation a-sit-plus)
- **Lists:** Curated list of open-source projects for Austrian and EU e-government: identity wallet, credential encodings, cryptography, Kotlin Multiplatform tooling
- **Entries:** 22 (22 project cards on the page on 2026-12-27 (19 repositories of the organisation a-sit-plus, 3 of other organisations; mapping/software/listings-at-a-sit-plus-2026-12-27.jsonl))
- **Metadata:** Own HTML page (title, description, repository link); no licence stated on the page · **Catalogue licence:** n/v
- **Legal basis / policy:** n/v
- **Notes:** Operator classed as in-house company by the operator check of 2026-12-16 (not re-checked). The whole GitHub organisation (54 repositories) is also listed under url-review-orgs. Found by the URL review (#21).

### Czech Ministry of Justice open-source repositories

- **Owner:** Ministerstvo spravedlnosti ČR · **Level:** national · **Country:** CZ · **Status:** active
- **URL:** https://ministryofjusticecz.github.io/
- **Access points:** web; git forge
- **Lists:** Public repositories of the ministry's GitHub organisation github.com/MinistryOfJusticeCZ (the GitHub Pages site only renders the organisation's repository list from the GitHub API)
- **Entries:** 23 (public_repos from the GitHub API on 2026-12-27)
- **Metadata:** GitHub · **Catalogue licence:** per repository (5 of 23 with a detected licence)
- **Legal basis / policy:** n/v
- **Notes:** Dormant: last push to any repository 2023-03-09; 5 forks, 2 archived. Found by the URL review (#21, #26).

### Ayuntamiento de Aranda de Duero GitHub organisation

- **Owner:** Ayuntamiento de Aranda de Duero · **Level:** local · **Country:** ES · **Status:** active
- **URL:** https://github.com/arandadeduero
- **Access points:** git forge
- **Lists:** Municipal software and city-data APIs published by the city council
- **Entries:** 18 (public_repos from the GitHub API on 2026-12-27)
- **Metadata:** GitHub · **Catalogue licence:** per repository (EUPL-1.2 on 14 of 18)
- **Legal basis / policy:** City open-source work
- **Notes:** Municipal. Found by the URL review through the mirror git.mitgai.net/orgs/arandadeduero/repositories; harvested from github.com.

### FLOSS-PSO Network directory of public-sector OSPOs

- **Owner:** FLOSS-PSO Network (OSPO Alliance; community, not a public body) · **Level:** EU · **Country:** EU · **Status:** active
- **URL:** https://floss-pso.network/public-sector-ospos/
- **Access points:** web; YAML https://floss-pso.network/all_public_sector_ospos.yaml (sources: gitlab.eclipse.org/eclipse/plato/public-ospos)
- **Lists:** Directory of open-source programme offices of public bodies, each with links to its code (GitHub organisations, GitLab groups, single repositories, whole forges); a list of organisations, not of software
- **Entries:** 19 (19 OSPOs in the YAML file on 2026-12-27, 15 with code links (55 links). The 1,198 listings are the repositories behind those links, expanded by the harvester and not counted by the directory (mapping/software/listings-eu-floss-pso-ospos-2026-12-27.jsonl))
- **Metadata:** Own YAML (name, country, creation date, policy URL, code links) · **Catalogue licence:** n/v
- **Legal basis / policy:** n/a
- **Notes:** Seed list: 35 links expanded, 6 single repositories listed, 6 already covered by another catalogue id, 3 outside Europe and not expanded, 2 whole forges not expanded, 3 non-forge links. Found by the URL review (#21).

### openMairie application catalogue

- **Owner:** openMairie community (association; projects hosted on ADULLACT forge and gitlab.com/openmairie) · **Level:** national · **Country:** FR · **Status:** active
- **URL:** http://www.openmairie.org/catalogue
- **Access points:** web
- **Lists:** Free software for French local authorities built on the openMairie framework (elections, permits, cemeteries, mail registers...)
- **Entries:** 37 (37 rows of the catalogue table on 2026-12-27 (+9 applications named only on the home page; mapping/software/listings-fr-openmairie-2026-12-27.jsonl))
- **Metadata:** Own HTML pages (keywords, status, pilot, governance); no publiccode.yml · **Catalogue licence:** n/v
- **Legal basis / policy:** Local-authority mutualisation (ADULLACT context)
- **Notes:** www.openelec.org redirects here. Many pages date from 2010-2020 and still link the old ADULLACT FusionForge; only 6 applications link gitlab.com/openmairie. Local level.

### Code @ LHC

- **Owner:** Luxembourg House of Cybersecurity (centres CIRCL and NC3) · **Level:** national · **Country:** LU · **Status:** active
- **URL:** https://code.lhc.lu/projects/
- **Access points:** web; GitHub (site source github.com/NC3-LU/code.lhc.lu)
- **Lists:** Open-source cybersecurity projects developed, supported and promoted by the Luxembourg House of Cybersecurity
- **Entries:** 20 (20 project cards on the list page on 2026-12-27 (CIRCL 12, NC3 8; mapping/software/listings-lu-lhc-code-2026-12-27.jsonl))
- **Metadata:** Own HTML pages (author, repository); no licence, version or category stated · **Catalogue licence:** n/v
- **Legal basis / policy:** n/v
- **Notes:** One listed repository (informed-governance-project/architecture) answers 404 on the GitHub API; 4 listed repository URLs are redirects to renamed repositories. Found by the URL review (#21).

### DELA (shared solutions of Swedish municipalities and regions)

- **Owner:** Sveriges Kommuner och Regioner (SKR) · **Level:** national · **Country:** SE · **Status:** active
- **URL:** https://dela.skr.se/losningar/
- **Access points:** web; WordPress REST API https://dela.skr.se/wp-json/wp/v2/losningar
- **Lists:** Solutions shared by Swedish municipalities and regions: mostly working methods, services and procured products, a few open-source software
- **Entries:** 93 (93 solutions returned by the REST API on 2026-12-27; 5 kept as open-source software by a keyword rule (no LLM), none with a repository link (mapping/software/listings-se-skr-dela-2026-12-27.jsonl))
- **Metadata:** Own WordPress pages (initiator, reusability, complexity, taxonomies) · **Catalogue licence:** n/v
- **Legal basis / policy:** n/v
- **Notes:** Not a software catalogue: 49 of 93 entries say they can be reused without restriction, 36 need procurement or a licence. The software filter is rule-based and was not checked by a second model. Found by the URL review (#21).

### Portal NIO (Slovenian National Interoperability Portal) asset catalogue

- **Owner:** Ministrstvo za digitalno preobrazbo (Ministry of Digital Transformation) · **Level:** national · **Country:** SI · **Status:** active
- **URL:** https://nio.gov.si/
- **Access points:** web; JSON API https://nio.gov.si/api/products/ (anonymous visitor token from /api/tokens/issue_unauthenticated/)
- **Lists:** Interoperability assets of the Slovenian public administration: applications, portals, building blocks, registers, standards, guidelines, code lists
- **Entries:** 147 (count field of GET /api/products/ on 2026-12-27 (147 published assets; 68 software-like by rule, 1 with a repository link; mapping/software/listings-si-nio-2026-12-27.jsonl))
- **Metadata:** Own schema (ADMS-inspired: status, interoperability level, building blocks, licence, owner institution) · **Catalogue licence:** Per asset: CC-BY-4.0 or CC-BY-SA-4.0 declared on the asset record
- **Legal basis / policy:** Slovenian National Interoperability Framework (NIO)
- **Notes:** Interoperability catalogue, not a software catalogue: no asset-type field; software-like assets selected by rule (extra.nio_kind). Most are services without published source code. The API is read with the anonymous visitor token every browser gets: maintainers to confirm this is within the no-login rule.

### National Institute of Biology (NIB) on GitHub

- **Owner:** National Institute of Biology (NIB), public research institute · **Level:** national · **Country:** SI · **Status:** active
- **URL:** https://github.com/NIB-SI
- **Access points:** git forge
- **Lists:** Research software of the institute (bioinformatics, systems biology, plant science)
- **Entries:** 57 (public_repos from the GitHub API on 2026-12-27)
- **Metadata:** GitHub · **Catalogue licence:** per repository
- **Legal basis / policy:** n/v
- **Notes:** Research institute organisation, not a government catalogue; found by the URL review (#21).

### University of Maribor FERI, Programming Methodologies Laboratory (UM-LPM) on GitHub

- **Owner:** University of Maribor, Faculty of Electrical Engineering and Computer Science (public university) · **Level:** local · **Country:** SI · **Status:** active
- **URL:** https://github.com/UM-LPM
- **Access points:** git forge
- **Lists:** Research software of a public university laboratory (evolutionary-algorithm tools such as EARS), plus course and infrastructure repositories
- **Entries:** 19 (public_repos from the GitHub API on 2026-12-27)
- **Metadata:** GitHub · **Catalogue licence:** per repository
- **Legal basis / policy:** n/v
- **Notes:** University laboratory, not a government catalogue; found by the URL review (#21) and discovery run 2026-12-24 (SI).

### GitLab of the Faculty of Mathematics and Physics, University of Ljubljana

- **Owner:** University of Ljubljana, Faculty of Mathematics and Physics · **Level:** local · **Country:** SI · **Status:** active
- **URL:** https://git.fmf.uni-lj.si/explore/projects
- **Access points:** git forge; GitLab API https://git.fmf.uni-lj.si/api/v4/projects
- **Lists:** Teaching and research repositories of the faculty (course templates, computing-centre tooling)
- **Entries:** 15 (x-total of public projects via anonymous GitLab API on 2026-12-27; 9 in group namespaces (listed), 6 in personal namespaces (excluded from listings))
- **Metadata:** GitLab metadata · **Catalogue licence:** per project
- **Legal basis / policy:** n/v
- **Notes:** University forge: course material rather than reusable public-sector software; low reuse relevance.

### Open Code Moldova

- **Owner:** Diginet Pro / UNDP · **Level:** national · **Country:** MD · **Status:** active
- **URL:** https://opencode.md
- **Access points:** web
- **Lists:** Registry of open-source digital public goods in Moldova
- **Entries:** n/v (Not counted)
- **Metadata:** DPG standard · **Catalogue licence:** n/v
- **Legal basis / policy:** UNDP support
- **Notes:** Non-EU extra.

### GCHQ repository

- **Owner:** GCHQ · **Level:** national · **Country:** GB · **Status:** active
- **URL:** https://github.com/gchq
- **Access points:** git forge
- **Lists:** GCHQ-released open-source tools
- **Entries:** n/v (Not counted)
- **Metadata:** GitHub · **Catalogue licence:** per repository
- **Legal basis / policy:** UK Service Standard
- **Notes:** Non-EU extra.

## Gaps and open questions

- No catalogue was verified for: AT (federal: only the project list of A-SIT Plus is mapped; the City of Vienna runs an *Open Source Hub*, not examined), CY, CZ (only a ministry GitHub organisation), GR (opensource.ellak.gr is a community list, not verified as public catalogue), HR, HU, IE, LT, LV, MT, RO, SK. Since 2026-12-27 LU (Code @ LHC) and SI (Portal NIO, an interoperability catalogue) have an entry. Absence is a research gap, not proof that none exists.
- Poland: a national code repository was announced in 2026 consultations; not found live.
- Portugal: OSOR describes an AMA list of OSS alternatives; its URL was not verified (only the `amagovpt` GitHub organisation was counted).
- Regional and municipal catalogues are largely invisible in national lists: Spain (Euskadi, Galicia/AMTEGA, Castilla y León, Valencia, Catalonia), Italy beyond Developers Italia publishers, German Länder and cities (Vienna, Munich, Schleswig-Holstein) are candidates to verify.
- The EU OSS Catalogue reports 'over 640 solutions' (OSOR page); the live count and its list of federated sources are rendered client-side and were not retrieved.
- GitHub organisation counts include non-reusable repositories (forks, tooling): they measure activity, not reusable products.
- Entries marked *status unclear* did not respond on the consulted date.

## How to contribute

Open a pull request editing `catalogues/build_catalogues.py` (add an entry with an official URL and how you verified the count). Rules: `AGENTS.md`.
