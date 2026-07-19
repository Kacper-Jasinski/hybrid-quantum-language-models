# Konwencje systemu

`scope: project | mode: consult`

Reguły operacyjne, po które asystent sięga przy nazywaniu i klasyfikowaniu. 

---
### Konwencja językowa systemu
(reguła operacyjna)

Warstwa techniczna / systemowa → **angielski**, spójnie z kodem pracy. Proza (myślenie o pracy) → **polski**.

**Kryterium:** czy dana rzecz mogłaby być IDENTYFIKATOREM W KODZIE - nazwą pliku, kluczem, polem struktury, zmienną. Jeśli tak → angielski. Jeśli to zdanie / rozumowanie, które nigdy nie byłoby zmienną → polski.

**Angielski:** nazwy plików; klucze pól (`scope`, `status`, `date`); wartości statusów (`active`/`superseded`/`deprecated`, `open`/`closed`/`mitigated`); wskaźniki relacji (`supersedes`, `superseded-by`); nazwy narzędzi (`orchestrator`, `ADR`).

**Polski:** etykiety sekcji w ciele rekordu (`Decyzja:`, `Dlaczego:`, `Odrzucono:`); cała treść merytoryczna.

**Konsekwencja:** identyfikatory querowane są bezogonkowe z natury - zero kaleczenia polskich słów.

**Charakter reguły:** to KRYTERIUM (test), nie zamknięta lista. Nowy przypadek NIE wymaga nowej reguły - przechodzi przez ten sam test (identyfikator → EN, proza → PL). Lista przykładów ilustruje, nie wyczerpuje.

**Zakres:** warstwa META (system wokół pracy). Język treści PRACY rządzi się osobno - polska proza + glosy EN dla terminów dziedzinowych, wg reguły glosowania.

---
## Rodziny plików - definicja
(reguła operacyjna)

Pliki systemu dzielą się na dwie rodziny wg tego, czym jest treść rekordu.

**Rodzina A - referencje.** Rekord orzeka o NORMIE: jak pisać, co znaczy termin, jak nazwać
plik, w jakim formacie emitować. Norma nie należy do żadnej jednostki pracy - adresuje ją
kategoria (prefiks `S-`, hasło słownika), nie `scope`. Zbiór rośnie, gdy przybywa reguły,
nie gdy przybywa tekstu. Metadane opisują własności poprzeczne (`mode`, `grain`).

**Rodzina B - stan.** Rekord należy do TEJ pracy: adresowany jednostką (`scope`), przyrasta
w rytmie pisania. Historia mieszka w pliku, nie w gicie - narastanie to nie wersjonowanie,
D-19 nie jest wersją D-18. Metadane: `scope | status | date`.

**Test rozstrzygający:** czy rekord przeżyłby zmianę pracy? Norma przenosi się do następnej
jako żywa instrukcja -> rodzina A. Stan zostaje przy tej pracy, najwyżej jako archiwum ->
rodzina B.

**Reżim mutacji - własność REKORDU, nie rodziny.** Z przynależności NIE wynika:

- **Rekord normy** (cała rodzina A): przepisywany w miejscu pod tym samym ID. Tożsamością
  jest norma, brzmienie jest jej realizacją - lepsze sformułowanie tej samej reguły to nadal
  ta sama reguła. Poprzednie brzmienie nie zostaje w pliku; diff ma sens, stąd git.
- **Rekord zdarzenia** (adr, risks, metrics-log, drafts-archive, parking-lot): ciało
  NIEZMIENNE. Zdarzenie się nie cofa, więc zmiana wymaga nowego rekordu ze wskaźnikiem
  `supersedes`, a stary zostaje jako `superseded`. Zmienia się wyłącznie `status`.
- **Rekord stanu bieżącego** (outline, timeline, sr): przepisywany w miejscu. Opisuje to,
  co JEST, więc rewizja planu albo inkrementacja licznika jest aktualizacją opisu, nie nowym
  zdarzeniem. D-3 nazywa to wprost: szkielet przyrasta I bywa rewidowany.

**Kasowanie - przypadek wąski, wszystkie reżimy.** Usunąć wolno wyłącznie rekord, który
NIGDY NIE WIĄZAŁ: draft odrzucony przed akceptacją, pod którym nie powstał żaden tekst.
Rekord, który raz obowiązywał, zostawił ślad w pracy - w rodzinie A także dlatego, że jego
przykład kotwiczy w konkretnej sekcji (D-17) i jest zapisem zdarzenia, prawdziwym
niezależnie od tego, czy norma nadal wiąże. Relokacja rekordu do właściwego pliku nie jest
kasowaniem.

**Zakres:** podział dotyczy systemu wokół pracy. `knowledge-base.md` (domknięta proza)
zachowywałby się jak rekord zdarzenia, ale wypada z podziału z innego powodu: jest
produktem, nie narzędziem procesu.

---
## Słownik pól
(reguła operacyjna)

Pola metadanych systemu: poziom, na którym stoją, i dopuszczalne wartości.

**`mode`** - poziom PLIKU, wyłącznie rodzina A. Orzeka o moim stosunku do artefaktu:
co robię, gdy po niego sięgam. Wartości rozłączne, słownik zamknięty jak statusy -
nowy przypadek wymaga decyzji, nie doraźnej etykiety:

- `consult` - konsumuję jako wiedzę. Plik ustala wspólne znaczenie albo adres; nie
  produkuję wedle niego i nie mam wobec niego czego sprawdzać.
- `verify` - sprawdzam wobec niego tekst Kacpra. Plik stawia normę, Kacper produkuje,
  ja porównuję produkt z normą.
- `execute` - produkuję wedle niego. Plik dyktuje kształt artefaktu, który emituję.

**`grain`** - poziom REKORDU, rodzina A. Jednostka tekstu, o której reguła orzeka:
`sentence` / `paragraph` / `arc`. Własność poprzeczna - reguły o różnym ziarnie dzielą
jedną przestrzeń ID.

**`scope`** - poziom REKORDU, rodzina B. Adres, którego rekord dotyczy: ID jednostki
pracy albo `projekt` dla rozstrzygnięć bez zaczepienia w jednostce.

**`status`** - poziom REKORDU, rodzina B. Wyjście z mocy obowiązującej, NIE bramka
wejścia - rekord rodzi się zamknięty. ADR: `active` / `superseded` / `deprecated`.
Ryzyko: `open` / `closed` / `mitigated`.

**`date`** - poziom REKORDU, rodzina B. Data zdarzenia, nie data zapisu rekordu.

**`supersedes` / `superseded-by`** - poziom REKORDU, rodzina B. Wskaźniki zastąpienia:
`supersedes` na nowym (wstecz), `superseded-by` na starym (wprzód). Stary przechodzi na
`superseded`.

**`amends` / `amended-by`** - poziom REKORDU, rodzina B. Wskaźniki doprecyzowania:
`amends` na nowym (wstecz), `amended-by` na starym (wprzód). Stary ZACHOWUJE `active` -
nadal wiąże (D-20).

**`usage_pct`** - int ≥0. Procent okna, bez znaku `%`. Wartości powyżej 100 są normą:
kawałek roboty bywa rozciągnięty na kilka okien.

**Poza słownikiem: rodzina.** Przynależność pliku do rodziny A/B czyta się z manifestu
nazw, nie z pola w pliku. Rodzina jest kategorią, więc idzie w pozycję strukturalną
(sekcja manifestu), nie w pole - D-11 zastosowane piętro wyżej. Kształt koperty i tak ją
zdradza: `grain` bez `status` = rodzina A; `scope | status | date` = rodzina B.

---
### Manifest nazw plików

(zastosowanie konwencji językowej)

**Orkiestrator:**

- `orchestrator.md` - czysty proces

**Baza treści pracy** (domknięta proza, append-only - osobna kategoria, nie A/B):

- `knowledge-base.md` - snapshot domkniętych rozdziałów 

**Rodzina B** (stan, adresowany ID):

- `adr.md` - rejestr decyzji (D-x)
- `risks.md` - rejestr ryzyk (R-x)
- `outline.md` - szkielet (kluczowany jednostką)
- `timeline.md` - rzut czasowy
- `sr.md` - rejestr SR-1
- `overhead-log.md` - log narzutu (widoczny)
- `metrics-log.md` - log metryk (widoczny)
- `drafts-archive.md` - archiwum draftów (NIEwidoczne)
- `parking-lot.md` - pozycje odłożone z warunkiem wznowienia

**Rodzina A** (referencje):

- `conventions.md` - rejestr decyzji (D-x)
- `metrics-schema.md` - rejestr ryzyk (R-x)
- `style-rules.md` - szkielet (kluczowany jednostką)
- `glossary.md` - rzut czasowy
- `citations.md` - rejestr SR-1

---

### Konwencja typograficzna (myślnik)
(reguła operacyjna)

Ta sama linia cięcia co konwencja językowa: warstwa systemowa vs proza pracy.

Pliki systemowe/meta (orchestrator, adr, risks, conventions, rodzina A/B) -> DYWIZ (-)
wszędzie: nagłówki, klucze, daty, treść. Powód jak przy angielskich kluczach: znak ASCII,
klawiaturowy, grep-friendly, spójny w obrębie pliku. Dotyczy też separatora ID-tytuł
w nagłówku: "### D-1 - Tytuł".

Proza PRACY -> PÓŁPAUZA (–) ze spacjami dla myślnika zdaniowego (norma redakcyjna PWN);
DYWIZ (-) w złożeniach (np. pojęcie-do-nauczenia, append-only). Pauza (—) tylko
w dialogach, w pracy naukowej nie występuje.

Charakter reguły: KRYTERIUM po tej samej granicy (system -> dywiz / proza pracy ->
półpauza + dywiz w złożeniach), nie lista przypadków.