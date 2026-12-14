<!-- DRAFT - NOT SENT. Machine-drafted translation of se-digg.en.md (en-draft: 2026-12-13), needs native review. Sending waits for the decisions in docs/OUTREACH-PLAN.md. -->
# Utkast till kontakt: diggsweden på GitHub
> Maskinöversatt utkast, behöver granskas av en modersmålstalare. / Machine-drafted, needs native review.

| | |
|---|---|
| Status | utkast, ej skickat |
| Mottagare | Digg - Agency for Digital Government (Myndigheten för digital förvaltning) (organisation) |
| Offentlig kontaktsida | https://www.digg.se/om-oss/kontakta-oss |
| Katalog | https://github.com/diggsweden |
| Post i granskningen | https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-se-digg |
| Språk | sv (maskinöversatt, behöver granskas av en modersmålstalare) |
| Granskningsdatum | 2026-12-13 |

**Ämne:** diggsweden på GitHub: några ändringar som skulle göra den lättare att återanvända och hålla uppdaterad

Hej,

Vi är Hermes Center for Transparency and Digital Human Rights, en italiensk ideell förening. Vi driver *Open Source First* (https://hermescenter.github.io/opensource1st/), ett öppet forskningsprojekt om hur offentliga förvaltningar i Europa utvärderar och återanvänder programvara med öppen källkod. Inom projektet kartlägger vi de kataloger och kodplattformar (forges) där offentliga organ publicerar programvara för återanvändning, så att förvaltningar, EU Open Source Solutions Catalogue och forskare kan hitta den.

Den 2026-12-13 läste vi organisationens 95 publika repositorier via GitHub API (GitHub-organisation: https://github.com/diggsweden). Därefter kontrollerade vi, med hänsynsfulla automatiserade förfrågningar (endast läsning, minst 5 sekunders mellanrum), det som organisationen själv har kontroll över: om repositorierna har standardiserad metadata (publiccode.yml), igenkännbara licenser och fungerande länkar, och om de når en katalog som är federerad med EU OSS Catalogue. Själva GitHub-plattformen (API, begränsningar) bedöms inte. Detta observerade vi:

- Det här fungerar bra: 100 % av 95 poster länkar till ett repositorium; av 95 unika kontrollerade repositorier är 100 % offentligt nåbara; 44 arkiverade.
- publiccode.yml hittades i minst 11 av 95 repositorier (12 %, GitHub-kodsökning, nedre gräns).
- Plattformen identifierar en licens för 53 % av repositorierna (50 av 95 kontrollerade); 1 har en licensfil som plattformen inte känner igen.
- Ingår inte bland källkatalogerna för EU OSS Catalogue (facett från 2026-12-12); 2 % av dess poster finns också i en federerad katalog.

Sammantaget får den 57/100 på de 7 av våra 18 kriterier som är tillämpliga på den. Detta är ingen rangordning av värdet av ert arbete eller av den programvara ni publicerar: det beskriver endast hur lätt maskiner kan återanvända uppgifterna i dag, och många brister går snabbt att åtgärda.

Våra förslag, i prioritetsordning:

1. **Lägg till publiccode.yml i återanvändbara repositorier** (medelhög prioritet). Lägg till en publiccode.yml-fil i varje repositorium som är avsett för återanvändning (beskrivning, licens, förvaltare, publiccode.yml-kategorier, språk).
   *Varför:* publiccode.yml hittades i minst 11 av 95 repositorier (12 %, GitHub-kodsökning, nedre gräns).
   *Nytta:* Er programvara blir automatiskt sökbar i nationella kataloger och i EU OSS Catalogue.
2. **Lägg till en igenkänd LICENSE-fil i varje repositorium** (medelhög prioritet). Lägg till en standardiserad LICENSE-fil (SPDX-licens) i de repositorier som saknar en, så att plattformen identifierar den.
   *Varför:* Plattformen identifierar en licens för 53 % av repositorierna (50 av 95 kontrollerade); 1 har en licensfil som plattformen inte känner igen.
   *Nytta:* Kod utan identifierbar licens kan inte återanvändas på ett säkert sätt av andra förvaltningar.
3. **Få in era repositorier i en federerad katalog** (medelhög prioritet). Förteckna återanvändbara repositorier i den nationella katalog som matar EU OSS Catalogue (vanligen genom att lägga till publiccode.yml).
   *Varför:* Ingår inte bland källkatalogerna för EU OSS Catalogue (facett från 2026-12-12); 2 % av dess poster finns också i en federerad katalog.
   *Nytta:* Er programvara når förvaltningar i hela EU utan extra arbete.

All dokumentation (datum, källor, den förfrågan vi gjorde och det svar vi fick) är offentlig: https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-se-digg. Data: https://hermescenter.github.io/eu-reuse-software-catalogue/api/catalogue-audit.json. Metod: https://github.com/hermescenter/eu-reuse-software-catalogue/blob/main/mapping/catalogue-audit/README.md.

Vi hjälper gärna till om det är till nytta: vi kan dela vår insamlingskod (EUPL-1.2), testa en ny export eller ett nytt flöde innan ni publicerar det, eller granska en publiccode.yml-mall. Om något vi har skrivit är felaktigt eller inaktuellt, meddela oss så rättar vi det offentligt.

Tack för att ni publicerar denna GitHub-organisation: den gör redan offentlig programvara lättare att hitta.

Med vänliga hälsningar,
Open Source First-teamet, Hermes Center for Transparency and Digital Human Rights
https://hermescenter.github.io/opensource1st/ · https://github.com/hermescenter/opensource1st

*Om ni föredrar att inte få fler meddelanden från oss om detta projekt, svara "no further contact" ("ingen ytterligare kontakt"), så noterar vi det och skriver inte igen.*
