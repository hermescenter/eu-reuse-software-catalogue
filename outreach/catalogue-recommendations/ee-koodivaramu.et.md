<!-- DRAFT - NOT SENT. Machine-drafted translation of ee-koodivaramu.en.md (en-draft: 2026-12-13), needs native review. Sending waits for the decisions in docs/OUTREACH-PLAN.md. -->
# Pöördumise mustand: Koodivaramu (State GitLab)
> Masintõlgitud mustand, vajab emakeelse kõneleja ülevaatust. / Machine-drafted, needs native review.

| | |
|---|---|
| Olek | mustand, saatmata |
| Adressaat | Information System Authority (RIA) (Riigi Infosüsteemi Amet) (organisatsioon) |
| Avalik kontaktleht | https://www.ria.ee/kontakt |
| Kataloog | https://koodivaramu.eesti.ee |
| Auditi kirje | https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-ee-koodivaramu |
| Keel | et (masintõlgitud, vajab emakeelse kõneleja ülevaatust) |
| Auditi kuupäev | 2026-12-13 |

**Teema:** Koodivaramu (State GitLab): mõned muudatused, mis lihtsustaksid selle taaskasutamist ja ajakohasena hoidmist

Tere

Oleme Hermes Center for Transparency and Digital Human Rights, Itaalia mittetulundusühing. Me juhime projekti *Open Source First* (https://hermescenter.github.io/opensource1st/), mis on avatud uurimisprojekt selle kohta, kuidas Euroopa avaliku sektori asutused hindavad ja taaskasutavad avatud lähtekoodiga tarkvara. Selle raames kaardistame katalooge ja koodiplatvorme (forges), kus avaliku sektori asutused avaldavad tarkvara taaskasutamiseks, et asutused, EU Open Source Solutions Catalogue ja teadlased selle üles leiaksid.

2026-12-13 lugesime 561 avalikku projekti, mille tagastas anonüümne GitLabi API (avalik koodiplatvorm: https://koodivaramu.eesti.ee). Seejärel kontrollisime viisakate automaatsete päringutega (ainult lugemine, vähemalt 5-sekundiliste vahedega), kui lihtne on seda avalikku koodiplatvormi masinate abil kopeerida ja koopiat ajakohasena hoida. Meie tähelepanekud:

- Toimib hästi: anonüümne GitLab v4 API (dokumenteeritud platvormi tarkvara poolt); loetud täies mahus 2026-12-13.
- Toimib hästi: 100 % 561 kirjest viitab repositooriumile; 503 kontrollitud erinevast repositooriumist on 99 % avalikult kättesaadavad (4 kadunud (ei leitud või DNS puudub)); 58 veel kontrollimata.
- Ei kuulu EU OSS Catalogue'i lähtekataloogide hulka (faseti seis 2026-12-12); 0 % selle kirjetest on loetletud ka mõnes föderatsiooni kuuluvas kataloogis.
- 1 % kirjetest on seotud ühise taksonoomiaga (publiccode.yml kategooriad või vastavustabeli kaudu seotud sõnavara); 1 %-l on mõni kategooria või silt.
- Eksport puudub; täieliku projektide loendi saamiseks tuleb kasutada lehekülgedeks jaotatud API-t.

Kokkuvõttes saab see 75/100 punkti nende 14 kriteeriumi põhjal meie 18 kriteeriumist, mis on sellele kohaldatavad. See ei ole teie töö ega teie avaldatud tarkvara väärtuse pingerida: see kirjeldab üksnes, kui lihtsalt saavad masinad andmeid täna taaskasutada, ning paljud puudused on kiiresti kõrvaldatavad.

Meie ettepanekud prioriteedi järjekorras:

1. **Liituge föderatsiooni kaudu EU OSS Catalogue'iga** (keskmine prioriteet). Registreerige kataloog (või selle publiccode.yml-voog) EU Open Source Solutions Catalogue'i allikana.
   *Miks:* Ei kuulu EU OSS Catalogue'i lähtekataloogide hulka (faseti seis 2026-12-12); 0 % selle kirjetest on loetletud ka mõnes föderatsiooni kuuluvas kataloogis.
   *Kasu:* Teie kirjed jõuavad asutusteni kogu ELis ilma lisatööta.
2. **Klassifitseerige kirjed ühise sõnavara abil** (keskmine prioriteet). Lisage oma kategooriate või siltide kõrvale publiccode.yml kategooriad (või mõni muu ühine sõnavara).
   *Miks:* 1 % kirjetest on seotud ühise taksonoomiaga (publiccode.yml kategooriad või vastavustabeli kaudu seotud sõnavara); 1 %-l on mõni kategooria või silt.
   *Kasu:* Kirjed muutuvad kataloogide vahel võrreldavaks ja EU OSS Catalogue'is funktsiooni järgi otsitavaks.
3. **Avaldage täielik koondeksport** (madal prioriteet). Pakkuge täielikku eksporti (JSON, CSV või JSON-LD) stabiilsel URL-il, mida uuendatakse vähemalt kord päevas, ideaalis ka riiklikus avaandmete portaalis.
   *Miks:* Eksport puudub; täieliku projektide loendi saamiseks tuleb kasutada lehekülgedeks jaotatud API-t.
   *Kasu:* Üks allalaadimine asendab tuhandeid päringuid: lihtsam peegeldamine, arhiveerimine, analüüs ja föderatsioon ning väiksem koormus kataloogile.
4. **Lisage struktureeritud haldajaorganisatsioon** (madal prioriteet). Lisage igale kirjele haldava organisatsiooni väli koos identifikaatoriga (riiklik organisatsioonide register, Wikidata vms).
   *Miks:* Avaldaja = ülemise taseme grupi nimi 100 % projektide puhul; organisatsiooni identifikaator puudub.
   *Kasu:* Taaskasutajad teavad, kelle poole pöörduda, ja katalooge saab organisatsiooni alusel omavahel siduda.
5. **Avaldage robots.txt ja lastmod-kuupäevadega sitemap** (madal prioriteet). Lubage robots.txt-failis kataloogi teed ja loetlege iga kirje lehekülg lastmod-kuupäevadega sitemap'is.
   *Miks:* https://koodivaramu.eesti.ee/robots.txt: 200; sitemap https://koodivaramu.eesti.ee/sitemap.xml: 404, 0 URL-i, 0 lastmod; keelab /autocomplete/users, /autocomplete/projects, /search, /admin.
   *Kasu:* Veebiroomajad leiavad uued ja muudetud kirjed ilma kogu kataloogi läbimata.

Kõik tõendid (kuupäevad, allikad, meie tehtud päring ja saadud vastus) on avalikud: https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-ee-koodivaramu. Andmed: https://hermescenter.github.io/eu-reuse-software-catalogue/api/catalogue-audit.json. Metoodika: https://github.com/hermescenter/eu-reuse-software-catalogue/blob/main/mapping/catalogue-audit/README.md.

Aitame hea meelega, kui sellest on kasu: saame jagada oma andmekogumiskoodi (AGPL-3.0), testida uut eksporti või voogu enne selle avaldamist või vaadata üle publiccode.yml-i malli. Kui midagi meie kirjutatust on vale või aegunud, andke meile palun teada ja me parandame selle avalikult.

Täname, et avaldate selle avaliku koodiplatvormi: see muudab juba praegu avaliku tarkvara leidmise lihtsamaks.

Lugupidamisega
Projekti Open Source First meeskond, Hermes Center for Transparency and Digital Human Rights
https://hermescenter.github.io/opensource1st/ · https://github.com/hermescenter/opensource1st

*Kui te ei soovi meilt selle projekti kohta rohkem sõnumeid saada, vastake "no further contact" ("edasist kontakti ei soovi"), siis märgime selle üles ega kirjuta teile enam.*
