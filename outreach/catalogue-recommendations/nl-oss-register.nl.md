<!-- DRAFT - NOT SENT. Machine-drafted translation of nl-oss-register.en.md (en-draft: 2026-12-13), needs native review. Sending waits for the decisions in docs/OUTREACH-PLAN.md. -->
# Concept voor outreach: Open Source Register (developer.overheid.nl)
> Automatisch vertaald concept, moet door een moedertaalspreker worden nagekeken. / Machine-drafted, needs native review.

| | |
|---|---|
| Status | concept, niet verzonden |
| Geadresseerde | Developer Overheid (Dutch government, Ministry of the Interior / Logius) (organisatie) |
| Openbare contactpagina | https://developer.overheid.nl/contact |
| Catalogus | https://oss.developer.overheid.nl/ |
| Auditvermelding | https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-nl-oss-register |
| Taal | nl (automatisch vertaald concept, moet door een moedertaalspreker worden nagekeken) |
| Auditdatum | 2026-12-13 |

**Onderwerp:** Open Source Register (developer.overheid.nl): enkele wijzigingen die hergebruik en actueel houden zouden vergemakkelijken

Geachte heer, mevrouw,

Wij zijn het Hermes Center for Transparency and Digital Human Rights, een Italiaanse vereniging zonder winstoogmerk. Wij voeren *Open Source First* uit (https://hermescenter.github.io/opensource1st/), een open onderzoeksproject naar de manier waarop overheidsorganisaties in Europa opensourcesoftware beoordelen en hergebruiken. In dat kader brengen wij de catalogi en codeplatforms (forges) in kaart waarop overheidsinstanties software voor hergebruik publiceren, zodat overheden, de EU Open Source Solutions Catalogue en onderzoekers die kunnen vinden.

Op 2026-12-13 hebben wij 3,238 vermeldingen gelezen (register: https://oss.developer.overheid.nl/). Vervolgens hebben wij met beleefde geautomatiseerde verzoeken (alleen lezen, met minstens 5 seconden tussenpauze) gecontroleerd hoe gemakkelijk dit register machinaal kan worden gekopieerd en hoe een kopie actueel kan worden gehouden. Wat wij hebben vastgesteld:

- Wat goed werkt: 100 % van 3,238 vermeldingen linkt naar een repository; van 2,804 gecontroleerde afzonderlijke repositories is 100 % openbaar bereikbaar; 434 nog niet gecontroleerd.
- Geen open bulkexport gevonden.
- Licentie vermeld voor 0 % van 3,238 vermeldingen; 0 % van de vermelde waarden zijn geldige SPDX-identifiers/-expressies.
- Er bestaat een JSON API, maar die antwoordt zonder geregistreerde sleutel met HTTP 401 'Missing credentials (Authorization or x-api-key)'; de lijst is daarom uit server-gerenderde pagina's gelezen.

In totaal scoort dit register 56/100 op de 18 van onze 18 criteria die van toepassing zijn. Dit is geen rangschikking van de waarde van uw werk of van de software die u publiceert: het beschrijft alleen hoe gemakkelijk machines de gegevens vandaag kunnen hergebruiken, en veel tekortkomingen zijn snel te verhelpen.

Onze suggesties, in volgorde van prioriteit:

1. **Publiceer een volledige bulkexport** (hoge prioriteit). Bied een volledige export (JSON, CSV of JSON-LD) aan op een stabiele URL, minstens dagelijks opnieuw gegenereerd, bij voorkeur ook op het nationale open-dataportaal.
   *Waarom:* Geen open bulkexport gevonden.
   *Voordeel:* Eén download vervangt duizenden verzoeken: eenvoudiger spiegelen, archiveren, analyseren en federeren, en minder belasting voor de catalogus.
2. **Vermeld licenties als SPDX-identifiers, in overeenstemming met de code** (hoge prioriteit). Leg elke licentie vast als SPDX-identifier of -expressie en controleer die aan de hand van het LICENSE-bestand in de repository.
   *Waarom:* Licentie vermeld voor 0 % van 3,238 vermeldingen; 0 % van de vermelde waarden zijn geldige SPDX-identifiers/-expressies.
   *Voordeel:* Inkopers en hergebruikers kunnen licentiecompatibiliteit automatisch controleren; afwijkingen worden vroeg ontdekt.
3. **Maak leestoegang tot de API mogelijk zonder sleutel** (gemiddelde prioriteit). Behoud API-sleutels voor schrijftoegang of zeer grote volumes, maar laat iedereen de openbare catalogusgegevens zonder registratie lezen.
   *Waarom:* Er bestaat een JSON API, maar die antwoordt zonder geregistreerde sleutel met HTTP 401 'Missing credentials (Authorization or x-api-key)'; de lijst is daarom uit server-gerenderde pagina's gelezen.
   *Voordeel:* Neemt de belangrijkste drempel weg voor hergebruik door andere overheden en voor federatie, zonder verlies van controle over de gegevens.
4. **Voeg een wijzigingsfeed of een updated-since-filter toe** (gemiddelde prioriteit). Bied een Atom/RSS- of JSON-wijzigingsfeed aan, of een `updated_since`-filter op de API, en vermeld per vermelding een datum van laatste wijziging.
   *Waarom:* 100 % van de vermeldingen heeft een datum van laatste bijwerking; geen wijzigingsfeed of updated-since-filter gevonden.
   *Voordeel:* Aggregators halen alleen op wat gewijzigd is en houden kopieën actueel met een fractie van de verzoeken.
5. **Bied een standaard metadataformaat aan** (gemiddelde prioriteit). Stel elke vermelding beschikbaar als publiccode.yml (en de catalogus als DCAT-AP / ADMS-AP of schema.org SoftwareSourceCode), naast uw eigen formaat.
   *Waarom:* Het register toont of een repository een publiccode.yml heeft (130 van 3,238 vermeldingen) en een volledigheidsscore; organisaties hebben TOOI-identifiers.
   *Voordeel:* De EU OSS Catalogue en andere nationale catalogi kunnen uw vermeldingen oogsten zonder speciaal ontwikkelde parsers.

Al het bewijsmateriaal (data, bronnen, het verzoek dat wij hebben gedaan en het antwoord dat wij kregen) is openbaar: https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-nl-oss-register. Gegevens: https://hermescenter.github.io/eu-reuse-software-catalogue/api/catalogue-audit.json. Methode: https://github.com/hermescenter/eu-reuse-software-catalogue/blob/main/mapping/catalogue-audit/README.md.

Wij helpen graag als dat nuttig is: wij kunnen onze harvestingcode (AGPL-3.0) delen, een nieuwe export of feed testen voordat u die publiceert, of een publiccode.yml-sjabloon nakijken. Als iets wat wij hebben geschreven onjuist of verouderd is, laat het ons dan weten; wij zullen het openbaar corrigeren.

Dank u voor het publiceren van dit register, dat publieke software nu al gemakkelijker vindbaar maakt.

Met vriendelijke groet,
Het team van Open Source First, Hermes Center for Transparency and Digital Human Rights
https://hermescenter.github.io/opensource1st/ · https://github.com/hermescenter/opensource1st

*Als u geen verdere berichten van ons over dit project wenst te ontvangen, antwoord dan met "no further contact" ("geen verder contact"); wij zullen dat vastleggen en u niet meer schrijven.*
