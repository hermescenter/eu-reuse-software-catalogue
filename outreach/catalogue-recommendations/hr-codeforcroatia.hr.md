<!-- DRAFT - NOT SENT. Machine-drafted translation of hr-codeforcroatia.en.md (en-draft: 2026-12-13), needs native review. Sending waits for the decisions in docs/OUTREACH-PLAN.md. -->
# Nacrt poruke: codeforcroatia na GitHubu
> Strojni prijevod, potrebna je provjera izvornog govornika. / Machine-drafted, needs native review.

| | |
|---|---|
| Status | nacrt, nije poslano |
| Primatelj | Code for Croatia (civic tech association) (organizacija) |
| Javna stranica za kontakt | https://codeforcroatia.org |
| Katalog | https://github.com/codeforcroatia |
| Zapis o provjeri | https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-hr-codeforcroatia |
| Jezik | hr (strojni prijevod, potrebna je provjera izvornog govornika) |
| Datum provjere | 2026-12-13 |

**Predmet:** codeforcroatia na GitHubu: nekoliko izmjena koje bi olakšale ponovnu uporabu i održavanje ažurnosti

Poštovani,

mi smo Hermes Center for Transparency and Digital Human Rights, talijanska neprofitna udruga. Vodimo *Open Source First* (https://hermescenter.github.io/opensource1st/), otvoreni istraživački projekt o tome kako javne uprave u Europi vrednuju i ponovno upotrebljavaju softver otvorenog koda. U sklopu projekta kartiramo kataloge i platforme za razvoj koda (forges) na kojima javna tijela objavljuju softver za ponovnu uporabu, kako bi ga uprave, Katalog rješenja otvorenog koda EU-a (EU Open Source Solutions Catalogue) i istraživači mogli pronaći.

Dana 2026-12-13 pročitali smo 87 javnih repozitorija organizacije putem GitHub API-ja (GitHub organizacija: https://github.com/codeforcroatia). Zatim smo obzirnim automatiziranim zahtjevima (samo čitanje, u razmacima od najmanje 5 sekundi) provjerili ono što je pod nadzorom same organizacije: sadrže li repozitoriji standardne metapodatke (publiccode.yml), prepoznatljive licencije i ispravne poveznice te dospijevaju li u katalog federiran s katalogom EU OSS Catalogue. Sama platforma GitHub (API, ograničenja) ne ocjenjuje se. Što smo utvrdili:

- Što dobro funkcionira: 100 % od 87 zapisa upućuje na repozitorij; od 87 provjerenih zasebnih repozitorija 100 % je javno dostupno; 1 je arhiviran.
- Pretraživanjem koda na GitHubu nije pronađen publiccode.yml ni u jednom od 87 repozitorija.
- Platforma prepoznaje licenciju za 39 % repozitorija (34 od 87 provjerenih); 9 ima datoteku licencije koju platforma ne prepoznaje.
- Nije među izvornim katalozima kataloga EU OSS Catalogue (faseta od 2026-12-12); 0 % njegovih zapisa navedeno je i u nekom federiranom katalogu.

Ukupno postiže 36/100 prema 7 od naših 18 kriterija koji su na nju primjenjivi. Ovo nije rangiranje vrijednosti Vašega rada ni softvera koji objavljujete: opisuje samo koliko lako strojevi danas mogu ponovno upotrijebiti podatke, a mnogi se nedostaci mogu brzo otkloniti.

Naši prijedlozi, prema redoslijedu prioriteta:

1. **Dodajte publiccode.yml u repozitorije namijenjene ponovnoj uporabi** (visok prioritet). Dodajte datoteku publiccode.yml u svaki repozitorij namijenjen ponovnoj uporabi (opis, licencija, održavatelj, kategorije publiccode.yml, jezici).
   *Zašto:* Pretraživanjem koda na GitHubu nije pronađen publiccode.yml ni u jednom od 87 repozitorija.
   *Korist:* Vaš softver automatski postaje vidljiv u nacionalnim katalozima i u katalogu EU OSS Catalogue.
2. **Dodajte prepoznatljivu datoteku LICENSE u svaki repozitorij** (visok prioritet). Dodajte standardnu datoteku LICENSE (licencija SPDX) u repozitorije koji je nemaju, kako bi je platforma prepoznala.
   *Zašto:* Platforma prepoznaje licenciju za 39 % repozitorija (34 od 87 provjerenih); 9 ima datoteku licencije koju platforma ne prepoznaje.
   *Korist:* Kod bez prepoznatljive licencije druge uprave ne mogu sigurno ponovno upotrijebiti.
3. **Uvrstite svoje repozitorije u federirani katalog** (srednji prioritet). Navedite repozitorije namijenjene ponovnoj uporabi u nacionalnom katalogu koji napaja EU OSS Catalogue (obično dodavanjem datoteke publiccode.yml).
   *Zašto:* Nije među izvornim katalozima kataloga EU OSS Catalogue (faseta od 2026-12-12); 0 % njegovih zapisa navedeno je i u nekom federiranom katalogu.
   *Korist:* Vaš softver dopire do uprava diljem EU-a bez dodatnog rada.
4. **Dodajte vidljiv kanal za kontakt ili povratne informacije** (nizak prioritet). Povežite stranicu za kontakt, sustav za praćenje prijava (issue tracker) ili funkcionalnu adresu za pitanja i ispravke podataka u katalogu.
   *Zašto:* Nije pronađena stranica za kontakt (na početnoj stranici nije pronađena poveznica za kontakt); zamjenski: https://github.com/codeforcroatia.
   *Korist:* Korisnici i alati za prikupljanje podataka (harvesteri) mogu prijaviti pogreške, čime katalog ostaje točan.

Svi dokazi (datumi, izvori, zahtjev koji smo uputili i odgovor koji smo primili) javno su dostupni: https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-hr-codeforcroatia. Podaci: https://hermescenter.github.io/eu-reuse-software-catalogue/api/catalogue-audit.json. Metodologija: https://github.com/hermescenter/eu-reuse-software-catalogue/blob/main/mapping/catalogue-audit/README.md.

Rado ćemo pomoći ako Vam je to korisno: možemo podijeliti naš kod za prikupljanje podataka (AGPL-3.0), testirati novi izvoz ili feed prije nego što ga objavite ili pregledati predložak datoteke publiccode.yml. Ako je nešto što smo napisali netočno ili zastarjelo, molimo da nam javite i javno ćemo to ispraviti.

Zahvaljujemo Vam što objavljujete ovu GitHub organizaciju: ona već sada olakšava pronalaženje javnog softvera.

S poštovanjem,
Tim projekta Open Source First, Hermes Center for Transparency and Digital Human Rights
https://hermescenter.github.io/opensource1st/ · https://github.com/hermescenter/opensource1st

*Ako ne želite primati daljnje poruke od nas u vezi s ovim projektom, odgovorite „no further contact” („bez daljnjeg kontakta”) i to ćemo zabilježiti te Vam više nećemo pisati.*
