<!-- DRAFT - NOT SENT. Machine-drafted translation of fi-dvv.en.md (en-draft: 2026-12-13), needs native review. Sending waits for the decisions in docs/OUTREACH-PLAN.md. -->
# Yhteydenottoluonnos: vrk-kpa GitHubissa
> Konekäännetty luonnos, äidinkielisen henkilön tarkistettava. / Machine-drafted, needs native review.

| | |
|---|---|
| Tila | luonnos, ei lähetetty |
| Vastaanottaja | Digital and Population Data Services Agency (DVV) (Digi- ja väestötietovirasto) (organisaatio) |
| Julkinen yhteystietosivu | https://dvv.fi/en/ |
| Luettelo | https://github.com/vrk-kpa |
| Arviointimerkintä | https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-fi-dvv |
| Kieli | fi (konekäännetty, äidinkielisen henkilön tarkistettava) |
| Arviointipäivä | 2026-12-13 |

**Aihe:** vrk-kpa GitHubissa: muutamia muutoksia, jotka helpottaisivat sen uudelleenkäyttöä ja ajan tasalla pitämistä

Hyvä vastaanottaja,

Olemme Hermes Center for Transparency and Digital Human Rights, italialainen voittoa tavoittelematon yhdistys. Toteutamme *Open Source First* -hanketta (https://hermescenter.github.io/opensource1st/), joka on avoin tutkimushanke siitä, miten julkishallinnot Euroopassa arvioivat ja uudelleenkäyttävät avoimen lähdekoodin ohjelmistoja. Osana hanketta kartoitamme luetteloita ja koodialustoja (forges), joissa julkiset toimijat julkaisevat ohjelmistoja uudelleenkäytettäviksi, jotta hallinnot, EU Open Source Solutions Catalogue ja tutkijat löytävät ne.

Luimme 2026-12-13 organisaation 117 julkista repositoriota GitHub API:n kautta (GitHub-organisaatio: https://github.com/vrk-kpa). Tämän jälkeen tarkistimme hienovaraisilla automaattisilla pyynnöillä (vain luku, vähintään 5 sekunnin välein) asiat, jotka ovat organisaation omassa hallinnassa: onko repositorioissa standardimuotoiset metatiedot (publiccode.yml), tunnistettavat lisenssit ja toimivat linkit, ja päätyvätkö ne EU OSS Catalogue -luettelon kanssa federoituun luetteloon. Itse GitHub-alustaa (API, rajoitukset) ei pisteytetä. Havaintomme:

- Toimii hyvin: 100 % 117 merkinnästä linkittää repositorioon; tarkistetuista 117 eri repositoriosta 100 % on julkisesti saatavilla; 9 arkistoitu.
- GitHubin koodihaku ei löytänyt publiccode.yml-tiedostoa yhdestäkään 117 repositoriosta.
- Alusta tunnistaa lisenssin 76 %:lle repositorioista (89 tarkistetusta 117:stä); 7 repositoriossa on lisenssitiedosto, jota alusta ei tunnista.
- Ei EU OSS Catalogue -luettelon lähdeluetteloiden joukossa (fasetti 2026-12-12); 0 % sen merkinnöistä on myös jossakin federoidussa luettelossa.

Kokonaisuutena pistemäärä on 43/100 niiden 7 kriteerin osalta, jotka 18 kriteeristämme soveltuvat siihen. Kyse ei ole työnne tai julkaisemienne ohjelmistojen arvon paremmuusjärjestyksestä: pistemäärä kuvaa ainoastaan, kuinka helposti koneet voivat tänään uudelleenkäyttää tietoja, ja monet puutteet on nopea korjata.

Ehdotuksemme tärkeysjärjestyksessä:

1. **Lisätkää publiccode.yml uudelleenkäytettäviin repositorioihin** (korkea prioriteetti). Lisätkää publiccode.yml-tiedosto jokaiseen uudelleenkäyttöön tarkoitettuun repositorioon (kuvaus, lisenssi, ylläpitäjä, publiccode.yml-kategoriat, kielet).
   *Miksi:* GitHubin koodihaku ei löytänyt publiccode.yml-tiedostoa yhdestäkään 117 repositoriosta.
   *Hyöty:* Ohjelmistonne löytyvät automaattisesti kansallisista luetteloista ja EU OSS Catalogue -luettelosta.
2. **Lisätkää tunnistettava LICENSE-tiedosto jokaiseen repositorioon** (keskitason prioriteetti). Lisätkää standardimuotoinen LICENSE-tiedosto (SPDX-lisenssi) repositorioihin, joista se puuttuu, jotta alusta tunnistaa sen.
   *Miksi:* Alusta tunnistaa lisenssin 76 %:lle repositorioista (89 tarkistetusta 117:stä); 7 repositoriossa on lisenssitiedosto, jota alusta ei tunnista.
   *Hyöty:* Koodia, jonka lisenssiä ei voida tunnistaa, muut hallinnot eivät voi turvallisesti uudelleenkäyttää.
3. **Tuokaa repositorionne federoituun luetteloon** (keskitason prioriteetti). Listatkaa uudelleenkäytettävät repositoriot kansalliseen luetteloon, josta tiedot siirtyvät EU OSS Catalogue -luetteloon (yleensä lisäämällä publiccode.yml).
   *Miksi:* Ei EU OSS Catalogue -luettelon lähdeluetteloiden joukossa (fasetti 2026-12-12); 0 % sen merkinnöistä on myös jossakin federoidussa luettelossa.
   *Hyöty:* Ohjelmistonne tavoittavat hallinnot koko EU:ssa ilman lisätyötä.
4. **Lisätkää näkyvä yhteydenotto- tai palautekanava** (matala prioriteetti). Linkittäkää yhteystietosivu, issue tracker tai toiminnallinen sähköpostiosoite luettelon tietoja koskevia kysymyksiä ja korjauksia varten.
   *Miksi:* Yhteystietosivua ei löytynyt (etusivu vastasi pyyntöömme HTTP 403); varavaihtoehto: https://github.com/vrk-kpa.
   *Hyöty:* Käyttäjät ja tietojen kerääjät voivat ilmoittaa virheistä, mikä pitää luettelon tiedot oikeina.

Kaikki todisteet (päivämäärät, lähteet, tekemämme pyyntö ja saamamme vastaus) ovat julkisia: https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-fi-dvv. Tiedot: https://hermescenter.github.io/eu-reuse-software-catalogue/api/catalogue-audit.json. Menetelmä: https://github.com/hermescenter/eu-reuse-software-catalogue/blob/main/mapping/catalogue-audit/README.md.

Autamme mielellämme, jos siitä on hyötyä: voimme jakaa tiedonkeruukoodimme (AGPL-3.0), testata uuden viennin tai syötteen ennen kuin julkaisette sen tai tarkistaa publiccode.yml-mallipohjan. Jos jokin kirjoittamamme on virheellistä tai vanhentunutta, kertokaa siitä meille, niin korjaamme sen julkisesti.

Kiitos, että julkaisette tämän GitHub-organisaation: se helpottaa jo nyt julkisten ohjelmistojen löytämistä.

Ystävällisin terveisin
Open Source First -tiimi, Hermes Center for Transparency and Digital Human Rights
https://hermescenter.github.io/opensource1st/ · https://github.com/hermescenter/opensource1st

*Jos ette halua saada meiltä enempää viestejä tästä hankkeesta, vastatkaa "no further contact" ("ei enempää yhteydenottoja"), niin kirjaamme asian emmekä kirjoita teille uudelleen.*
