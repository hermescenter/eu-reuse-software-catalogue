<!-- DRAFT - NOT SENT. Machine-drafted translation of de-muenchen-opensource.en.md (en-draft: 2026-12-13), needs native review. Sending waits for the decisions in docs/OUTREACH-PLAN.md. -->
# Entwurf für eine Kontaktaufnahme: it-at-m auf GitHub
> Maschinell erstellte Übersetzung, muss muttersprachlich geprüft werden. / Machine-drafted, needs native review.

| | |
|---|---|
| Status | Entwurf, nicht versandt |
| Empfänger | City of Munich - it@M / OSPO (Landeshauptstadt München) (Organisation) |
| Öffentliche Kontaktseite | https://opensource.muenchen.de/impress.html |
| Katalog | https://github.com/it-at-m |
| Audit-Eintrag | https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-de-muenchen-opensource |
| Sprache | de (maschinell erstellte Übersetzung, muss muttersprachlich geprüft werden) |
| Audit-Datum | 2026-12-13 |

**Betreff:** it-at-m auf GitHub: einige Änderungen, die die Nachnutzung und Aktualisierung erleichtern würden

Sehr geehrte Damen und Herren,

wir sind das Hermes Center for Transparency and Digital Human Rights, ein italienischer gemeinnütziger Verein. Wir betreiben *Open Source First* (https://hermescenter.github.io/opensource1st/), ein offenes Forschungsprojekt dazu, wie öffentliche Verwaltungen in Europa Open-Source-Software bewerten und nachnutzen. In diesem Rahmen erfassen wir die Kataloge und Code-Plattformen (Forges), auf denen öffentliche Stellen Software zur Nachnutzung veröffentlichen, damit Verwaltungen, der EU Open Source Solutions Catalogue und Forschende sie finden können.

Am 2026-12-13 haben wir die 228 öffentlichen Repositories der Organisation über die GitHub API gelesen (GitHub-Organisation: https://github.com/it-at-m). Anschließend haben wir mit zurückhaltenden automatisierten Anfragen (nur lesend, mit mindestens 5 Sekunden Abstand) geprüft, was die Organisation selbst in der Hand hat: ob die Repositories Standard-Metadaten (publiccode.yml), erkennbare Lizenzen und funktionierende Links enthalten und ob sie in einen mit dem EU OSS Catalogue föderierten Katalog gelangen. Die GitHub-Plattform selbst (API, Limits) wird nicht bewertet. Unsere Beobachtungen:

- Was gut funktioniert: 100 % von 228 Einträgen verweisen auf ein Repository; von 228 geprüften unterschiedlichen Repositories sind 100 % öffentlich erreichbar; 45 archiviert.
- Was gut funktioniert: Die Plattform erkennt bei 84 % der Repositories eine Lizenz (192 von 228 geprüft); 9 haben eine Lizenzdatei, die die Plattform nicht erkennt.
- publiccode.yml in mindestens 5 von 228 Repositories gefunden (2 %, GitHub code search, Untergrenze).
- Nicht unter den Quellkatalogen des EU OSS Catalogue (Facette vom 2026-12-12); 0 % der Einträge sind auch in einem föderierten Katalog verzeichnet.

Insgesamt erreicht diese GitHub-Organisation 64/100 bei den 7 unserer 18 Kriterien, die hier anwendbar sind. Dies ist keine Rangliste des Werts Ihrer Arbeit oder der von Ihnen veröffentlichten Software: Es beschreibt nur, wie leicht Maschinen die Daten heute nachnutzen können, und viele Lücken lassen sich rasch schließen.

Unsere Vorschläge, nach Priorität geordnet:

1. **publiccode.yml in nachnutzbare Repositories aufnehmen** (mittlere Priorität). Fügen Sie jedem zur Nachnutzung gedachten Repository eine publiccode.yml-Datei hinzu (Beschreibung, Lizenz, Maintainer, publiccode.yml-Kategorien, Sprachen).
   *Warum:* publiccode.yml in mindestens 5 von 228 Repositories gefunden (2 %, GitHub code search, Untergrenze).
   *Nutzen:* Ihre Software wird automatisch in nationalen Katalogen und im EU OSS Catalogue auffindbar.
2. **Ihre Repositories in einen föderierten Katalog bringen** (mittlere Priorität). Verzeichnen Sie nachnutzbare Repositories im nationalen Katalog, der den EU OSS Catalogue speist (in der Regel durch Hinzufügen einer publiccode.yml).
   *Warum:* Nicht unter den Quellkatalogen des EU OSS Catalogue (Facette vom 2026-12-12); 0 % der Einträge sind auch in einem föderierten Katalog verzeichnet.
   *Nutzen:* Ihre Software erreicht ohne Zusatzaufwand Verwaltungen in der gesamten EU.

Alle Belege (Daten, Quellen, die von uns gestellte Anfrage und die erhaltene Antwort) sind öffentlich: https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-de-muenchen-opensource. Daten: https://hermescenter.github.io/eu-reuse-software-catalogue/api/catalogue-audit.json. Methode: https://github.com/hermescenter/eu-reuse-software-catalogue/blob/main/mapping/catalogue-audit/README.md.

Gerne unterstützen wir Sie, wenn es hilfreich ist: Wir können unseren Harvesting-Code (AGPL-3.0) teilen, einen neuen Export oder Feed vor der Veröffentlichung testen oder eine publiccode.yml-Vorlage prüfen. Sollte etwas, das wir geschrieben haben, falsch oder veraltet sein, teilen Sie es uns bitte mit; wir werden es öffentlich korrigieren.

Vielen Dank für die Veröffentlichung dieser GitHub-Organisation, die das Auffinden öffentlicher Software bereits heute erleichtert.

Mit freundlichen Grüßen
Das Team von Open Source First, Hermes Center for Transparency and Digital Human Rights
https://hermescenter.github.io/opensource1st/ · https://github.com/hermescenter/opensource1st

*Wenn Sie keine weiteren Nachrichten von uns zu diesem Projekt erhalten möchten, antworten Sie bitte mit "no further contact" ("kein weiterer Kontakt"); wir werden dies vermerken und Ihnen nicht mehr schreiben.*
