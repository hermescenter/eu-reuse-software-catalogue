<!-- DRAFT - NOT SENT. Machine-drafted translation of de-opencode.en.md (en-draft: 2026-12-13), needs native review. Sending waits for the decisions in docs/OUTREACH-PLAN.md. -->
# Entwurf für eine Kontaktaufnahme: openCode (Open CoDE)
> Maschinell erstellte Übersetzung, muss muttersprachlich geprüft werden. / Machine-drafted, needs native review.

| | |
|---|---|
| Status | Entwurf, nicht versandt |
| Empfänger | ZenDiS (Zentrum für Digitale Souveränität) for Bund and Länder (Organisation) |
| Öffentliche Kontaktseite | https://opencode.de/de/kontakt |
| Katalog | https://gitlab.opencode.de |
| Audit-Eintrag | https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-de-opencode |
| Sprache | de (maschinell erstellte Übersetzung, muss muttersprachlich geprüft werden) |
| Audit-Datum | 2026-12-13 |

**Betreff:** openCode (Open CoDE): einige Änderungen, die die Nachnutzung und Aktualisierung erleichtern würden

Sehr geehrte Damen und Herren,

wir sind das Hermes Center for Transparency and Digital Human Rights, ein italienischer gemeinnütziger Verein. Wir betreiben *Open Source First* (https://hermescenter.github.io/opensource1st/), ein offenes Forschungsprojekt dazu, wie öffentliche Verwaltungen in Europa Open-Source-Software bewerten und nachnutzen. In diesem Rahmen erfassen wir die Kataloge und Code-Plattformen (Forges), auf denen öffentliche Stellen Software zur Nachnutzung veröffentlichen, damit Verwaltungen, der EU Open Source Solutions Catalogue und Forschende sie finden können.

Am 2026-12-13 haben wir die 3,542 öffentlichen Projekte gelesen, die die anonyme GitLab API liefert (öffentliche Code-Plattform: https://gitlab.opencode.de). Anschließend haben wir mit zurückhaltenden automatisierten Anfragen (nur lesend, mit mindestens 5 Sekunden Abstand) geprüft, wie leicht sich diese öffentliche Code-Plattform maschinell kopieren und eine Kopie aktuell halten lässt. Unsere Beobachtungen:

- Was gut funktioniert: Anonyme GitLab v4 API (von der Plattform-Software dokumentiert); am 2026-12-13 vollständig gelesen.
- Was gut funktioniert: 100 % von 3,542 Einträgen verweisen auf ein Repository; von 532 geprüften unterschiedlichen Repositories sind 99 % öffentlich erreichbar (3 nicht mehr vorhanden (nicht gefunden oder kein DNS)); 3,010 noch nicht geprüft.
- openCoDE drosselt Anfragespitzen: Die Harvester verwenden 6 s Abstand zwischen Anfragen und bis zu 6 Wiederholungsversuche.
- Mindestens 572 Projekte veröffentlichen eine gültige publiccode.yml (Lösungen, die der EU OSS Catalogue aus der Quelle 'DE - Open Code' einsammelt), d. h. 16 % von 3,542 öffentlichen Projekten.
- Kein Export; für die vollständige Projektliste ist die seitenweise abgefragte API nötig.

Insgesamt erreicht diese öffentliche Code-Plattform 73/100 bei den 15 unserer 18 Kriterien, die hier anwendbar sind. Dies ist keine Rangliste des Werts Ihrer Arbeit oder der von Ihnen veröffentlichten Software: Es beschreibt nur, wie leicht Maschinen die Daten heute nachnutzen können, und viele Lücken lassen sich rasch schließen.

Unsere Vorschläge, nach Priorität geordnet:

1. **Rate Limits dokumentieren und rücksichtsvolle Crawler zulassen** (mittlere Priorität). Veröffentlichen Sie die Limits, senden Sie standardisierte RateLimit- / Retry-After-Header und erlauben Sie identifizierten Forschungs-Crawlern mindestens etwa eine Anfrage pro Sekunde (oder bieten Sie stattdessen den Gesamtexport an).
   *Warum:* openCoDE drosselt Anfragespitzen: Die Harvester verwenden 6 s Abstand zwischen Anfragen und bis zu 6 Wiederholungsversuche.
   *Nutzen:* Das Einsammeln des gesamten Katalogs dauert Minuten statt Stunden, und gut programmierte Clients können sich automatisch anpassen.
2. **Ein Standard-Metadatenformat bereitstellen** (mittlere Priorität). Stellen Sie jeden Eintrag als publiccode.yml bereit (und den Katalog als DCAT-AP / ADMS-AP oder schema.org SoftwareSourceCode), zusätzlich zu Ihrem eigenen Format.
   *Warum:* Mindestens 572 Projekte veröffentlichen eine gültige publiccode.yml (Lösungen, die der EU OSS Catalogue aus der Quelle 'DE - Open Code' einsammelt), d. h. 16 % von 3,542 öffentlichen Projekten.
   *Nutzen:* Der EU OSS Catalogue und andere nationale Kataloge können Ihre Einträge ohne eigens entwickelte Parser einsammeln.
3. **Einen vollständigen Gesamtexport veröffentlichen** (niedrige Priorität). Stellen Sie einen vollständigen Export (JSON, CSV oder JSON-LD) unter einer stabilen URL bereit, mindestens täglich neu erzeugt, idealerweise auch im nationalen Open-Data-Portal.
   *Warum:* Kein Export; für die vollständige Projektliste ist die seitenweise abgefragte API nötig.
   *Nutzen:* Ein einziger Download ersetzt Tausende von Anfragen: einfacheres Spiegeln, Archivieren, Analysieren und Föderieren sowie weniger Last für den Katalog.
4. **Mit dem EU OSS Catalogue föderieren** (niedrige Priorität). Registrieren Sie den Katalog (oder seinen publiccode.yml-Feed) als Quelle des EU Open Source Solutions Catalogue.
   *Warum:* Quelle 'DE - Open Code' des EU OSS Catalogue mit 572 Lösungen (16 % der 3,542 hier gelesenen Einträge).
   *Nutzen:* Ihre Einträge erreichen ohne Zusatzaufwand Verwaltungen in der gesamten EU.
5. **Eine strukturierte pflegende Organisation angeben** (niedrige Priorität). Geben Sie jedem Eintrag ein Feld für die pflegende Organisation mit einer Kennung (nationales Organisationsregister, Wikidata o. Ä.).
   *Warum:* Herausgeber = Name der obersten Gruppe bei 100 % der Projekte; keine Organisationskennung.
   *Nutzen:* Nachnutzende wissen, an wen sie sich wenden können, und Kataloge lassen sich über die Organisation verknüpfen.

Alle Belege (Daten, Quellen, die von uns gestellte Anfrage und die erhaltene Antwort) sind öffentlich: https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-de-opencode. Daten: https://hermescenter.github.io/eu-reuse-software-catalogue/api/catalogue-audit.json. Methode: https://github.com/hermescenter/eu-reuse-software-catalogue/blob/main/mapping/catalogue-audit/README.md.

Gerne unterstützen wir Sie, wenn es hilfreich ist: Wir können unseren Harvesting-Code (EUPL-1.2) teilen, einen neuen Export oder Feed vor der Veröffentlichung testen oder eine publiccode.yml-Vorlage prüfen. Sollte etwas, das wir geschrieben haben, falsch oder veraltet sein, teilen Sie es uns bitte mit; wir werden es öffentlich korrigieren.

Vielen Dank für die Veröffentlichung dieser öffentlichen Code-Plattform, die das Auffinden öffentlicher Software bereits heute erleichtert.

Mit freundlichen Grüßen
Das Team von Open Source First, Hermes Center for Transparency and Digital Human Rights
https://hermescenter.github.io/opensource1st/ · https://github.com/hermescenter/opensource1st

*Wenn Sie keine weiteren Nachrichten von uns zu diesem Projekt erhalten möchten, antworten Sie bitte mit "no further contact" ("kein weiterer Kontakt"); wir werden dies vermerken und Ihnen nicht mehr schreiben.*
