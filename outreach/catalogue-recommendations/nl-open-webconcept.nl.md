<!-- DRAFT - NOT SENT. Machine-drafted translation of nl-open-webconcept.en.md (en-draft: 2026-12-13), needs native review. Sending waits for the decisions in docs/OUTREACH-PLAN.md. -->
# Concept voor outreach: OpenWebconcept op GitHub
> Automatisch vertaald concept, moet door een moedertaalspreker worden nagekeken. / Machine-drafted, needs native review.

| | |
|---|---|
| Status | concept, niet verzonden |
| Geadresseerde | Open Webconcept (municipal community) (organisatie) |
| Openbare contactpagina | https://openwebconcept.nl/ |
| Catalogus | https://github.com/OpenWebconcept |
| Auditvermelding | https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-nl-open-webconcept |
| Taal | nl (automatisch vertaald concept, moet door een moedertaalspreker worden nagekeken) |
| Auditdatum | 2026-12-13 |

**Onderwerp:** OpenWebconcept op GitHub: enkele wijzigingen die hergebruik en actueel houden zouden vergemakkelijken

Geachte heer, mevrouw,

Wij zijn het Hermes Center for Transparency and Digital Human Rights, een Italiaanse vereniging zonder winstoogmerk. Wij voeren *Open Source First* uit (https://hermescenter.github.io/opensource1st/), een open onderzoeksproject naar de manier waarop overheidsorganisaties in Europa opensourcesoftware beoordelen en hergebruiken. In dat kader brengen wij de catalogi en codeplatforms (forges) in kaart waarop overheidsinstanties software voor hergebruik publiceren, zodat overheden, de EU Open Source Solutions Catalogue en onderzoekers die kunnen vinden.

Op 2026-12-13 hebben wij de 60 openbare repositories van de organisatie gelezen via de GitHub API (GitHub-organisatie: https://github.com/OpenWebconcept). Vervolgens hebben wij met beleefde geautomatiseerde verzoeken (alleen lezen, met minstens 5 seconden tussenpauze) gecontroleerd wat de organisatie zelf in handen heeft: of de repositories standaardmetadata (publiccode.yml), herkenbare licenties en werkende links bevatten, en of zij terechtkomen in een catalogus die gefedereerd is met de EU OSS Catalogue. Het GitHub-platform zelf (API, limieten) wordt niet beoordeeld. Wat wij hebben vastgesteld:

- Wat goed werkt: 100 % van 60 vermeldingen linkt naar een repository; van 60 gecontroleerde afzonderlijke repositories is 100 % openbaar bereikbaar; 3 gearchiveerd.
- GitHub code search vond geen publiccode.yml in de 60 repositories.
- Het codeplatform detecteert een licentie voor 78 % van de repositories (47 van 60 gecontroleerd); 2 hebben een licentiebestand dat het codeplatform niet herkent.
- Niet opgenomen in de broncatalogi van de EU OSS Catalogue (facet van 2026-12-12); 93 % van de vermeldingen staat ook in een gefedereerde catalogus.

In totaal scoort deze GitHub-organisatie 50/100 op de 7 van onze 18 criteria die van toepassing zijn. Dit is geen rangschikking van de waarde van uw werk of van de software die u publiceert: het beschrijft alleen hoe gemakkelijk machines de gegevens vandaag kunnen hergebruiken, en veel tekortkomingen zijn snel te verhelpen.

Onze suggesties, in volgorde van prioriteit:

1. **Voeg publiccode.yml toe aan herbruikbare repositories** (hoge prioriteit). Voeg een publiccode.yml-bestand toe aan elke repository die bedoeld is voor hergebruik (beschrijving, licentie, beheerder, publiccode.yml-categorieën, talen).
   *Waarom:* GitHub code search vond geen publiccode.yml in de 60 repositories.
   *Voordeel:* Uw software wordt automatisch vindbaar in nationale catalogi en in de EU OSS Catalogue.
2. **Voeg aan elke repository een herkend LICENSE-bestand toe** (gemiddelde prioriteit). Voeg een standaard LICENSE-bestand (SPDX-licentie) toe aan repositories die er geen hebben, zodat het codeplatform de licentie herkent.
   *Waarom:* Het codeplatform detecteert een licentie voor 78 % van de repositories (47 van 60 gecontroleerd); 2 hebben een licentiebestand dat het codeplatform niet herkent.
   *Voordeel:* Code zonder herkenbare licentie kan niet veilig door andere overheden worden hergebruikt.
3. **Zorg dat uw repositories in een gefedereerde catalogus terechtkomen** (lage prioriteit). Neem herbruikbare repositories op in de nationale catalogus die de EU OSS Catalogue voedt (meestal door publiccode.yml toe te voegen).
   *Waarom:* Niet opgenomen in de broncatalogi van de EU OSS Catalogue (facet van 2026-12-12); 93 % van de vermeldingen staat ook in een gefedereerde catalogus.
   *Voordeel:* Uw software bereikt zonder extra werk overheden in de hele EU.
4. **Voeg een zichtbaar contact- of feedbackkanaal toe** (lage prioriteit). Link naar een contactpagina, issuetracker of functioneel adres voor vragen en correcties over de catalogusgegevens.
   *Waarom:* Geen contactpagina gevonden (geen contactlink op de startpagina); alternatief: https://github.com/OpenWebconcept.
   *Voordeel:* Gebruikers en harvesters kunnen fouten melden, waardoor de catalogus accuraat blijft.

Al het bewijsmateriaal (data, bronnen, het verzoek dat wij hebben gedaan en het antwoord dat wij kregen) is openbaar: https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-nl-open-webconcept. Gegevens: https://hermescenter.github.io/eu-reuse-software-catalogue/api/catalogue-audit.json. Methode: https://github.com/hermescenter/eu-reuse-software-catalogue/blob/main/mapping/catalogue-audit/README.md.

Wij helpen graag als dat nuttig is: wij kunnen onze harvestingcode (EUPL-1.2) delen, een nieuwe export of feed testen voordat u die publiceert, of een publiccode.yml-sjabloon nakijken. Als iets wat wij hebben geschreven onjuist of verouderd is, laat het ons dan weten; wij zullen het openbaar corrigeren.

Dank u voor het publiceren van deze GitHub-organisatie, die publieke software nu al gemakkelijker vindbaar maakt.

Met vriendelijke groet,
Het team van Open Source First, Hermes Center for Transparency and Digital Human Rights
https://hermescenter.github.io/opensource1st/ · https://github.com/hermescenter/opensource1st

*Als u geen verdere berichten van ons over dit project wenst te ontvangen, antwoord dan met "no further contact" ("geen verder contact"); wij zullen dat vastleggen en u niet meer schrijven.*
