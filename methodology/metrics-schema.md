# Schemat metryk
`mode: execute`

Schemat logu metryk akapitowych. Ja emituję wiersz przy domknięciu akapitu, wedle tego pliku - stąd `execute`. Plik trzyma definicję kolumn; dane mieszkają w `metrics-log`.

**Kanon.** To jedyne źródło prawdy dla nazw, typów i wartości. Sekcja METRYKI w orkiestratorze odsyła tutaj, nie powtarza (L4).

**Granice.** Log mierzy koszt i przebieg PISANIA AKAPITU. Nie wchodzą tu: koszt sesji planistycznych i meta (`overhead-log`); brzmienie pierwszych wersji (`drafts-archive` - niewidoczne dla asystenta, R-1); pojęcia merytoryczne i poziom Blooma (`sr`).

**Format.** Tabela markdown, nie rekordy w kopercie - to jedyny plik systemu przeznaczony do wczytania maszynowego. Separator `|` wymusza jeden twardy zakaz: żadnego `|` ani markdownu w kolumnach tekstowych.

---

## Kolumny

| Kolumna              | Typ        | Wartości                                          | Znaczenie                                                                                                                                                                   |
| -------------------- | ---------- | ------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `id`                 | string     | A-01 ... A-99                                     | Identyfikator akapitu, wspólny z `outline` i `drafts-archive`.                                                                                                              |
| `fix_logic`          | int        | ≥0                                                | Logika wywodu: teza bez dowodu, błędne następstwo, przeskok myślowy.                                                                                                        |
| `fix_structure`      | int        | ≥0                                                | Struktura akapitu: zgubione ogniwo, zła kolejność zdań, brak mostu, zdublowana myśl.                                                                                        |
| `fix_term`           | int        | ≥0                                                | Terminologia: złe użycie pojęcia, nieścisłe nazwanie.                                                                                                                       |
| `fix_style`          | int        | ≥0                                                | Rejestr: sformułowania potoczne, niezręczne konstrukcje, nadużyte metafory.                                                                                                 |
| `fix_citation`       | int        | ≥0                                                | Cytowania: dodanie, usunięcie, zła atrybucja, format.                                                                                                                       |
| `fix_grammar`        | int        | ≥0                                                | Gramatyka i składnia: odmiana, zgoda, odniesienie zaimka, szyk.                                                                                                             |
| `citation_present`   | enum       | `yes` `no`                                        | Czy finał niesie cytowanie. Rozstrzyga dwuznaczność `fix_citation = 0`: brak korekt czy świadoma decyzja o braku cytowania.                                                 |
| `words`              | int        | ≥0                                                | Wersja finalna.                                                                                                                                                             |
| `answer_accuracy`    | enum       | `good` `medium` `weak`                            | Trafność odpowiedzi w dialogu. Kotwice obserwowalne: `good` - trafia bez naprowadzania; `medium` - trafia po pytaniu naprowadzającym; `weak` - wymagała podania odpowiedzi. |
| `initiative_count`   | int        | ≥0                                                | Liczba aktów inicjatywy autora.                                                                                                                                             |
| `initiative_meta`    | enum       | `yes` `no`                                        | Czy któryś akt dotyczył procesu, nie treści akapitu.                                                                                                                        |
| `initiative_notes`   | text       | proza PL                                          | Opis aktów. Średnik między pozycjami.                                                                                                                                       |
| `question_type`      | multi-enum | `conceptual` `structural` `methodical` `rhythmic` | Typy pytań obecne w sesji, nie dominujący. Separator `+` bez spacji, kolejność jak w wyliczeniu.                                                                            |
| `load_self`          | int        | 1-5                                               | Obciążenie poznawcze. Uzupełnia autor.                                                                                                                                      |
| `understanding_self` | int        | 1-5                                               | Zrozumienie materiału. Uzupełnia autor.                                                                                                                                     |
| `draft_quality_self` | int        | 1-5                                               | Jakość PIERWSZEJ WERSJI, nie finału. Finał zawsze jest dobry - po to są warstwy - więc jego ocena nic nie mierzy. Uzupełnia autor.                                          |

Pola wspólne z `overhead-log`, definicja w `conventions`: `model`, `effort`, `section`,
`usage_pct`, `notes`.

---

## Reguły globalne

**Puste ≠ zero.** Zero to pomiar o wartości zero, puste to brak pomiaru. Nie wypełniamy zerami tego, czego nie liczono.

**Konwencja liczenia korekt.** Zdarzenia korekcyjne między pierwszą pełną wersją a finałem. Skalibrowana na A-01...A-05: sumy bezwzględne mieszczą się w tym samym rzędzie niezależnie od długości akapitu.

**Kolejność kolumn `fix_*`: od głębi do powierzchni.** Wiersz czyta się wtedy jako profil głębokości korekty. Odpowiedniość z sześcioma warstwami Kroku 5 jest PRZYBLIŻONA: warstwa rejestru i terminologii ma dwie kolumny, warstwa powtórzeń i rytmu nie ma żadnej, `fix_grammar` obejmuje więcej niż warstwa literówek. Do rozstrzygnięcia, czy dokładać kolumnę rytmu.

**Nic wyliczalnego w tabeli.** Wskaźnik korekt na 100 słów liczy się w analizie. Kolumna przechowywana rozjeżdża się ze składnikami przy każdej zmianie po policzeniu - w starym pliku rozjechało się pięć wierszy na piętnaście.

**Wartości enum po angielsku**, jak statusy rodziny B. Proza w `initiative_notes` i `notes` po polsku.

---

## Wczytanie

```python
import pandas as pd

df = pd.read_csv('metrics-log.md', sep='|', skiprows=[1], skipinitialspace=True)
df = df.iloc[:, 1:-1]
df.columns = df.columns.str.strip()
df = df.apply(lambda c: c.str.strip() if c.dtype == 'object' else c)

# wskaźnik liczony, nie przechowywany
fix = df.filter(like='fix_').astype('Int64')
df['fix_per_100'] = fix.sum(axis=1) / df['words'].astype('Int64') * 100

# multi-enum -> macierz zero-jedynkowa
qt = df['question_type'].str.get_dummies(sep='+')
```

---

## Kalibracja

Zestawienie `draft_quality_self` z `answer_accuracy` i sumą korekt w czasie ujawnia iluzję płynności. Wzorzec zdrowy: samoocena różnicuje między akapitami i bywa lekko poniżej oceny obiektywnej. Wzorzec ostrzegawczy: przykleja się do sufitu niezależnie od liczby korekt - sygnał zaniku samokrytycyzmu, nie wzrostu jakości.

**Kolumna bez wariancji nic nie mierzy.** W starym pliku `trafność`, `kompletność` i flaga inicjatywy miały wartość stałą w piętnastu wierszach na piętnaście. `kompletność` usunięta - była stała konstrukcyjnie, bo akapit domykamy dopiero pełny. Flaga zastąpiona liczbą aktów, która różnicuje. `answer_accuracy` zostaje mimo stałej wartości: materiał kwantowy w 1.4-1.6 jest nowy i skala ma tam prawo zadziałać - kotwice obserwowalne dodane po to, żeby stała wartość była zjawiskiem, a nie życzliwością oceniającego.