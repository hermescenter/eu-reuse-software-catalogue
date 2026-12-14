<!-- DRAFT - NOT SENT. Machine-drafted translation of dk-digst-github.en.md (en-draft: 2026-12-13), needs native review. Sending waits for the decisions in docs/OUTREACH-PLAN.md. -->
# Udkast til henvendelse: digst på GitHub
> Maskinoversat udkast, skal gennemgås af en person med dansk som modersmål. / Machine-drafted, needs native review.

| | |
|---|---|
| Status | udkast, ikke sendt |
| Modtager | Danish Agency for Digital Government (Digitaliseringsstyrelsen) (organisation) |
| Offentlig kontaktside | https://digst.dk |
| Katalog | https://github.com/digst |
| Post i gennemgangen | https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-dk-digst-github |
| Sprog | da (maskinoversat, skal gennemgås af en person med dansk som modersmål) |
| Dato for gennemgang | 2026-12-13 |

**Emne:** digst på GitHub: nogle få ændringer, der ville gøre den lettere at genbruge og holde opdateret

Goddag,

Vi er Hermes Center for Transparency and Digital Human Rights, en italiensk almennyttig forening. Vi driver *Open Source First* (https://hermescenter.github.io/opensource1st/), et åbent forskningsprojekt om, hvordan offentlige myndigheder i Europa vurderer og genbruger open source-software. Som en del af projektet kortlægger vi de kataloger og kodeplatforme (forges), hvor offentlige myndigheder offentliggør software til genbrug, så myndigheder, EU Open Source Solutions Catalogue og forskere kan finde den.

Den 2026-12-13 læste vi organisationens 46 offentlige repositorier via GitHub API (GitHub-organisation: https://github.com/digst). Derefter kontrollerede vi med hensynsfulde automatiserede forespørgsler (kun læsning, mindst 5 sekunders mellemrum), hvad organisationen selv har kontrol over: om repositorierne har standardiserede metadata (publiccode.yml), genkendelige licenser og fungerende links, og om de når et katalog, der er fødereret med EU OSS Catalogue. Selve GitHub-platformen (API, begrænsninger) indgår ikke i vurderingen. Det observerede vi:

- Det fungerer godt: 100 % af 46 poster linker til et repositorium; af 46 forskellige kontrollerede repositorier er 100 % offentligt tilgængelige.
- GitHub-kodesøgningen fandt ingen publiccode.yml i de 46 repositorier.
- Platformen registrerer en licens for 11 % af repositorierne (5 af 46 kontrollerede); 3 har en licensfil, som platformen ikke genkender.
- Ikke blandt kildekatalogerne for EU OSS Catalogue (facet af 2026-12-12); 0 % af dets poster er også opført i et fødereret katalog.

Samlet scorer den 36/100 på de 7 af vores 18 kriterier, der er relevante for den. Dette er ikke en rangering af værdien af jeres arbejde eller af den software, I offentliggør: det beskriver kun, hvor let maskiner kan genbruge dataene i dag, og mange mangler kan hurtigt udbedres.

Vores forslag i prioriteret rækkefølge:

1. **Tilføj publiccode.yml til genbrugelige repositorier** (høj prioritet). Tilføj en publiccode.yml-fil til hvert repositorium, der er beregnet til genbrug (beskrivelse, licens, vedligeholder, publiccode.yml-kategorier, sprog).
   *Hvorfor:* GitHub-kodesøgningen fandt ingen publiccode.yml i de 46 repositorier.
   *Fordel:* Jeres software bliver automatisk synlig i nationale kataloger og i EU OSS Catalogue.
2. **Tilføj en genkendt LICENSE-fil til hvert repositorium** (høj prioritet). Tilføj en standard LICENSE-fil (SPDX-licens) til de repositorier, der ikke har en, så platformen kan registrere den.
   *Hvorfor:* Platformen registrerer en licens for 11 % af repositorierne (5 af 46 kontrollerede); 3 har en licensfil, som platformen ikke genkender.
   *Fordel:* Kode uden en registrerbar licens kan ikke genbruges sikkert af andre myndigheder.
3. **Få jeres repositorier ind i et fødereret katalog** (middel prioritet). Opfør genbrugelige repositorier i det nationale katalog, der leverer data til EU OSS Catalogue (normalt ved at tilføje publiccode.yml).
   *Hvorfor:* Ikke blandt kildekatalogerne for EU OSS Catalogue (facet af 2026-12-12); 0 % af dets poster er også opført i et fødereret katalog.
   *Fordel:* Jeres software når myndigheder i hele EU uden ekstra arbejde.
4. **Tilføj en synlig kontakt- eller feedbackkanal** (lav prioritet). Link til en kontaktside, en issue tracker eller en funktionspostkasse til spørgsmål og rettelser vedrørende katalogdata.
   *Hvorfor:* Ingen kontaktside fundet (forsiden svarede ikke på vores forespørgsel (timeout eller forbindelsesfejl)); alternativ: https://github.com/digst.
   *Fordel:* Brugere og høstere kan indberette fejl, hvilket holder kataloget korrekt.

Al dokumentation (datoer, kilder, den forespørgsel vi foretog, og det svar vi fik) er offentlig: https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-dk-digst-github. Data: https://hermescenter.github.io/eu-reuse-software-catalogue/api/catalogue-audit.json. Metode: https://github.com/hermescenter/eu-reuse-software-catalogue/blob/main/mapping/catalogue-audit/README.md.

Vi hjælper gerne, hvis det kan være nyttigt: vi kan dele vores høstningskode (EUPL-1.2), teste en ny eksport eller et nyt feed, før I offentliggør det, eller gennemgå en publiccode.yml-skabelon. Hvis noget af det, vi har skrevet, er forkert eller forældet, så giv os besked, og vi retter det offentligt.

Tak, fordi I offentliggør denne GitHub-organisation: den gør det allerede lettere at finde offentlig software.

Med venlig hilsen
Open Source First-teamet, Hermes Center for Transparency and Digital Human Rights
https://hermescenter.github.io/opensource1st/ · https://github.com/hermescenter/opensource1st

*Hvis I foretrækker ikke at modtage flere henvendelser fra os om dette projekt, så svar "no further contact" ("ingen yderligere kontakt"), så noterer vi det og skriver ikke igen.*
