<!-- DRAFT - NOT SENT. Machine-drafted translation of de-opencode-softwareverzeichnis.en.md (en-draft: 2026-12-13), needs native review. Sending waits for the decisions in docs/OUTREACH-PLAN.md. -->
# Entwurf für eine Kontaktaufnahme: openCoDE Softwareverzeichnis
> Maschinell erstellte Übersetzung, muss muttersprachlich geprüft werden. / Machine-drafted, needs native review.

| | |
|---|---|
| Status | Entwurf, nicht versandt |
| Empfänger | ZenDiS (Zentrum für Digitale Souveränität) for Bund and Länder (Organisation) |
| Öffentliche Kontaktseite | https://opencode.de/de/kontakt |
| Katalog | https://software.opencode.de/de/verzeichnis |
| Audit-Eintrag | https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-de-opencode-softwareverzeichnis |
| Sprache | de (maschinell erstellte Übersetzung, muss muttersprachlich geprüft werden) |
| Audit-Datum | 2026-12-13 |

**Betreff:** openCoDE Softwareverzeichnis: einige Änderungen, die die Nachnutzung und Aktualisierung erleichtern würden

Sehr geehrte Damen und Herren,

wir sind das Hermes Center for Transparency and Digital Human Rights, ein italienischer gemeinnütziger Verein. Wir betreiben *Open Source First* (https://hermescenter.github.io/opensource1st/), ein offenes Forschungsprojekt dazu, wie öffentliche Verwaltungen in Europa Open-Source-Software bewerten und nachnutzen. In diesem Rahmen erfassen wir die Kataloge und Code-Plattformen (Forges), auf denen öffentliche Stellen Software zur Nachnutzung veröffentlichen, damit Verwaltungen, der EU Open Source Solutions Catalogue und Forschende sie finden können.

Am 2026-12-13 haben wir 442 Einträge gelesen (Harvesting läuft noch) (Katalog: https://software.opencode.de/de/verzeichnis). Anschließend haben wir mit zurückhaltenden automatisierten Anfragen (nur lesend, mit mindestens 5 Sekunden Abstand) geprüft, wie leicht sich dieser Katalog maschinell kopieren und eine Kopie aktuell halten lässt. Unsere Beobachtungen:

- Was gut funktioniert: 352 von 442 Verzeichniseinträgen haben eine publiccode.yml in ihrem GitLab-Projekt (80 %).
- Was gut funktioniert: Quelle 'DE - Open Code' des EU OSS Catalogue mit 572 Lösungen (129 % der 442 hier gelesenen Einträge).
- Keine API für das kuratierte Verzeichnis gefunden; die Einträge wurden aus etwa 50 HTML-Ergebnisseiten ermittelt, anschließend wurden jedes GitLab-Projekt und seine publiccode.yml von gitlab.opencode.de gelesen.
- Kein Export des Verzeichnisses gefunden.
- openCoDE drosselt Anfragespitzen; das Harvesting verwendete 5-6 s Abstand zwischen Anfragen und bis zu 6 Wiederholungsversuche.

Insgesamt erreicht dieser Katalog 58/100 bei den 18 unserer 18 Kriterien, die hier anwendbar sind. Dies ist keine Rangliste des Werts Ihrer Arbeit oder der von Ihnen veröffentlichten Software: Es beschreibt nur, wie leicht Maschinen die Daten heute nachnutzen können, und viele Lücken lassen sich rasch schließen.

Unsere Vorschläge, nach Priorität geordnet:

1. **Eine dokumentierte, schlüsselfreie Lese-API anbieten** (hohe Priorität). Veröffentlichen Sie die Daten hinter den Katalogseiten als JSON über eine dokumentierte Nur-Lese-API (OpenAPI-Beschreibung), ohne Registrierung für den Lesezugriff.
   *Warum:* Keine API für das kuratierte Verzeichnis gefunden; die Einträge wurden aus etwa 50 HTML-Ergebnisseiten ermittelt, anschließend wurden jedes GitLab-Projekt und seine publiccode.yml von gitlab.opencode.de gelesen.
   *Nutzen:* Öffentliche Stellen, nationale und EU-Aggregatoren sowie Forschende können den Katalog ohne Scraping nachnutzen, und Ihre Server erhalten weniger und leichtere Anfragen.
2. **Einen vollständigen Gesamtexport veröffentlichen** (hohe Priorität). Stellen Sie einen vollständigen Export (JSON, CSV oder JSON-LD) unter einer stabilen URL bereit, mindestens täglich neu erzeugt, idealerweise auch im nationalen Open-Data-Portal.
   *Warum:* Kein Export des Verzeichnisses gefunden.
   *Nutzen:* Ein einziger Download ersetzt Tausende von Anfragen: einfacheres Spiegeln, Archivieren, Analysieren und Föderieren sowie weniger Last für den Katalog.
3. **Rate Limits dokumentieren und rücksichtsvolle Crawler zulassen** (mittlere Priorität). Veröffentlichen Sie die Limits, senden Sie standardisierte RateLimit- / Retry-After-Header und erlauben Sie identifizierten Forschungs-Crawlern mindestens etwa eine Anfrage pro Sekunde (oder bieten Sie stattdessen den Gesamtexport an).
   *Warum:* openCoDE drosselt Anfragespitzen; das Harvesting verwendete 5-6 s Abstand zwischen Anfragen und bis zu 6 Wiederholungsversuche.
   *Nutzen:* Das Einsammeln des gesamten Katalogs dauert Minuten statt Stunden, und gut programmierte Clients können sich automatisch anpassen.
4. **Einen Änderungsfeed oder einen updated-since-Filter hinzufügen** (mittlere Priorität). Bieten Sie einen Atom/RSS- oder JSON-Änderungsfeed oder einen `updated_since`-Filter in der API an und geben Sie pro Eintrag ein Datum der letzten Änderung aus.
   *Warum:* 80 % der Einträge tragen ein Datum der letzten Aktualisierung; die Sitemap enthält 456 lastmod-Daten; kein Änderungsfeed oder updated-since-Filter gefunden.
   *Nutzen:* Aggregatoren holen nur das Geänderte ab und halten Kopien mit einem Bruchteil der Anfragen aktuell.
5. **Lizenzen als SPDX-Kennungen angeben, übereinstimmend mit dem Code** (mittlere Priorität). Erfassen Sie jede Lizenz als SPDX-Kennung oder -Ausdruck und gleichen Sie sie mit der LICENSE-Datei im Repository ab.
   *Warum:* Lizenz bei 71 % von 442 Einträgen angegeben; 78 % der angegebenen Werte sind gültige SPDX-Kennungen/-Ausdrücke (68 verwenden veraltete SPDX-Kennungen).
   *Nutzen:* Beschaffende und Nachnutzende können die Lizenzkompatibilität automatisch prüfen; Abweichungen werden früh erkannt.

Alle Belege (Daten, Quellen, die von uns gestellte Anfrage und die erhaltene Antwort) sind öffentlich: https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-de-opencode-softwareverzeichnis. Daten: https://hermescenter.github.io/eu-reuse-software-catalogue/api/catalogue-audit.json. Methode: https://github.com/hermescenter/eu-reuse-software-catalogue/blob/main/mapping/catalogue-audit/README.md.

Gerne unterstützen wir Sie, wenn es hilfreich ist: Wir können unseren Harvesting-Code (EUPL-1.2) teilen, einen neuen Export oder Feed vor der Veröffentlichung testen oder eine publiccode.yml-Vorlage prüfen. Sollte etwas, das wir geschrieben haben, falsch oder veraltet sein, teilen Sie es uns bitte mit; wir werden es öffentlich korrigieren.

Vielen Dank für die Veröffentlichung dieses Katalogs, der das Auffinden öffentlicher Software bereits heute erleichtert.

Mit freundlichen Grüßen
Das Team von Open Source First, Hermes Center for Transparency and Digital Human Rights
https://hermescenter.github.io/opensource1st/ · https://github.com/hermescenter/opensource1st

*Wenn Sie keine weiteren Nachrichten von uns zu diesem Projekt erhalten möchten, antworten Sie bitte mit "no further contact" ("kein weiterer Kontakt"); wir werden dies vermerken und Ihnen nicht mehr schreiben.*
