<!-- DRAFT - NOT SENT. Machine-drafted translation of nl-code-overheid.en.md (en-draft: 2026-12-13), needs native review. Sending waits for the decisions in docs/OUTREACH-PLAN.md. -->
# Concept voor outreach: code.overheid.nl
> Automatisch vertaald concept, moet door een moedertaalspreker worden nagekeken. / Machine-drafted, needs native review.

| | |
|---|---|
| Status | concept, niet verzonden |
| Geadresseerde | Dutch government (Ministry of the Interior and Kingdom Relations) (Ministerie van Binnenlandse Zaken en Koninkrijksrelaties) (organisatie) |
| Openbare contactpagina | https://code.overheid.nl |
| Catalogus | https://code.overheid.nl |
| Auditvermelding | https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-nl-code-overheid |
| Taal | nl (automatisch vertaald concept, moet door een moedertaalspreker worden nagekeken) |
| Auditdatum | 2026-12-13 |

**Onderwerp:** code.overheid.nl: enkele wijzigingen die hergebruik en actueel houden zouden vergemakkelijken

Geachte heer, mevrouw,

Wij zijn het Hermes Center for Transparency and Digital Human Rights, een Italiaanse vereniging zonder winstoogmerk. Wij voeren *Open Source First* uit (https://hermescenter.github.io/opensource1st/), een open onderzoeksproject naar de manier waarop overheidsorganisaties in Europa opensourcesoftware beoordelen en hergebruiken. In dat kader brengen wij de catalogi en codeplatforms (forges) in kaart waarop overheidsinstanties software voor hergebruik publiceren, zodat overheden, de EU Open Source Solutions Catalogue en onderzoekers die kunnen vinden.

Op 2026-12-13 hebben wij de 248 openbare projecten gelezen die de anonieme Forgejo API teruggeeft (openbaar codeplatform: https://code.overheid.nl). Vervolgens hebben wij met beleefde geautomatiseerde verzoeken (alleen lezen, met minstens 5 seconden tussenpauze) gecontroleerd hoe gemakkelijk dit openbare codeplatform machinaal kan worden gekopieerd en hoe een kopie actueel kan worden gehouden. Wat wij hebben vastgesteld:

- Wat goed werkt: anonieme Forgejo v1 API (gedocumenteerd door de platformsoftware); volledig gelezen op 2026-12-13.
- Wat goed werkt: 100 % van 248 vermeldingen linkt naar een repository; van 248 gecontroleerde afzonderlijke repositories is 100 % openbaar bereikbaar.
- Repositories hebben een bijwerkdatum en kunnen op bijwerking worden gesorteerd (sort=updated); er is geen updated-since-filter of wijzigingsfeed.
- 2 % van de vermeldingen is gekoppeld aan de gedeelde taxonomie (publiccode.yml-categorieën of een via een crosswalk gekoppelde woordenlijst); 23 % heeft een categorie of tag.
- Geen throttling waargenomen bij één verzoek per 5 s, maar geen rate-limit-headers of gedocumenteerde limieten van de instantie.

In totaal scoort dit openbare codeplatform 68/100 op de 14 van onze 18 criteria die van toepassing zijn. Dit is geen rangschikking van de waarde van uw werk of van de software die u publiceert: het beschrijft alleen hoe gemakkelijk machines de gegevens vandaag kunnen hergebruiken, en veel tekortkomingen zijn snel te verhelpen.

Onze suggesties, in volgorde van prioriteit:

1. **Voeg een wijzigingsfeed of een updated-since-filter toe** (gemiddelde prioriteit). Bied een Atom/RSS- of JSON-wijzigingsfeed aan, of een `updated_since`-filter op de API, en vermeld per vermelding een datum van laatste wijziging.
   *Waarom:* Repositories hebben een bijwerkdatum en kunnen op bijwerking worden gesorteerd (sort=updated); er is geen updated-since-filter of wijzigingsfeed.
   *Voordeel:* Aggregators halen alleen op wat gewijzigd is en houden kopieën actueel met een fractie van de verzoeken.
2. **Classificeer vermeldingen met een gedeelde woordenlijst** (gemiddelde prioriteit). Voeg publiccode.yml-categorieën (of een andere gedeelde woordenlijst) toe naast uw eigen categorieën of tags.
   *Waarom:* 2 % van de vermeldingen is gekoppeld aan de gedeelde taxonomie (publiccode.yml-categorieën of een via een crosswalk gekoppelde woordenlijst); 23 % heeft een categorie of tag.
   *Voordeel:* Vermeldingen worden vergelijkbaar tussen catalogi en doorzoekbaar op functie in de EU OSS Catalogue.
3. **Documenteer de rate limits** (lage prioriteit). Vermeld de limieten in de API-documentatie en stuur standaard RateLimit- / Retry-After-headers mee.
   *Waarom:* Geen throttling waargenomen bij één verzoek per 5 s, maar geen rate-limit-headers of gedocumenteerde limieten van de instantie.
   *Voordeel:* Clients kunnen hun tempo automatisch aanpassen in plaats van te gissen, en niemand wordt onverwacht geblokkeerd.
4. **Publiceer een volledige bulkexport** (lage prioriteit). Bied een volledige export (JSON, CSV of JSON-LD) aan op een stabiele URL, minstens dagelijks opnieuw gegenereerd, bij voorkeur ook op het nationale open-dataportaal.
   *Waarom:* Geen export; voor de volledige projectlijst is de gepagineerde API nodig.
   *Voordeel:* Eén download vervangt duizenden verzoeken: eenvoudiger spiegelen, archiveren, analyseren en federeren, en minder belasting voor de catalogus.
5. **Federeer met de EU OSS Catalogue** (lage prioriteit). Registreer de catalogus (of de publiccode.yml-feed ervan) als bron van de EU Open Source Solutions Catalogue.
   *Waarom:* Niet opgenomen in de broncatalogi van de EU OSS Catalogue (facet van 2026-12-12); 63 % van de vermeldingen staat ook in een gefedereerde catalogus.
   *Voordeel:* Uw vermeldingen bereiken zonder extra werk overheden in de hele EU.

Al het bewijsmateriaal (data, bronnen, het verzoek dat wij hebben gedaan en het antwoord dat wij kregen) is openbaar: https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-nl-code-overheid. Gegevens: https://hermescenter.github.io/eu-reuse-software-catalogue/api/catalogue-audit.json. Methode: https://github.com/hermescenter/eu-reuse-software-catalogue/blob/main/mapping/catalogue-audit/README.md.

Wij helpen graag als dat nuttig is: wij kunnen onze harvestingcode (EUPL-1.2) delen, een nieuwe export of feed testen voordat u die publiceert, of een publiccode.yml-sjabloon nakijken. Als iets wat wij hebben geschreven onjuist of verouderd is, laat het ons dan weten; wij zullen het openbaar corrigeren.

Dank u voor het publiceren van dit openbare codeplatform, dat publieke software nu al gemakkelijker vindbaar maakt.

Met vriendelijke groet,
Het team van Open Source First, Hermes Center for Transparency and Digital Human Rights
https://hermescenter.github.io/opensource1st/ · https://github.com/hermescenter/opensource1st

*Als u geen verdere berichten van ons over dit project wenst te ontvangen, antwoord dan met "no further contact" ("geen verder contact"); wij zullen dat vastleggen en u niet meer schrijven.*
