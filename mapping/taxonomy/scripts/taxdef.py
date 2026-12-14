# Unified taxonomy definition (editorial layer). Codes in the crosswalk fields are copied
# verbatim from the fetched vocabularies in mapping/taxonomy/sources/.
# Keys: pc = publiccode.yml categories (v0.8.0); sill = SILL API 'categories';
# cdl = Comptoir du Libre cartographie slug; gemma = GEMMA referentiecomponent (VNG GEMMA-Archi-repository);
# eira = EIRA v7.0.0 ABB (AC = ApplicationComponent, AS = ApplicationService, TS = TechnologyService, N = Node);
# govstack = GovStack BB (spec 26Q1.3); dstack = Deutschland-Stack Tech-Stack Landkarte layer/subcategory;
# opendesk = openDesk README 'Function'; lasuite = La Suite numérique product; os2 = OS2 product slug;
# dk = Digitaliseringskataloget infrastrukturløsning; es = PAe 'Kit Subsecretaría' shared service;
# bereuse = ICT ReUse (BE) catalogue area; dpi = DPGA 'DPGs for DPI' domain; offkod = offentligkod.se keyword;
# opencode = openCoDE Softwareverzeichnis category; theme = EU data-theme (ADMS-AP dcat:theme).
# examples = product names (verified against fetched catalogues by build script).

DOMAINS = [
 ("office", "Office, productivity & desktop tools", "Personal productivity software used by every civil servant: office suites, online co-editing, desktop utilities, graphics/CAD."),
 ("collab", "Collaboration, files & knowledge", "Team collaboration: integrated digital-workplace suites, file sync and share, wikis/knowledge bases, intranets, project and task management."),
 ("mail", "E-mail, calendar & messaging", "Asynchronous and instant communication between staff: mail servers and clients, groupware/calendar, chat and team messaging, meeting polls."),
 ("conf", "Video-conferencing, events & telephony", "Synchronous audio/video communication: video meetings, webinars and video publishing, VoIP/IPBX and contact-centre telephony."),
 ("docs", "Document management, records & archiving", "Lifecycle of administrative documents and records: DMS/ECM, incoming/outgoing mail registration and capture, document generation, long-term electronic archiving."),
 ("trust", "E-signature & trust services", "eIDAS trust services and their use in workflows: signature creation/validation, signature books (parapheurs), seals and timestamps, registered e-delivery."),
 ("iam", "Identity & access management", "Authentication and authorisation of staff and citizens: IAM/SSO, directories, eID, digital identity wallets and verifiable credentials."),
 ("front", "Citizen services & front office", "Channels through which residents and businesses deal with the administration: portals/one-stop shops, e-forms/online services, appointments, CRM/contact centre, surveys, notifications."),
 ("pay", "Payments & invoicing", "Collection of money from citizens/businesses and e-invoicing between suppliers and the administration."),
 ("case", "Case management, workflow & BPM", "Back-office handling of cases (zaken, dossiers, procedimientos), workflow/BPM engines and low-code process platforms."),
 ("erp", "ERP, finance, HR & assets", "Resource management of the administration: accounting/budget/ERP, HR/payroll/time, assets/fleet/facilities/real estate, grants."),
 ("proc", "Procurement & contracts", "Purchasing: e-procurement/e-tendering, e-marketplaces, requirements and contract management."),
 ("gov", "Governance, decision-making & participation", "Democratic and institutional processes: council/board decisions, elections, e-participation and consultation, transparency/FOI/whistleblowing, legislative drafting."),
 ("data", "Data, interoperability & open data", "Data platforms: open-data portals and catalogues, analytics/BI/statistics, data exchange and API management, base registries, ETL/data quality/metadata."),
 ("gis", "Geographic information & spatial planning", "Geospatial software: desktop GIS, map servers/spatial DB/web mapping, geo base registers, spatial planning and 3D/digital twins."),
 ("web", "Web, content & digital presence", "Public websites and outreach: CMS/website builders, design systems, web analytics/SEO, site search, accessibility testing, social media/newsletters/signage."),
 ("edu", "Education, research, culture & libraries", "Sector software for schools, universities/research, libraries and cultural heritage."),
 ("health", "Health & social care", "Sector software for health information systems, public health and social-care casework."),
 ("lob", "Municipal & regulatory lines of business", "Sector software for local-government and regulatory tasks: civil registry, permits/inspection, local taxes, cemeteries, public space/environment, public safety and justice."),
 ("smart", "Smart city, IoT, mobility & energy", "Sensor/IoT platforms, urban data platforms, mobility/transport and energy/climate tools."),
 ("itsm", "IT service & operations management", "Running IT: service desk/ITSM/asset inventory, monitoring/observability, backup, configuration and deployment, remote support."),
 ("sec", "Cybersecurity & privacy", "Protection of systems and data: network security, anti-malware/mail filtering, SIEM/vulnerability/threat intelligence, password and secrets management, GDPR/privacy/risk compliance."),
 ("infra", "Infrastructure, cloud & end-user platform", "Base platform: server and desktop operating systems, virtualisation/containers/cloud, storage, databases, web/application servers, browsers, network services, endpoint management."),
 ("dev", "Software development & forges", "Building software: forges/version control, CI/CD and testing, IDEs and developer tools, frameworks/languages/SDKs."),
 ("ai", "AI & language technologies", "Generative-AI assistants and RAG, speech/translation/text tools, ML platforms, OCR/anonymisation/document AI."),
]

C = []  # categories
def cat(id, label, definition, **kw):
    C.append(dict(id=id, label=label, definition=definition, **kw))

# ---------------- office
cat("office.suite", "Office suite (desktop)", "Word processor, spreadsheet and presentation software installed on the workstation, ODF-native.",
    pc=["office", "productivity-suite"], sill=["Office & Productivity"], cdl=["generique/bureautique"], gemma=["Kantoorautomatiseringcomponent"],
    eira=["AC/AS Digital Workplace"], os2=["os2template"], theme=[],
    examples=["LibreOffice", "Scribus", "OpenDocument Reader", "Collabora Mobile"])
cat("office.online", "Online office & collaborative editing", "Browser-based co-editing of office documents, notes and spreadsheets, usually embedded in a file-sharing or workplace suite.",
    pc=["office", "web-collaboration"], cdl=["generique/bureautique"], opendesk=["Weboffice", "Collaborative notes", "Diagram editor"], lasuite=["Docs", "Grist"],
    eira=["AC/AS Digital Workplace"],
    examples=["Collabora Online", "LibreOffice (Collabora) online", "ONLYOFFICE Docs", "CryptPad", "Hedgedoc", "Docs", "Grist", "Etherpad"])
cat("office.utilities", "Desktop utilities (PDF, archives, editors, accessibility)", "Small workstation tools: PDF viewers/editors, file archivers, plain-text editors, screen readers, screenshot and file-transfer clients.",
    sill=["Desktop Applications"], cdl=["generique/bureautique"],
    examples=["7zip", "PDFSam Basic", "SumatraPDF", "PDF Arranger", "Notepad++", "NVDA", "GreenShot", "Filezilla", "Okular"])
cat("office.graphics", "Graphics, multimedia & digital assets", "Image, vector, layout, audio and video editing, photo/media libraries and digital-asset management.",
    pc=["graphic-design", "design", "video-editing", "digital-asset-management"], cdl=["generique/multimedia"],
    examples=["GIMP", "Inkscape", "Krita", "Scribus", "Kdenlive", "Shotcut", "OpenShot", "Audacity", "OBS Studio", "VLC", "digiKam", "Piwigo", "Immich", "Penpot"])
cat("office.cad", "CAD, 3D & technical drawing", "2D/3D computer-aided design and modelling for technical services, architecture and engineering.",
    pc=["cad"], gemma=["Architectuur- en ontwerpcomponent", "Digitaal ontwerpencomponent"],
    examples=["FreeCAD", "Blender", "KiCad", "CloudCompare", "LibreCAD", "QCAD"])
cat("office.diagram", "Diagramming & mind mapping", "Diagram, flowchart, architecture-model and mind-map editors.",
    pc=["mind-mapping"], opendesk=["Diagram editor"],
    examples=["Draw.io Desktop", "Dia", "Freeplane", "FreeMind", "PlantUML", "Archi", "Pencil Project"])

# ---------------- collab
cat("collab.workspace", "Integrated digital-workplace suite", "Bundled, integrated set of workplace tools (files, mail, chat, video, office, wiki, projects) offered as one sovereign alternative to commercial cloud suites.",
    pc=["collaboration", "web-collaboration"], opendesk=["(whole openDesk suite)"], lasuite=["LaSuite (whole)"], os2=["os2fri"],
    eira=["AC/AS Digital Workplace"], gemma=["Samenwerkingscomponent"],
    examples=["openDesk", "NextCloud", "Yunohost", "eXo Platform", "LaBoite", "Tracim"])
cat("collab.files", "File sync, sharing & transfer", "Storage, synchronisation and sharing of files between staff and with externals, incl. large-file transfer.",
    pc=["collaboration", "document-management"], opendesk=["File management"], lasuite=["Fichiers", "FranceTransfert"], es=["Almacén – envío y recepción de ficheros de gran tamaño"],
    examples=["NextCloud", "Seafile", "Sync-in", "FileSender", "LinShare", "Syncthing", "Fichiers", "transfer.sh", "Cryptomator", "Rclone"])
cat("collab.wiki", "Wiki & knowledge management", "Wikis, documentation and knowledge bases, personal and team note-taking.",
    pc=["knowledge-management"], opendesk=["Knowledge management"], gemma=["Kennisbeheercomponent"],
    examples=["XWiki", "MediaWiki", "BookStack", "DokuWiki", "Wiki.js", "YesWiki", "Joplin", "Logseq", "Zim", "MkDocs", "Outline"])
cat("collab.intranet", "Intranet, forums & enterprise social network", "Internal portals, enterprise social networks, discussion forums and communities of practice.",
    pc=["enterprise-social-networking", "online-community"], gemma=["Intranetcomponent", "Cocreatiecomponent"], os2=["os2loop"],
    examples=["Discourse", "PHPBB", "eXo Platform", "uPortal", "Pleio", "HumHub", "iA·Quaive"])
cat("collab.projects", "Project & task management", "Project planning, Kanban boards, issue tracking and time tracking for project teams.",
    pc=["project-management", "agile-project-management", "enterprise-project-management", "project-collaboration", "task-management"], sill=["Project Management & Collaboration"],
    opendesk=["Project management"], gemma=["Projectmanagementcomponent"], offkod=["projekthantering"],
    examples=["OpenProject", "Redmine", "Taiga", "Wekan", "Kanboard", "ProjeQtOr", "ProjectLibre", "GanttProject", "Tuleap", "Mantis Bug Tracker"])

# ---------------- mail
cat("mail.groupware", "Mail server & groupware", "Mail transfer/storage servers, webmail and groupware (shared calendars, contacts).",
    pc=["email-management"], sill=["Email Clients & Servers"], opendesk=["Groupware"], lasuite=["Messagerie"], es=["Correo electrónico multidominio"],
    dstack=["Infrastruktur/Transport (IMAPS, SMTPS)"], eira=["AC/AS Agenda Management", "AC/AS Schedule Management"],
    examples=["Open-Xchange", "BlueMind", "Zimbra Core", "SOGo", "Roundcube", "Postfix", "Dovecot", "Sympa", "Proxmox Mail Gateway"])
cat("mail.client", "Desktop & mobile mail client", "Mail/calendar clients on workstation and mobile.",
    pc=["email-management"], sill=["Email Clients & Servers"],
    examples=["Mozilla Thunderbird", "K-9 Mail", "Delta Chat"])
cat("mail.chat", "Instant messaging & team chat", "Secure instant messaging and team chat for staff, incl. federated Matrix-based messaging.",
    pc=["instant-messaging"], opendesk=["Chat & collaboration"], lasuite=["Tchap"], govstack=[], offkod=["kommunikation"],
    examples=["Element", "Tchap", "Rocketchat", "Mattermost", "Zulip", "Delta Chat"])
cat("mail.scheduling", "Meeting scheduling & polls", "Date polls and personal booking pages for internal meetings.",
    pc=["time-management"], eira=["AC/AS Schedule Management"], govstack=["Scheduler"],
    examples=["Framadate (logiciel)", "cal.com", "newdle"])

# ---------------- conf
cat("conf.video", "Video-conferencing", "Real-time audio/video meetings, screen sharing and virtual classrooms.",
    pc=["video-conferencing", "web-conferencing"], opendesk=["Videoconferencing"], lasuite=["Visio"], es=["Reúnete – Servicio común de reuniones virtuales"],
    examples=["Jitsi Meet", "BigBlueButton", "Galène", "La Suite Meet"])
cat("conf.events-video", "Webinars, events & video publishing", "Public webinars and online events, video hosting/streaming and event/conference management.",
    pc=["event-management"],
    examples=["Peertube", "Esup-Pod", "OBS Studio", "Pretalx", "PA Webinar", "Mobilizon"])
cat("conf.telephony", "VoIP, IPBX & contact centre", "IP telephony, softphones and call-centre software.",
    pc=["voip", "call-center-management"], gemma=["Callcentercomponent"],
    examples=["XiVO", "Linphone", "Asterisk", "Wazo"])

# ---------------- docs
cat("docs.dms", "Document management (DMS/ECM)", "Storage, classification, versioning and retrieval of administrative documents and files (GED).",
    pc=["document-management"], cdl=["outillage/ged-gestion-electronique-de-documents"], gemma=["Documentbeheercomponent", "Documentregistratiecomponent"],
    eira=["AS Content Management"], es=["INSIDE · Infraestructura y Sistemas de Documentación Electrónica"],
    examples=["Alfresco", "Nuxeo", "Maarch Courrier", "Pastell", "DocFetcher", "Paperless-ngx"])
cat("docs.mail-registry", "Mail registration, capture & correspondence", "Registration of incoming/outgoing mail (courrier, registro), scanning/OCR capture and routing to services.",
    pc=["document-management", "workflow-management"], cdl=["outillage/courrier"], gemma=["Scanning-en-imagingcomponent", "Documentregistratiecomponent"],
    es=["Geiser – Servicio de Registro electrónico"], os2=["os2korrespondance"],
    examples=["Maarch Courrier", "MEM Courrier", "Open-Capture", "NAPS2", "XSane", "iA·Docs"])
cat("docs.output", "Document generation & output management", "Template-based generation of letters/decisions and bulk output (print, mail, digital channels).",
    gemma=["Documentcreatiecomponent", "Outputmanagementcomponent"], os2=["os2template"],
    examples=["pandoc", "Typst", "LaTeX", "Carbone"])
cat("docs.archiving", "Electronic archiving & records preservation", "Long-term preservation (SAE/e-archiving, OAIS), archival description and access portals for records.",
    cdl=["outillage/sae-archivage"], gemma=["Archiefbeheercomponent", "Archiefregistratiecomponent", "Archiefportaalcomponent"], eira=["AC/AS E-Archiving", "TS e-Archiving"],
    es=["ARCHIVE - Archivo definitivo de expedientes y documentos"], offkod=["arkiv"],
    examples=["VITAM", "asalae", "Archifiltre", "AtoM - Access to Memory", "Archivematica", "NumaHOP"])

# ---------------- trust
cat("trust.esignature", "E-signature & signature workflow", "Creation and validation of advanced/qualified e-signatures and signature books routing documents to signatories (parapheur, portafirmas).",
    pc=["e-signature"], cdl=["outillage/signature"], gemma=["Digitale-handtekeningcomponent"], govstack=["E-Signature"], dpi=["Trust Infrastructure"],
    eira=["AS E-Signature Creation", "AS E-Signature Verification And Validation", "AS E-Signature Preservation"],
    es=["Portafirmas – Firma Electrónica del empleado público"], bereuse=["Services IT génériques / Services de signature digitale"],
    examples=["Iparapheur", "Esup-Signature", "Paraphéo", "Docuseal", "LibreSign", "DSS"])
cat("trust.seal-timestamp-pki", "E-seal, timestamp & PKI", "Electronic seals, qualified timestamps, certificate authorities and key management.",
    eira=["AS E-Seal Creation", "AS E-Seal Verification And Validation", "AS E-Timestamp Creation", "AS E-Timestamp Verification And Validation", "AC Trust Service Provisioning", "TS PKICertificate Manager"],
    dpi=["Trust Infrastructure"], dstack=["Betrieb/Sicherheit"],
    examples=["Kleopatra", "GNU Privacy Guard", "EJBCA"])
cat("trust.edelivery", "Registered e-delivery & secure transmission", "Registered electronic delivery and secure G2G/B2G transmission (AS4, legality-control transmission, e-Box).",
    pc=["communications"], eira=["AS Registered Electronic Delivery"], bereuse=["Communication externe / e-Box"], dk=["Filudveksling", "Beskedfordeler"],
    examples=["Domibus", "DomiSMP", "S²LOW", "Pastell", "Waarp"])

# ---------------- iam
cat("iam.sso", "IAM, SSO & identity federation", "Identity and access management, single sign-on, MFA, role catalogues and identity federation for staff and services.",
    pc=["identity-management"], opendesk=["Portal & IAM"], gemma=["Gebruikersbeheercomponent"], os2=["os2adgang", "os2faktor", "os2rollekatalog", "os2sync"],
    eira=["AC Access Management", "AS Access Management", "AS Authentication", "AS Authorisation", "AS Identity Management", "AS Centralized Identity Management", "TS Federated Identity Provider", "TS Identity Provider"],
    dk=["Adgangsstyring for brugere", "Adgangsstyring for systemer"], dstack=["Betrieb/Sicherheit (OIDC, OAuth, Kerberos, OTP)"], bereuse=["Sécurité"],
    examples=["Keycloak", "LemonLDAP::NG", "Apereo CAS", "Nubus", "Canaille", "ESUP-OTP", "Authentik"])
cat("iam.directory", "Directory services", "LDAP/AD-compatible directories and directory administration.",
    eira=["TS Active Directory", "TS Lightweight Directory Access Protocol", "TS Directory Access"],
    examples=["OpenLdap", "Samba", "FusionDirectory", "LSC-Project", "FreeIPA"])
cat("iam.eid-wallet", "eID, digital identity wallet & credentials", "National eID integration, EUDI/identity wallets, verifiable credentials issuance/verification and foundational ID systems.",
    pc=["identity-management"], govstack=["Identity", "Wallet"], dpi=["Digital Identity"],
    eira=["AC Digital Identity Wallet", "AC Credential Issuer", "AC Credential Verifier", "AC Credential Revocation", "AC Self Sovereign Identity", "AC DIDResolver", "AS Decentralized Identity Management"],
    examples=["MOSIP", "Inji", "SPID", "CIE"])

# ---------------- front
cat("front.portal", "Citizen portal, one-stop shop & app", "Single window / personal space where citizens and businesses find services, track requests and receive documents; government apps.",
    pc=["digital-citizenship"], cdl=["outillage/gru-gestion-de-la-relation-usager"], gemma=["Mijngemeentecomponent", "Producten-en-dienstencataloguscomponent", "Openbare informatieportaalcomponent", "Ketenpartner-portaalcomponent"],
    eira=["AC/AS Public Administration Single Window"], es=["Acceda2 - Sede electrónica y tramitación electrónica de procedimientos", "Canal 060"], offkod=["e-service"],
    examples=["Publik", "IO", "iA·Citizen", "Signalen", "Démarche Numérique"])
cat("front.eforms", "E-forms & online application services", "Form builders and online procedures (OZG/EfA services, démarches) collecting applications and data from citizens/businesses.",
    pc=["data-collection"], gemma=["E-formulieren publicatie-en-beheercomponent"], eira=["AC/AS Forms Management", "AS Registration"], govstack=["Registration"], os2=["os2forms"],
    opencode=["Bürgerdienste"], es=[],
    examples=["Démarches simplifiées", "Démarche Numérique", "Open Formulieren", "OS2forms", "iA·Téléservices", "Goupile"])
cat("front.survey", "Surveys & feedback", "Questionnaires, satisfaction surveys and feedback collection.",
    pc=["survey", "feedback-and-reviews-management"], gemma=["Klanttevredenheidcomponent", "Klantfeedbackcomponent"],
    examples=["Limesurvey", "Survey (questionnaire)", "Framaforms"])
cat("front.appointments", "Appointments, booking & visitor management", "Appointment booking for counters, queue management, room/resource booking and visitor registration.",
    pc=["appointment-scheduling", "online-booking", "visitor-management"], gemma=["Afsprakenbeheercomponent", "Klantgeleidingcomponent", "Baliecomponent"], govstack=["Scheduler"],
    es=["Cita previa – Gestión de citas presenciales y virtuales"],
    examples=["cal.com", "Planno"])
cat("front.crm", "CRM, contact centre & citizen requests", "Customer/citizen relationship management, multichannel contact handling, complaints and reports.",
    pc=["crm", "contact-management", "customer-service-and-support", "sales-management"], gemma=["Relatiebeheercomponent (CRM)", "Klachten- en meldingencomponent", "Meldingen openbare ruimtecomponent", "Callcentercomponent"],
    offkod=["crm"],
    examples=["SuiteCRM", "CiviCRM", "Zammad", "Corteza", "Signalen", "KISS"])
cat("front.notifications", "Citizen notifications & digital mailbox", "Outbound notifications and legally valid digital delivery to citizens (digital post, app messages, SMS/e-mail notification hubs).",
    pc=["communications"], govstack=["Messaging"], dk=["Postkomponent"], es=["NOTIFICA · Gestión de notificaciones"], bereuse=["Communication externe / e-Box"],
    examples=["ComunicaPA", "Notify"])

# ---------------- pay
cat("pay.epayment", "Online payments & cash collection", "Payment gateways/PSP integration, payment notices, cash desk and receivables for fees and taxes.",
    pc=["payment-gateway", "mobile-payment", "e-commerce"], govstack=["Payments"], dpi=["Digital Payments"], gemma=["Onlinebetalingcomponent", "Kascomponent", "Inningencomponent"],
    examples=["pagoPA", "Mojaloop"])
cat("pay.einvoicing", "E-invoicing & billing", "Issuing/receiving structured e-invoices (EN 16931, Peppol) and billing.",
    pc=["billing-and-invoicing"], dk=["Økonomiintegrationer"],
    examples=["phase4", "Oxalis", "Invoice Ninja"])

# ---------------- case
cat("case.case-management", "Case management (zaakgericht werken)", "Generic case/file handling across procedures: case registration, case-type catalogue, assignment, status and decisions.",
    pc=["workflow-management", "document-management", "compliance-management"], gemma=["Zaakregistratiecomponent", "Generiek zaakafhandelcomponent", "Zaaktypecataloguscomponent"],
    dk=["Sags- og Dokumentindeks"],
    examples=["Open Zaak", "zaakafhandelcomponent", "SIMEL2 e SIMEL2EVO"])
cat("case.bpm", "Workflow & BPM engines", "BPMN/DMN process engines, workflow automation and rule engines.",
    pc=["business-process-management", "workflow-management"], gemma=["BPM-engine component", "Bedrijfsproces beheercomponent (BPM)"], govstack=["Workflow"],
    eira=["AC/AS Orchestration", "TS Business Process Manager"], os2=["os2autoproces"],
    examples=["Bonita", "Drools", "Flowable", "Camunda", "Apache Airflow", "StackStorm", "Rundeck"])
cat("case.lowcode", "Low-code & no-code application platforms", "Visual builders for internal apps, databases and automations.",
    dstack=["Plattform/LowCode"],
    examples=["Appsmith", "Budibase", "Joget", "Node-RED", "n8n", "Grist", "Corteza"])

# ---------------- erp
cat("erp.finance", "Accounting, budget & ERP", "Public accounting, budgeting, financial reporting and integrated ERP.",
    pc=["accounting", "budgeting", "erp", "financial-reporting"], gemma=["Financieel component", "Planning en control component"], eira=["AS Accounting"],
    cdl=["metiers/administration-generale-rh-finances"], dk=["Økonomiintegrationer"],
    examples=["Dolibarr", "Odoo", "ERPNext", "Tryton", "OpenFisca"])
cat("erp.hr", "HR, payroll & time", "Personnel administration, payroll, recruitment, training, rostering and time/attendance; organisation master data.",
    pc=["hr", "payroll", "employee-management", "talent-management", "applicant-tracking", "time-tracking", "time-management"],
    gemma=["Personeelsinformatiecomponent", "Salarisadministratie en -verwerkingcomponent", "Tijdregistratiecomponent", "Roosterbeheercomponent", "Medewerker-registratiecomponent", "Aanwezigheid- en toegangscontrolecomponent"],
    es=["Nedaes – Gestión de las nóminas de los empleados públicos", "SIGP - Sistema Integrado de Gestión de Personal", "TRAMA - Tramitación de permisos e incidencias y control de presencia"],
    os2=["os2mo", "os2sofd", "os2indberetning"], dk=["Organisationssystem"], bereuse=["Services de support / Gestion du personnel"],
    examples=["SYGEFOR (SYstème de GEstion des FORmations)", "OrangeHRM", "Kimai", "OS2mo"])
cat("erp.assets", "Assets, fleet, facilities & real estate", "Inventory/warehouse, fleet, facility and building management, property and lease administration, resource booking.",
    pc=["inventory-management", "warehouse-management", "fleet-management", "facility-management", "property-management", "real-estate-management", "resource-management"],
    gemma=["Vastgoedexploitatiecomponent", "Gemeentelijke eigendommencomponent", "Accommodatiebeheercomponent", "Voorraadbeheercomponent", "Facilitair reserveer- en uitleencomponent", "Gebouwinstallatiecomponent", "Erfpachtrechtcomponent", "Terreinexploitatiecomponent"],
    os2=["os2fleetoptimiser"],
    examples=["OS2fleetoptimiser", "Snipe-IT", "opendcim"])
cat("erp.grants", "Grants & subsidies", "Grant/subsidy schemes, applications and payments; donor/fundraising tools.",
    pc=["grant-management", "fundraising", "donor-management"], gemma=["Subsidiecomponent"],
    examples=[])

# ---------------- proc
cat("proc.eprocurement", "E-procurement & e-tendering", "Publication of tenders, electronic submission, evaluation, e-marketplaces and requirements engines.",
    pc=["procurement"], gemma=["Inkoopcomponent", "Bestekkencomponent"], govstack=["E-Marketplace"], os2=["os2kravmotor"],
    examples=["OS2kravmotor", "Prozorro"])
cat("proc.contracts", "Contract management", "Contract register, obligations, renewals and supplier management.",
    pc=["procurement", "compliance-management"], gemma=["Contractbeheercomponent"],
    examples=[])

# ---------------- gov
cat("gov.decisions", "Council, board & decision management", "Agendas, minutes, deliberations and decisions of councils/boards; legality-control submission.",
    pc=["regulations-and-directives"], gemma=["Bestuur- en Raadsinformatiecomponent", "Bestuurlijk activiteiten bewakingcomponent"], os2=["os2dagsorden"],
    cdl=["metiers/administration-generale-rh-finances"],
    examples=["webdelib", "iA·Délib", "idelibre", "OS2dagsorden"])
cat("gov.participation", "E-participation & consultation", "Participatory budgeting, proposals, debates, public consultations and hearing portals.",
    pc=["online-community", "digital-citizenship", "survey"], cdl=["outillage/civic-tech"], gemma=["Ideeëncomponent", "Cocreatiecomponent"], os2=["os2agora"],
    examples=["Decidim", "CONSUL Democracy", "OS2agora", "iA·Ideabox"])
cat("gov.elections", "Elections & electoral rolls", "Electoral roll management, polling-station staffing and election results.",
    gemma=["Verkiezingencomponent"], cdl=["metiers/regalien-etat-civil-cimetiere-elections-securite-publique"], os2=["os2valghalla"],
    examples=["openElec", "openRésultat", "OS2valghalla"])
cat("gov.transparency", "Transparency, FOI & whistleblowing", "Access-to-information requests, proactive publication and secure whistleblowing channels.",
    pc=["whistleblowing"], gemma=["GWV - Generieke Woo-voorziening"], es=["Canal de denuncias (Ley 2/2023)"],
    examples=["Alaveteli", "GlobaLeaks"])
cat("gov.legislation", "Legislative drafting & official publication", "Drafting, consolidation and publication of legislation and regulations (Akoma Ntoso/ELI).",
    pc=["regulations-and-directives"],
    examples=["LEOS"])

# ---------------- data
cat("data.opendata", "Open-data portals & data catalogues", "Publication and cataloguing of datasets (DCAT-AP), harvesting and federation.",
    gemma=["Open-data-portaalcomponent"], eira=["AC/AS Data Publication", "AS Data Catalogue Management", "AS Federated Data Catalogue Management", "TS Data Publication"],
    dstack=["Plattform/Daten (CKAN, Piveau, DCAT)"], os2=["os2opendatadk"], offkod=["datadelning"],
    examples=["udata", "CKAN", "Piveau", "DKAN", "uMap", "GeoNetwork opensource"])
cat("data.analytics", "Analytics, BI, statistics & dataviz", "Dashboards, BI, statistical computing, notebooks and data visualisation.",
    pc=["data-analytics", "business-intelligence", "data-visualization", "predictive-analysis"], gemma=["BI-component", "Data-warehousecomponent", "Gegevensmagazijncomponent"],
    eira=["AC/AS Data Analytics", "AC/AS Knowledge Discovery", "TS Business Intelligence", "TS Reporting And Dashboarding", "TS Analytics"], offkod=["dataanalys"],
    examples=["Metabase", "Apache Superset", "Grafana", "R", "RStudio", "JupyterLab", "KNIME Analytics Platform", "Shiny", "Dash", "GNU Octave", "Scilab", "Gephi", "LabPlot"])
cat("data.exchange", "Data exchange, API management & integration", "Secure data exchange between administrations (once-only), API gateways/catalogues, service buses, message brokers.",
    sill=["API Management & Networking"], gemma=["Gemeentelijke servicebuscomponent", "Gegevensdistributiecomponent", "Notificatierouteringcomponent", "Serviceregistercomponent"],
    govstack=["Information Mediator"], dpi=["Data Exchange"],
    eira=["AC/AS Data Exchange", "AC APIManagement Middleware", "AC APICatalogue", "AS APIDiscovery And Catalogue", "AC/AS Service Registry", "TS APIGateway", "TS Enterprise Service Bus", "TS Message Broker"],
    dstack=["Plattform/Integration"], dk=["Beskedfordeler", "Fordelingskomponent", "Filudveksling"], offkod=["integration", "middleware"],
    examples=["X-Road", "Gravitee Community Edition", "Kong", "WSO2 API Manager", "Apache NiFi", "PostgREST", "Waarp"])
cat("data.registries", "Base registries & master data", "Authoritative registers (persons, businesses, addresses, organisations) and master-data services.",
    govstack=["Digital Registries"], dpi=["Foundational Registries"], gemma=["Bedrijven- en instellingen-registratiecomponent", "Terugmeldingen-registratiecomponent"],
    eira=["AC/AS Data Management"], dk=["Organisationssystem", "Personoplysninger", "Klassifikationssystem"], os2=["os2sofd", "os2cprbroker", "os2kle"],
    examples=["OpenCRVS", "OS2sofd", "Mes Adresses"])
cat("data.etl-quality", "ETL, data quality & metadata/semantics", "Data pipelines, cleaning, quality checks, metadata management and vocabulary/thesaurus tools.",
    eira=["AC/AS Data Extraction Transformation And Loading", "AC/AS Data Quality", "AS Metadata Management", "AS Vocabulary Hub", "AC/AS Data Virtualization"],
    gemma=["Data-laad-en-transformatiecomponent"], offkod=["dataprocessering"],
    examples=["Apache Hop", "OpenRefine", "Apache Airflow", "Apache NiFi", "TemaTres", "Opentheso", "Apache Atlas", "VisiData", "DuckDB"])

# ---------------- gis
cat("gis.desktop", "Desktop GIS & field data capture", "Desktop GIS editing/analysis and mobile field data collection.",
    pc=["geographic-information-systems"], sill=["GeoSpatial"], cdl=["outillage/sig-systeme-d-information-geographique"], gemma=["Geo-gegevens analysecomponent", "Geo-gegevens inwincomponent"], govstack=["Geographic Information System (GIS)"],
    offkod=["geodata"],
    examples=["Qgis", "QField", "JOSM", "gvSIG"])
cat("gis.server-webmap", "Map servers, spatial DB & web mapping", "OGC map/feature servers, spatial databases, web-GIS viewers and SDI catalogues.",
    pc=["geographic-information-systems"], sill=["GeoSpatial"], cdl=["outillage/sig-systeme-d-information-geographique"], govstack=["Geographic Information System (GIS)"],
    examples=["GeoServer", "PostGIS", "Lizmap", "geOrchestra", "mviewer", "Masterportal", "uMap", "MapServer", "GeoNetwork opensource"])
cat("gis.registers", "Geo base registers (addresses, cadastre, topography, utilities)", "Maintenance of address, building, large-scale topography and cable/pipe registers.",
    gemma=["BAG-beheercomponent", "BGT-beheercomponent", "KLIC-component"],
    examples=["Mes Adresses"])
cat("gis.planning-3d", "Spatial planning, 3D & digital twins", "Land-use planning (e.g. XPlanung), 3D city models and urban digital twins.",
    gemma=["WRO-component", "Modelbeheercomponent"], opencode=["Smart City Anwendungen"],
    examples=["VC Map", "Masterportal", "DiPlanung"])

# ---------------- web
cat("web.cms", "CMS & website builders", "Content management systems, website builders and theme kits for public websites.",
    pc=["content-management", "website-builder", "blog"], sill=["Content Management Systems"], cdl=["generique/web"], gemma=["Webcontentpublicatie- en beheercomponent"],
    eira=["AS Content Management"], bereuse=["Services de support / CMS - Système de gestion de contenu web"], offkod=["cms"],
    examples=["Wordpress", "Drupal", "TYPO3", "joomla!", "SPIP", "Wagtail", "Grav", "osuny", "Plone", "iA·SmartWeb", "io-Comune - Il sito AgID per Comuni ed Enti Pubblici"])
cat("web.design-system", "Design systems & UI kits", "Government design systems, component libraries and front-end kits.",
    pc=["design-system", "design"],
    examples=["react-dsfr", "Design Angular Kit", "NL Design System", "Bootstrap Italia"])
cat("web.analytics", "Web analytics, SEO & uptime", "Privacy-friendly audience measurement, SEO and public status pages.",
    pc=["seo", "marketing"], offkod=["webbanalys"],
    examples=["Matomo", "Cachet", "Uptime Kuma", "DashLord"])
cat("web.search", "Search engines", "Full-text/site search and enterprise search.",
    gemma=["Zoekmachinecomponent"], offkod=["search"],
    examples=["Apache Solr", "Elasticsearch", "OpenSearch", "DocFetcher"])
cat("web.accessibility", "Accessibility testing", "Automated and assisted accessibility audits (WCAG/EN 301 549/RGAA).",
    examples=["Asqatasun", "Tanaguru", "Colour Contrast Analyser", "Assistant RGAA"])
cat("web.outreach", "Social media, newsletters & digital signage", "Federated social media, mailing lists/newsletters, RSS and screens/narrowcasting.",
    pc=["social-media-management", "email-marketing", "mobile-marketing", "marketing"], gemma=["Sociale mediacomponent", "Mediamonitor- en webcarecomponent", "Narrowcasting component"], os2=["os2display"],
    examples=["Mastodon", "Sympa", "FreshRSS", "OS2display", "Mobilizon"])

# ---------------- edu
cat("edu.lms", "Learning management & e-learning", "LMS, MOOC platforms, authoring tools, e-portfolios and educational content.",
    pc=["learning-management-system", "educational-content", "gamification"], sill=["E-Learning & Education"], offkod=["e-learning"],
    examples=["Moodle", "Chamilo", "Open EDX", "ILIAS", "Mahara", "ScenariChain", "Opale", "GCompris", "Sugarizer", "OpenBoard"])
cat("edu.school", "School administration & classroom IT", "Student administration, school data exchange, school transport and classroom workstation distributions.",
    gemma=["Leerlingenbeheercomponent", "Leerlingenvervoercomponent"], cdl=["metiers/famille-enfance-education-scolaire"], os2=["os2skoledata", "os2skole", "os2udoglaer"],
    examples=["ScoDoc", "PrimTux", "SambaÉdu", "LliureX", "FUSS", "Veyon"])
cat("edu.research", "Research data, publications & scientific tools", "Research data management, repositories, reference managers and scientific computing.",
    examples=["Zotero", "JabRef", "InvenioRDM", "Dataverse", "Jupyter Notebook", "Heurist", "TXM", "ImageJ"])
cat("edu.library-heritage", "Libraries, museums & cultural heritage", "Integrated library systems, museum collection management, digital libraries and heritage registers.",
    pc=["integrated-library-system"], cdl=["metiers/culture-patrimoine"], gemma=["Monumentencomponent", "Archeologiecomponent"],
    examples=["Koha", "PMB", "InvenioILS", "CollectiveAccess", "Omeka", "Omeka S", "NumaHOP", "iA·Bibliotheca"])

# ---------------- health
cat("health.clinical", "Health information systems", "EHR, hospital/lab information systems, medical imaging and health data platforms.",
    examples=["OpenMRS", "DHIS2", "GNU Health", "Orthanc"])
cat("health.public-health", "Public-health surveillance & response", "Disease surveillance, outbreak management, contact tracing and public-health apps.",
    examples=["SORMAS", "Corona-Warn-App"])
cat("health.social", "Social care & welfare casework", "Social-service casework: benefits/income support, youth care, Wmo/home care, debt counselling, employment reintegration.",
    cdl=["metiers/sante-social"], gemma=["Wmo-component", "Jeugdzorgcomponent", "Inkomenscomponent", "Budgetadvies- en schuldhulpverleningcomponent", "Schuldenadministratiecomponent", "Reïntegratie- en werkzoekendencomponent", "Toezicht- en handhavingcomponent sociaal domein", "Sociale werkvoorzieningcomponent", "Zelfredzaamheidontwikkelcomponent", "Zelfdiagnosecomponent", "Vacaturematchingcomponent", "Kredietverstrekkingcomponent"],
    examples=["Départements & Notaires"])

# ---------------- lob
cat("lob.civil-registry", "Civil status & population registry", "Civil-status acts, population register and identity documents at municipal level.",
    gemma=["Burgerzakencomponent", "GBA-administratiecomponent"], cdl=["metiers/regalien-etat-civil-cimetiere-elections-securite-publique"], os2=["os2cprbroker"],
    examples=[])
cat("lob.permits", "Permits, licensing, inspection & enforcement", "Building/environmental permits, licences, inspections and enforcement (VTH, ADS).",
    gemma=["Vergunning- Toezicht- Handhavingcomponent", "Inspectiecomponent", "Keuringcomponent", "Mobiel-toezicht-en-handhavingcomponent"], cdl=["metiers/urbanisme-espace-public-environnement"],
    examples=["openADS", "openADS Services Consultés", "openDébitDeBoissons", "iA·Urban"])
cat("lob.local-tax", "Local taxes, levies & property valuation", "Assessment and collection of local taxes and levies, property valuation (WOZ).",
    pc=["taxes-management"], gemma=["Belastingencomponent", "WOZ-beheercomponent", "WOZ-taxatiecomponent", "WOZ-voormeldingcomponent"],
    examples=["OpenFisca"])
cat("lob.cemeteries", "Cemeteries", "Grave concession and cemetery management.",
    gemma=["Gravenbeheercomponent"], cdl=["metiers/regalien-etat-civil-cimetiere-elections-securite-publique"],
    examples=["openCimetière"])
cat("lob.public-space", "Public space, works, waste & environment", "Public-space maintenance, technical services, waste collection, soil/environment and nature registers.",
    gemma=["BOR-component", "Afvalbeheercomponent", "Afvalinzamelingcomponent", "Bodembeheercomponent", "Meldingen openbare ruimtecomponent", "Havencomponent"], cdl=["metiers/urbanisme-espace-public-environnement"],
    os2=["os2flytjord"],
    examples=["iA·Tech", "GeoNature", "Geotrek", "GeoRivière", "OS2flytjord"])
cat("lob.safety-justice", "Public safety, emergency & justice", "Crisis management, emergency services, CCTV, policing/inspection data and justice/court systems.",
    gemma=["Crisismanagementcomponent", "Cameratoezichtcomponent", "Veiligheidsmanagementcomponent", "Data-analyse criminaliteit component", "Agressieregistratie-component", "CRIB-component", "JUBES-component (voorheen CORV)", "Schadeafhandelcomponent"],
    os2=["os2skadesokonomi"],
    examples=["NATINFo", "OS2-SkadesØkonomi"])

# ---------------- smart
cat("smart.iot", "IoT & sensor platforms", "LoRaWAN/IoT device management, sensor data ingestion and context brokers.",
    opencode=["Smart City Anwendungen"], offkod=["iot"], os2=["os2iot"],
    examples=["OS2iot", "Chirpstack", "FIWARE", "ThingsBoard", "istSOS", "FROST-Server"])
cat("smart.urban-data", "Urban data platforms & city apps", "City data platforms, dashboards and municipal apps aggregating services.",
    opencode=["Smart City Anwendungen", "Dienstekonsolidierung"],
    examples=["URBO", "CiviDash", "Masterportal"])
cat("smart.mobility", "Mobility & transport", "Journey planning, public-transport data, parking and traffic management.",
    gemma=["Parkeerbeheercomponent", "Verkeer- en vervoerinformatiecomponent", "Verkeersregelinstallatiecomponent"], cdl=["metiers/transport"],
    examples=["OpenTripPlanner", "Digitransit journey planner"])
cat("smart.energy-climate", "Energy & climate", "Energy management, heating control, CO2 accounting and climate/solar tools.",
    os2=["os2aiheatcontrol", "os2planco2"],
    examples=["OS2planCo2", "PVGIS", "OpenModelica"])

# ---------------- itsm
cat("itsm.servicedesk", "Service desk, ITSM & IT asset inventory", "Helpdesk ticketing, ITIL processes, CMDB, IT asset/licence inventory and IT portfolio.",
    pc=["it-service-management", "help-desk", "service-desk", "it-asset-management", "it-management"], gemma=["Helpdeskcomponent", "IT-objectencomponent", "Software-licentiebeheercomponent"], os2=["os2kitos"],
    examples=["GLPI", "ITSM-NG", "iTop", "Zammad", "OCS Inventory", "Netbox", "phpIPAM", "Mercator"])
cat("itsm.monitoring", "Monitoring, logging & observability", "Infrastructure/application monitoring, metrics, log management and alerting.",
    sill=["Monitoring & Logging"], gemma=["Technische logging component", "Netwerkbeheercomponent"],
    eira=["AC/AS Observability", "AS Monitoring", "TS Monitoring", "TS Log Collection Service", "TS Telemetry", "TS Health Availability Monitoring"],
    examples=["Zabbix", "Centreon", "Nagios", "Prometheus", "Grafana", "Icinga", "Checkmk", "LibreNMS", "Loki (Grafana Loki)", "Syslog-ng", "Rsyslog", "VictoriaMetrics", "Uptime Kuma"])
cat("itsm.backup", "Backup & recovery", "Backup, replication and disaster recovery.",
    pc=["backup"], gemma=["Data-back-up-en-herstel-component"], eira=["TS Backup", "TS Recovery"],
    examples=["Bareos", "BackupPC", "restic", "Duplicati", "Proxmox Backup Server", "FreeFileSync", "Clonezilla Live"])
cat("itsm.config-deploy", "Configuration, automation & software deployment", "Infrastructure-as-code, configuration management, workstation software deployment and imaging.",
    sill=["Configuration Management"], eira=["TS Environment Management", "TS Release Management", "TS Infrastructure Provisioning"], gemma=["Mobile-device-managementcomponent"],
    offkod=["devops"],
    examples=["Ansible", "SaltStack", "Rudder", "AWX", "Packer", "FOG", "Medulla", "updatengine", "Chocolatey", "WAPT"])
cat("itsm.remote", "Remote support & remote desktop", "Remote assistance, remote desktop gateways and terminal clients.",
    pc=["remote-support"], eira=["TS Remote Desktop"],
    examples=["Apache Guacamole", "RustDesk", "Remmina", "PuTTY", "Veyon", "WinSCP"])

# ---------------- sec
cat("sec.network", "Network security (firewall, VPN, WAF, IDS)", "Firewalls, VPN, web application firewalls, intrusion detection and DDoS protection.",
    gemma=["Firewall component", "VPN-beheercomponent", "IDS-IPS-beheercomponent", "Anti-DDOS-component"], eira=["AS Firewall Service", "TS Firewall", "TS Virtual Private Network", "TS Traffic Protection Service"],
    offkod=["security", "network"],
    examples=["pfSense", "Opnsense", "WireGuard", "bunkerweb", "Vulture Project", "PacketFence", "Suricata"])
cat("sec.antimalware", "Anti-malware & mail filtering", "Antivirus scanning, anti-spam and mail gateways.",
    gemma=["Anti-Malware-component", "Anti-spamcomponent"],
    examples=["ClamAV", "Proxmox Mail Gateway", "Rspamd", "AgentJ"])
cat("sec.siem-vuln", "SIEM, vulnerability & threat intelligence", "Security monitoring/SIEM, vulnerability scanning, security testing, forensics and CTI.",
    gemma=["SIEM-beheercomponent", "Vulnerability-beheercomponent", "Forensisch-onderzoekscomponent"], eira=["TS Vulnerability Scanning", "TS Source Code Analysis", "AC/AS Audit"],
    sill=["Security & Privacy"],
    examples=["Wazuh", "OpenCTI", "OWASP ZAP", "Trivy", "Kali Linux", "Wireshark", "Greenbone", "MISP"])
cat("sec.secrets", "Password & secrets management, encryption", "Password managers, secret vaults and file/disk encryption.",
    gemma=["Wachtwoordbeheercomponent"], eira=["TS Secrets And Key Management"],
    examples=["Bitwarden", "vaultwarden", "KeePass", "KeePassXC", "Passbolt Community Edition", "VeraCrypt", "Cryptomator", "git-crypt"])
cat("sec.privacy-compliance", "Privacy, GDPR, risk & compliance", "Records of processing, DPIA, consent, anonymisation, information-security risk/ISMS and business continuity.",
    pc=["compliance-management"], gemma=["Verwerkingenregistercomponent", "Risicobeheercomponent", "Bedrijfscontinuïteitsbeheercomponent", "Beveiliging- en privacycomponent", "Preventie-dataverliescomponent", "Media-behandelingcomponent"],
    eira=["AC/AS Privacy", "AS Data Policy Engine"], govstack=["Consent"], os2=["os2compliance"], offkod=["krav"],
    examples=["Madis", "CNIL PIA (Privacy Impact Assessment)", "CISO-Assistant CE", "OS2compliance", "ARX Data Anonymization Tool", "DigiRisk", "exodus-privacy (standalone)", "Deming"])

# ---------------- infra
cat("infra.server-os", "Server operating systems", "Linux/BSD server distributions and kernels.",
    sill=["Operating Systems"], eira=["TS Operating System Platform"], offkod=["operativsystem"],
    examples=["Debian", "Ubuntu Server Edition", "Rocky Linux", "AlmaLinux", "Alpine Linux", "openSUSE", "FreeBSD", "OpenBSD", "Noyau Linux", "EOLE (Ubuntu)"])
cat("infra.desktop-os", "Desktop OS & public-access PCs", "Workstation Linux distributions, desktop environments and locked-down public PCs.",
    sill=["Operating Systems"], os2=["os2borgerpc"], dstack=["Zugang/Native Apps"],
    examples=["Ubuntu", "Linux Mint", "GNOME", "KDE Plasma 5", "OS2borgerPC", "PrimTux", "LliureX", "FUSS", "GrapheneOS"])
cat("infra.cloud", "Virtualisation, containers & cloud platforms", "Hypervisors, private cloud (IaaS/PaaS), container runtimes and orchestration.",
    pc=["cloud-management"], sill=["Virtualization & Containers"], govstack=["Cloud Infrastructure"], dstack=["Plattform/Integration (Kubernetes, OKD, Rancher, Nomad)"],
    eira=["TS Iaa S", "TS Paa S", "TS Saas", "TS Containers Orchestrator", "TS Containers Manager", "N Virtual Machine", "SystemSoftware Container"], offkod=["devops"],
    examples=["Proxmox Virtual Environment", "KVM", "XCP-ng", "OpenStack", "OpenNebula Community Edition", "Kubernetes", "Rancher", "Docker", "podman", "LXC", "Portainer", "Onyxia", "Nivola", "VirtualBox"])
cat("infra.storage", "Storage", "Distributed, object and network storage.",
    eira=["TS Block Storage", "TS File Storage", "TS Distributed File System", "TS Data Lake Storage"],
    examples=["Ceph", "TrueNAS", "MinIO", "Phobos object store", "Swift (OpenStack)"])
cat("infra.databases", "Database management systems", "Relational, NoSQL, graph, vector and in-memory databases and DB tools.",
    sill=["Databases"], dstack=["Plattform/Daten (PostgreSQL, MariaDB, MongoDB, Cassandra, Neo4J, Milvus …)"], eira=["TS Relational Database Manager", "TS No SQLDatabase Manager", "TS Graph Database Manager", "TS Database Cache Manager", "AC/AS Data Persistence"],
    offkod=["database", "databas"],
    examples=["PostgreSQL", "MariaDB", "Redis", "Apache CouchDB", "Cassandra", "H2", "DuckDB", "CloudNativePG", "DBeaver", "HeidiSQL"])
cat("infra.web-servers", "Web/application servers, proxies & load balancers", "HTTP servers, application servers, reverse proxies, caches and load balancers.",
    sill=["Web Servers"], dstack=["Plattform/Integration (NGINX, Traefik, Envoy, Kong …)"], eira=["TS Web Server", "TS Application Server", "TS Load Balancer", "AC HTTPSLoad Balancer", "TS Caching Service"],
    examples=["Apache HTTP Server", "Nginx", "Apache Tomcat", "HAProxy", "Traefik Proxy", "Varnish", "Squid", "Caddy", "Nginx Proxy Manager"])
cat("infra.browsers", "Web browsers & extensions", "Browsers and privacy/security extensions for the workstation.",
    sill=["Web Browsers & Extensions"], dstack=["Zugang/Browser"],
    examples=["Mozilla Firefox (Extended Support Release)", "Chromium", "uBlock Origin", "Bitwarden Browser Extensions"])
cat("infra.network", "Network services & management", "DNS/DHCP/RADIUS, IP address management, network access control and network management.",
    pc=["network-management"], dstack=["Infrastruktur/Verteilung", "Infrastruktur/Transport", "Infrastruktur/Anschluss"], eira=["TS Domain Name Service", "TS Router", "TS Gateway"],
    gemma=["Netwerkbeheercomponent"], offkod=["network"],
    examples=["phpIPAM", "PacketFence", "Netdisco", "LibreNMS", "OpenSSH", "FreeRADIUS"])
cat("infra.endpoint", "Endpoint & mobile device management", "Workstation/mobile fleet management, MDM, inventory agents and imaging.",
    gemma=["Mobile-device-managementcomponent"], es=["WorkSpace One – Gestión de puesto de trabajo"],
    examples=["WAPT", "Medulla", "OCS Inventory", "FOG", "Clonezilla Live", "UniGetUi"])

# ---------------- dev
cat("dev.forge", "Forges & version control", "Git hosting, code review, issue tracking and package registries.",
    sill=["Version Control"], dstack=["Betrieb/Inbetriebnahme (GitLab)"], eira=["TS Source Code Management", "TS Artifact Repository", "TS Container Registry"], gemma=["Software-ontwikkelcomponent"],
    offkod=["utvecklingsplattform"],
    examples=["GitLab Community Edition", "Gitea", "Forgejo", "Git", "Nexus", "Tuleap"])
cat("dev.cicd-testing", "CI/CD, testing & code quality", "Build pipelines, automated testing, conformance testing and static analysis.",
    pc=["test-management"], sill=["Testing & CI/CD"], dstack=["Betrieb/Inbetriebnahme"], eira=["AC/AS Conformance Testing", "TS Pipeline", "TS Source Code Analysis"], gemma=["Software-testcomponent", "Software-releasecomponent"],
    examples=["Jenkins", "SonarQube", "Selenium IDE", "Apache Jmeter", "Cypress", "Squash TM", "Testlink", "JUnit", "PHPUnit", "OpenTestFactory"])
cat("dev.tools", "IDEs, editors & developer tools", "IDEs, code editors, API clients and other developer utilities.",
    pc=["ide", "it-development"], sill=["IDEs & Text Editors", "Other Development Tools"], offkod=["utvecklarverktyg"],
    examples=["VSCodium", "Eclipse IDE", "Vim", "neovim", "GNU Emacs", "Geany", "Pycharm Community Edition", "Spyder", "Hoppscotch", "Insomnium", "DBeaver", "Zed"])
cat("dev.frameworks", "Frameworks, languages, SDKs & libraries", "Programming languages, runtimes, web frameworks, SDKs for national platforms and reusable libraries.",
    pc=["application-development", "it-development"], sill=["Programming Languages", "Web Frameworks"], dstack=["Betrieb/Entwicklung"], offkod=["ramverk"],
    examples=["Python", "R", "Julia", "OpenJDK", "NodeJS", "Spring Boot", "django", "Symfony", "Laravel", "React", "Angular", "Vue.js", "Svelte"])

# ---------------- ai
cat("ai.assistants", "Generative-AI assistants & RAG", "LLM chat assistants, retrieval-augmented generation, agent frameworks and model serving for administrations.",
    eira=["AC/AS Artificial Intelligence", "TS AIModel Inference"], dstack=["Plattform/KI (RAGFlow, Haystack, LangGraph, MCP …)"], os2=["os2ai"], offkod=["sprakmodeller", "ai"], lasuite=["Assistant IA"],
    examples=["MUCGPT", "OpenGateLLM", "Ollama", "ChatMD", "Albert", "F13"])
cat("ai.language", "Speech, translation & text tools", "Speech-to-text transcription, machine translation, spelling/terminology and text simplification.",
    pc=["translation"], eira=["AC/AS Machine Translation"],
    examples=["aTrain", "Grammalecte", "Correcteur terminologique fr (FranceTerme)", "LibreTranslate", "Subtitle Edit"])
cat("ai.ml", "ML platforms & data science", "Machine-learning frameworks, MLOps and model registries.",
    dstack=["Plattform/KI (PyTorch, TensorFlow, MLflow, HuggingFace Transformers …)"], eira=["TS Machine Learning", "TS AIModel Training", "TS AIModel Registry", "TS AIModel Lifecycle Management"], offkod=["ml"],
    examples=["scikit-learn", "PyTorch", "TensorFlow", "MLflow", "JupyterHub"])
cat("ai.document-ai", "OCR, anonymisation & document AI", "OCR, classification/extraction from documents, pseudonymisation and anonymisation of texts and data.",
    gemma=["Anonimiseringscomponent", "AI-component"], eira=["AC Data Extraction Transformation And Loading"],
    examples=["Open-Capture", "ARX Data Anonymization Tool", "Tesseract"])

# publiccode.yml category -> unified category (primary). A value "domain:xx" means only domain-level placement.
PC_MAP = {
 "accounting":"erp.finance","agile-project-management":"collab.projects","applicant-tracking":"erp.hr","application-development":"dev.frameworks",
 "appointment-scheduling":"front.appointments","backup":"itsm.backup","billing-and-invoicing":"pay.einvoicing","blog":"web.cms","budgeting":"erp.finance",
 "business-intelligence":"data.analytics","business-process-management":"case.bpm","cad":"office.cad","call-center-management":"conf.telephony",
 "cloud-management":"infra.cloud","collaboration":"collab.workspace","communications":"front.notifications","compliance-management":"sec.privacy-compliance",
 "contact-management":"front.crm","content-management":"web.cms","crm":"front.crm","customer-service-and-support":"front.crm","data-analytics":"data.analytics",
 "data-collection":"front.eforms","data-visualization":"data.analytics","design":"office.graphics","design-system":"web.design-system",
 "digital-asset-management":"office.graphics","digital-citizenship":"front.portal","document-management":"docs.dms","donor-management":"erp.grants",
 "e-commerce":"pay.epayment","e-signature":"trust.esignature","educational-content":"edu.lms","email-management":"mail.groupware","email-marketing":"web.outreach",
 "employee-management":"erp.hr","enterprise-project-management":"collab.projects","enterprise-social-networking":"collab.intranet","erp":"erp.finance",
 "event-management":"conf.events-video","facility-management":"erp.assets","feedback-and-reviews-management":"front.survey","financial-reporting":"erp.finance",
 "fleet-management":"erp.assets","fundraising":"erp.grants","gamification":"edu.lms","geographic-information-systems":"domain:gis","grant-management":"erp.grants",
 "graphic-design":"office.graphics","help-desk":"itsm.servicedesk","hr":"erp.hr","ide":"dev.tools","identity-management":"domain:iam",
 "instant-messaging":"mail.chat","integrated-library-system":"edu.library-heritage","inventory-management":"erp.assets","it-asset-management":"itsm.servicedesk",
 "it-development":"domain:dev","it-management":"domain:itsm","it-security":"domain:sec","it-service-management":"itsm.servicedesk","knowledge-management":"collab.wiki",
 "learning-management-system":"edu.lms","marketing":"web.outreach","mind-mapping":"office.diagram","mobile-marketing":"web.outreach","mobile-payment":"pay.epayment",
 "network-management":"infra.network","office":"office.suite","online-booking":"front.appointments","online-community":"collab.intranet","payment-gateway":"pay.epayment",
 "payroll":"erp.hr","predictive-analysis":"data.analytics","procurement":"proc.eprocurement","productivity-suite":"office.suite","project-collaboration":"collab.projects",
 "project-management":"collab.projects","property-management":"erp.assets","real-estate-management":"erp.assets","regulations-and-directives":"domain:gov",
 "remote-support":"itsm.remote","resource-management":"erp.assets","sales-management":"front.crm","seo":"web.analytics","service-desk":"itsm.servicedesk",
 "social-media-management":"web.outreach","survey":"front.survey","talent-management":"erp.hr","task-management":"collab.projects","taxes-management":"lob.local-tax",
 "test-management":"dev.cicd-testing","time-management":"erp.hr","time-tracking":"erp.hr","translation":"ai.language","video-conferencing":"conf.video",
 "video-editing":"office.graphics","visitor-management":"front.appointments","voip":"conf.telephony","warehouse-management":"erp.assets","web-collaboration":"collab.workspace",
 "web-conferencing":"conf.video","website-builder":"web.cms","whistleblowing":"gov.transparency","workflow-management":"domain:case","other":None,
}
# ambiguous pc codes (documented as conflicts)
PC_AMBIGUOUS = {
 "communications": "Used both for citizen notifications (ComunicaPA) and for e-delivery/G2G messaging (DomiSMP) and internal communication tools.",
 "data-collection": "Used for e-forms/online services, but also for sensor/IoT ingestion, data-collection APIs and surveys.",
 "collaboration": "Generic: covers suites, file sharing, chat and co-editing; mapped to collab.workspace at domain level.",
 "web-collaboration": "Overlaps online office co-editing and workspace suites.",
 "help-desk": "IT help desk vs citizen help desk (front.crm).",
 "design": "Graphic design vs UI/design systems.",
 "online-community": "Intranet communities vs public e-participation.",
 "geographic-information-systems": "Single code for desktop GIS, map servers, web viewers and geo registers.",
 "identity-management": "Single code for staff IAM/SSO and citizen eID/wallets.",
 "workflow-management": "Generic workflow engines vs case management vs mail registry.",
 "regulations-and-directives": "Legislative drafting vs council decision management vs compliance.",
 "time-management": "Staff time/attendance vs meeting scheduling.",
 "it-development": "Developer tools vs libraries/frameworks.",
 "document-management": "DMS vs file sharing vs mail registry vs case files.",
}

# publiccode.yml intendedAudience/scope -> sector domain(s)
SCOPE_MAP = {"education":["edu"],"research":["edu"],"culture":["edu"],"healthcare":["health"],"welfare":["health"],"emergency-services":["lob"],"justice":["lob"],
 "security":["lob","sec"],"transportation":["smart"],"energy":["smart"],"environment":["lob","smart"],"infrastructures":["smart","infra"],
 "local-authorities":[],"government":[],"employment":["health"],"finance-and-economic-development":["erp"],"tourism":["web"],"agriculture":[],"defence":[],
 "foreign-affairs":[],"manufacturing":[],"science-and-technology":["edu"],"society":["gov"],"sport":["edu"]}

# SILL 'categories' -> unified
SILL_MAP = {"Web Applications":None,"Testing & CI/CD":"dev.cicd-testing","Other Development Tools":"dev.tools","Desktop Applications":"domain:office",
 "Miscellaneous":None,"Project Management & Collaboration":"collab.projects","Security & Privacy":"domain:sec","Databases":"infra.databases",
 "Virtualization & Containers":"infra.cloud","API Management & Networking":"data.exchange","IDEs & Text Editors":"dev.tools",
 "Content Management Systems":"web.cms","Office & Productivity":"office.suite","GeoSpatial":"domain:gis","Email Clients & Servers":"domain:mail",
 "Web Frameworks":"dev.frameworks","E-Learning & Education":"edu.lms","Operating Systems":"domain:infra","Web Browsers & Extensions":"infra.browsers",
 "Programming Languages":"dev.frameworks","Web Servers":"infra.web-servers","Version Control":"dev.forge","Configuration Management":"itsm.config-deploy",
 "Monitoring & Logging":"itsm.monitoring"}

# Comptoir du Libre cartographie -> unified (domain level; Comptoir categories are 'usage areas' tagged by users)
CDL_MAP = {"generique/bureautique":"domain:office","generique/developpement":"domain:dev","generique/infrastructure":"domain:infra",
 "generique/multimedia":"office.graphics","generique/web":"domain:web","metiers/administration-generale-rh-finances":"domain:erp",
 "metiers/culture-patrimoine":"edu.library-heritage","metiers/famille-enfance-education-scolaire":"edu.school",
 "metiers/regalien-etat-civil-cimetiere-elections-securite-publique":"domain:lob","metiers/sante-social":"health.social","metiers/sport":"domain:edu",
 "metiers/transport":"smart.mobility","metiers/urbanisme-espace-public-environnement":"domain:lob","metiers/vie-economique":None,
 "outillage/civic-tech":"gov.participation","outillage/courrier":"docs.mail-registry","outillage/ged-gestion-electronique-de-documents":"docs.dms",
 "outillage/gru-gestion-de-la-relation-usager":"front.portal","outillage/sae-archivage":"docs.archiving","outillage/sig-systeme-d-information-geographique":"domain:gis",
 "outillage/signature":"trust.esignature"}

# offentligkod keyword -> unified
OFFKOD_MAP = {"kommunikation":"domain:mail","devops":"domain:itsm","security":"domain:sec","integration":"data.exchange","e-service":"front.portal",
 "datadelning":"data.opendata","cms":"web.cms","ramverk":"dev.frameworks","arkiv":"docs.archiving","network":"infra.network","sprakmodeller":"ai.assistants",
 "dataprocessering":"data.etl-quality","operativsystem":"domain:infra","utvecklarverktyg":"dev.tools","geodata":"domain:gis","utvecklingsplattform":"dev.forge",
 "ai":"domain:ai","ml":"ai.ml","dataanalys":"data.analytics","iot":"smart.iot","database":"infra.databases","databas":"infra.databases","webbanalys":"web.analytics",
 "e-learning":"edu.lms","crm":"front.crm","search":"web.search","projekthantering":"collab.projects","dokumentation":"collab.wiki","middleware":"data.exchange",
 "krav":"proc.eprocurement"}

# Curated canonical names of proprietary products seen in SILL 'similarExternalSoftwares' (proprietary status = editorial,
# based on the vendor's licence; the substitution link itself is the SILL record). Wikidata IDs used when the label is missing.
PROPRIETARY = {
 "1Password":"1Password","ABBYY":"ABBYY FineReader","ACDSee":"ACDSee","Acronis":"Acronis","Adobe After Effects":"Adobe After Effects","Adobe Dreamweaver":"Adobe Dreamweaver",
 "Adobe Illustrator":"Adobe Illustrator","Adobe Photoshop Elements":"Adobe Photoshop Elements","Adobe Photoshop Lightroom":"Adobe Lightroom","Adobe Premiere Elements":"Adobe Premiere Elements",
 "Adobe Premiere Pro":"Adobe Premiere Pro","Adobe XD":"Adobe XD","Affinity Photo":"Affinity Photo","Airtable":"Airtable","Algolia":"Algolia","AnyDesk":"AnyDesk",
 "ArcGIS":"Esri ArcGIS","ArcGIS Server":"Esri ArcGIS Server","Esri":"Esri ArcGIS","AutoCAD":"Autodesk AutoCAD","Autodesk Revit":"Autodesk Revit","Axiell":"Axiell","Axiell Collections":"Axiell Collections",
 "Azure Cognitive Search":"Azure AI Search","Calendly":"Calendly","ChatGPT":"ChatGPT","Clipchamp":"Microsoft Clipchamp","Contentful":"Contentful","Corel AfterShot Pro":"Corel AfterShot Pro",
 "CorelDRAW":"CorelDRAW","DataGrip":"JetBrains DataGrip","Dataiku":"Dataiku","Dashlane":"Dashlane","Docusign":"DocuSign","Dropbox":"Dropbox","Enpass":"Enpass","Evernote":"Evernote",
 "Figma":"Figma","FileMaker Pro Database, version 12":"FileMaker Pro","Fortinet":"Fortinet FortiGate","GeoConcept":"GeoConcept","GitHub":"GitHub","Google Chrome":"Google Chrome",
 "Google Docs":"Google Docs","Google Forms":"Google Forms","Google Hangouts":"Google Hangouts","Google Meet":"Google Meet","Google My Maps":"Google My Maps","Google Photos":"Google Photos",
 "Google Sheets":"Google Sheets","Google Talk":"Google Talk","GraphPad Prism":"GraphPad Prism","HubSpot":"HubSpot","Hyper-V":"Microsoft Hyper-V","IBM Db2":"IBM Db2",
 "IBM InfoSphere DataStage":"IBM InfoSphere DataStage","Informatica":"Informatica","InVision":"InVision","Jira":"Atlassian Jira","LabVIEW":"LabVIEW","MATLAB":"MATLAB","Maple":"Maple",
 "Microsoft Access":"Microsoft Access","Microsoft Dynamics 365 Sales":"Microsoft Dynamics 365","Microsoft Excel":"Microsoft Excel","Microsoft OneNote":"Microsoft OneNote",
 "Microsoft Outlook":"Microsoft Outlook","Microsoft Project":"Microsoft Project","Microsoft SharePoint":"Microsoft SharePoint","Microsoft Teams":"Microsoft Teams",
 "Microsoft Whiteboard":"Microsoft Whiteboard","Microsoft Windows":"Microsoft Windows","Microsoft Word":"Microsoft Word","MobaXterm":"MobaXterm","NetApp":"NetApp","Notion":"Notion","notion":"Notion",
 "Nutanix":"Nutanix","Opendatasoft":"Opendatasoft","Oracle Database":"Oracle Database","PaintShop Pro":"PaintShop Pro","PowerArchiver":"PowerArchiver","Pronote":"Pronote",
 "PyCharm":"JetBrains PyCharm Professional","Remedy":"BMC Remedy","Remote Desktop Services":"Microsoft Remote Desktop Services","Salesforce":"Salesforce","SAS":"SAS","SAS Viya":"SAS Viya",
 "Sibelius":"Sibelius","Skype for Business":"Skype for Business","Slack":"Slack","SolarWinds":"SolarWinds","SOLIDWORKS":"SOLIDWORKS","Splunk Inc.":"Splunk","Squarespace":"Squarespace",
 "Stata":"Stata","Stormshield":"Stormshield","Sublime Text":"Sublime Text","Tableau Software, Inc.":"Tableau","The Museum System":"The Museum System","Threema":"Threema",
 "VMware":"VMware","VMware ESXi":"VMware ESXi","VMware vSphere":"VMware vSphere","VMware Workstation Player":"VMware Workstation Player","WatchGuard":"WatchGuard","WeTransfer":"WeTransfer",
 "Webex by Cisco":"Cisco Webex","Webflow":"Webflow","WebStorm":"JetBrains WebStorm","WinRAR":"WinRAR","WinZip":"WinZip","Windows Movie Maker":"Windows Movie Maker","WordPad":"Microsoft WordPad",
 "XMind":"XMind","Zendesk":"Zendesk","Zoom":"Zoom","macOS":"Apple macOS","monday.com":"monday.com","SwissTransfer":"SwissTransfer","Viber":"Viber","Messenger":"Facebook Messenger",
 "Sketch Engine":"Sketch Engine","WordSmith":"WordSmith Tools","Tungsten Automation":"Tungsten Automation (Kofax)","Twilio":"Twilio","Firebase":"Google Firebase","Postman":"Postman",
 "Synology Inc.":"Synology DSM","EMC Isilon":"Dell EMC Isilon","Dell EMC Unity":"Dell EMC Unity","DataCore":"DataCore","Docaposte":"Docaposte (vendor services)","Sencha Ext JS":"Sencha Ext JS",
 "Q11255":"Microsoft Office","Q11266":"Microsoft PowerPoint","Q1049511":"WhatsApp","Q207902":"Adobe Acrobat","Q472277":"FastStone Image Viewer","Q129793":"Adobe Photoshop","Q866":"YouTube","Q9340":"Google Drive",
}
