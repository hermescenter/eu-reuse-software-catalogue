<!-- DRAFT - NOT SENT. Machine-drafted translation of se-offentligkod.en.md (en-draft: 2026-12-13), needs native review. Sending waits for the decisions in docs/OUTREACH-PLAN.md. -->
# Utkast till kontakt: offentligkod.se
> Maskinöversatt utkast, behöver granskas av en modersmålstalare. / Machine-drafted, needs native review.

| | |
|---|---|
| Status | utkast, ej skickat |
| Mottagare | NOSAD network (Swedish public-sector open-source community) (organisation) |
| Offentlig kontaktsida | https://offentligkod.se |
| Katalog | https://offentligkod.se |
| Post i granskningen | https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-se-offentligkod |
| Språk | sv (maskinöversatt, behöver granskas av en modersmålstalare) |
| Granskningsdatum | 2026-12-13 |

**Ämne:** offentligkod.se: några ändringar som skulle göra den lättare att återanvända och hålla uppdaterad

Hej,

Vi är Hermes Center for Transparency and Digital Human Rights, en italiensk ideell förening. Vi driver *Open Source First* (https://hermescenter.github.io/opensource1st/), ett öppet forskningsprojekt om hur offentliga förvaltningar i Europa utvärderar och återanvänder programvara med öppen källkod. Inom projektet kartlägger vi de kataloger och kodplattformar (forges) där offentliga organ publicerar programvara för återanvändning, så att förvaltningar, EU Open Source Solutions Catalogue och forskare kan hitta den.

Den 2026-12-13 läste vi 166 poster (katalog: https://offentligkod.se). Därefter kontrollerade vi, med hänsynsfulla automatiserade förfrågningar (endast läsning, minst 5 sekunders mellanrum), hur lätt det är att kopiera denna katalog maskinellt och att hålla en kopia uppdaterad. Detta observerade vi:

- Det här fungerar bra: Offentlig JSON på /api/ ('katalog'-array), ingen nyckel krävs.
- Det här fungerar bra: Hela katalogen i ett enda JSON-svar.
- Endast egna fält (name, description, url, keyword, user organisations); inget fält för publiccode.yml-länk, licens eller repositorium.
- Licens angiven för 0 % av 166 poster; 0 % av de angivna värdena är giltiga SPDX-identifierare/-uttryck.
- 34 % av 166 poster länkar till ett repositorium; av 54 unika kontrollerade repositorier är 98 % offentligt nåbara (1 kan inte läsas som ett git-repositorium via någon väg (inte en git-URL, TLS, tidsgräns överskriden eller anslutning nekad)); 1 arkiverat; 2 ännu inte kontrollerade.

Sammantaget får den 44/100 på de 17 av våra 18 kriterier som är tillämpliga på den. Detta är ingen rangordning av värdet av ert arbete eller av den programvara ni publicerar: det beskriver endast hur lätt maskiner kan återanvända uppgifterna i dag, och många brister går snabbt att åtgärda.

Våra förslag, i prioritetsordning:

1. **Tillhandahåll ett standardiserat metadataformat** (hög prioritet). Exponera varje post som publiccode.yml (och katalogen som DCAT-AP / ADMS-AP eller schema.org SoftwareSourceCode), vid sidan av ert eget format.
   *Varför:* Endast egna fält (name, description, url, keyword, user organisations); inget fält för publiccode.yml-länk, licens eller repositorium.
   *Nytta:* EU OSS Catalogue och andra nationella kataloger kan hämta era poster utan specialanpassade parsrar.
2. **Ange licenser som SPDX-identifierare, i överensstämmelse med koden** (hög prioritet). Registrera varje licens som en SPDX-identifierare eller ett SPDX-uttryck och stäm av den mot LICENSE-filen i repositoriet.
   *Varför:* Licens angiven för 0 % av 166 poster; 0 % av de angivna värdena är giltiga SPDX-identifierare/-uttryck.
   *Nytta:* Upphandlare och återanvändare kan kontrollera licenskompatibilitet automatiskt; avvikelser upptäcks tidigt.
3. **Kontrollera repositorielänkar och åtgärda döda eller privata länkar** (hög prioritet). Kör en regelbunden länkkontroll av repositorie-URL:er; rätta flyttade länkar, markera arkiverade projekt och ta bort eller flagga privata/döda länkar.
   *Varför:* 34 % av 166 poster länkar till ett repositorium; av 54 unika kontrollerade repositorier är 98 % offentligt nåbara (1 kan inte läsas som ett git-repositorium via någon väg (inte en git-URL, TLS, tidsgräns överskriden eller anslutning nekad)); 1 arkiverat; 2 ännu inte kontrollerade.
   *Nytta:* Användare och offentliga upphandlare kan alltid granska koden; trasiga länkar undergräver förtroendet för katalogen.
4. **Lägg till ett ändringsflöde eller ett updated-since-filter** (medelhög prioritet). Erbjud ett ändringsflöde i Atom/RSS eller JSON, eller ett `updated_since`-filter i API:et, och visa ett datum för senaste ändring för varje post.
   *Varför:* 0 % av posterna har ett datum för senaste uppdatering; inget ändringsflöde eller updated-since-filter hittades.
   *Nytta:* Aggregatorer hämtar bara det som har ändrats och håller kopior aktuella med en bråkdel av förfrågningarna.
5. **Ange en öppen licens för katalogens metadata** (medelhög prioritet). Publicera en uttrycklig öppen licens (t.ex. CC0, CC BY 4.0 eller den nationella öppna licensen) för katalogens metadata.
   *Varför:* Ingen licens för katalogens metadata hittades (vår notering: 'n/v', konsulterad 2026-12-12).
   *Nytta:* Andra får lagligen kopiera, federera och återpublicera katalogens data.

All dokumentation (datum, källor, den förfrågan vi gjorde och det svar vi fick) är offentlig: https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-se-offentligkod. Data: https://hermescenter.github.io/eu-reuse-software-catalogue/api/catalogue-audit.json. Metod: https://github.com/hermescenter/eu-reuse-software-catalogue/blob/main/mapping/catalogue-audit/README.md.

Vi hjälper gärna till om det är till nytta: vi kan dela vår insamlingskod (EUPL-1.2), testa en ny export eller ett nytt flöde innan ni publicerar det, eller granska en publiccode.yml-mall. Om något vi har skrivit är felaktigt eller inaktuellt, meddela oss så rättar vi det offentligt.

Tack för att ni publicerar denna katalog: den gör redan offentlig programvara lättare att hitta.

Med vänliga hälsningar,
Open Source First-teamet, Hermes Center for Transparency and Digital Human Rights
https://hermescenter.github.io/opensource1st/ · https://github.com/hermescenter/opensource1st

*Om ni föredrar att inte få fler meddelanden från oss om detta projekt, svara "no further contact" ("ingen ytterligare kontakt"), så noterar vi det och skriver inte igen.*
