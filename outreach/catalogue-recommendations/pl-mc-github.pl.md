<!-- DRAFT - NOT SENT. Machine-drafted translation of pl-mc-github.en.md (en-draft: 2026-12-13), needs native review. Sending waits for the decisions in docs/OUTREACH-PLAN.md. -->
# Projekt wiadomości: Ministerstwo-Cyfryzacji w serwisie GitHub
> Wersja przetłumaczona maszynowo, wymaga weryfikacji przez rodzimego użytkownika języka. / Machine-drafted, needs native review.

| | |
|---|---|
| Status | projekt, niewysłany |
| Adresat | Ministry of Digital Affairs (PL) (Ministerstwo Cyfryzacji) (organizacja) |
| Publiczna strona kontaktowa | https://mc.gov.pl |
| Katalog | https://github.com/Ministerstwo-Cyfryzacji |
| Wpis w audycie | https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-pl-mc-github |
| Język | pl (tłumaczenie maszynowe, wymaga weryfikacji przez rodzimego użytkownika języka) |
| Data audytu | 2026-12-13 |

**Temat:** Ministerstwo-Cyfryzacji w serwisie GitHub: kilka zmian, które ułatwiłyby ponowne wykorzystanie i bieżącą aktualizację

Szanowni Państwo,

jesteśmy Hermes Center for Transparency and Digital Human Rights, włoskim stowarzyszeniem non-profit. Prowadzimy *Open Source First* (https://hermescenter.github.io/opensource1st/), otwarty projekt badawczy poświęcony temu, jak administracje publiczne w Europie oceniają i ponownie wykorzystują oprogramowanie open source. W ramach projektu mapujemy katalogi i platformy hostingu kodu (forge), na których instytucje publiczne udostępniają oprogramowanie do ponownego wykorzystania, tak aby administracje, EU Open Source Solutions Catalogue i badacze mogli je odnaleźć.

W dniu 2026-12-13 odczytaliśmy 3 publiczne repozytoria organizacji za pośrednictwem API GitHub (organizacja GitHub: https://github.com/Ministerstwo-Cyfryzacji). Następnie, za pomocą oszczędnych zautomatyzowanych zapytań (wyłącznie odczyt, w odstępach co najmniej 5 sekund), sprawdziliśmy elementy pozostające pod kontrolą samej organizacji: czy repozytoria zawierają standardowe metadane (publiccode.yml), rozpoznawalne licencje i działające linki oraz czy trafiają do katalogu sfederowanego z EU OSS Catalogue. Sama platforma GitHub (API, limity) nie podlega ocenie. Nasze obserwacje:

- Co działa dobrze: 100 % z 3 wpisów zawiera link do repozytorium; spośród 3 sprawdzonych odrębnych repozytoriów 100 % jest publicznie dostępnych.
- Wyszukiwarka kodu GitHub nie znalazła pliku publiccode.yml w żadnym z 3 repozytoriów.
- Platforma wykrywa licencję w 0 % repozytoriów (0 z 3).
- Brak wśród katalogów źródłowych EU OSS Catalogue (zestawienie źródeł z 2026-12-12); 0 % wpisów figuruje również w katalogu sfederowanym.

Łącznie organizacja uzyskuje 36/100 w 7 z naszych 18 kryteriów, które mają do niej zastosowanie. Nie jest to ranking wartości Państwa pracy ani publikowanego oprogramowania: wynik opisuje jedynie, jak łatwo maszyny mogą dziś ponownie wykorzystywać te dane, a wiele braków można szybko uzupełnić.

Nasze sugestie, w kolejności priorytetu:

1. **Dodanie publiccode.yml do repozytoriów przeznaczonych do ponownego wykorzystania** (wysoki priorytet). Dodanie pliku publiccode.yml do każdego repozytorium przeznaczonego do ponownego wykorzystania (opis, licencja, opiekun, kategorie publiccode.yml, języki).
   *Dlaczego:* Wyszukiwarka kodu GitHub nie znalazła pliku publiccode.yml w żadnym z 3 repozytoriów.
   *Korzyść:* Oprogramowanie staje się automatycznie widoczne w katalogach krajowych i w EU OSS Catalogue.
2. **Dodanie rozpoznawalnego pliku LICENSE do każdego repozytorium** (wysoki priorytet). Dodanie standardowego pliku LICENSE (licencja SPDX) do repozytoriów, które go nie mają, tak aby platforma go wykrywała.
   *Dlaczego:* Platforma wykrywa licencję w 0 % repozytoriów (0 z 3).
   *Korzyść:* Kod bez wykrywalnej licencji nie może być bezpiecznie ponownie wykorzystany przez inne administracje.
3. **Włączenie repozytoriów do katalogu sfederowanego** (średni priorytet). Umieszczenie repozytoriów przeznaczonych do ponownego wykorzystania w katalogu krajowym, który zasila EU OSS Catalogue (zwykle poprzez dodanie publiccode.yml).
   *Dlaczego:* Brak wśród katalogów źródłowych EU OSS Catalogue (zestawienie źródeł z 2026-12-12); 0 % wpisów figuruje również w katalogu sfederowanym.
   *Korzyść:* Oprogramowanie trafia do administracji w całej UE bez dodatkowej pracy.
4. **Udostępnienie widocznego kanału kontaktu lub zgłaszania uwag** (niski priorytet). Dodanie linku do strony kontaktowej, systemu zgłoszeń (issue tracker) lub adresu funkcyjnego, pod który można kierować pytania i korekty dotyczące danych katalogu.
   *Dlaczego:* Nie znaleziono strony kontaktowej (strona główna nie odpowiedziała na nasze zapytanie – przekroczenie limitu czasu lub błąd połączenia); rozwiązanie zastępcze: https://github.com/Ministerstwo-Cyfryzacji.
   *Korzyść:* Użytkownicy i systemy automatycznie pobierające dane (harvestery) mogą zgłaszać błędy, co pozwala utrzymać dokładność katalogu.

Wszystkie dowody (daty, źródła, wysłane przez nas zapytanie i otrzymana odpowiedź) są publiczne: https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-pl-mc-github. Dane: https://hermescenter.github.io/eu-reuse-software-catalogue/api/catalogue-audit.json. Metoda: https://github.com/hermescenter/eu-reuse-software-catalogue/blob/main/mapping/catalogue-audit/README.md.

Chętnie pomożemy, jeśli będzie to przydatne: możemy udostępnić nasz kod do pobierania danych (EUPL-1.2), przetestować nowy eksport lub feed przed jego publikacją albo przejrzeć szablon publiccode.yml. Jeżeli cokolwiek z tego, co napisaliśmy, jest błędne lub nieaktualne, prosimy o informację – poprawimy to publicznie.

Dziękujemy za udostępnienie tej organizacji GitHub: już teraz ułatwia ona odnalezienie oprogramowania publicznego.

Z wyrazami szacunku
Zespół Open Source First, Hermes Center for Transparency and Digital Human Rights
https://hermescenter.github.io/opensource1st/ · https://github.com/hermescenter/opensource1st

*Jeżeli nie życzą sobie Państwo otrzymywać od nas dalszych wiadomości dotyczących tego projektu, wystarczy odpowiedzieć "no further contact" („proszę o brak dalszego kontaktu”) – odnotujemy to i nie będziemy więcej pisać.*
