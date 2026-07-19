# Słownik pojęć

`mode: consult

Słownik pojęć warsztatowych - języka, którym opisujemy pracę nad pracą. Pojęcia z dziedziny (ML, kwant) tu nie wchodzą: te idą do tekstu i do `sr`. Prowadzony wspólnie, dla spójności - stąd `consult`.

**Klucz naturalny:** hasło jest własnym ID. Nazwy się nie powtarzają, więc numer nic nie dokłada. Odsyłanie po nazwie, nie po prefiksie.

**Relacja do `adr`:** słownik mówi, co słowo ZNACZY; ADR mówi, dlaczego tak POSTANOWILIŚMY. Gdzie jedno stoi na drugim, hasło odsyła do rekordu, zamiast powtarzać uzasadnienie.

**Oznaczenia pewności:** hasła bez adnotacji pochodzą z sesji, w których padły wprost. `[zweryfikuj]` oznacza brzmienie odtworzone z zapisu sesji, nie zacytowane z ustalenia.

---
### drogowskaz

Zdanie kierujące czytelnika w przód, poza bieżący akapit. Domyślnie usterka - akapit domyka się kierunkowo (S-4). Dopuszczony w akapicie ostatnim sekcji, gdzie skierowanie dalej jest funkcją.

Przykład: „w dalszych etapach treningu" (A-15) - jedyny drogowskaz w 1.3.1.

---
### łuk

Ciąg akapitów realizujący jedno rozumowanie rozłożone na kilka jednostek - jednostka większa niż akapit, mniejsza niż sekcja. Ziarno reguły S-9: łuk widać dopiero, gdy jeden akapit stawia zadanie, późniejszy je zmienia, a domykający orzeka wstecz.

---
### most

Pierwsze zdanie akapitu, zaczepiające wskaźnikiem o poprzednika. Pełna definicja i reguła: `style-rules` S-1.

---
### ogniwo

Pojedyncze pojęcie w mapie dydaktycznej akapitu - jednostka, przez którą przechodzimy w dialogu sokratejskim, zanim powstanie tekst. Ogniwa istnieją WYŁĄCZNIE na piętrze akapitu; piętra wyższe produkują kawałki i spoiwo, nie ogniwa.

Odróżnienie: ogniwo jest jednostką UCZENIA (co mam zrozumieć), kawałek jednostką TEKSTU (co ma powstać).

---
### oś

Zasada porządkująca, w roli rozstrzygającej o SKŁADZIE: które jednostki niższego rzędu w ogóle istnieją. Ustalana na piętrze podrozdziału.

Przykład: oś 1.3 to „proces" - pięć etapów treningu. To ona przesądza, że sekcje odpowiadają etapom, a nie klastrom pojęciowym.

Patrz też: rama. Uzasadnienie rozdziału ról: `adr` D-1.

---
### rama

Ta sama zasada porządkująca co oś, w roli rozstrzygającej o KOLEJNOŚCI wewnątrz zbioru już zamkniętego. Ustalana na piętrze sekcji.

Rama jest mechanicznie podporządkowana osi: może uszeregować tylko to, co oś wpuściła. Ta sama zasada bywa osią na jednym piętrze i ramą piętro niżej - to role, nie różne typy obiektu.

Przykład: rama 1.3.2 to „ewolucyjna" (tworzymy narzędzie -> ujawnia się problem -> naprawa -> wersja docelowa). Sama wartość „ewolucyjna" jest jednorazówką do logu, nie regułą.

---
### rusztowanie

Zrozumienie wypracowane w dialogu, które ZOSTAJE POZA tekstem. Materiał potrzebny mnie, żeby napisać akapit, ale nietrafiający do akapitu.

Przykład: wyprowadzenie, dlaczego gradienty są równe z obu stron neuronu - rusztowanie dla A-13, treść dla sekcji o propagacji wstecznej.

Drugie znaczenie, z metodyki: rusztowanie dydaktyczne, czyli podpora stopniowo wycofywana w miarę wzrostu samodzielności (maleje liczba pytań strukturalnych w kolejnych akapitach).

---
### spina

Uporządkowana lista jednostek niższego rzędu, będąca produktem aktu cięcia. Spina podrozdziału wylicza sekcje, spina sekcji wylicza akapity - każdy z jedną myślą. Każde piętro planowania produkuje kawałki i spoiwo; tylko piętro akapitu dokłada ogniwa dydaktyczne.

Drabina kończy się na akapicie — jego zdania nie są spiną, bo nie przechodzą przez akt cięcia; ich odpowiednikiem w rekordzie są ogniwa.

Przykład: spina 1.3.1 to sześć akapitów (architektura, inicjalizacja, zapaść, trwałość, złamanie symetrii, domknięcie).

---
### spoiwo

Element wiążący kawałki w całość - to, co sprawia, że lista jednostek jest ciągiem, a nie zbiorem. Nazywanie spoiwa należy do aktu cięcia (Krok 0), na każdym piętrze.

Rozgraniczenie spoiwa od ramy odtworzone z zapisu sesji 16.07: rama porządkuje kolejność, spoiwo niesie przejście między sąsiadami. Potwierdzić przy montażu. 

Rolę spoiwa pełni oś na podrozdziale, rama na sekcji, most i puenta na akapicie.

---
### zamrożona decyzja

Rozstrzygnięcie z sesji wcześniejszej, którego nie otwiera się ponownie. Nie znaczy „nieodwracalne" - znaczy „nie wracamy do niego bez nowego faktu". Obalenie ramy dwóch problemów inicjalizacji (kwerenda 15.07) było takim faktem.

Po v3.0 decyzje mieszkają w `adr`; „zamrożone decyzje" w bazie wiedzy to warstwa historyczna sprzed rozdzielenia.

---
### ziarno

Jednostka tekstu, o której orzeka reguła: poziom, na którym da się sprawdzić jej spełnienie albo złamanie. Reguły o tej samej pozycji, lecz różnym ziarnie, stoją osobno - kryterium rozstrzyga, czy dokleić do istniejącej, czy osadzić nową.

Przykłady: zdanie w funkcji mostu (S-1); akapit (S-2...S-6); zdanie wyjęte z kontekstu (S-7, S-8); łuk (S-9).

Granica: C1 i C2 z v2.5 nie miały ziarna tekstu - orzekały o reżimie korekty. To był pierwszy sygnał, że nie należą do `style-rules`.

W `style-rules` ziarno jest polem `grain`, nie prefiksem: reguła może zmienić ziarno przy przeformułowaniu i pozostać tą samą regułą. Uzasadnienie: `adr` D-11.

---
### koperta

Kształt rekordu, niezależny od jego treści: nagłówek `### ID - Tytuł`, linia metadanych tuż
pod nim, sekcje prozy z etykietami. Koperta mówi, jak rekord wygląda; treść - co orzeka.

Wspólna dla obu rodzin. Jednorodna jest sama koperta, nie zestaw pól i etykiet: `adr` niesie
Decyzja/Dlaczego/Odrzucono, `risks` Ryzyko/Mitygacja/Monitorowanie, `outline` Spina/Spoiwo,
`style-rules` samą prozę reguły pod `grain`. Uzasadnienie: `adr` D-19.

Nagłówek-separator daje trzy rzeczy naraz: blok do skopiowania jednym ruchem (od `###` do
`###`), querying (`grep '^### D-'`) i spis treści w Obsidianie.

Granica: rekordy tabelaryczne koperty nie mają - `metrics-log` jest wierszem CSV, nie
rekordem w kopercie.

---
## HASŁA-KANDYDACI (bez definicji - NIE zmyślać)

Terminy w użyciu, których definicji nie ustalono osobno. Wpisywać, gdy definicja realnie padnie: **puenta**, **zarzut** (reguła w S-5, samo pojęcie bez definicji), **granice** (piętro podrozdziału, obok osi), **dług** (w sensie warsztatowym, odrębny od `parking-lot`), **akt cięcia**, **mapa dydaktyczna**.