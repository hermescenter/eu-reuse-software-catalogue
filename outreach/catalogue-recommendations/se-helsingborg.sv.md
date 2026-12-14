<!-- DRAFT - NOT SENT. Machine-drafted translation of se-helsingborg.en.md (en-draft: 2026-12-13), needs native review. Sending waits for the decisions in docs/OUTREACH-PLAN.md. -->
# Utkast till kontakt: helsingborg-stad på GitHub
> Maskinöversatt utkast, behöver granskas av en modersmålstalare. / Machine-drafted, needs native review.

| | |
|---|---|
| Status | utkast, ej skickat |
| Mottagare | City of Helsingborg (Helsingborgs stad) (organisation) |
| Offentlig kontaktsida | https://helsingborg.se/kommun-och-politik/kontakt-och-paverkan/kontakta-kommunen/ |
| Katalog | https://github.com/helsingborg-stad |
| Post i granskningen | https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-se-helsingborg |
| Språk | sv (maskinöversatt, behöver granskas av en modersmålstalare) |
| Granskningsdatum | 2026-12-13 |

**Ämne:** helsingborg-stad på GitHub: några ändringar som skulle göra den lättare att återanvända och hålla uppdaterad

Hej,

Vi är Hermes Center for Transparency and Digital Human Rights, en italiensk ideell förening. Vi driver *Open Source First* (https://hermescenter.github.io/opensource1st/), ett öppet forskningsprojekt om hur offentliga förvaltningar i Europa utvärderar och återanvänder programvara med öppen källkod. Inom projektet kartlägger vi de kataloger och kodplattformar (forges) där offentliga organ publicerar programvara för återanvändning, så att förvaltningar, EU Open Source Solutions Catalogue och forskare kan hitta den.

Den 2026-12-13 läste vi organisationens 382 publika repositorier via GitHub API (GitHub-organisation: https://github.com/helsingborg-stad). Därefter kontrollerade vi, med hänsynsfulla automatiserade förfrågningar (endast läsning, minst 5 sekunders mellanrum), det som organisationen själv har kontroll över: om repositorierna har standardiserad metadata (publiccode.yml), igenkännbara licenser och fungerande länkar, och om de når en katalog som är federerad med EU OSS Catalogue. Själva GitHub-plattformen (API, begränsningar) bedöms inte. Detta observerade vi:

- Det här fungerar bra: 100 % av 382 poster länkar till ett repositorium; av 382 unika kontrollerade repositorier är 100 % offentligt nåbara; 223 arkiverade.
- GitHub-kodsökningen hittade ingen publiccode.yml i de 382 repositorierna.
- Plattformen identifierar en licens för 61 % av repositorierna (234 av 382 kontrollerade); 12 har en licensfil som plattformen inte känner igen.
- Ingår inte bland källkatalogerna för EU OSS Catalogue (facett från 2026-12-12); 0 % av dess poster finns också i en federerad katalog.

Sammantaget får den 50/100 på de 7 av våra 18 kriterier som är tillämpliga på den. Detta är ingen rangordning av värdet av ert arbete eller av den programvara ni publicerar: det beskriver endast hur lätt maskiner kan återanvända uppgifterna i dag, och många brister går snabbt att åtgärda.

Våra förslag, i prioritetsordning:

1. **Lägg till publiccode.yml i återanvändbara repositorier** (hög prioritet). Lägg till en publiccode.yml-fil i varje repositorium som är avsett för återanvändning (beskrivning, licens, förvaltare, publiccode.yml-kategorier, språk).
   *Varför:* GitHub-kodsökningen hittade ingen publiccode.yml i de 382 repositorierna.
   *Nytta:* Er programvara blir automatiskt sökbar i nationella kataloger och i EU OSS Catalogue.
2. **Lägg till en igenkänd LICENSE-fil i varje repositorium** (medelhög prioritet). Lägg till en standardiserad LICENSE-fil (SPDX-licens) i de repositorier som saknar en, så att plattformen identifierar den.
   *Varför:* Plattformen identifierar en licens för 61 % av repositorierna (234 av 382 kontrollerade); 12 har en licensfil som plattformen inte känner igen.
   *Nytta:* Kod utan identifierbar licens kan inte återanvändas på ett säkert sätt av andra förvaltningar.
3. **Få in era repositorier i en federerad katalog** (medelhög prioritet). Förteckna återanvändbara repositorier i den nationella katalog som matar EU OSS Catalogue (vanligen genom att lägga till publiccode.yml).
   *Varför:* Ingår inte bland källkatalogerna för EU OSS Catalogue (facett från 2026-12-12); 0 % av dess poster finns också i en federerad katalog.
   *Nytta:* Er programvara når förvaltningar i hela EU utan extra arbete.

All dokumentation (datum, källor, den förfrågan vi gjorde och det svar vi fick) är offentlig: https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-se-helsingborg. Data: https://hermescenter.github.io/eu-reuse-software-catalogue/api/catalogue-audit.json. Metod: https://github.com/hermescenter/eu-reuse-software-catalogue/blob/main/mapping/catalogue-audit/README.md.

Vi hjälper gärna till om det är till nytta: vi kan dela vår insamlingskod (AGPL-3.0), testa en ny export eller ett nytt flöde innan ni publicerar det, eller granska en publiccode.yml-mall. Om något vi har skrivit är felaktigt eller inaktuellt, meddela oss så rättar vi det offentligt.

Tack för att ni publicerar denna GitHub-organisation: den gör redan offentlig programvara lättare att hitta.

Med vänliga hälsningar,
Open Source First-teamet, Hermes Center for Transparency and Digital Human Rights
https://hermescenter.github.io/opensource1st/ · https://github.com/hermescenter/opensource1st

*Om ni föredrar att inte få fler meddelanden från oss om detta projekt, svara "no further contact" ("ingen ytterligare kontakt"), så noterar vi det och skriver inte igen.*
