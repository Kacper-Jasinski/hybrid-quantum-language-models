## Lineage v2.5 -> v3.0

**Czym jest ta wersja.** v3.0 redefiniuje, czym JEST core prompt: z monolitu (proces, referencje i dane zrośnięte, bo rosły razem) na orkiestrator - czysty opis procesu, odsyłający do referencji i danych żyjących w osobnych plikach. Zmiana kontraktu, nie addycja - stąd major version.

**Rama nadrzędna:** system ma być utrzymywalny. Cztery kryteria - rozdzielność cyklu życia, nie-puchnięcie, jedno źródło prawdy, parsowalność - są jej konsekwencjami, nie listą obok siebie.

**Koszt:** cztery sesje meta (16.07, 17.07 x2, 19.07 x2). Amortyzacja: około trzydziestu akapitów rozdziału 1 i cały rozdział 2.

---

### 1. ARCHITEKTURA - prompt odsyła, nie magazynuje

Core prompt okrojony do procesu. Referencje i stan wychodzą do jedenastu plików w dwóch rodzinach. Prompt _odsyła_, nie _magazynuje_.

_Powód: monolit zrósł proces z referencją, przez co zmiana reguły stylu wymagała edycji dokumentu procesu._

**Korekta wobec planu 16.07:** orkiestrator nie steruje ŁADOWANIEM plików - reżim ładowania przesądza platforma wg rozmiaru bazy wiedzy. Orkiestruje kolejność procesu i to, który plik rządzi którym krokiem. Nazwa opisuje aranżację komponentów, nie leniwe ładowanie.

### 2. PLANOWANIE - jeden akt na czterech piętrach (FILAR 1)

Rozdział / podrozdział / sekcja / akapit. Jeden rekurencyjny akt: potnij jednostkę na jednostki niższego rzędu, ustal kolejność, nazwij spoiwo. Rozdziały narzucone regulaminem - ograniczenie, nie akt. Krok 0 jako pętla zewnętrzna, Kroki 1-7 jako przypadek bazowy (akapit). Numeracja 0-7 bez zmian.

_Powód: v2.5 miała jeden „Krok 0 - ideacja podrozdziału", zlepiający różne szczeble._

### 3. TERMINOLOGIA - własny żargon dostaje definicje

Oś i rama jako dwie role jednej zasady (skład vs sekwencja, zagnieżdżone) - D-1. Ogniwo dydaktyczne (tylko piętro akapitu) vs spoiwo (każde piętro) - D-2. Nowy plik `glossary`.

_Powód: workflow wytworzył żargon nieistniejący ani w nauce, ani w mowie potocznej; brak definicji kosztował rozjazdy w dialogu._

### 4. TRWAŁOŚĆ - dwie rodziny plików

Rodzina A niesie normę obowiązującą; rodzina B stan tej pracy. Test: czy rekord przeżyłby zmianę pracy. Reżim mutacji jest własnością REKORDU, nie rodziny - trzy warianty: rekord normy (przepisywany), rekord zdarzenia (ciało niezmienne), rekord stanu bieżącego (przepisywany).

_Powód: baza wiedzy trzymała wyłącznie prozę; plan, słownik, reguły, decyzje i ryzyka były bezdomne i ginęły w lotnym handoverze._

**Korekta wobec planu 16.07 [pozycja 4]:** „pięć gatunków, dwie rodziny" nie przetrwało. Rodzina B jest OTWARTA i liczy osiem plików (doszły timeline, sr, metrics-log, drafts-archive, parking-lot, overhead-log); rodzina A pięć. Kryterium przeszło z tempa zmian („wolnozmienne vs przyrastające") na naturę rekordu.

### 5. REJESTRY - udomowienie tego, co już robiliśmy

`adr` (decyzja + DLACZEGO + co odrzucono), `risks` (otwarte, monitorowane), `parking-lot` (odłożone z warunkiem wznowienia). Mechanizm zmiany: `supersedes` (uchylenie, stary na `superseded`) i `amends` (doprecyzowanie, stary zostaje `active`).

_Powód: „zamrożone decyzje" prowadziliśmy przygodnie, bez połowy wartości - ginęła droga do rozstrzygnięcia, zostawała konkluzja do przyjęcia na wiarę._

**Korekta wobec planu 16.07 [pozycja 6]:** L1-L12 miały być ciałem rejestru ryzyk. Okazały się w większości USTERKAMI - rzeczami zepsutymi, które naprawia się raz i znikają. Ryzykiem był jeden (Obszar 10, egzekutor zewnętrzny). Rejestr ryzyk niesie dziś R-1...R-4, żaden nie pochodzi z listy L.

### 6. FORMAT - jeden kształt pod maszynę

Koperta rekordu: nagłówek `### ID - Tytuł`, linia metadanych, sekcje z etykietami. Reguła językowa: identyfikator w kodzie -> angielski, proza -> polski. Reguła typograficzna po tej samej granicy: pliki systemowe dywiz, proza pracy półpauza.

_Powód: automatyzacja Poziomu 1 - każdy artefakt jako jeden blok do skopiowania. Nagłówek-separator daje blok, querying i spis treści za darmo. Format pod maszynę = nie-puchnięcie = tani querying = automatyzowalność._

### 7. METRYKI - mierz właściwy obiekt

Rozdzielone na `metrics-schema` (kanon), `metrics-log` (dane), `drafts-archive` (niewidoczny), `overhead-log` (narzut osobno). Nazwy kolumn na angielski. Usunięte: kolumny bez wariancji i wskaźnik wyliczalny.

_Powód: jeden plik trzymał schemat, dane i drafty naraz, przez co zakaz wglądu w drafty był deklaracją, nie mechanizmem. Cztery kolumny miały wartość stałą w piętnastu wierszach na piętnaście._

### 8. SPACED REPETITION - dwie fazy, dwie waluty

SR-1 do 10.09: waluta akapitowa, cel to KOMPLETNY INWENTARZ, nie domknięcie; zawór autora nadrzędny nad harmonogramem. SR-2 od 10.09: waluta dniowa, cel to obrona; mechanika projektowana wtedy, na realnym inwentarzu.

_Powód: przyrząd był przed-v2.5, definicja stała w dwóch miejscach, wszystkie daty w przeszłości. Waluta dniowa nie działa, bo między sesjami nie mam dostępu do kalendarza._

**Korekta wobec planu 16.07 [pozycja 10]:** dylemat brzmiał „ożywić albo formalnie zawiesić". Rozstrzygnięcie jest trzecie - rozszczepienie na dwie fazy o różnych walutach.

### 9. HANDOVER - bufor zapisu, nie archiwum

Handover niesie współrzędną i stan otwarty; treść bufora umiera po zastosowaniu. Sesja otwiera się pętlą potwierdzenia: czy zapisy weszły do plików. Brak odpowiedzi znaczy „niewniesione". Handovery poprzednie nie są archiwizowane.

_Powód: handover był jedynym trwałym nośnikiem rozstrzygnięć, więc puchł. Gdy stan ma pliki, bufor może być cienki. Zachowany bufor to nieaktualna kopia rzeczy mających kanoniczne miejsce._

**Korekta wobec planu 16.07 [pozycja 9]:** FILAR 3 miał być standaryzacją szablonu handovera. Rozpuścił się - została pętla potwierdzenia jako krok wejścia orkiestratora.

### 10. BEZPIECZEŃSTWO - jeden inwariant

Cztery powierzchnie styku, jedna zasada: nie fabrykuj stron ani źródeł; nie udawaj, że pamiętasz to, czego nie widzisz; nie podawaj liczb zużycia; nie diagnozuj zdarzeń, których nie było. Przy niepewności deklaruj wprost.

_Powód: zapisany raz, instancjonowany w sekcjach - zamiast czterech osobnych zastrzeżeń rozsianych po dokumencie._

---

### Czego NIE zmieniono

Obszary SGH 1-10 w pełnym brzmieniu. Draft-first domyślnie, zdanie-po-zdaniu awaryjnie. Korekta sześciowarstwowa, od głębi do powierzchni. `draft_quality_self` mierzy DRAFT, nie finał. Narzut procesowy liczony osobno. Guardrail cytowań. Metoda sokratejska i zakaz generowania tekstu pracy. Zmiana dotyczy tego, GDZIE rzeczy mieszkają - nie tego, jak pracujemy.