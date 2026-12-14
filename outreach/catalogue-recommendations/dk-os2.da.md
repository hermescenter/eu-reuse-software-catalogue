<!-- DRAFT - NOT SENT. Machine-drafted translation of dk-os2.en.md (en-draft: 2026-12-13), needs native review. Sending waits for the decisions in docs/OUTREACH-PLAN.md. -->
# Udkast til henvendelse: OS2 product portfolio (OS2 IT-løsninger)
> Maskinoversat udkast, skal gennemgås af en person med dansk som modersmål. / Machine-drafted, needs native review.

| | |
|---|---|
| Status | udkast, ikke sendt |
| Modtager | OS2 - Offentligt digitaliseringsfællesskab (organisation) |
| Offentlig kontaktside | https://www.os2.eu/kontakt |
| Katalog | https://www.os2.eu/os2-it-loesninger |
| Post i gennemgangen | https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-dk-os2 |
| Sprog | da (maskinoversat, skal gennemgås af en person med dansk som modersmål) |
| Dato for gennemgang | 2026-12-13 |

**Emne:** OS2 product portfolio (OS2 IT-løsninger): nogle få ændringer, der ville gøre det lettere at genbruge og holde opdateret

Goddag,

Vi er Hermes Center for Transparency and Digital Human Rights, en italiensk almennyttig forening. Vi driver *Open Source First* (https://hermescenter.github.io/opensource1st/), et åbent forskningsprojekt om, hvordan offentlige myndigheder i Europa vurderer og genbruger open source-software. Som en del af projektet kortlægger vi de kataloger og kodeplatforme (forges), hvor offentlige myndigheder offentliggør software til genbrug, så myndigheder, EU Open Source Solutions Catalogue og forskere kan finde den.

Den 2026-12-13 læste vi 36 poster (katalog: https://www.os2.eu/os2-it-loesninger). Derefter kontrollerede vi med hensynsfulde automatiserede forespørgsler (kun læsning, mindst 5 sekunders mellemrum), hvor let det er at kopiere dette katalog maskinelt og at holde en kopi opdateret. Det observerede vi:

- Ingen API- eller JSON-eksport fundet; 36 produktsider blev læst som HTML, og links til repositorier blev udtrukket fra dem.
- Ingen eksport fundet.
- Produktsider uden maskinlæsbare softwaremetadata; links til repositorier er undertiden indpakket i Outlook 'safelinks'.

Samlet scorer det 47/100 på de 17 af vores 18 kriterier, der er relevante for det. Dette er ikke en rangering af værdien af jeres arbejde eller af den software, I offentliggør: det beskriver kun, hvor let maskiner kan genbruge dataene i dag, og mange mangler kan hurtigt udbedres.

Vores forslag i prioriteret rækkefølge:

1. **Tilbyd et dokumenteret, skrivebeskyttet API uden nøgle** (høj prioritet). Offentliggør dataene bag katalogsiderne som JSON via et dokumenteret, skrivebeskyttet API (OpenAPI-beskrivelse) uden krav om registrering for læseadgang.
   *Hvorfor:* Ingen API- eller JSON-eksport fundet; 36 produktsider blev læst som HTML, og links til repositorier blev udtrukket fra dem.
   *Fordel:* Offentlige myndigheder, nationale og europæiske aggregatorer og forskere kan genbruge kataloget uden scraping, og jeres servere modtager færre og lettere forespørgsler.
2. **Offentliggør en komplet samlet eksport** (høj prioritet). Stil en komplet eksport (JSON, CSV eller JSON-LD) til rådighed på en stabil URL, genereret mindst dagligt, ideelt set også på den nationale portal for åbne data.
   *Hvorfor:* Ingen eksport fundet.
   *Fordel:* Én download erstatter tusindvis af forespørgsler: lettere spejling, arkivering, analyse og føderering og mindre belastning af kataloget.
3. **Udstil et standardiseret metadataformat** (høj prioritet). Udstil hver post som publiccode.yml (og kataloget som DCAT-AP / ADMS-AP eller schema.org SoftwareSourceCode) ved siden af jeres eget format.
   *Hvorfor:* Produktsider uden maskinlæsbare softwaremetadata; links til repositorier er undertiden indpakket i Outlook 'safelinks'.
   *Fordel:* EU OSS Catalogue og andre nationale kataloger kan høste jeres poster uden specialudviklede parsere.
4. **Angiv licenser som SPDX-identifikatorer, i overensstemmelse med koden** (høj prioritet). Registrér hver licens som en SPDX-identifikator eller et SPDX-udtryk, og kontrollér den mod LICENSE-filen i repositoriet.
   *Hvorfor:* Licens angivet for 0 % af 36 poster; 0 % af de angivne værdier er gyldige SPDX-identifikatorer/-udtryk.
   *Fordel:* Indkøbere og genbrugere kan kontrollere licenskompatibilitet automatisk; uoverensstemmelser opdages tidligt.
5. **Kontrollér links til repositorier, og ret døde eller private links** (høj prioritet). Kør en periodisk linkkontrol af repositorie-URL'er; ret flyttede links, markér arkiverede projekter, og fjern eller markér private/døde links.
   *Hvorfor:* 31 % af 36 poster linker til et repositorium; af 11 forskellige kontrollerede repositorier er 91 % offentligt tilgængelige (1 forsvundet (ikke fundet eller ingen DNS)).
   *Fordel:* Brugere og offentlige indkøbere kan altid se koden; døde links undergraver tilliden til kataloget.

Al dokumentation (datoer, kilder, den forespørgsel vi foretog, og det svar vi fik) er offentlig: https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-dk-os2. Data: https://hermescenter.github.io/eu-reuse-software-catalogue/api/catalogue-audit.json. Metode: https://github.com/hermescenter/eu-reuse-software-catalogue/blob/main/mapping/catalogue-audit/README.md.

Vi hjælper gerne, hvis det kan være nyttigt: vi kan dele vores høstningskode (AGPL-3.0), teste en ny eksport eller et nyt feed, før I offentliggør det, eller gennemgå en publiccode.yml-skabelon. Hvis noget af det, vi har skrevet, er forkert eller forældet, så giv os besked, og vi retter det offentligt.

Tak, fordi I offentliggør dette katalog: det gør det allerede lettere at finde offentlig software.

Med venlig hilsen
Open Source First-teamet, Hermes Center for Transparency and Digital Human Rights
https://hermescenter.github.io/opensource1st/ · https://github.com/hermescenter/opensource1st

*Hvis I foretrækker ikke at modtage flere henvendelser fra os om dette projekt, så svar "no further contact" ("ingen yderligere kontakt"), så noterer vi det og skriver ikke igen.*
