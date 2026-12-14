<!-- DRAFT - NOT SENT. Machine-drafted translation of ee-egov.en.md (en-draft: 2026-12-13), needs native review. Sending waits for the decisions in docs/OUTREACH-PLAN.md. -->
# Pöördumise mustand: e-gov GitHubis
> Masintõlgitud mustand, vajab emakeelse kõneleja ülevaatust. / Machine-drafted, needs native review.

| | |
|---|---|
| Olek | mustand, saatmata |
| Adressaat | Information System Authority (RIA) (Riigi Infosüsteemi Amet) (organisatsioon) |
| Avalik kontaktleht | https://www.ria.ee/kontakt |
| Kataloog | https://github.com/e-gov |
| Auditi kirje | https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-ee-egov |
| Keel | et (masintõlgitud, vajab emakeelse kõneleja ülevaatust) |
| Auditi kuupäev | 2026-12-13 |

**Teema:** e-gov GitHubis: mõned muudatused, mis lihtsustaksid selle taaskasutamist ja ajakohasena hoidmist

Tere

Oleme Hermes Center for Transparency and Digital Human Rights, Itaalia mittetulundusühing. Me juhime projekti *Open Source First* (https://hermescenter.github.io/opensource1st/), mis on avatud uurimisprojekt selle kohta, kuidas Euroopa avaliku sektori asutused hindavad ja taaskasutavad avatud lähtekoodiga tarkvara. Selle raames kaardistame katalooge ja koodiplatvorme (forges), kus avaliku sektori asutused avaldavad tarkvara taaskasutamiseks, et asutused, EU Open Source Solutions Catalogue ja teadlased selle üles leiaksid.

2026-12-13 lugesime GitHubi API kaudu organisatsiooni 92 avalikku repositooriumi (GitHubi organisatsioon: https://github.com/e-gov). Seejärel kontrollisime viisakate automaatsete päringutega (ainult lugemine, vähemalt 5-sekundiliste vahedega) seda, mis on organisatsiooni enda kontrolli all: kas repositooriumidel on standardsed metaandmed (publiccode.yml), äratuntavad litsentsid ja töötavad lingid ning kas need jõuavad EU OSS Catalogue'iga föderatsioonis olevasse kataloogi. GitHubi platvormi ennast (API, piirangud) ei hinnata. Meie tähelepanekud:

- Toimib hästi: 100 % 92 kirjest viitab repositooriumile; 92 kontrollitud erinevast repositooriumist on 100 % avalikult kättesaadavad; 29 arhiveeritud.
- GitHubi koodiotsing ei leidnud üheski 92 repositooriumist publiccode.yml-faili.
- Platvorm tuvastab litsentsi 66 % repositooriumide puhul (61 kontrollitud 92-st); 2 repositooriumil on litsentsifail, mida platvorm ära ei tunne.
- Ei kuulu EU OSS Catalogue'i lähtekataloogide hulka (faseti seis 2026-12-12); 0 % selle kirjetest on loetletud ka mõnes föderatsiooni kuuluvas kataloogis.

Kokkuvõttes saab see 50/100 punkti nende 7 kriteeriumi põhjal meie 18 kriteeriumist, mis on sellele kohaldatavad. See ei ole teie töö ega teie avaldatud tarkvara väärtuse pingerida: see kirjeldab üksnes, kui lihtsalt saavad masinad andmeid täna taaskasutada, ning paljud puudused on kiiresti kõrvaldatavad.

Meie ettepanekud prioriteedi järjekorras:

1. **Lisage taaskasutatavatele repositooriumidele publiccode.yml** (kõrge prioriteet). Lisage publiccode.yml-fail igasse taaskasutamiseks mõeldud repositooriumi (kirjeldus, litsents, haldaja, publiccode.yml kategooriad, keeled).
   *Miks:* GitHubi koodiotsing ei leidnud üheski 92 repositooriumist publiccode.yml-faili.
   *Kasu:* Teie tarkvara muutub automaatselt leitavaks riiklikes kataloogides ja EU OSS Catalogue'is.
2. **Lisage igasse repositooriumi äratuntav LICENSE-fail** (keskmine prioriteet). Lisage standardne LICENSE-fail (SPDX-litsents) repositooriumidesse, kus see puudub, et platvorm selle tuvastaks.
   *Miks:* Platvorm tuvastab litsentsi 66 % repositooriumide puhul (61 kontrollitud 92-st); 2 repositooriumil on litsentsifail, mida platvorm ära ei tunne.
   *Kasu:* Tuvastamatu litsentsiga koodi ei saa teised asutused turvaliselt taaskasutada.
3. **Viige oma repositooriumid föderatsiooni kuuluvasse kataloogi** (keskmine prioriteet). Lisage taaskasutatavad repositooriumid riiklikku kataloogi, millest andmed liiguvad EU OSS Catalogue'i (tavaliselt publiccode.yml lisamise teel).
   *Miks:* Ei kuulu EU OSS Catalogue'i lähtekataloogide hulka (faseti seis 2026-12-12); 0 % selle kirjetest on loetletud ka mõnes föderatsiooni kuuluvas kataloogis.
   *Kasu:* Teie tarkvara jõuab asutusteni kogu ELis ilma lisatööta.

Kõik tõendid (kuupäevad, allikad, meie tehtud päring ja saadud vastus) on avalikud: https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-ee-egov. Andmed: https://hermescenter.github.io/eu-reuse-software-catalogue/api/catalogue-audit.json. Metoodika: https://github.com/hermescenter/eu-reuse-software-catalogue/blob/main/mapping/catalogue-audit/README.md.

Aitame hea meelega, kui sellest on kasu: saame jagada oma andmekogumiskoodi (AGPL-3.0), testida uut eksporti või voogu enne selle avaldamist või vaadata üle publiccode.yml-i malli. Kui midagi meie kirjutatust on vale või aegunud, andke meile palun teada ja me parandame selle avalikult.

Täname, et avaldate selle GitHubi organisatsiooni: see muudab juba praegu avaliku tarkvara leidmise lihtsamaks.

Lugupidamisega
Projekti Open Source First meeskond, Hermes Center for Transparency and Digital Human Rights
https://hermescenter.github.io/opensource1st/ · https://github.com/hermescenter/opensource1st

*Kui te ei soovi meilt selle projekti kohta rohkem sõnumeid saada, vastake "no further contact" ("edasist kontakti ei soovi"), siis märgime selle üles ega kirjuta teile enam.*
