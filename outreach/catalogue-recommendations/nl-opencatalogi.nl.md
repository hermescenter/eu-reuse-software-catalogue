<!-- DRAFT - NOT SENT. Machine-drafted translation of nl-opencatalogi.en.md (en-draft: 2026-12-13), needs native review. Sending waits for the decisions in docs/OUTREACH-PLAN.md. -->
# Concept voor outreach: OpenCatalogi
> Automatisch vertaald concept, moet door een moedertaalspreker worden nagekeken. / Machine-drafted, needs native review.

| | |
|---|---|
| Status | concept, niet verzonden |
| Geadresseerde | OpenCatalogi (Gemeente Rotterdam and participating municipalities; built by Conduction) (organisatie) |
| Openbare contactpagina | https://opencatalogi.nl |
| Catalogus | https://opencatalogi.nl/ |
| Auditvermelding | https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-nl-opencatalogi |
| Taal | nl (automatisch vertaald concept, moet door een moedertaalspreker worden nagekeken) |
| Auditdatum | 2026-12-13 |

**Onderwerp:** OpenCatalogi: enkele wijzigingen die hergebruik en actueel houden zouden vergemakkelijken

Geachte heer, mevrouw,

Wij zijn het Hermes Center for Transparency and Digital Human Rights, een Italiaanse vereniging zonder winstoogmerk. Wij voeren *Open Source First* uit (https://hermescenter.github.io/opensource1st/), een open onderzoeksproject naar de manier waarop overheidsorganisaties in Europa opensourcesoftware beoordelen en hergebruiken. In dat kader brengen wij de catalogi en codeplatforms (forges) in kaart waarop overheidsinstanties software voor hergebruik publiceren, zodat overheden, de EU Open Source Solutions Catalogue en onderzoekers die kunnen vinden.

Op 2026-12-13 hebben wij 1,611 vermeldingen gelezen (geaggregeerde catalogus: https://opencatalogi.nl/). Vervolgens hebben wij met beleefde geautomatiseerde verzoeken (alleen lezen, met minstens 5 seconden tussenpauze) gecontroleerd hoe gemakkelijk deze geaggregeerde catalogus machinaal kan worden gekopieerd en hoe een kopie actueel kan worden gehouden. Wat wij hebben vastgesteld:

- Wat goed werkt: openbare JSON API /api/components zonder sleutel; het API-toegangspunt verwijst naar Hydra-documentatie (docs.jsonld).
- Wat goed werkt: 100 % van 1,611 vermeldingen linkt naar een repository; van 1,372 gecontroleerde afzonderlijke repositories is 100 % openbaar bereikbaar (1 verdwenen (niet gevonden of geen DNS)); 258 gearchiveerd; 141 nog niet gecontroleerd.
- Geen export; pagina's bevatten elk gekoppeld object (ongeveer 95 MB per 200 componenten) en er is geen veldselectie.
- Licentie vermeld voor 16 % van 1,611 vermeldingen; 94 % van de vermelde waarden zijn geldige SPDX-identifiers/-expressies (4 gebruiken verouderde SPDX-id's); 16 van 97 vergelijkbare vermeldingen wijken af van de licentie die in de repository is gedetecteerd.
- 100 % van de vermeldingen heeft een datum van laatste bijwerking; geen wijzigingsfeed of updated-since-filter gevonden.

In totaal scoort deze geaggregeerde catalogus 50/100 op de 18 van onze 18 criteria die van toepassing zijn. Dit is geen rangschikking van de waarde van uw werk of van de software die u publiceert: het beschrijft alleen hoe gemakkelijk machines de gegevens vandaag kunnen hergebruiken, en veel tekortkomingen zijn snel te verhelpen.

Onze suggesties, in volgorde van prioriteit:

1. **Publiceer een volledige bulkexport** (hoge prioriteit). Bied een volledige export (JSON, CSV of JSON-LD) aan op een stabiele URL, minstens dagelijks opnieuw gegenereerd, bij voorkeur ook op het nationale open-dataportaal.
   *Waarom:* Geen export; pagina's bevatten elk gekoppeld object (ongeveer 95 MB per 200 componenten) en er is geen veldselectie.
   *Voordeel:* Eén download vervangt duizenden verzoeken: eenvoudiger spiegelen, archiveren, analyseren en federeren, en minder belasting voor de catalogus.
2. **Vermeld licenties als SPDX-identifiers, in overeenstemming met de code** (hoge prioriteit). Leg elke licentie vast als SPDX-identifier of -expressie en controleer die aan de hand van het LICENSE-bestand in de repository.
   *Waarom:* Licentie vermeld voor 16 % van 1,611 vermeldingen; 94 % van de vermelde waarden zijn geldige SPDX-identifiers/-expressies (4 gebruiken verouderde SPDX-id's); 16 van 97 vergelijkbare vermeldingen wijken af van de licentie die in de repository is gedetecteerd.
   *Voordeel:* Inkopers en hergebruikers kunnen licentiecompatibiliteit automatisch controleren; afwijkingen worden vroeg ontdekt.
3. **Voeg een wijzigingsfeed of een updated-since-filter toe** (gemiddelde prioriteit). Bied een Atom/RSS- of JSON-wijzigingsfeed aan, of een `updated_since`-filter op de API, en vermeld per vermelding een datum van laatste wijziging.
   *Waarom:* 100 % van de vermeldingen heeft een datum van laatste bijwerking; geen wijzigingsfeed of updated-since-filter gevonden.
   *Voordeel:* Aggregators halen alleen op wat gewijzigd is en houden kopieën actueel met een fractie van de verzoeken.
4. **Bied een standaard metadataformaat aan** (gemiddelde prioriteit). Stel elke vermelding beschikbaar als publiccode.yml (en de catalogus als DCAT-AP / ADMS-AP of schema.org SoftwareSourceCode), naast uw eigen formaat.
   *Waarom:* Componentschema afgeleid van publiccode.yml; 103 van 1,611 componenten bevatten een volledige publiccode.yml.
   *Voordeel:* De EU OSS Catalogue en andere nationale catalogi kunnen uw vermeldingen oogsten zonder speciaal ontwikkelde parsers.
5. **Vermeld een open licentie voor de catalogusmetadata** (gemiddelde prioriteit). Publiceer een expliciete open licentie (bijv. CC0, CC BY 4.0 of de nationale open licentie) voor de catalogusmetadata.
   *Waarom:* Geen licentie voor de catalogusmetadata gevonden (onze registratie: 'EUPL-1.2 (software)', geraadpleegd op 2026-12-12).
   *Voordeel:* Anderen mogen de catalogusgegevens rechtmatig kopiëren, federeren en opnieuw publiceren.

Al het bewijsmateriaal (data, bronnen, het verzoek dat wij hebben gedaan en het antwoord dat wij kregen) is openbaar: https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-nl-opencatalogi. Gegevens: https://hermescenter.github.io/eu-reuse-software-catalogue/api/catalogue-audit.json. Methode: https://github.com/hermescenter/eu-reuse-software-catalogue/blob/main/mapping/catalogue-audit/README.md.

Wij helpen graag als dat nuttig is: wij kunnen onze harvestingcode (EUPL-1.2) delen, een nieuwe export of feed testen voordat u die publiceert, of een publiccode.yml-sjabloon nakijken. Als iets wat wij hebben geschreven onjuist of verouderd is, laat het ons dan weten; wij zullen het openbaar corrigeren.

Dank u voor het publiceren van deze geaggregeerde catalogus, die publieke software nu al gemakkelijker vindbaar maakt.

Met vriendelijke groet,
Het team van Open Source First, Hermes Center for Transparency and Digital Human Rights
https://hermescenter.github.io/opensource1st/ · https://github.com/hermescenter/opensource1st

*Als u geen verdere berichten van ons over dit project wenst te ontvangen, antwoord dan met "no further contact" ("geen verder contact"); wij zullen dat vastleggen en u niet meer schrijven.*
