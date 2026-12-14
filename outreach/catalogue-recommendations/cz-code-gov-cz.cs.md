<!-- DRAFT - NOT SENT. Machine-drafted translation of cz-code-gov-cz.en.md (en-draft: 2026-12-13), needs native review. Sending waits for the decisions in docs/OUTREACH-PLAN.md. -->
# Návrh oslovení: Portál otevřeného kódu (code.gov.cz)
> Strojově přeložený návrh, vyžaduje kontrolu rodilým mluvčím. / Machine-drafted, needs native review.

| | |
|---|---|
| Stav | návrh, neodesláno |
| Adresát | Digital and Information Agency (DIA) (Digitální a informační agentura) (organizace) |
| Veřejná kontaktní stránka | https://www.dia.gov.cz/cs/kontakty |
| Katalog | https://code.gov.cz |
| Záznam v auditu | https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-cz-code-gov-cz |
| Jazyk | cs (strojový překlad, vyžaduje kontrolu rodilým mluvčím) |
| Datum auditu | 2026-12-13 |

**Předmět:** Portál otevřeného kódu (code.gov.cz): několik změn, které by usnadnily jeho opakované využití a udržování aktuálnosti

Vážená paní, vážený pane,

jsme Hermes Center for Transparency and Digital Human Rights, italské neziskové sdružení. Provozujeme *Open Source First* (https://hermescenter.github.io/opensource1st/), otevřený výzkumný projekt o tom, jak orgány veřejné správy v Evropě hodnotí a opakovaně využívají software s otevřeným zdrojovým kódem. V jeho rámci mapujeme katalogy a platformy pro sdílení kódu (forge), na nichž veřejné instituce zveřejňují software k opakovanému využití, aby jej mohly najít úřady, EU Open Source Solutions Catalogue i výzkumníci.

Dne 2026-12-13 jsme načetli 29 veřejných projektů vrácených anonymním GitLab API (veřejná platforma pro sdílení kódu: https://code.gov.cz). Poté jsme pomocí šetrných automatizovaných požadavků (pouze čtení, s odstupem nejméně 5 sekund) ověřili, jak snadno lze tuto veřejnou platformu strojově zkopírovat a kopii udržovat aktuální. Naše zjištění:

- Co funguje dobře: anonymní GitLab v4 API (zdokumentované softwarem platformy); dne 2026-12-13 načteno v plném rozsahu.
- Co funguje dobře: 100 % z 29 záznamů odkazuje na repozitář; z 29 ověřených různých repozitářů je 100 % veřejně dostupných.
- Není mezi zdrojovými katalogy EU OSS Catalogue (přehled zdrojů ke dni 2026-12-12); 0 % jeho záznamů je uvedeno i ve federovaném katalogu.
- 7 % záznamů lze přiřadit ke sdílené taxonomii (kategorie publiccode.yml nebo převodníkem propojený slovník); 7 % má jakoukoli kategorii nebo štítek.
- Žádný export; úplný seznam projektů vyžaduje stránkované API.

Celkově dosahuje 75/100 ve 14 z našich 18 kritérií, která se na něj vztahují. Nejde o hodnocení přínosu Vaší práce ani softwaru, který zveřejňujete: popisuje to pouze, jak snadno mohou dnes stroje data opakovaně využívat, a mnoho nedostatků lze rychle odstranit.

Naše doporučení podle priority:

1. **Federace s EU OSS Catalogue** (střední priorita). Zaregistrovat katalog (nebo jeho feed publiccode.yml) jako zdroj EU Open Source Solutions Catalogue.
   *Proč:* Není mezi zdrojovými katalogy EU OSS Catalogue (přehled zdrojů ke dni 2026-12-12); 0 % jeho záznamů je uvedeno i ve federovaném katalogu.
   *Přínos:* Vaše záznamy se bez další práce dostanou k úřadům v celé EU.
2. **Klasifikace záznamů pomocí sdíleného slovníku** (střední priorita). Doplnit k vlastním kategoriím či štítkům kategorie publiccode.yml (nebo jiný sdílený slovník).
   *Proč:* 7 % záznamů lze přiřadit ke sdílené taxonomii (kategorie publiccode.yml nebo převodníkem propojený slovník); 7 % má jakoukoli kategorii nebo štítek.
   *Přínos:* Záznamy budou srovnatelné napříč katalogy a v EU OSS Catalogue dohledatelné podle funkce.
3. **Zveřejnění úplného hromadného exportu** (nízká priorita). Poskytnout úplný export (JSON, CSV nebo JSON-LD) na stabilní URL, generovaný alespoň jednou denně, ideálně také na národním portálu otevřených dat.
   *Proč:* Žádný export; úplný seznam projektů vyžaduje stránkované API.
   *Přínos:* Jedno stažení nahradí tisíce požadavků: snazší zrcadlení, archivace, analýza a federace a menší zátěž katalogu.
4. **Doplnění strukturovaného údaje o spravující organizaci** (nízká priorita). Doplnit ke každému záznamu pole spravující organizace s identifikátorem (národní registr organizací, Wikidata apod.).
   *Proč:* Vydavatel = název skupiny nejvyšší úrovně u 100 % projektů; žádný identifikátor organizace.
   *Přínos:* Uživatelé vědí, na koho se obrátit, a katalogy lze propojovat podle organizace.
5. **Zveřejnění robots.txt a sitemap s lastmod** (nízká priorita). Povolit v robots.txt cesty katalogu a uvést všechny stránky záznamů v sitemap s daty lastmod.
   *Proč:* https://code.gov.cz/robots.txt: 200; sitemap https://code.gov.cz/sitemap.xml: 404, 0 URL, 0 lastmod; zakazuje /*/-/raw/*, /*/-/blob/*, /*/-/tree/*, /*/-/commit/*.
   *Přínos:* Vyhledávací roboti (crawlery) objeví nové a změněné záznamy, aniž by museli procházet celý katalog.

Veškeré podklady (data zjištění, zdroje, námi odeslaný požadavek a obdržená odpověď) jsou veřejné: https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-cz-code-gov-cz. Data: https://hermescenter.github.io/eu-reuse-software-catalogue/api/catalogue-audit.json. Metodika: https://github.com/hermescenter/eu-reuse-software-catalogue/blob/main/mapping/catalogue-audit/README.md.

Rádi pomůžeme, bude-li to užitečné: můžeme poskytnout náš kód pro sběr dat (AGPL-3.0), otestovat nový export nebo feed před jeho zveřejněním nebo zkontrolovat šablonu publiccode.yml. Pokud je cokoli z toho, co jsme uvedli, chybné nebo zastaralé, dejte nám prosím vědět a veřejně to opravíme.

Děkujeme za provozování této veřejné platformy pro sdílení kódu: již nyní usnadňuje vyhledávání veřejného softwaru.

S pozdravem
tým Open Source First, Hermes Center for Transparency and Digital Human Rights
https://hermescenter.github.io/opensource1st/ · https://github.com/hermescenter/opensource1st

*Pokud si nepřejete dostávat od nás další zprávy týkající se tohoto projektu, odpovězte prosím "no further contact" („žádný další kontakt“); tuto skutečnost zaznamenáme a již Vám nebudeme psát.*
