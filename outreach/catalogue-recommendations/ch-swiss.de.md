<!-- DRAFT - NOT SENT. Machine-drafted translation of ch-swiss.en.md (en-draft: 2026-12-13), needs native review. Sending waits for the decisions in docs/OUTREACH-PLAN.md. -->
# Entwurf für eine Kontaktaufnahme: swiss auf GitHub
> Maschinell erstellte Übersetzung, muss muttersprachlich geprüft werden. / Machine-drafted, needs native review.

| | |
|---|---|
| Status | Entwurf, nicht versandt |
| Empfänger | Swiss Federal Chancellery (Schweizerische Bundeskanzlei) (Organisation) |
| Öffentliche Kontaktseite | https://www.bk.admin.ch/de/kontakt-bundeskanzlei |
| Katalog | https://github.com/swiss |
| Audit-Eintrag | https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-ch-swiss |
| Sprache | de (maschinell erstellte Übersetzung, muss muttersprachlich geprüft werden) |
| Audit-Datum | 2026-12-13 |

**Betreff:** swiss auf GitHub: einige Änderungen, die die Nachnutzung und Aktualisierung erleichtern würden

Sehr geehrte Damen und Herren

Wir sind das Hermes Center for Transparency and Digital Human Rights, ein italienischer gemeinnütziger Verein. Wir betreiben *Open Source First* (https://hermescenter.github.io/opensource1st/), ein offenes Forschungsprojekt dazu, wie öffentliche Verwaltungen in Europa Open-Source-Software bewerten und nachnutzen. In diesem Rahmen erfassen wir die Kataloge und Code-Plattformen (Forges), auf denen öffentliche Stellen Software zur Nachnutzung veröffentlichen, damit Verwaltungen, der EU Open Source Solutions Catalogue und Forschende sie finden können.

Am 2026-12-13 haben wir die 59 öffentlichen Repositories der Organisation über die GitHub API gelesen (GitHub-Organisation: https://github.com/swiss). Anschliessend haben wir mit zurückhaltenden automatisierten Anfragen (nur lesend, mit mindestens 5 Sekunden Abstand) geprüft, was die Organisation selbst in der Hand hat: ob die Repositories Standard-Metadaten (publiccode.yml), erkennbare Lizenzen und funktionierende Links enthalten und ob sie in einen mit dem EU OSS Catalogue föderierten Katalog gelangen. Die GitHub-Plattform selbst (API, Limits) wird nicht bewertet. Unsere Beobachtungen:

- Was gut funktioniert: 100 % von 59 Einträgen verweisen auf ein Repository; von 59 geprüften unterschiedlichen Repositories sind 100 % öffentlich erreichbar; 1 archiviert.
- publiccode.yml in mindestens 9 von 59 Repositories gefunden (15 %, GitHub code search, Untergrenze).
- Die Plattform erkennt bei 70 % der Repositories eine Lizenz (41 von 59 geprüft); 6 haben eine Lizenzdatei, die die Plattform nicht erkennt.
- Nicht unter den Quellkatalogen des EU OSS Catalogue (Facette vom 2026-12-12); 0 % der Einträge sind auch in einem föderierten Katalog verzeichnet.

Insgesamt erreicht diese GitHub-Organisation 57/100 bei den 7 unserer 18 Kriterien, die hier anwendbar sind. Dies ist keine Rangliste des Werts Ihrer Arbeit oder der von Ihnen veröffentlichten Software: Es beschreibt nur, wie leicht Maschinen die Daten heute nachnutzen können, und viele Lücken lassen sich rasch schliessen.

Unsere Vorschläge, nach Priorität geordnet:

1. **publiccode.yml in nachnutzbare Repositories aufnehmen** (mittlere Priorität). Fügen Sie jedem zur Nachnutzung gedachten Repository eine publiccode.yml-Datei hinzu (Beschreibung, Lizenz, Maintainer, publiccode.yml-Kategorien, Sprachen).
   *Warum:* publiccode.yml in mindestens 9 von 59 Repositories gefunden (15 %, GitHub code search, Untergrenze).
   *Nutzen:* Ihre Software wird automatisch in nationalen Katalogen und im EU OSS Catalogue auffindbar.
2. **Jedem Repository eine erkannte LICENSE-Datei hinzufügen** (mittlere Priorität). Fügen Sie Repositories ohne Lizenzdatei eine Standard-LICENSE-Datei (SPDX-Lizenz) hinzu, damit die Plattform sie erkennt.
   *Warum:* Die Plattform erkennt bei 70 % der Repositories eine Lizenz (41 von 59 geprüft); 6 haben eine Lizenzdatei, die die Plattform nicht erkennt.
   *Nutzen:* Code ohne erkennbare Lizenz kann von anderen Verwaltungen nicht rechtssicher nachgenutzt werden.
3. **Ihre Repositories in einen föderierten Katalog bringen** (mittlere Priorität). Verzeichnen Sie nachnutzbare Repositories im nationalen Katalog, der den EU OSS Catalogue speist (in der Regel durch Hinzufügen einer publiccode.yml).
   *Warum:* Nicht unter den Quellkatalogen des EU OSS Catalogue (Facette vom 2026-12-12); 0 % der Einträge sind auch in einem föderierten Katalog verzeichnet.
   *Nutzen:* Ihre Software erreicht ohne Zusatzaufwand Verwaltungen in der gesamten EU.

Alle Belege (Daten, Quellen, die von uns gestellte Anfrage und die erhaltene Antwort) sind öffentlich: https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-ch-swiss. Daten: https://hermescenter.github.io/eu-reuse-software-catalogue/api/catalogue-audit.json. Methode: https://github.com/hermescenter/eu-reuse-software-catalogue/blob/main/mapping/catalogue-audit/README.md.

Gerne unterstützen wir Sie, wenn es hilfreich ist: Wir können unseren Harvesting-Code (EUPL-1.2) teilen, einen neuen Export oder Feed vor der Veröffentlichung testen oder eine publiccode.yml-Vorlage prüfen. Sollte etwas, das wir geschrieben haben, falsch oder veraltet sein, teilen Sie es uns bitte mit; wir werden es öffentlich korrigieren.

Vielen Dank für die Veröffentlichung dieser GitHub-Organisation, die das Auffinden öffentlicher Software bereits heute erleichtert.

Freundliche Grüsse
Das Team von Open Source First, Hermes Center for Transparency and Digital Human Rights
https://hermescenter.github.io/opensource1st/ · https://github.com/hermescenter/opensource1st

*Wenn Sie keine weiteren Nachrichten von uns zu diesem Projekt erhalten möchten, antworten Sie bitte mit "no further contact" ("kein weiterer Kontakt"); wir werden dies vermerken und Ihnen nicht mehr schreiben.*
