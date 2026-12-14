<!-- DRAFT - NOT SENT. Machine-drafted translation of sk-slovak-egov.en.md (en-draft: 2026-12-13), needs native review. Sending waits for the decisions in docs/OUTREACH-PLAN.md. -->
# Návrh oslovenia: slovak-egov na GitHube
> Strojovo preložený návrh, vyžaduje kontrolu rodeným hovoriacim. / Machine-drafted, needs native review.

| | |
|---|---|
| Stav | návrh, neodoslané |
| Adresát | Ministry of Investments, Regional Development and Informatisation (MIRRI) (Ministerstvo investícií, regionálneho rozvoja a informatizácie Slovenskej republiky) (organizácia) |
| Verejná kontaktná stránka | https://mirri.gov.sk/kontakt/ |
| Katalóg | https://github.com/slovak-egov |
| Záznam v audite | https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-sk-slovak-egov |
| Jazyk | sk (strojový preklad, vyžaduje kontrolu rodeným hovoriacim) |
| Dátum auditu | 2026-12-13 |

**Predmet:** slovak-egov na GitHube: niekoľko zmien, ktoré by uľahčili opätovné použitie a udržiavanie aktuálnosti

Vážená pani, vážený pán,

sme Hermes Center for Transparency and Digital Human Rights, talianske neziskové združenie. Prevádzkujeme *Open Source First* (https://hermescenter.github.io/opensource1st/), otvorený výskumný projekt o tom, ako orgány verejnej správy v Európe hodnotia a opätovne využívajú softvér s otvoreným zdrojovým kódom. V jeho rámci mapujeme katalógy a platformy na zdieľanie kódu (forge), na ktorých verejné inštitúcie zverejňujú softvér na opätovné použitie, aby ho mohli nájsť úrady, EU Open Source Solutions Catalogue aj výskumníci.

Dňa 2026-12-13 sme načítali 28 verejných repozitárov organizácie prostredníctvom GitHub API (organizácia GitHub: https://github.com/slovak-egov). Následne sme pomocou šetrných automatizovaných požiadaviek (iba čítanie, s odstupom najmenej 5 sekúnd) overili to, čo má organizácia sama pod kontrolou: či repozitáre obsahujú štandardné metadáta (publiccode.yml), rozpoznateľné licencie a funkčné odkazy a či sa dostávajú do katalógu federovaného s EU OSS Catalogue. Samotná platforma GitHub (API, limity) sa nehodnotí. Naše zistenia:

- Čo funguje dobre: 100 % z 28 záznamov odkazuje na repozitár; z 28 overených rôznych repozitárov je 100 % verejne dostupných; 1 archivovaný.
- Vyhľadávanie kódu GitHub nenašlo publiccode.yml v žiadnom z 28 repozitárov.
- Platforma rozpozná licenciu pri 21 % repozitárov (6 z 28 overených); 2 majú licenčný súbor, ktorý platforma nerozpozná.
- Nie je medzi zdrojovými katalógmi EU OSS Catalogue (prehľad zdrojov k 2026-12-12); 0 % jej záznamov je uvedených aj vo federovanom katalógu.

Celkovo dosahuje 43/100 v 7 z našich 18 kritérií, ktoré sa na ňu vzťahujú. Nejde o hodnotenie prínosu Vašej práce ani softvéru, ktorý zverejňujete: opisuje to iba, ako ľahko môžu dnes stroje dáta opätovne využívať, a mnohé nedostatky sa dajú rýchlo odstrániť.

Naše odporúčania podľa priority:

1. **Pridanie publiccode.yml do repozitárov určených na opätovné použitie** (vysoká priorita). Pridať súbor publiccode.yml do každého repozitára určeného na opätovné použitie (opis, licencia, správca, kategórie publiccode.yml, jazyky).
   *Prečo:* Vyhľadávanie kódu GitHub nenašlo publiccode.yml v žiadnom z 28 repozitárov.
   *Prínos:* Softvér sa automaticky stane vyhľadateľným v národných katalógoch a v EU OSS Catalogue.
2. **Pridanie rozpoznateľného súboru LICENSE do každého repozitára** (vysoká priorita). Pridať štandardný súbor LICENSE (licencia SPDX) do repozitárov, ktoré ho nemajú, aby ho platforma rozpoznala.
   *Prečo:* Platforma rozpozná licenciu pri 21 % repozitárov (6 z 28 overených); 2 majú licenčný súbor, ktorý platforma nerozpozná.
   *Prínos:* Kód bez rozpoznateľnej licencie nemôžu iné úrady bezpečne opätovne použiť.
3. **Zaradenie repozitárov do federovaného katalógu** (stredná priorita). Uviesť repozitáre určené na opätovné použitie v národnom katalógu, ktorý napĺňa EU OSS Catalogue (zvyčajne pridaním publiccode.yml).
   *Prečo:* Nie je medzi zdrojovými katalógmi EU OSS Catalogue (prehľad zdrojov k 2026-12-12); 0 % jej záznamov je uvedených aj vo federovanom katalógu.
   *Prínos:* Softvér sa bez ďalšej práce dostane k úradom v celej EÚ.

Všetky podklady (dátumy, zdroje, nami odoslaná požiadavka a prijatá odpoveď) sú verejné: https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-sk-slovak-egov. Dáta: https://hermescenter.github.io/eu-reuse-software-catalogue/api/catalogue-audit.json. Metodika: https://github.com/hermescenter/eu-reuse-software-catalogue/blob/main/mapping/catalogue-audit/README.md.

Radi pomôžeme, ak to bude užitočné: môžeme poskytnúť náš kód na zber dát (EUPL-1.2), otestovať nový export alebo feed pred jeho zverejnením alebo skontrolovať šablónu publiccode.yml. Ak je čokoľvek z toho, čo sme uviedli, nesprávne alebo neaktuálne, dajte nám, prosím, vedieť a verejne to opravíme.

Ďakujeme za zverejňovanie tejto organizácie GitHub: už teraz uľahčuje vyhľadávanie verejného softvéru.

S pozdravom
tím Open Source First, Hermes Center for Transparency and Digital Human Rights
https://hermescenter.github.io/opensource1st/ · https://github.com/hermescenter/opensource1st

*Ak si neželáte dostávať od nás ďalšie správy týkajúce sa tohto projektu, odpovedzte, prosím, "no further contact" („žiadny ďalší kontakt“); zaznamenáme to a už Vám nebudeme písať.*
