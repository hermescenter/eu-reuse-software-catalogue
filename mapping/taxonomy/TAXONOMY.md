# Taxonomy of public-sector software categories (v0.1.0, 2026-12-12)

A source-based, two-level taxonomy (**domain → category**) of the software that European public administrations use, built from the category vocabularies of the publiccode.yml standard, EU architecture frameworks and national open-source catalogues. It is the pivot for the next mapping passes: which catalogues list which kinds of software, which bodies (associations, consortia, in-house companies) maintain, deploy or push each category, and which proprietary products each category substitutes.

Files: `taxonomy.json` (machine-readable taxonomy, crosswalk, mappings, examples, substitutes) · `catalogue-counts.json` (entries per domain/category per catalogue, publishers per category) · `offers.jsonl` (entity → offers) · `sources/` (raw vocabularies as fetched) · `unreadable.json` (URLs that could not be read, merged into the retry index by `mapping/build_access_index.py`).

Categories describe *what the software does for the administration*, not a ranking or a recommendation. No vendor endorsement. “Not found” is a research gap, not proof of absence.

## 1. Method

1. **Collect vocabularies.** Every list was fetched directly (APIs, raw files from GitHub/GitLab, server-rendered pages) on 2026-12-12; web search was not used. Each source file in `sources/` records the URL, version/commit and fetch date. Personal data (SILL referents, Comptoir users, contact persons, e-mail addresses) were not copied.
2. **Choose the backbone.** The publiccode.yml `categories` list (v0.8.0, 103 values) is the only functional vocabulary shared by several national catalogues (Developers Italia, openCoDE, OpenCatalogi, EU OSS Catalogue). It is horizontal (no sector codes) and has ambiguous codes, so the domains were built by merging it with the GEMMA referentiecomponenten (the richest municipal functional model, 164 components), the Comptoir du Libre cartography (French local-authority usage areas), EIRA v7.0.0 ABBs and GovStack building blocks (architecture), the SILL categories (State software base) and the Deutschland-Stack (technology layers).
3. **Define domains and categories.** 25 domains and 109 categories. A category is kept when at least one official vocabulary names it or when a catalogue lists several products for it; each has a one-line definition.
4. **Crosswalk.** For each category the matching codes of each source vocabulary are recorded verbatim (`crosswalk` in `taxonomy.json`); the build checks that every publiccode.yml, SILL, Comptoir and GEMMA code used exists in the fetched vocabulary (0 mismatches). Many-to-many relations are allowed; publiccode.yml codes additionally have one *primary* mapping (`mappings.publiccode_categories`), with `domain:` placement when the code is too ambiguous (e.g. `geographic-information-systems`, `identity-management`, `workflow-management`).
5. **Examples.** Open-source products per category are listed only when the name was found in at least one fetched catalogue (SILL, Comptoir du Libre, Developers Italia, openCoDE directory, offentligkod, OpenCatalogi, EU OSS Catalogue solution page) or official page (openDesk README, La Suite, OS2, iMio); each carries its catalogue URL(s). Names not found are kept separately as `examples_unverified` (75) for the next pass.
6. **Substitutes.** Proprietary products a category replaces come from the SILL field `similarExternalSoftwares` (Wikidata items the SILL declares similar to a free software). Because that field mixes unrelated items and its `isLibreSoftware` flag is unreliable, a substitute is accepted only when (a) the product is in a curated list of proprietary products (licence status = editorial knowledge, Wikidata ID kept), and (b) the product's own category equals the category of the free software that cites it. 90 links were rejected by rule (b) (listed in `catalogue-counts.json → sill_similar_noise`). One further official statement (OS2template: “alternativer til Microsofts kontorpakke”) is added with its quote.
7. **Counts.** Catalogue entries were placed in categories through the catalogue's own vocabulary and the crosswalk (Developers Italia, openCoDE and OpenCatalogi via publiccode.yml categories; EU OSS Catalogue via its server-rendered category facet; SILL via example names, SILL categories and transparent keyword rules; Comptoir via its cartography; offentligkod via its keyword). An entry with several codes counts in each category.
8. **Offers.** `offers.jsonl` holds, per organisation, the offers that are *directly derivable* from catalogue data or an official page (see §8). Matching to existing mapping records (`entity_ids`) is by exact normalised name plus a short hand-checked alias list.

## 2. Vocabularies collected

| Vocabulary | Owner | Version / date | Size | Nature | Source file |
|---|---|---|---|---|---|
| publiccode.yml `categories`, `softwareType`, `maintenance/type`, `platforms`, `intendedAudience/scope`, `usedBy` (deprecated), `isBasedOn`, `dependsOn` (`open` deprecated, `proprietary`, `hardware`), `supports` aliases; Italian extension `it` (all keys deprecated) | publiccode.yml community / Developers Italia | v0.8.0 (2026-10-19) | 103 categories, 9 softwareType, 4 maintenance types, 6 platforms, 24 scope tags | functional (horizontal) | publiccode-v0.8.0-*.rst |
| EU OSS Solutions Catalogue category / audience / software-type facets | European Commission, Interoperable Europe | portal 2.18.1, 1,286 solutions | 159 category values (incl. ~55 non-standard) | publiccode.yml as harvested | eu-oss-catalogue-facets-2026-12-12.json |
| ADMS-AP: asset type, publisher type, status, interoperability level; dcat:theme = EU Data Theme | SEMIC (European Commission) | ADMS-AP 2.01; data-theme 20241211-0 | no functional software list; 14 data themes | metadata | adms-ap-2.01-vocabularies.json |
| EIRA architecture building blocks (application components/services, technology services) | EIRA Team, DG DIGIT | EIRA v7.0.0 (2026-02-28) | 41 AC, 66 AS, 98 TS, 2 nodes, 1 system software | architecture | eira-v7.0.0-abbs.json |
| GovStack building blocks | GovStack initiative | spec 26Q1.3 | 14 BBs (+6 repos outside the release list) | architecture | govstack-building-blocks-26Q1.3.json |
| Digital Public Goods: DPG types, SDGs, DPI domains | DPG Alliance | 2026-12-12; DPI collection draft | 259 DPGs, 5 types, 17 SDGs, 5 DPI domains | type / sector | dpga-2026-12-12.json |
| SILL categories and `similarExternalSoftwares` | DINUM (code.gouv.fr) | API 2026-12-12 | 615 live entries, 24 categories (231 entries categorised) | functional + substitution | sill-categories-and-similar-2026-12-12.json |
| Developers Italia catalogue (publiccode.yml) | AgID / Dipartimento per la trasformazione digitale | API 2026-12-12 | 613 active entries, 163 publishers | publiccode.yml | developers-italia-catalogue-2026-12-12.json |
| Comptoir du Libre cartographie (Métiers / Outillage / Générique) | ADULLACT | v2.13.2, 2026-12-12 | 21 categories, 816 software | usage areas (local authorities) | comptoir-du-libre-cartographie-2026-12-12.json |
| openCoDE Softwareverzeichnis filters + entries' publiccode.yml | ZenDiS | 2026-12-12 | 3 categories, 3 levels, 450 entries | publiccode.yml + own facets | opencode-softwareverzeichnis-2026-12-12.json |
| Deutschland-Stack Tech-Stack Landkarte | German federal government (D-Stack) | data/full.json 2026-12-12 | 4 layers, 11 subcategories, 128 items | technology / standards | deutschland-stack-landkarte-2026-12-12.json |
| openDesk functional components | ZenDiS / BMI (openCoDE) | README develop, 2026-12 | 10 functions | product suite | opendesk-components-2026-12.json |
| La Suite numérique products | DINUM | 2026-12-12 | 8 products | product suite | lasuite-numerique-2026-12-12.json |
| GEMMA referentiecomponenten + buitengemeentelijke voorzieningen | VNG Realisatie | GEMMA-Archi-repository @9f7b939 (2026-11-10) | 164 + 53 | functional (municipal reference architecture) | gemma-referentiecomponenten-2026-11-10.json |
| OpenCatalogi components (Common Ground ecosystem) | Conduction / OpenCatalogi | API 2026-12-12 | 1,611 components, 63 category values | publiccode.yml | opencatalogi-2026-12-12.json |
| OS2 product portfolio | OS2 (DK) | 2026-12-12 | 36 products | product portfolio | os2-products-2026-12-12.json |
| offentligkod.se keywords | NOSAD network (SE) | API 2026-12-12 | 166 entries, 30 keywords | free keyword | offentligkod-2026-12-12.json |
| Forge topics: openCoDE GitLab, code.europa.eu, Koodivaramu (EE), code.gov.cz | ZenDiS, EC, RIA, DIA | 2026-12-12 | 746 / 160 / 41 / 10 topics | free tags | forge-topics-2026-12-12.json |
| DK fælleskommunal infrastruktur; ES Kit Subsecretaría; BE ICT ReUse areas; BE iMio apps; NL Dimpact PodiumD; FI avoinkoodi | KOMBIT/Digitaliseringskataloget, AEAD, Smals, iMio, Dimpact, COSS | 2026-12-12 | 14 / 25 / 4 areas + 16 sub-areas / 15 / 4 / 3 lists | service lists | national-service-lists-2026-12-12.json |

Not readable (see `unreadable.json`): GEMMA **Softwarecatalogus** (HTTP 403), **Common Ground componentencatalogus** (no response), Spanish **CTT** functional/technical area lists (client-side rendering), Slovak **MetaIS** (JavaScript shell), Bulgarian git.egov.bg API (403). No functional vocabulary exists for Koodivaramu, code.europa.eu or code.gov.cz (free GitLab topics only) or avoinkoodi.fi (lists by government level).

## 3. Domains

Counts = catalogue entries placed in the domain (an entry with codes in two domains counts in both). EU OSS = facet hits, not distinct entries.

| # | Domain | Categories | Developers Italia | SILL | openCoDE dir.* | EU OSS (hits) | Comptoir (listings) | offentligkod |
|---|---|---|---|---|---|---|---|---|
| 1 | **Office, productivity & desktop tools** `office` | 6 | 60 | 82 | 26 | 136 | 304 | 0 |
| 2 | **Collaboration, files & knowledge** `collab` | 5 | 77 | 47 | 96 | 442 | 0 | 2 |
| 3 | **E-mail, calendar & messaging** `mail` | 4 | 18 | 20 | 5 | 69 | 0 | 21 |
| 4 | **Video-conferencing, events & telephony** `conf` | 3 | 26 | 11 | 23 | 85 | 0 | 0 |
| 5 | **Document management, records & archiving** `docs` | 4 | 88 | 14 | 29 | 152 | 142 | 7 |
| 6 | **E-signature & trust services** `trust` | 3 | 14 | 5 | 1 | 20 | 24 | 0 |
| 7 | **Identity & access management** `iam` | 3 | 11 | 11 | 12 | 54 | 0 | 0 |
| 8 | **Citizen services & front office** `front` | 6 | 224 | 11 | 142 | 585 | 46 | 10 |
| 9 | **Payments & invoicing** `pay` | 2 | 29 | 0 | 5 | 37 | 0 | 0 |
| 10 | **Case management, workflow & BPM** `case` | 3 | 85 | 7 | 25 | 160 | 0 | 0 |
| 11 | **ERP, finance, HR & assets** `erp` | 4 | 95 | 4 | 26 | 230 | 234 | 0 |
| 12 | **Procurement & contracts** `proc` | 2 | 23 | 0 | 4 | 35 | 0 | 1 |
| 13 | **Governance, decision-making & participation** `gov` | 5 | 5 | 4 | 4 | 10 | 93 | 0 |
| 14 | **Data, interoperability & open data** `data` | 5 | 167 | 41 | 110 | 431 | 0 | 27 |
| 15 | **Geographic information & spatial planning** `gis` | 4 | 49 | 20 | 56 | 113 | 44 | 4 |
| 16 | **Web, content & digital presence** `web` | 6 | 85 | 32 | 36 | 211 | 195 | 9 |
| 17 | **Education, research, culture & libraries** `edu` | 4 | 8 | 28 | 12 | 36 | 340 | 1 |
| 18 | **Health & social care** `health` | 3 | 0 | 0 | 0 | 1 | 101 | 0 |
| 19 | **Municipal & regulatory lines of business** `lob` | 6 | 4 | 9 | 3 | 8 | 226 | 0 |
| 20 | **Smart city, IoT, mobility & energy** `smart` | 4 | 0 | 3 | 0 | 7 | 78 | 1 |
| 21 | **IT service & operations management** `itsm` | 5 | 29 | 57 | 25 | 102 | 0 | 16 |
| 22 | **Cybersecurity & privacy** `sec` | 5 | 24 | 45 | 31 | 117 | 0 | 12 |
| 23 | **Infrastructure, cloud & end-user platform** `infra` | 9 | 6 | 92 | 5 | 27 | 259 | 13 |
| 24 | **Software development & forges** `dev` | 4 | 72 | 91 | 80 | 236 | 151 | 14 |
| 25 | **AI & language technologies** `ai` | 4 | 2 | 10 | 1 | 9 | 0 | 12 |

\* openCoDE: Entries enumerated from the 50 directory pages (395 of 450 listed); categories from publiccode.yml (GitLab API) or, when the API was throttled, from the tags on the directory detail page; 369 entries have categories.

## 4. Categories, examples and substitutes

Examples: open-source products verified in at least one catalogue (first 8 shown; all with URLs in `taxonomy.json`). Substitutes: proprietary products from SILL `similarExternalSoftwares` filtered as in §1.6 (number of SILL records in brackets), plus official statements.

### Office, productivity & desktop tools (`office`)

Personal productivity software used by every civil servant: office suites, online co-editing, desktop utilities, graphics/CAD.

| Category | Definition | OSS examples (verified) | Proprietary products substituted |
|---|---|---|---|
| **Office suite (desktop)** `office.suite` | Word processor, spreadsheet and presentation software installed on the workstation, ODF-native. | LibreOffice, Scribus, OpenDocument Reader, Collabora Mobile | Microsoft Office (3), Microsoft Excel (2), Microsoft PowerPoint (2), Microsoft Word (2), Microsoft Access (1), Microsoft 365 / Microsoft Office (kontorpakke) (1) |
| **Online office & collaborative editing** `office.online` | Browser-based co-editing of office documents, notes and spreadsheets, usually embedded in a file-sharing or workplace suite. | Collabora Online, LibreOffice (Collabora) online, ONLYOFFICE Docs, CryptPad, Hedgedoc, Docs, Grist, Etherpad | Airtable (1), Google Docs (1), Google Sheets (1), Microsoft Access (1), Microsoft Excel (1), Microsoft Word (1) |
| **Desktop utilities (PDF, archives, editors, accessibility)** `office.utilities` | Small workstation tools: PDF viewers/editors, file archivers, plain-text editors, screen readers, screenshot and file-transfer clients. | 7zip, PDFSam Basic, SumatraPDF, PDF Arranger, Notepad++, NVDA, GreenShot, Filezilla | Adobe Acrobat (2), PowerArchiver (1), WinRAR (1), WinZip (1) |
| **Graphics, multimedia & digital assets** `office.graphics` | Image, vector, layout, audio and video editing, photo/media libraries and digital-asset management. | GIMP, Inkscape, Krita, Scribus, Kdenlive, Shotcut, OpenShot, Audacity | Adobe After Effects (2), Adobe Premiere Elements (2), Adobe Premiere Pro (2), Google Photos (2), Microsoft Clipchamp (2), ACDSee (1), Adobe Illustrator (1), Adobe Lightroom (1) |
| **CAD, 3D & technical drawing** `office.cad` | 2D/3D computer-aided design and modelling for technical services, architecture and engineering. | FreeCAD, Blender, KiCad, CloudCompare · *unverified:* LibreCAD, QCAD | Autodesk AutoCAD (1), Autodesk Revit (1), SOLIDWORKS (1) |
| **Diagramming & mind mapping** `office.diagram` | Diagram, flowchart, architecture-model and mind-map editors. | Draw.io Desktop, Dia, Freeplane, FreeMind, PlantUML, Archi, Pencil Project | XMind (1) |

### Collaboration, files & knowledge (`collab`)

Team collaboration: integrated digital-workplace suites, file sync and share, wikis/knowledge bases, intranets, project and task management.

| Category | Definition | OSS examples (verified) | Proprietary products substituted |
|---|---|---|---|
| **Integrated digital-workplace suite** `collab.workspace` | Bundled, integrated set of workplace tools (files, mail, chat, video, office, wiki, projects) offered as one sovereign alternative to commercial cloud suites. | openDesk, NextCloud, Yunohost, eXo Platform, LaBoite, Tracim | Microsoft Teams (1) |
| **File sync, sharing & transfer** `collab.files` | Storage, synchronisation and sharing of files between staff and with externals, incl. large-file transfer. | NextCloud, Seafile, Sync-in, FileSender, LinShare, Syncthing, Fichiers, transfer.sh | Dropbox (2), Google Drive (2), Microsoft SharePoint (1), Microsoft Teams (1), SwissTransfer (1), WeTransfer (1) |
| **Wiki & knowledge management** `collab.wiki` | Wikis, documentation and knowledge bases, personal and team note-taking. | XWiki, MediaWiki, BookStack, DokuWiki, Wiki.js, YesWiki, Joplin, Logseq · *unverified:* Outline | Evernote (2), Microsoft OneNote (2), Notion (2) |
| **Intranet, forums & enterprise social network** `collab.intranet` | Internal portals, enterprise social networks, discussion forums and communities of practice. | Discourse, PHPBB, eXo Platform, uPortal, Pleio, iA·Quaive · *unverified:* HumHub | — (no source) |
| **Project & task management** `collab.projects` | Project planning, Kanban boards, issue tracking and time tracking for project teams. | OpenProject, Redmine, Taiga, Wekan, Kanboard, ProjeQtOr, ProjectLibre, GanttProject | Microsoft Project (3), Atlassian Jira (1), monday.com (1) |

### E-mail, calendar & messaging (`mail`)

Asynchronous and instant communication between staff: mail servers and clients, groupware/calendar, chat and team messaging, meeting polls.

| Category | Definition | OSS examples (verified) | Proprietary products substituted |
|---|---|---|---|
| **Mail server & groupware** `mail.groupware` | Mail transfer/storage servers, webmail and groupware (shared calendars, contacts). | Open-Xchange, BlueMind, Zimbra Core, SOGo, Roundcube, Postfix, Dovecot, Sympa | — (no source) |
| **Desktop & mobile mail client** `mail.client` | Mail/calendar clients on workstation and mobile. | Mozilla Thunderbird, K-9 Mail, Delta Chat | Microsoft Outlook (1) |
| **Instant messaging & team chat** `mail.chat` | Secure instant messaging and team chat for staff, incl. federated Matrix-based messaging. | Element, Tchap, Rocketchat, Mattermost, Delta Chat · *unverified:* Zulip | WhatsApp (2), Facebook Messenger (1), Slack (1), Threema (1), Viber (1) |
| **Meeting scheduling & polls** `mail.scheduling` | Date polls and personal booking pages for internal meetings. | Framadate (logiciel), cal.com, newdle | Calendly (1) |

### Video-conferencing, events & telephony (`conf`)

Synchronous audio/video communication: video meetings, webinars and video publishing, VoIP/IPBX and contact-centre telephony.

| Category | Definition | OSS examples (verified) | Proprietary products substituted |
|---|---|---|---|
| **Video-conferencing** `conf.video` | Real-time audio/video meetings, screen sharing and virtual classrooms. | Jitsi Meet, BigBlueButton, Galène, La Suite Meet | Microsoft Teams (2), Cisco Webex (1), Google Hangouts (1), Google Meet (1), Zoom (1) |
| **Webinars, events & video publishing** `conf.events-video` | Public webinars and online events, video hosting/streaming and event/conference management. | Peertube, Esup-Pod, OBS Studio, Pretalx, PA Webinar · *unverified:* Mobilizon | — (no source) |
| **VoIP, IPBX & contact centre** `conf.telephony` | IP telephony, softphones and call-centre software. | XiVO, Linphone, Asterisk, Wazo | — (no source) |

### Document management, records & archiving (`docs`)

Lifecycle of administrative documents and records: DMS/ECM, incoming/outgoing mail registration and capture, document generation, long-term electronic archiving.

| Category | Definition | OSS examples (verified) | Proprietary products substituted |
|---|---|---|---|
| **Document management (DMS/ECM)** `docs.dms` | Storage, classification, versioning and retrieval of administrative documents and files (GED). | Alfresco, Nuxeo, Maarch Courrier, Pastell, DocFetcher, Paperless-ngx | — (no source) |
| **Mail registration, capture & correspondence** `docs.mail-registry` | Registration of incoming/outgoing mail (courrier, registro), scanning/OCR capture and routing to services. | Maarch Courrier, MEM Courrier, Open-Capture, NAPS2, XSane, iA·Docs | — (no source) |
| **Document generation & output management** `docs.output` | Template-based generation of letters/decisions and bulk output (print, mail, digital channels). | pandoc, Typst, LaTeX · *unverified:* Carbone | Microsoft 365 / Microsoft Office (templates) (1) |
| **Electronic archiving & records preservation** `docs.archiving` | Long-term preservation (SAE/e-archiving, OAIS), archival description and access portals for records. | VITAM, asalae, Archifiltre, AtoM - Access to Memory, Archivematica, NumaHOP | — (no source) |

### E-signature & trust services (`trust`)

eIDAS trust services and their use in workflows: signature creation/validation, signature books (parapheurs), seals and timestamps, registered e-delivery.

| Category | Definition | OSS examples (verified) | Proprietary products substituted |
|---|---|---|---|
| **E-signature & signature workflow** `trust.esignature` | Creation and validation of advanced/qualified e-signatures and signature books routing documents to signatories (parapheur, portafirmas). | Iparapheur, Esup-Signature, Paraphéo, LibreSign, DSS · *unverified:* Docuseal | Docaposte (vendor services) (1), DocuSign (1) |
| **E-seal, timestamp & PKI** `trust.seal-timestamp-pki` | Electronic seals, qualified timestamps, certificate authorities and key management. | Kleopatra, GNU Privacy Guard, EJBCA | — (no source) |
| **Registered e-delivery & secure transmission** `trust.edelivery` | Registered electronic delivery and secure G2G/B2G transmission (AS4, legality-control transmission, e-Box). | DomiSMP, S²LOW, Pastell, Waarp · *unverified:* Domibus | — (no source) |

### Identity & access management (`iam`)

Authentication and authorisation of staff and citizens: IAM/SSO, directories, eID, digital identity wallets and verifiable credentials.

| Category | Definition | OSS examples (verified) | Proprietary products substituted |
|---|---|---|---|
| **IAM, SSO & identity federation** `iam.sso` | Identity and access management, single sign-on, MFA, role catalogues and identity federation for staff and services. | Keycloak, LemonLDAP::NG, Apereo CAS, Nubus, Canaille, ESUP-OTP, Authentik | — (no source) |
| **Directory services** `iam.directory` | LDAP/AD-compatible directories and directory administration. | OpenLdap, Samba, FusionDirectory, LSC-Project, FreeIPA | — (no source) |
| **eID, digital identity wallet & credentials** `iam.eid-wallet` | National eID integration, EUDI/identity wallets, verifiable credentials issuance/verification and foundational ID systems. | — · *unverified:* MOSIP, Inji, SPID, CIE | — (no source) |

### Citizen services & front office (`front`)

Channels through which residents and businesses deal with the administration: portals/one-stop shops, e-forms/online services, appointments, CRM/contact centre, surveys, notifications.

| Category | Definition | OSS examples (verified) | Proprietary products substituted |
|---|---|---|---|
| **Citizen portal, one-stop shop & app** `front.portal` | Single window / personal space where citizens and businesses find services, track requests and receive documents; government apps. | Publik, IO, iA·Citizen, Démarche Numérique · *unverified:* Signalen | — (no source) |
| **E-forms & online application services** `front.eforms` | Form builders and online procedures (OZG/EfA services, démarches) collecting applications and data from citizens/businesses. | Démarches simplifiées, Démarche Numérique, Open Formulieren, OS2forms, iA·Téléservices, Goupile | — (no source) |
| **Surveys & feedback** `front.survey` | Questionnaires, satisfaction surveys and feedback collection. | Limesurvey, Survey (questionnaire) · *unverified:* Framaforms | Google Forms (1) |
| **Appointments, booking & visitor management** `front.appointments` | Appointment booking for counters, queue management, room/resource booking and visitor registration. | cal.com, Planno | Calendly (1) |
| **CRM, contact centre & citizen requests** `front.crm` | Customer/citizen relationship management, multichannel contact handling, complaints and reports. | SuiteCRM, CiviCRM, Zammad, Corteza · *unverified:* Signalen, KISS | Salesforce (2), HubSpot (1), Microsoft Dynamics 365 (1), Zendesk (1) |
| **Citizen notifications & digital mailbox** `front.notifications` | Outbound notifications and legally valid digital delivery to citizens (digital post, app messages, SMS/e-mail notification hubs). | ComunicaPA, Notify | — (no source) |

### Payments & invoicing (`pay`)

Collection of money from citizens/businesses and e-invoicing between suppliers and the administration.

| Category | Definition | OSS examples (verified) | Proprietary products substituted |
|---|---|---|---|
| **Online payments & cash collection** `pay.epayment` | Payment gateways/PSP integration, payment notices, cash desk and receivables for fees and taxes. | — · *unverified:* pagoPA, Mojaloop | — (no source) |
| **E-invoicing & billing** `pay.einvoicing` | Issuing/receiving structured e-invoices (EN 16931, Peppol) and billing. | — · *unverified:* phase4, Oxalis, Invoice Ninja | — (no source) |

### Case management, workflow & BPM (`case`)

Back-office handling of cases (zaken, dossiers, procedimientos), workflow/BPM engines and low-code process platforms.

| Category | Definition | OSS examples (verified) | Proprietary products substituted |
|---|---|---|---|
| **Case management (zaakgericht werken)** `case.case-management` | Generic case/file handling across procedures: case registration, case-type catalogue, assignment, status and decisions. | Open Zaak, SIMEL2 e SIMEL2EVO · *unverified:* zaakafhandelcomponent | — (no source) |
| **Workflow & BPM engines** `case.bpm` | BPMN/DMN process engines, workflow automation and rule engines. | Bonita, Drools, Camunda, Apache Airflow, StackStorm, Rundeck · *unverified:* Flowable | — (no source) |
| **Low-code & no-code application platforms** `case.lowcode` | Visual builders for internal apps, databases and automations. | Grist, Corteza · *unverified:* Appsmith, Budibase, Joget, Node-RED | Airtable (1), Microsoft Access (1) |

### ERP, finance, HR & assets (`erp`)

Resource management of the administration: accounting/budget/ERP, HR/payroll/time, assets/fleet/facilities/real estate, grants.

| Category | Definition | OSS examples (verified) | Proprietary products substituted |
|---|---|---|---|
| **Accounting, budget & ERP** `erp.finance` | Public accounting, budgeting, financial reporting and integrated ERP. | Dolibarr, Odoo, Tryton, OpenFisca · *unverified:* ERPNext | — (no source) |
| **HR, payroll & time** `erp.hr` | Personnel administration, payroll, recruitment, training, rostering and time/attendance; organisation master data. | SYGEFOR (SYstème de GEstion des FORmations), OS2mo · *unverified:* OrangeHRM, Kimai | — (no source) |
| **Assets, fleet, facilities & real estate** `erp.assets` | Inventory/warehouse, fleet, facility and building management, property and lease administration, resource booking. | OS2fleetoptimiser, Snipe-IT, opendcim | — (no source) |
| **Grants & subsidies** `erp.grants` | Grant/subsidy schemes, applications and payments; donor/fundraising tools. | — | — (no source) |

### Procurement & contracts (`proc`)

Purchasing: e-procurement/e-tendering, e-marketplaces, requirements and contract management.

| Category | Definition | OSS examples (verified) | Proprietary products substituted |
|---|---|---|---|
| **E-procurement & e-tendering** `proc.eprocurement` | Publication of tenders, electronic submission, evaluation, e-marketplaces and requirements engines. | OS2kravmotor · *unverified:* Prozorro | — (no source) |
| **Contract management** `proc.contracts` | Contract register, obligations, renewals and supplier management. | — | — (no source) |

### Governance, decision-making & participation (`gov`)

Democratic and institutional processes: council/board decisions, elections, e-participation and consultation, transparency/FOI/whistleblowing, legislative drafting.

| Category | Definition | OSS examples (verified) | Proprietary products substituted |
|---|---|---|---|
| **Council, board & decision management** `gov.decisions` | Agendas, minutes, deliberations and decisions of councils/boards; legality-control submission. | webdelib, iA·Délib, idelibre, OS2dagsorden | — (no source) |
| **E-participation & consultation** `gov.participation` | Participatory budgeting, proposals, debates, public consultations and hearing portals. | Decidim, OS2agora, iA·Ideabox · *unverified:* CONSUL Democracy | — (no source) |
| **Elections & electoral rolls** `gov.elections` | Electoral roll management, polling-station staffing and election results. | openElec, openRésultat, OS2valghalla | — (no source) |
| **Transparency, FOI & whistleblowing** `gov.transparency` | Access-to-information requests, proactive publication and secure whistleblowing channels. | GlobaLeaks · *unverified:* Alaveteli | — (no source) |
| **Legislative drafting & official publication** `gov.legislation` | Drafting, consolidation and publication of legislation and regulations (Akoma Ntoso/ELI). | — · *unverified:* LEOS | — (no source) |

### Data, interoperability & open data (`data`)

Data platforms: open-data portals and catalogues, analytics/BI/statistics, data exchange and API management, base registries, ETL/data quality/metadata.

| Category | Definition | OSS examples (verified) | Proprietary products substituted |
|---|---|---|---|
| **Open-data portals & data catalogues** `data.opendata` | Publication and cataloguing of datasets (DCAT-AP), harvesting and federation. | udata, CKAN, uMap, GeoNetwork opensource · *unverified:* Piveau, DKAN | — (no source) |
| **Analytics, BI, statistics & dataviz** `data.analytics` | Dashboards, BI, statistical computing, notebooks and data visualisation. | Metabase, Apache Superset, Grafana, R, RStudio, JupyterLab, KNIME Analytics Platform, Shiny | MATLAB (3), Dataiku (1), GraphPad Prism (1), LabVIEW (1), SAS (1), Stata (1), Tableau (1) |
| **Data exchange, API management & integration** `data.exchange` | Secure data exchange between administrations (once-only), API gateways/catalogues, service buses, message brokers. | Gravitee Community Edition, WSO2 API Manager, Apache NiFi, PostgREST, Waarp · *unverified:* X-Road, Kong | IBM InfoSphere DataStage (1), Informatica (1) |
| **Base registries & master data** `data.registries` | Authoritative registers (persons, businesses, addresses, organisations) and master-data services. | OS2sofd, Mes Adresses · *unverified:* OpenCRVS | — (no source) |
| **ETL, data quality & metadata/semantics** `data.etl-quality` | Data pipelines, cleaning, quality checks, metadata management and vocabulary/thesaurus tools. | Apache Hop, OpenRefine, Apache Airflow, Apache NiFi, TemaTres, Opentheso, Apache Atlas, VisiData | IBM InfoSphere DataStage (1), Informatica (1) |

### Geographic information & spatial planning (`gis`)

Geospatial software: desktop GIS, map servers/spatial DB/web mapping, geo base registers, spatial planning and 3D/digital twins.

| Category | Definition | OSS examples (verified) | Proprietary products substituted |
|---|---|---|---|
| **Desktop GIS & field data capture** `gis.desktop` | Desktop GIS editing/analysis and mobile field data collection. | Qgis, QField, JOSM · *unverified:* gvSIG | Esri ArcGIS (1), Esri ArcGIS Server (1), GeoConcept (1) |
| **Map servers, spatial DB & web mapping** `gis.server-webmap` | OGC map/feature servers, spatial databases, web-GIS viewers and SDI catalogues. | GeoServer, PostGIS, Lizmap, geOrchestra, mviewer, uMap, MapServer, GeoNetwork opensource · *unverified:* Masterportal | — (no source) |
| **Geo base registers (addresses, cadastre, topography, utilities)** `gis.registers` | Maintenance of address, building, large-scale topography and cable/pipe registers. | Mes Adresses | — (no source) |
| **Spatial planning, 3D & digital twins** `gis.planning-3d` | Land-use planning (e.g. XPlanung), 3D city models and urban digital twins. | — · *unverified:* VC Map, Masterportal, DiPlanung | — (no source) |

### Web, content & digital presence (`web`)

Public websites and outreach: CMS/website builders, design systems, web analytics/SEO, site search, accessibility testing, social media/newsletters/signage.

| Category | Definition | OSS examples (verified) | Proprietary products substituted |
|---|---|---|---|
| **CMS & website builders** `web.cms` | Content management systems, website builders and theme kits for public websites. | Wordpress, Drupal, TYPO3, joomla!, SPIP, Wagtail, Grav, osuny · *unverified:* Plone | Squarespace (2), Webflow (2), Contentful (1) |
| **Design systems & UI kits** `web.design-system` | Government design systems, component libraries and front-end kits. | react-dsfr, Design Angular Kit, Bootstrap Italia · *unverified:* NL Design System | — (no source) |
| **Web analytics, SEO & uptime** `web.analytics` | Privacy-friendly audience measurement, SEO and public status pages. | Matomo, Cachet, Uptime Kuma, DashLord | — (no source) |
| **Search engines** `web.search` | Full-text/site search and enterprise search. | Apache Solr, Elasticsearch, OpenSearch, DocFetcher | Algolia (2), Azure AI Search (2) |
| **Accessibility testing** `web.accessibility` | Automated and assisted accessibility audits (WCAG/EN 301 549/RGAA). | Asqatasun, Tanaguru, Colour Contrast Analyser, Assistant RGAA | — (no source) |
| **Social media, newsletters & digital signage** `web.outreach` | Federated social media, mailing lists/newsletters, RSS and screens/narrowcasting. | Mastodon, Sympa, FreshRSS, OS2display · *unverified:* Mobilizon | — (no source) |

### Education, research, culture & libraries (`edu`)

Sector software for schools, universities/research, libraries and cultural heritage.

| Category | Definition | OSS examples (verified) | Proprietary products substituted |
|---|---|---|---|
| **Learning management & e-learning** `edu.lms` | LMS, MOOC platforms, authoring tools, e-portfolios and educational content. | Moodle, Chamilo, Open EDX, ILIAS, Mahara, ScenariChain, Opale, GCompris | — (no source) |
| **School administration & classroom IT** `edu.school` | Student administration, school data exchange, school transport and classroom workstation distributions. | ScoDoc, PrimTux, SambaÉdu, FUSS, Veyon · *unverified:* LliureX | Pronote (1) |
| **Research data, publications & scientific tools** `edu.research` | Research data management, repositories, reference managers and scientific computing. | Zotero, JabRef, InvenioRDM, Jupyter Notebook, Heurist, TXM, ImageJ · *unverified:* Dataverse | Sketch Engine (1), WordSmith Tools (1) |
| **Libraries, museums & cultural heritage** `edu.library-heritage` | Integrated library systems, museum collection management, digital libraries and heritage registers. | Koha, PMB, InvenioILS, CollectiveAccess, Omeka, Omeka S, NumaHOP, iA·Bibliotheca | Axiell (1), Axiell Collections (1), The Museum System (1) |

### Health & social care (`health`)

Sector software for health information systems, public health and social-care casework.

| Category | Definition | OSS examples (verified) | Proprietary products substituted |
|---|---|---|---|
| **Health information systems** `health.clinical` | EHR, hospital/lab information systems, medical imaging and health data platforms. | — · *unverified:* OpenMRS, DHIS2, GNU Health, Orthanc | — (no source) |
| **Public-health surveillance & response** `health.public-health` | Disease surveillance, outbreak management, contact tracing and public-health apps. | — · *unverified:* SORMAS, Corona-Warn-App | — (no source) |
| **Social care & welfare casework** `health.social` | Social-service casework: benefits/income support, youth care, Wmo/home care, debt counselling, employment reintegration. | Départements & Notaires | — (no source) |

### Municipal & regulatory lines of business (`lob`)

Sector software for local-government and regulatory tasks: civil registry, permits/inspection, local taxes, cemeteries, public space/environment, public safety and justice.

| Category | Definition | OSS examples (verified) | Proprietary products substituted |
|---|---|---|---|
| **Civil status & population registry** `lob.civil-registry` | Civil-status acts, population register and identity documents at municipal level. | — | — (no source) |
| **Permits, licensing, inspection & enforcement** `lob.permits` | Building/environmental permits, licences, inspections and enforcement (VTH, ADS). | openADS, openADS Services Consultés, openDébitDeBoissons, iA·Urban | — (no source) |
| **Local taxes, levies & property valuation** `lob.local-tax` | Assessment and collection of local taxes and levies, property valuation (WOZ). | OpenFisca | — (no source) |
| **Cemeteries** `lob.cemeteries` | Grave concession and cemetery management. | openCimetière | — (no source) |
| **Public space, works, waste & environment** `lob.public-space` | Public-space maintenance, technical services, waste collection, soil/environment and nature registers. | iA·Tech, GeoNature, Geotrek, GeoRivière, OS2flytjord | — (no source) |
| **Public safety, emergency & justice** `lob.safety-justice` | Crisis management, emergency services, CCTV, policing/inspection data and justice/court systems. | NATINFo, OS2-SkadesØkonomi | — (no source) |

### Smart city, IoT, mobility & energy (`smart`)

Sensor/IoT platforms, urban data platforms, mobility/transport and energy/climate tools.

| Category | Definition | OSS examples (verified) | Proprietary products substituted |
|---|---|---|---|
| **IoT & sensor platforms** `smart.iot` | LoRaWAN/IoT device management, sensor data ingestion and context brokers. | OS2iot, Chirpstack, ThingsBoard, istSOS, FROST-Server · *unverified:* FIWARE | — (no source) |
| **Urban data platforms & city apps** `smart.urban-data` | City data platforms, dashboards and municipal apps aggregating services. | URBO · *unverified:* CiviDash, Masterportal | — (no source) |
| **Mobility & transport** `smart.mobility` | Journey planning, public-transport data, parking and traffic management. | OpenTripPlanner, Digitransit journey planner | — (no source) |
| **Energy & climate** `smart.energy-climate` | Energy management, heating control, CO2 accounting and climate/solar tools. | OS2planCo2, OpenModelica · *unverified:* PVGIS | — (no source) |

### IT service & operations management (`itsm`)

Running IT: service desk/ITSM/asset inventory, monitoring/observability, backup, configuration and deployment, remote support.

| Category | Definition | OSS examples (verified) | Proprietary products substituted |
|---|---|---|---|
| **Service desk, ITSM & IT asset inventory** `itsm.servicedesk` | Helpdesk ticketing, ITIL processes, CMDB, IT asset/licence inventory and IT portfolio. | GLPI, ITSM-NG, iTop, Zammad, OCS Inventory, Netbox, phpIPAM, Mercator | Atlassian Jira (2), BMC Remedy (2) |
| **Monitoring, logging & observability** `itsm.monitoring` | Infrastructure/application monitoring, metrics, log management and alerting. | Zabbix, Centreon, Nagios, Prometheus, Grafana, Icinga, Checkmk, LibreNMS | Splunk (1) |
| **Backup & recovery** `itsm.backup` | Backup, replication and disaster recovery. | Bareos, BackupPC, restic, Duplicati, Proxmox Backup Server, FreeFileSync, Clonezilla Live | Acronis (1) |
| **Configuration, automation & software deployment** `itsm.config-deploy` | Infrastructure-as-code, configuration management, workstation software deployment and imaging. | Ansible, SaltStack, Rudder, AWX, Packer, FOG, Medulla, updatengine · *unverified:* WAPT | — (no source) |
| **Remote support & remote desktop** `itsm.remote` | Remote assistance, remote desktop gateways and terminal clients. | Apache Guacamole, RustDesk, Remmina, PuTTY, Veyon, WinSCP | MobaXterm (2), AnyDesk (1), Microsoft Remote Desktop Services (1) |

### Cybersecurity & privacy (`sec`)

Protection of systems and data: network security, anti-malware/mail filtering, SIEM/vulnerability/threat intelligence, password and secrets management, GDPR/privacy/risk compliance.

| Category | Definition | OSS examples (verified) | Proprietary products substituted |
|---|---|---|---|
| **Network security (firewall, VPN, WAF, IDS)** `sec.network` | Firewalls, VPN, web application firewalls, intrusion detection and DDoS protection. | pfSense, Opnsense, WireGuard, bunkerweb, Vulture Project, PacketFence · *unverified:* Suricata | Fortinet FortiGate (1), Stormshield (1), WatchGuard (1) |
| **Anti-malware & mail filtering** `sec.antimalware` | Antivirus scanning, anti-spam and mail gateways. | ClamAV, Proxmox Mail Gateway, AgentJ · *unverified:* Rspamd | — (no source) |
| **SIEM, vulnerability & threat intelligence** `sec.siem-vuln` | Security monitoring/SIEM, vulnerability scanning, security testing, forensics and CTI. | Wazuh, OpenCTI, OWASP ZAP, Trivy, Kali Linux, Wireshark · *unverified:* Greenbone, MISP | Splunk (1) |
| **Password & secrets management, encryption** `sec.secrets` | Password managers, secret vaults and file/disk encryption. | Bitwarden, vaultwarden, KeePass, KeePassXC, Passbolt Community Edition, VeraCrypt, Cryptomator, git-crypt | 1Password (1), Dashlane (1), Enpass (1) |
| **Privacy, GDPR, risk & compliance** `sec.privacy-compliance` | Records of processing, DPIA, consent, anonymisation, information-security risk/ISMS and business continuity. | Madis, CNIL PIA (Privacy Impact Assessment), CISO-Assistant CE, OS2compliance, ARX Data Anonymization Tool, DigiRisk, exodus-privacy (standalone), Deming | — (no source) |

### Infrastructure, cloud & end-user platform (`infra`)

Base platform: server and desktop operating systems, virtualisation/containers/cloud, storage, databases, web/application servers, browsers, network services, endpoint management.

| Category | Definition | OSS examples (verified) | Proprietary products substituted |
|---|---|---|---|
| **Server operating systems** `infra.server-os` | Linux/BSD server distributions and kernels. | Debian, Ubuntu Server Edition, Rocky Linux, AlmaLinux, Alpine Linux, openSUSE, FreeBSD, OpenBSD | Microsoft Windows (2), Apple macOS (1) |
| **Desktop OS & public-access PCs** `infra.desktop-os` | Workstation Linux distributions, desktop environments and locked-down public PCs. | Ubuntu, Linux Mint, GNOME, KDE Plasma 5, OS2borgerPC, PrimTux, FUSS, GrapheneOS · *unverified:* LliureX | Apple macOS (3), Microsoft Windows (3) |
| **Virtualisation, containers & cloud platforms** `infra.cloud` | Hypervisors, private cloud (IaaS/PaaS), container runtimes and orchestration. | Proxmox Virtual Environment, KVM, XCP-ng, OpenStack, OpenNebula Community Edition, Kubernetes, Rancher, Docker | VMware (4), Microsoft Hyper-V (3), VMware ESXi (2), VMware vSphere (2), Nutanix (1), VMware Workstation Player (1) |
| **Storage** `infra.storage` | Distributed, object and network storage. | Ceph, TrueNAS, MinIO, Phobos object store, Swift (OpenStack) | DataCore (1), Dell EMC Isilon (1), Dell EMC Unity (1), NetApp (1), Synology DSM (1) |
| **Database management systems** `infra.databases` | Relational, NoSQL, graph, vector and in-memory databases and DB tools. | PostgreSQL, MariaDB, Redis, Apache CouchDB, Cassandra, H2, DuckDB, CloudNativePG | IBM Db2 (1), Oracle Database (1) |
| **Web/application servers, proxies & load balancers** `infra.web-servers` | HTTP servers, application servers, reverse proxies, caches and load balancers. | Apache HTTP Server, Nginx, Apache Tomcat, HAProxy, Traefik Proxy, Varnish, Squid, Caddy | — (no source) |
| **Web browsers & extensions** `infra.browsers` | Browsers and privacy/security extensions for the workstation. | Mozilla Firefox (Extended Support Release), Chromium, uBlock Origin, Bitwarden Browser Extensions | Google Chrome (1) |
| **Network services & management** `infra.network` | DNS/DHCP/RADIUS, IP address management, network access control and network management. | phpIPAM, PacketFence, Netdisco, LibreNMS, OpenSSH · *unverified:* FreeRADIUS | — (no source) |
| **Endpoint & mobile device management** `infra.endpoint` | Workstation/mobile fleet management, MDM, inventory agents and imaging. | Medulla, OCS Inventory, FOG, Clonezilla Live, UniGetUi · *unverified:* WAPT | — (no source) |

### Software development & forges (`dev`)

Building software: forges/version control, CI/CD and testing, IDEs and developer tools, frameworks/languages/SDKs.

| Category | Definition | OSS examples (verified) | Proprietary products substituted |
|---|---|---|---|
| **Forges & version control** `dev.forge` | Git hosting, code review, issue tracking and package registries. | GitLab Community Edition, Gitea, Forgejo, Git, Nexus, Tuleap | GitHub (3) |
| **CI/CD, testing & code quality** `dev.cicd-testing` | Build pipelines, automated testing, conformance testing and static analysis. | Jenkins, SonarQube, Selenium IDE, Apache Jmeter, Cypress, Squash TM, Testlink, JUnit | — (no source) |
| **IDEs, editors & developer tools** `dev.tools` | IDEs, code editors, API clients and other developer utilities. | VSCodium, Eclipse IDE, Vim, neovim, GNU Emacs, Geany, Pycharm Community Edition, Spyder | Sublime Text (5), JetBrains WebStorm (4), JetBrains PyCharm Professional (2), Postman (2), JetBrains DataGrip (1) |
| **Frameworks, languages, SDKs & libraries** `dev.frameworks` | Programming languages, runtimes, web frameworks, SDKs for national platforms and reusable libraries. | Python, R, Julia, OpenJDK, NodeJS, Spring Boot, django, Symfony | Sencha Ext JS (1) |

### AI & language technologies (`ai`)

Generative-AI assistants and RAG, speech/translation/text tools, ML platforms, OCR/anonymisation/document AI.

| Category | Definition | OSS examples (verified) | Proprietary products substituted |
|---|---|---|---|
| **Generative-AI assistants & RAG** `ai.assistants` | LLM chat assistants, retrieval-augmented generation, agent frameworks and model serving for administrations. | MUCGPT, OpenGateLLM, Ollama, ChatMD · *unverified:* Albert, F13 | ChatGPT (2) |
| **Speech, translation & text tools** `ai.language` | Speech-to-text transcription, machine translation, spelling/terminology and text simplification. | aTrain, Grammalecte, Correcteur terminologique fr (FranceTerme), Subtitle Edit · *unverified:* LibreTranslate | — (no source) |
| **ML platforms & data science** `ai.ml` | Machine-learning frameworks, MLOps and model registries. | scikit-learn, PyTorch, JupyterHub · *unverified:* TensorFlow, MLflow | — (no source) |
| **OCR, anonymisation & document AI** `ai.document-ai` | OCR, classification/extraction from documents, pseudonymisation and anonymisation of texts and data. | Open-Capture, ARX Data Anonymization Tool · *unverified:* Tesseract | ABBYY FineReader (1), Tungsten Automation (Kofax) (1) |

## 5. Crosswalk to source vocabularies

Codes are verbatim. Columns: publiccode.yml (pc) · SILL / Comptoir (cdl) · GEMMA referentiecomponent · EIRA v7 ABB · GovStack BB / DPGA DPI domain · national suites and lists (openDesk, La Suite, OS2, DK, ES, BE, D-Stack, openCoDE, offentligkod). Full lists in `taxonomy.json`.

| Category | pc | SILL / cdl | GEMMA | EIRA | GovStack / DPI | National |
|---|---|---|---|---|---|---|
| `office.suite` | office, productivity-suite | Office & Productivity, generique/bureautique | Kantoorautomatiseringcomponent | AC/AS Digital Workplace |  | OS2: os2template |
| `office.online` | office, web-collaboration | generique/bureautique |  | AC/AS Digital Workplace |  | openDesk: Weboffice, Collaborative notes +1; LaSuite: Docs, Grist |
| `office.utilities` |  | Desktop Applications, generique/bureautique |  |  |  |  |
| `office.graphics` | graphic-design, design, video-editing, digital-asset-management | generique/multimedia |  |  |  |  |
| `office.cad` | cad |  | Architectuur- en ontwerpcomponent, Digitaal ontwerpencomponent |  |  |  |
| `office.diagram` | mind-mapping |  |  |  |  | openDesk: Diagram editor |
| `collab.workspace` | collaboration, web-collaboration |  | Samenwerkingscomponent | AC/AS Digital Workplace |  | openDesk: (whole openDesk suite); LaSuite: LaSuite (whole); OS2: os2fri |
| `collab.files` | collaboration, document-management |  |  |  |  | openDesk: File management; LaSuite: Fichiers, FranceTransfert; ES: Almacén – envío y recepción de ficheros de gran tamaño |
| `collab.wiki` | knowledge-management |  | Kennisbeheercomponent |  |  | openDesk: Knowledge management |
| `collab.intranet` | enterprise-social-networking, online-community |  | Intranetcomponent, Cocreatiecomponent |  |  | OS2: os2loop |
| `collab.projects` | project-management, agile-project-management, enterprise-project-management, project-collaboration +1 | Project Management & Collaboration | Projectmanagementcomponent |  |  | openDesk: Project management; offkod: projekthantering |
| `mail.groupware` | email-management | Email Clients & Servers |  | AC/AS Agenda Management, AC/AS Schedule Management |  | openDesk: Groupware; LaSuite: Messagerie; ES: Correo electrónico multidominio; D-Stack: Infrastruktur/Transport (IMAPS, SMTPS) |
| `mail.client` | email-management | Email Clients & Servers |  |  |  |  |
| `mail.chat` | instant-messaging |  |  |  |  | openDesk: Chat & collaboration; LaSuite: Tchap; offkod: kommunikation |
| `mail.scheduling` | time-management |  |  | AC/AS Schedule Management | Scheduler |  |
| `conf.video` | video-conferencing, web-conferencing |  |  |  |  | openDesk: Videoconferencing; LaSuite: Visio; ES: Reúnete – Servicio común de reuniones virtuales |
| `conf.events-video` | event-management |  |  |  |  |  |
| `conf.telephony` | voip, call-center-management |  | Callcentercomponent |  |  |  |
| `docs.dms` | document-management | outillage/ged-gestion-electronique-de-documents | Documentbeheercomponent, Documentregistratiecomponent | AS Content Management |  | ES: INSIDE · Infraestructura y Sistemas de Documentación Electrónica |
| `docs.mail-registry` | document-management, workflow-management | outillage/courrier | Scanning-en-imagingcomponent, Documentregistratiecomponent |  |  | OS2: os2korrespondance; ES: Geiser – Servicio de Registro electrónico |
| `docs.output` |  |  | Documentcreatiecomponent, Outputmanagementcomponent |  |  | OS2: os2template |
| `docs.archiving` |  | outillage/sae-archivage | Archiefbeheercomponent, Archiefregistratiecomponent, Archiefportaalcomponent | AC/AS E-Archiving, TS e-Archiving |  | ES: ARCHIVE - Archivo definitivo de expedientes y documentos; offkod: arkiv |
| `trust.esignature` | e-signature | outillage/signature | Digitale-handtekeningcomponent | AS E-Signature Creation, AS E-Signature Verification And Validation, AS E-Signature Preservation | E-Signature, Trust Infrastructure | ES: Portafirmas – Firma Electrónica del empleado público; BE: Services IT génériques / Services de signature digitale |
| `trust.seal-timestamp-pki` |  |  |  | AS E-Seal Creation, AS E-Seal Verification And Validation, AS E-Timestamp Creation +3 | Trust Infrastructure | D-Stack: Betrieb/Sicherheit |
| `trust.edelivery` | communications |  |  | AS Registered Electronic Delivery |  | DK: Filudveksling, Beskedfordeler; BE: Communication externe / e-Box |
| `iam.sso` | identity-management |  | Gebruikersbeheercomponent | AC Access Management, AS Access Management, AS Authentication +5 |  | openDesk: Portal & IAM; OS2: os2adgang, os2faktor +2; DK: Adgangsstyring for brugere, Adgangsstyring for systemer; BE: Sécurité; D-Stack: Betrieb/Sicherheit (OIDC, OAuth, Kerberos, OTP) |
| `iam.directory` |  |  |  | TS Active Directory, TS Lightweight Directory Access Protocol, TS Directory Access |  |  |
| `iam.eid-wallet` | identity-management |  |  | AC Digital Identity Wallet, AC Credential Issuer, AC Credential Verifier +4 | Identity, Wallet, Digital Identity |  |
| `front.portal` | digital-citizenship | outillage/gru-gestion-de-la-relation-usager | Mijngemeentecomponent, Producten-en-dienstencataloguscomponent, Openbare informatieportaalcomponent +1 | AC/AS Public Administration Single Window |  | ES: Acceda2 - Sede electrónica y tramitación electrónica de procedimientos, Canal 060; offkod: e-service |
| `front.eforms` | data-collection |  | E-formulieren publicatie-en-beheercomponent | AC/AS Forms Management, AS Registration | Registration | OS2: os2forms; openCoDE: Bürgerdienste |
| `front.survey` | survey, feedback-and-reviews-management |  | Klanttevredenheidcomponent, Klantfeedbackcomponent |  |  |  |
| `front.appointments` | appointment-scheduling, online-booking, visitor-management |  | Afsprakenbeheercomponent, Klantgeleidingcomponent, Baliecomponent |  | Scheduler | ES: Cita previa – Gestión de citas presenciales y virtuales |
| `front.crm` | crm, contact-management, customer-service-and-support, sales-management |  | Relatiebeheercomponent (CRM), Klachten- en meldingencomponent, Meldingen openbare ruimtecomponent +1 |  |  | offkod: crm |
| `front.notifications` | communications |  |  |  | Messaging | DK: Postkomponent; ES: NOTIFICA · Gestión de notificaciones; BE: Communication externe / e-Box |
| `pay.epayment` | payment-gateway, mobile-payment, e-commerce |  | Onlinebetalingcomponent, Kascomponent, Inningencomponent |  | Payments, Digital Payments |  |
| `pay.einvoicing` | billing-and-invoicing |  |  |  |  | DK: Økonomiintegrationer |
| `case.case-management` | workflow-management, document-management, compliance-management |  | Zaakregistratiecomponent, Generiek zaakafhandelcomponent, Zaaktypecataloguscomponent |  |  | DK: Sags- og Dokumentindeks |
| `case.bpm` | business-process-management, workflow-management |  | BPM-engine component, Bedrijfsproces beheercomponent (BPM) | AC/AS Orchestration, TS Business Process Manager | Workflow | OS2: os2autoproces |
| `case.lowcode` |  |  |  |  |  | D-Stack: Plattform/LowCode |
| `erp.finance` | accounting, budgeting, erp, financial-reporting | metiers/administration-generale-rh-finances | Financieel component, Planning en control component | AS Accounting |  | DK: Økonomiintegrationer |
| `erp.hr` | hr, payroll, employee-management, talent-management +3 |  | Personeelsinformatiecomponent, Salarisadministratie en -verwerkingcomponent, Tijdregistratiecomponent +3 |  |  | OS2: os2mo, os2sofd +1; DK: Organisationssystem; ES: Nedaes – Gestión de las nóminas de los empleados públicos, SIGP - Sistema Integrado de Gestión de Personal +1; BE: Services de support / Gestion du personnel |
| `erp.assets` | inventory-management, warehouse-management, fleet-management, facility-management +3 |  | Vastgoedexploitatiecomponent, Gemeentelijke eigendommencomponent, Accommodatiebeheercomponent +5 |  |  | OS2: os2fleetoptimiser |
| `erp.grants` | grant-management, fundraising, donor-management |  | Subsidiecomponent |  |  |  |
| `proc.eprocurement` | procurement |  | Inkoopcomponent, Bestekkencomponent |  | E-Marketplace | OS2: os2kravmotor |
| `proc.contracts` | procurement, compliance-management |  | Contractbeheercomponent |  |  |  |
| `gov.decisions` | regulations-and-directives | metiers/administration-generale-rh-finances | Bestuur- en Raadsinformatiecomponent, Bestuurlijk activiteiten bewakingcomponent |  |  | OS2: os2dagsorden |
| `gov.participation` | online-community, digital-citizenship, survey | outillage/civic-tech | Ideeëncomponent, Cocreatiecomponent |  |  | OS2: os2agora |
| `gov.elections` |  | metiers/regalien-etat-civil-cimetiere-elections-securite-publique | Verkiezingencomponent |  |  | OS2: os2valghalla |
| `gov.transparency` | whistleblowing |  | GWV - Generieke Woo-voorziening |  |  | ES: Canal de denuncias (Ley 2/2023) |
| `gov.legislation` | regulations-and-directives |  |  |  |  |  |
| `data.opendata` |  |  | Open-data-portaalcomponent | AC/AS Data Publication, AS Data Catalogue Management, AS Federated Data Catalogue Management +1 |  | OS2: os2opendatadk; D-Stack: Plattform/Daten (CKAN, Piveau, DCAT); offkod: datadelning |
| `data.analytics` | data-analytics, business-intelligence, data-visualization, predictive-analysis |  | BI-component, Data-warehousecomponent, Gegevensmagazijncomponent | AC/AS Data Analytics, AC/AS Knowledge Discovery, TS Business Intelligence +2 |  | offkod: dataanalys |
| `data.exchange` |  | API Management & Networking | Gemeentelijke servicebuscomponent, Gegevensdistributiecomponent, Notificatierouteringcomponent +1 | AC/AS Data Exchange, AC APIManagement Middleware, AC APICatalogue +5 | Information Mediator, Data Exchange | DK: Beskedfordeler, Fordelingskomponent +1; D-Stack: Plattform/Integration; offkod: integration, middleware |
| `data.registries` |  |  | Bedrijven- en instellingen-registratiecomponent, Terugmeldingen-registratiecomponent | AC/AS Data Management | Digital Registries, Foundational Registries | OS2: os2sofd, os2cprbroker +1; DK: Organisationssystem, Personoplysninger +1 |
| `data.etl-quality` |  |  | Data-laad-en-transformatiecomponent | AC/AS Data Extraction Transformation And Loading, AC/AS Data Quality, AS Metadata Management +2 |  | offkod: dataprocessering |
| `gis.desktop` | geographic-information-systems | GeoSpatial, outillage/sig-systeme-d-information-geographique | Geo-gegevens analysecomponent, Geo-gegevens inwincomponent |  | Geographic Information System (GIS) | offkod: geodata |
| `gis.server-webmap` | geographic-information-systems | GeoSpatial, outillage/sig-systeme-d-information-geographique |  |  | Geographic Information System (GIS) |  |
| `gis.registers` |  |  | BAG-beheercomponent, BGT-beheercomponent, KLIC-component |  |  |  |
| `gis.planning-3d` |  |  | WRO-component, Modelbeheercomponent |  |  | openCoDE: Smart City Anwendungen |
| `web.cms` | content-management, website-builder, blog | Content Management Systems, generique/web | Webcontentpublicatie- en beheercomponent | AS Content Management |  | BE: Services de support / CMS - Système de gestion de contenu web; offkod: cms |
| `web.design-system` | design-system, design |  |  |  |  |  |
| `web.analytics` | seo, marketing |  |  |  |  | offkod: webbanalys |
| `web.search` |  |  | Zoekmachinecomponent |  |  | offkod: search |
| `web.accessibility` |  |  |  |  |  |  |
| `web.outreach` | social-media-management, email-marketing, mobile-marketing, marketing |  | Sociale mediacomponent, Mediamonitor- en webcarecomponent, Narrowcasting component |  |  | OS2: os2display |
| `edu.lms` | learning-management-system, educational-content, gamification | E-Learning & Education |  |  |  | offkod: e-learning |
| `edu.school` |  | metiers/famille-enfance-education-scolaire | Leerlingenbeheercomponent, Leerlingenvervoercomponent |  |  | OS2: os2skoledata, os2skole +1 |
| `edu.research` |  |  |  |  |  |  |
| `edu.library-heritage` | integrated-library-system | metiers/culture-patrimoine | Monumentencomponent, Archeologiecomponent |  |  |  |
| `health.clinical` |  |  |  |  |  |  |
| `health.public-health` |  |  |  |  |  |  |
| `health.social` |  | metiers/sante-social | Wmo-component, Jeugdzorgcomponent, Inkomenscomponent +9 |  |  |  |
| `lob.civil-registry` |  | metiers/regalien-etat-civil-cimetiere-elections-securite-publique | Burgerzakencomponent, GBA-administratiecomponent |  |  | OS2: os2cprbroker |
| `lob.permits` |  | metiers/urbanisme-espace-public-environnement | Vergunning- Toezicht- Handhavingcomponent, Inspectiecomponent, Keuringcomponent +1 |  |  |  |
| `lob.local-tax` | taxes-management |  | Belastingencomponent, WOZ-beheercomponent, WOZ-taxatiecomponent +1 |  |  |  |
| `lob.cemeteries` |  | metiers/regalien-etat-civil-cimetiere-elections-securite-publique | Gravenbeheercomponent |  |  |  |
| `lob.public-space` |  | metiers/urbanisme-espace-public-environnement | BOR-component, Afvalbeheercomponent, Afvalinzamelingcomponent +3 |  |  | OS2: os2flytjord |
| `lob.safety-justice` |  |  | Crisismanagementcomponent, Cameratoezichtcomponent, Veiligheidsmanagementcomponent +5 |  |  | OS2: os2skadesokonomi |
| `smart.iot` |  |  |  |  |  | OS2: os2iot; openCoDE: Smart City Anwendungen; offkod: iot |
| `smart.urban-data` |  |  |  |  |  | openCoDE: Smart City Anwendungen, Dienstekonsolidierung |
| `smart.mobility` |  | metiers/transport | Parkeerbeheercomponent, Verkeer- en vervoerinformatiecomponent, Verkeersregelinstallatiecomponent |  |  |  |
| `smart.energy-climate` |  |  |  |  |  | OS2: os2aiheatcontrol, os2planco2 |
| `itsm.servicedesk` | it-service-management, help-desk, service-desk, it-asset-management +1 |  | Helpdeskcomponent, IT-objectencomponent, Software-licentiebeheercomponent |  |  | OS2: os2kitos |
| `itsm.monitoring` |  | Monitoring & Logging | Technische logging component, Netwerkbeheercomponent | AC/AS Observability, AS Monitoring, TS Monitoring +3 |  |  |
| `itsm.backup` | backup |  | Data-back-up-en-herstel-component | TS Backup, TS Recovery |  |  |
| `itsm.config-deploy` |  | Configuration Management | Mobile-device-managementcomponent | TS Environment Management, TS Release Management, TS Infrastructure Provisioning |  | offkod: devops |
| `itsm.remote` | remote-support |  |  | TS Remote Desktop |  |  |
| `sec.network` |  |  | Firewall component, VPN-beheercomponent, IDS-IPS-beheercomponent +1 | AS Firewall Service, TS Firewall, TS Virtual Private Network +1 |  | offkod: security, network |
| `sec.antimalware` |  |  | Anti-Malware-component, Anti-spamcomponent |  |  |  |
| `sec.siem-vuln` |  | Security & Privacy | SIEM-beheercomponent, Vulnerability-beheercomponent, Forensisch-onderzoekscomponent | TS Vulnerability Scanning, TS Source Code Analysis, AC/AS Audit |  |  |
| `sec.secrets` |  |  | Wachtwoordbeheercomponent | TS Secrets And Key Management |  |  |
| `sec.privacy-compliance` | compliance-management |  | Verwerkingenregistercomponent, Risicobeheercomponent, Bedrijfscontinuïteitsbeheercomponent +3 | AC/AS Privacy, AS Data Policy Engine | Consent | OS2: os2compliance; offkod: krav |
| `infra.server-os` |  | Operating Systems |  | TS Operating System Platform |  | offkod: operativsystem |
| `infra.desktop-os` |  | Operating Systems |  |  |  | OS2: os2borgerpc; D-Stack: Zugang/Native Apps |
| `infra.cloud` | cloud-management | Virtualization & Containers |  | TS Iaa S, TS Paa S, TS Saas +4 | Cloud Infrastructure | D-Stack: Plattform/Integration (Kubernetes, OKD, Rancher, Nomad); offkod: devops |
| `infra.storage` |  |  |  | TS Block Storage, TS File Storage, TS Distributed File System +1 |  |  |
| `infra.databases` |  | Databases |  | TS Relational Database Manager, TS No SQLDatabase Manager, TS Graph Database Manager +2 |  | D-Stack: Plattform/Daten (PostgreSQL, MariaDB, MongoDB, Cassandra, Neo4J, Milvus …); offkod: database, databas |
| `infra.web-servers` |  | Web Servers |  | TS Web Server, TS Application Server, TS Load Balancer +2 |  | D-Stack: Plattform/Integration (NGINX, Traefik, Envoy, Kong …) |
| `infra.browsers` |  | Web Browsers & Extensions |  |  |  | D-Stack: Zugang/Browser |
| `infra.network` | network-management |  | Netwerkbeheercomponent | TS Domain Name Service, TS Router, TS Gateway |  | D-Stack: Infrastruktur/Verteilung, Infrastruktur/Transport +1; offkod: network |
| `infra.endpoint` |  |  | Mobile-device-managementcomponent |  |  | ES: WorkSpace One – Gestión de puesto de trabajo |
| `dev.forge` |  | Version Control | Software-ontwikkelcomponent | TS Source Code Management, TS Artifact Repository, TS Container Registry |  | D-Stack: Betrieb/Inbetriebnahme (GitLab); offkod: utvecklingsplattform |
| `dev.cicd-testing` | test-management | Testing & CI/CD | Software-testcomponent, Software-releasecomponent | AC/AS Conformance Testing, TS Pipeline, TS Source Code Analysis |  | D-Stack: Betrieb/Inbetriebnahme |
| `dev.tools` | ide, it-development | IDEs & Text Editors, Other Development Tools |  |  |  | offkod: utvecklarverktyg |
| `dev.frameworks` | application-development, it-development | Programming Languages, Web Frameworks |  |  |  | D-Stack: Betrieb/Entwicklung; offkod: ramverk |
| `ai.assistants` |  |  |  | AC/AS Artificial Intelligence, TS AIModel Inference |  | LaSuite: Assistant IA; OS2: os2ai; D-Stack: Plattform/KI (RAGFlow, Haystack, LangGraph, MCP …); offkod: sprakmodeller, ai |
| `ai.language` | translation |  |  | AC/AS Machine Translation |  |  |
| `ai.ml` |  |  |  | TS Machine Learning, TS AIModel Training, TS AIModel Registry +1 |  | D-Stack: Plattform/KI (PyTorch, TensorFlow, MLflow, HuggingFace Transformers …); offkod: ml |
| `ai.document-ai` |  |  | Anonimiseringscomponent, AI-component | AC Data Extraction Transformation And Loading |  |  |

## 6. Top substitutions

| Proprietary product | Free software cited as equivalent (SILL / official) | Unified categories |
|---|---|---|
| Microsoft Windows | GNOME, KDE Plasma 5, Noyau Linux, PrimTux, openSUSE | `infra.desktop-os`, `infra.server-os` |
| Sublime Text | GNU Emacs, Helix, VSCodium, Vim, vi | `dev.tools` |
| Apple macOS | GNOME, KDE Plasma 5, Noyau Linux, PrimTux | `infra.desktop-os`, `infra.server-os` |
| JetBrains WebStorm | GNU Emacs, VSCodium, Vim, vi | `dev.tools` |
| VMware | OpenNebula Community Edition, OpenStack, Proxmox Virtual Environment, XCP-ng | `infra.cloud` |
| Atlassian Jira | GLPI, ITSM-NG, Mantis Bug Tracker | `collab.projects`, `itsm.servicedesk` |
| GitHub | Forgejo, GitLab Community Edition, Gitea | `dev.forge` |
| MATLAB | GNU Octave, LabPlot, Scilab | `data.analytics` |
| Microsoft Excel | Grist, LibreOffice, OptimOffice | `office.online`, `office.suite` |
| Microsoft Hyper-V | OpenNebula Community Edition, Proxmox Virtual Environment, XCP-ng | `infra.cloud` |
| Microsoft Office | Collabora Mobile, LibreOffice, OptimOffice | `office.suite` |
| Microsoft Project | OpenProject, ProjeQtOr, ProjectLibre | `collab.projects` |
| Microsoft Teams | Galène, La Suite Meet, NextCloud | `collab.files`, `collab.workspace`, `conf.video` |
| Microsoft Word | Docs, LibreOffice, OptimOffice | `office.online`, `office.suite` |
| Adobe Acrobat | Okular, Xournal++ | `office.utilities` |
| Adobe After Effects | P5.js, Processing | `office.graphics` |
| Adobe Premiere Elements | OpenShot, Shotcut | `office.graphics` |
| Adobe Premiere Pro | OpenShot, Shotcut | `office.graphics` |
| Algolia | Elasticsearch, OpenSearch | `web.search` |
| Azure AI Search | Elasticsearch, OpenSearch | `web.search` |
| BMC Remedy | GLPI, ITSM-NG | `itsm.servicedesk` |
| ChatGPT | Ollama, OpenGateLLM | `ai.assistants` |
| Dropbox | Rclone, Seafile | `collab.files` |
| Evernote | Joplin, Notesnook | `collab.wiki` |
| Google Drive | Fichiers, Rclone | `collab.files` |
| Google Photos | Immich, digiKam | `office.graphics` |
| JetBrains PyCharm Professional | Geany, Thonny | `dev.tools` |
| Microsoft Access | Grist, LibreOffice | `case.lowcode`, `office.online`, `office.suite` |
| Microsoft Clipchamp | OpenShot, Shotcut | `office.graphics` |
| Microsoft OneNote | Joplin, Notesnook | `collab.wiki` |
| Microsoft PowerPoint | LibreOffice, OptimOffice | `office.suite` |
| MobaXterm | PuTTY, Remmina | `itsm.remote` |
| Notion | Logseq, Notesnook | `collab.wiki` |
| Postman | Hoppscotch, Insomnium | `dev.tools` |
| Salesforce | CiviCRM, Corteza | `front.crm` |
| Splunk | Loki (Grafana Loki), Wazuh | `itsm.monitoring`, `sec.siem-vuln` |
| Squarespace | SPIP, joomla! | `web.cms` |
| VMware ESXi | OpenNebula Community Edition, Proxmox Virtual Environment | `infra.cloud` |
| VMware vSphere | OpenNebula Community Edition, Proxmox Virtual Environment | `infra.cloud` |
| Webflow | SPIP, joomla! | `web.cms` |

Key substitutions (proprietary ← free software that the source cites as equivalent):

- **Microsoft Office** ← Collabora Mobile, LibreOffice, OptimOffice
- **Microsoft Word** ← Docs, LibreOffice, OptimOffice
- **Microsoft Excel** ← Grist, LibreOffice, OptimOffice
- **Microsoft PowerPoint** ← LibreOffice, OptimOffice
- **Microsoft 365 / Microsoft Office (kontorpakke)** ← OS2template project page
- **Microsoft Teams** ← Galène, La Suite Meet, NextCloud
- **Microsoft SharePoint** ← Fichiers
- **Microsoft Outlook** ← Mozilla Thunderbird
- **Google Docs** ← Docs
- **Google Sheets** ← Grist
- **Google Drive** ← Fichiers, Rclone
- **Dropbox** ← Rclone, Seafile
- **WeTransfer** ← transfer.sh
- **Zoom** ← Galène
- **Cisco Webex** ← La Suite Meet
- **Google Meet** ← La Suite Meet
- **Slack** ← Element
- **WhatsApp** ← Delta Chat, Element
- **Esri ArcGIS** ← Qgis
- **VMware vSphere** ← OpenNebula Community Edition, Proxmox Virtual Environment
- **Microsoft Hyper-V** ← OpenNebula Community Edition, Proxmox Virtual Environment, XCP-ng
- **Oracle Database** ← PostgreSQL
- **IBM Db2** ← PostgreSQL
- **Microsoft Windows** ← GNOME, KDE Plasma 5, Noyau Linux, PrimTux, openSUSE
- **SAS** ← R
- **Stata** ← R
- **Tableau** ← Metabase
- **Salesforce** ← CiviCRM, Corteza
- **DocuSign** ← Esup-Signature
- **GitHub** ← Forgejo, GitLab Community Edition, Gitea
- **Atlassian Jira** ← GLPI, ITSM-NG, Mantis Bug Tracker
- **ChatGPT** ← Ollama, OpenGateLLM
- **Google Forms** ← Limesurvey
- **Calendly** ← cal.com
- **Splunk** ← Loki (Grafana Loki), Wazuh
- **Fortinet FortiGate** ← pfSense

Categories with **no sourced substitute** are where the next pass needs other evidence (procurement notices, migration reports, official comparisons): see §10.

## 7. Catalogue counts

- **developers_italia**: 613 entries, 15 unclassified; top categories: `data.analytics` 167, `front.eforms` 112, `docs.dms` 88, `web.cms` 76, `front.portal` 59, `dev.frameworks` 57, `collab.workspace` 56, `erp.finance` 51, `case.bpm` 48, `front.notifications` 44, `front.crm` 32, `office.suite` 30.
- **opencode_softwareverzeichnis**: 369 entries, 6 unclassified; top categories: `data.analytics` 110, `front.eforms` 76, `collab.workspace` 64, `dev.frameworks` 51, `front.notifications` 36, `web.cms` 33, `docs.dms` 29, `front.portal` 28, `collab.wiki` 27, `itsm.servicedesk` 18, `collab.projects` 16, `erp.assets` 16.
- **openCoDE directory filter** (server-side, all 450 entries; facet hits): top categories: `data.analytics` 172, `front.eforms` 89, `collab.workspace` 82, `dev.frameworks` 62, `web.cms` 56, `collab.projects` 44, `front.notifications` 42, `docs.dms` 41, `erp.assets` 41, `collab.wiki` 37, `front.portal` 34, `itsm.servicedesk` 27.
- **opencatalogi_nl**: 1611 entries, 1295 unclassified; top categories: `collab.workspace` 48, `web.cms` 32, `data.analytics` 24, `dev.frameworks` 23, `front.eforms` 23, `office.suite` 19, `front.notifications` 15, `docs.dms` 14, `collab.projects` 11, `front.portal` 10, `front.crm` 10, `itsm.servicedesk` 9.
- **EU OSS Catalogue**: 1286 solutions; top category facets: `data.analytics` 425, `front.eforms` 217, `collab.workspace` 210, `web.cms` 171, `docs.dms` 152, `front.notifications` 129, `dev.frameworks` 124, `collab.projects` 122, `front.portal` 103, `erp.finance` 91, `collab.wiki` 86, `front.crm` 81. Source catalogues: BE - City of Ghent 1, BE - Open Code Belgium 8, CY - Dept. of IT Services 1, DE - Open Code 572, EU - Code Europa EU 29, FI - Avoinkoodi.fi 1, FR - Awesome CodeGouvFr 14, IE - OGCIO Building Blocks 2, IT - Developers Italia 588, NL - Developer Overheid 7, PT - ARTE 1, SE - Offentligkod.se 29, Other 35. Unmapped facet values: 12.
- **sill**: 615 entries, 38 unclassified; top categories: `dev.tools` 35, `office.graphics` 31, `dev.frameworks` 25, `dev.cicd-testing` 22, `collab.projects` 19, `infra.cloud` 19, `itsm.monitoring` 18, `infra.databases` 16, `web.cms` 16, `data.exchange` 15, `office.utilities` 14, `data.analytics` 14.
- **Comptoir du Libre**: 816 software; listings per cartography category: bureautique 213, developpement 151, infrastructure 259, multimedia 91, web 195, administration-generale-rh-finances 234, culture-patrimoine 130, famille-enfance-education-scolaire 124, regalien-etat-civil-cimetiere-elections-securite-publique 111, sante-social 101, sport 86, transport 78, urbanisme-espace-public-environnement 115, vie-economique 88, civic-tech 93, courrier 50, ged-gestion-electronique-de-documents 66, gru-gestion-de-la-relation-usager 46, sae-archivage 26, sig-systeme-d-information-geographique 44, signature 24.
- **offentligkod**: 166 entries, 16 unclassified; top categories: `data.exchange` 12, `front.portal` 9, `data.opendata` 7, `web.cms` 7, `dev.frameworks` 7, `docs.archiving` 7, `infra.network` 7, `ai.assistants` 7, `data.etl-quality` 6, `dev.tools` 4, `dev.forge` 3, `infra.databases` 2.

- **openCoDE directory, server-side filter per publiccode.yml category** (`?categories=categories-<code>`, all 450 entries): `data-visualization` 93, `data-collection` 89, `geographic-information-systems` 69, `collaboration` 66, `application-development` 62, `data-analytics` 58, `it-security` 49, `communications` 42, `document-management` 41, `content-management` 38, `knowledge-management` 37, `digital-citizenship` 34, `workflow-management` 28, `it-development` 27, `identity-management` 18, `digital-asset-management` 16, `office` 16, `resource-management` 16, `web-collaboration` 16, `event-management` 15; 13 of 103 codes have zero entries.

Publishers/maintainers per category (organisation level) are in `catalogue-counts.json → publishers_by_category` (Developers Italia publishers, openCoDE groups, SILL organisations with a referent, offentligkod user organisations). Examples:

- `office.suite` — developers italia publishers: Regione Basilicata (6), Regione Piemonte (6), Istituto Superiore per la Protezione e la Ricerca Ambientale (2), PagoPA S.p.A. (2), Unione Montana del Catria e Nerone (1) · opencode groups: it.nrw (6), ovgrlp (3), landeshauptstadt-muenchen (2), wechange-eg (2) · sill referent organisations: MI (5), MEN (3), MESR (3), CNRS (2), MTE (2)
- `collab.workspace` — developers italia publishers: UNIVERSITA' DELLA CALABRIA (6), Regione Puglia (4), Regione del Veneto (4), Citta' Metropolitana di Venezia (3), Regione Lombardia (3) · opencode groups: it.nrw (6), fitko (5), bwi (5), sh (3), ovgrlp (3) · sill referent organisations: MEN (2), MESR (1), PREF (1), CNRS (1), Eurométropole de Strasbourg (1)
- `conf.video` — developers italia publishers: Regione Puglia (3), Regione Lombardia (2) · opencode groups: it.nrw (4), opentalk (2), gonicus (1), THM-Health (1) · sill referent organisations: DINUM (2), CNRS (1), Eurométropole de Strasbourg (1), DGA-Ta (1), MEN (1)
- `docs.dms` — developers italia publishers: Regione Piemonte (11), Agenzia delle Entrate - Riscossione (5), Comune di Bari (4), Regione Campania (4), Azienda Zero (3) · opencode groups: kosmos (6), sh (3), cern (2), kompetenzteam-datenschutz-it-planungsrat (1), samarbeid (1) · sill referent organisations: DGDDI (1), POLICE NATIONALE (1), SGAMI SUD OUEST (1)
- `front.portal` — developers italia publishers: Consorzio per il sistema informativo CSI-Piemonte (7), Presidenza del Consiglio dei Ministri (5), PagoPA S.p.A. (5), Comune di Trento (4), Regione Puglia (3) · opencode groups: fitko (6), bad-belzig (1), openculturas (1), vivodepot (1), stadt-jena (1) · sill referent organisations: MEN (1), Toulouse Métropole (1) · offentligkod user organisations: Göteborgs kommun (5), Sunet (2), Umeå kommun (1), Botkyrka kommun (1), Helsingborgs kommun (1)
- `front.eforms` — developers italia publishers: Regione Emilia-Romagna (22), Istituto Nazionale di Geofisica e Vulcanologia - INGV (11), Regione Piemonte (7), Regione Puglia (5), Presidenza del Consiglio dei Ministri (5) · opencode groups: smart-city-olpe (16), smart-city-arnsberg (6), bad-belzig (4), fitko (4), stadt-konstanz (3) · sill referent organisations: DINUM (1), Ministère de la Santé et de la Prévention (1)
- `data.analytics` — developers italia publishers: Regione Emilia-Romagna (20), Agent Engineering Studio (16), Istituto Nazionale di Geofisica e Vulcanologia - INGV (14), Regione Piemonte (12), Agenzia Regionale per la Prevenzione, l'Ambiente e l'Energia dell'Emilia Romagna (10) · opencode groups: smart-city-arnsberg (6), uba-ki-lab (6), smart-city-olpe (6), sh (5), fitko (5) · sill referent organisations: MESR (4), DINUM (2), SGCD 01 (1), MA (1), CISR (1) · offentligkod user organisations: Statskontorets datalabb (2)
- `domain:gis` — developers italia publishers: Agent Engineering Studio (10), Regione Piemonte (6), Agenzia per L'Italia Digitale (5), Citta' Metropolitana di Venezia (4), Comune di Bari (3) · opencode groups: smart-city-arnsberg (6), connected-urban-twins (5), kreis-viersen (3), sh (3), xleitstelle (2) · sill referent organisations: AFB (2), MI (2), MC (1), MS (1), Commune de Vandœuvre-lès-Nancy (1) · offentligkod user organisations: Sundsvalls kommun (3), Sveriges meteorologiska och hydrologiska institut (3), LFV (1), Gotland kommun (1), Region Gotland (1)
- `web.cms` — developers italia publishers: UNIVERSITA' DELLA CALABRIA (12), Regione Emilia-Romagna (11), Regione Puglia (5), Comune di Trento (4), Agenzia Regionale per la Prevenzione, l'Ambiente e l'Energia dell'Emilia Romagna (3) · opencode groups: smarte.land.regionen (3), bad-belzig (2), stadt-detmold (2), sgemlichheim (2), smart-city-ulm (2) · sill referent organisations: DINUM (2), MTE (2), DGFIP (1), DGDDI (1), MEAE (1) · offentligkod user organisations: Alingsås kommun (2), Eslövs kommun (2), Helsingborgs kommun (2), Digg (2), Region Västra Götaland (1)
- `pay.epayment` — developers italia publishers: Regione Puglia (3), Regione Piemonte (3), Comune di Genova (2), Consorzio Informatica e Territorio S.P.A. (1), Scuola Normale Superiore (1) · opencode groups: disy (1), chameleon-system (1)
- `erp.finance` — developers italia publishers: Regione Piemonte (24), Consorzio per il sistema informativo CSI-Piemonte (3), Innovapuglia Spa (2), Regione Basilicata (2), Comune di Milano (2) · opencode groups: bmi (1), sh (1), disy (1), thlv (1), smarte.land.regionen (1) · sill referent organisations: PREF (1), Instituts Nationaux Polytechniques (INP) (1)
- `trust.esignature` — developers italia publishers: Regione Puglia (3), Regione Emilia-Romagna (2), Regione Basilicata (1), Azienda USL di Bologna (1), Comune di Mesagne (1) · opencode groups: zki.de (1) · sill referent organisations: ADEME (1), Département de la Vendée (1), Université Le Havre Normandie (1), MESR (1), Université de Rouen (1)

## 8. Offers schema and first fill

One JSON object per organisation in `offers.jsonl`:

```json
{"entity_name": "…", "entity_ids": ["ids in mapping/data/*.jsonl, if matched"], "entity_kinds": ["…"], "country": "XX",
 "offers": [{"category": "<taxonomy category id>", "role": "maintains|develops|deploys/hosts|operates-as-service|distributes|promotes|procures-framework",
             "product": "…", "evidence_url": "…", "source": "how the role was derived", "date": "YYYY-MM-DD", "confidence": "high|medium|low", "note": "optional"}]}
```

`source` holds a short code; the legend (full derivation rule per code) is in `taxonomy.json → offers_source_legend`.

Role rules used in this pass: Developers Italia publisher → `maintains` when `maintenance.type: internal`, otherwise `develops` (owner/commissioner); publiccode.yml contractor (organisation names only) → `maintains`; SILL organisation with a declared referent → `deploys/hosts` (medium); SILL public instance or legacy `services` entry → `operates-as-service`; openCoDE top-level GitLab namespace → `develops` (medium; group status inferred from the namespace name because the GitLab groups API and web UI were throttled/bot-checked; 35 user-like namespaces such as `OC000…` ids and personal names excluded); offentligkod 'Används av' → `deploys/hosts`; OS2 → `maintains` its products; ZenDiS → `develops` openDesk and `distributes` its components; govdigital → `procures-framework` (openDesk SaaS on the Marktplatz); DINUM → `operates-as-service` La Suite; Dimpact → `distributes` PodiumD modules; iMio → `operates-as-service` its apps (medium); AEAD → `operates-as-service` Kit Subsecretaría shared services (open-source status not stated).

Filled: **625 organisations, 3315 offers**; 66 organisations matched to existing mapping records. By source: SILL referent organisation 169, openCoDE group 113, offentligkod user organisation 100, publisher (Developers Italia) 97, SILL instance operator 86, contractor (publiccode.yml maintenance.contractors) 60, SILL service operator (legacy export) 47, intercommunal (in-house) of Walloon local authorities 1, federal in-house company 1, cooperative of public IT service providers 1, municipal IT company 1, public-sector open-source community (association) 1, national digital agency 1, national digital directorate 1, cooperative association of municipalities 1. By role: develops 1147, deploys/hosts 998, maintains 863, operates-as-service 292, distributes 14, procures-framework 1.

Not filled yet (next pass): associations and consortia without catalogue data (Déclic members beyond SILL, Assinter members, VNG Realisatie, Komm.ONE, Dataport, AKDB, Smals, Digitaal Vlaanderen, KOMBIT's own portfolio, Kuntaliitto, Sambruk, Inera…), and `promotes` roles (OSOR, Foundation for Public Code, APELL, CNLL, OW2), which need reading their pages against the taxonomy.

## 9. Conflicts between vocabularies

- publiccode.yml `communications`: Used both for citizen notifications (ComunicaPA) and for e-delivery/G2G messaging (DomiSMP) and internal communication tools.
- publiccode.yml `data-collection`: Used for e-forms/online services, but also for sensor/IoT ingestion, data-collection APIs and surveys.
- publiccode.yml `collaboration`: Generic: covers suites, file sharing, chat and co-editing; mapped to collab.workspace at domain level.
- publiccode.yml `web-collaboration`: Overlaps online office co-editing and workspace suites.
- publiccode.yml `help-desk`: IT help desk vs citizen help desk (front.crm).
- publiccode.yml `design`: Graphic design vs UI/design systems.
- publiccode.yml `online-community`: Intranet communities vs public e-participation.
- publiccode.yml `geographic-information-systems`: Single code for desktop GIS, map servers, web viewers and geo registers.
- publiccode.yml `identity-management`: Single code for staff IAM/SSO and citizen eID/wallets.
- publiccode.yml `workflow-management`: Generic workflow engines vs case management vs mail registry.
- publiccode.yml `regulations-and-directives`: Legislative drafting vs council decision management vs compliance.
- publiccode.yml `time-management`: Staff time/attendance vs meeting scheduling.
- publiccode.yml `it-development`: Developer tools vs libraries/frameworks.
- publiccode.yml `document-management`: DMS vs file sharing vs mail registry vs case files.
- **Granularity**: GEMMA has 164 municipal components (e.g. separate Zaakregistratie-, Zaaktypecatalogus- and Generiek zaakafhandelcomponent), publiccode.yml has none for case management, civil registry, permits, elections or local taxes; Comptoir groups the same space into 9 broad 'métiers'. Sector domains (`lob`, `health`, `edu`) therefore rest on GEMMA and Comptoir, not on publiccode.yml.
- **Architecture vs product**: EIRA and GovStack describe building blocks (Identity, Payments, Information Mediator, Registration, Workflow…), not end-user products; EIRA's 'Digital Workplace' covers the whole office/collaboration space that SILL, openDesk and La Suite split into 10+ products. GovStack 'Messaging' means notifications to citizens, while openDesk/SILL 'chat' means staff instant messaging (mapped to `front.notifications` vs `mail.chat`).
- **Technology vs function**: the Deutschland-Stack Landkarte classifies standards and technologies (protocols, languages, databases, AI frameworks) in layers Zugang/Plattform/Betrieb/Infrastruktur; it maps only to `infra`, `dev`, `data.exchange`, `case.lowcode` and `ai`, never to business functions.
- **Type vs function**: ADMS-AP's `dct:type` points to EIRA and `dcat:theme` to the EU data-theme table (sector), so no ADMS-AP field carries a functional software category; the DPG registry classifies by DPG type and SDG only (its `sectors` field is empty).
- **SILL**: SILL categories are developer-oriented (Testing & CI/CD, Web Frameworks…) and fill only 231 of 615 entries; the business categories of the French ecosystem live in the Comptoir cartography instead. SILL `isLibreSoftware` is wrong for several items (QGIS, BigBlueButton, SOGo flagged non-free), and `similarExternalSoftwares` mixes unrelated products (e.g. Esri, Stata and SAS listed as similar to LibreOffice).
- **openCoDE**: the directory exposes only 3 own categories (Bürgerdienste 4, Smart City 22, Dienstekonsolidierung 2 of 450) but its filter also accepts every publiccode.yml code; the 'Empfohlene Kategorien' (Content-Management, Anwendung, Kommunikation) are not in either list.
- **EU OSS Catalogue**: harvests free-text category values (e.g. `IAM`, `Single Sign-On`, `artificial-intelligence`, `smart-city`, `communication` vs `communications`), 56 values outside the publiccode.yml list; mapped in `mappings.eu_oss_nonstandard_values`.
- **Missing codes in publiccode.yml** that several sources need: artificial intelligence (EIRA, D-Stack, OS2, offentligkod, EU OSS free values), IoT/smart city (openCoDE, EU OSS free values), accessibility testing, archiving/records preservation, data exchange/API management, case management, open-data portal, e-delivery, eID/wallet. Candidates for a proposal to the publiccode.yml maintainers.

## 10. Gaps

- 75 example names could not be verified in any fetched catalogue (`examples_unverified`), concentrated in health, mobility, payments/e-invoicing, eID/wallets, low-code and legislation: these domains are thinly covered by the national catalogues read.
- No sourced proprietary substitute for: `collab.intranet`, `mail.groupware`, `conf.events-video`, `conf.telephony`, `docs.dms`, `docs.mail-registry`, `docs.archiving`, `trust.seal-timestamp-pki`, `trust.edelivery`, `iam.sso`, `iam.directory`, `iam.eid-wallet`, `front.portal`, `front.eforms`, `front.notifications`, `pay.epayment`, `pay.einvoicing`, `case.case-management`, `case.bpm`, `erp.finance`, `erp.hr`, `erp.assets`, `erp.grants`, `proc.eprocurement`, `proc.contracts`, `gov.decisions`, `gov.participation`, `gov.elections`, `gov.transparency`, `gov.legislation`, `data.opendata`, `data.registries`, `gis.server-webmap`, `gis.registers`, `gis.planning-3d`, `web.design-system`, `web.analytics`, `web.accessibility`, `web.outreach`, `edu.lms`, `health.clinical`, `health.public-health`, `health.social`, `lob.civil-registry`, `lob.permits`, `lob.local-tax`, `lob.cemeteries`, `lob.public-space`, `lob.safety-justice`, `smart.iot`, `smart.urban-data`, `smart.mobility`, `smart.energy-climate`, `itsm.config-deploy`, `sec.antimalware`, `sec.privacy-compliance`, `infra.web-servers`, `infra.network`, `infra.endpoint`, `dev.cicd-testing`, `ai.language`, `ai.ml`.
- Not read: https://www.softwarecatalogus.nl/ (HTTP 403 from datacenter IP (also /api/)); https://componentencatalogus.commonground.nl/ (no response (connection failed, curl 000)); https://componentencatalogus.commonground.nl/api/components (no response (connection failed, curl 000)); https://administracionelectronica.gob.es/soluciones-ctt/listado-de-todas-las-soluciones/soluciones-por-area-funcional (solution list rendered client-side (only navigation in HTML)); https://administracionelectronica.gob.es/soluciones-ctt/listado-de-todas-las-soluciones/soluciones-por-area-tecnica (solution list rendered client-side (only navigation in HTML)); https://git.egov.bg/api/v4/topics (HTTP 403); https://api.digitalpublicgoods.net/dpgs (no response (curl 000)); https://metais.slovensko.sk/ (JavaScript application shell only (1.2 KB HTML), no data without a browser); https://joinup.ec.europa.eu/svn/eia/taxonomy/EIRA_SKOS.rdf (HTTP 301 (legacy Joinup SVN URL still referenced by ADMS-AP 2.01 dct:type)); https://www.zendis.de/opendesk (HTTP 404); https://gitlab.opencode.de/bmi/opendesk/deployment/opendesk/-/raw/main/README.md (web raw URL returned an HTML page (bot check) instead of the file); https://gitlab.opencode.de/api/v4/projects (HTTP 429 (unauthenticated API throttle, 60 requests per period) while reading publiccode.yml of openCoDE directory entries); https://gitlab.opencode.de/api/v4/groups?top_level_only=true (HTTP 429 (throttle_unauthenticated_api, ratelimit-observed above 2,000 in the window, shared egress)); https://avoinkoodi.fi/ (readable, but lists are by government level (valtionhallinto, kunnat, opetusala) without functional categories).
- Not attempted in this pass: Danish/Finnish municipal application catalogues beyond KOMBIT infrastructure and OS2, Polish/Czech/Slovak registers beyond topic lists, FIT-Store/Marktplatz service categories, Joinup solution 'type' facets.
- Counts for SILL rely partly on keyword rules (documented in the build) and for Comptoir on user-declared usage areas; both are indicative.

## 11. Reproduce

Re-fetch the URLs recorded in each `sources/*.json` (`source_url`), map entries with `taxonomy.json → mappings`, and recompute. Paths and rules are deterministic except the SILL keyword rules and the curated proprietary list, which are editorial and listed in this document's method. Run `python3 mapping/build_access_index.py` after editing `unreadable.json`.
