# Anomalie i odstępstwa

Raport, nie korekta. Żadnego braku nie uzupełniono imputacją, żadnej wartości nie wygładzono.

## Kompletność danych

- Wczytano **90** przebiegów z `experiments/results/`.
- Konfiguracji: **9**. Konfiguracje o liczbie przebiegów innej niż 10: **brak**.
- Katalogi `experiments/results_3epochs_backup/` i `experiments/10eq8l1/` nie były czytane.

## Pola zakazane

Poniższe pola występują w plikach wyników, lecz nie wchodzą do żadnego wyliczenia w tej analizie. Skrypt ich nie odczytuje.

- `history.grad_details`
- `runtime.quantum_parameters`
- `runtime.classical_parameters`
- `config.optimizer_name`
- `config.activation_before_quantum`

## Normy gradientu

- Do tempa zanikania wchodzi wyłącznie klucz `quantum.qlayer.weights`.
- Klucze `pre_quantum.weight` i `pre_quantum.bias` są obecne w każdym pliku hybrydowym. To warstwa klasyczna `nn.Linear(hidden_dim, num_qubits)`, złapana w Trainerze filtrem podłańcuchowym `"quantum" in name`. **Wykluczone z analizy.**
- Przebiegów hybrydowych z normą niedodatnią (tempo niezdefiniowane): **0**.
- Najmniejsza norma epokowa w całym zbiorze: `hybrid_angle_q4_l1_seed7.json` = 7.696558e-08. Dodatnia, więc logarytm zdefiniowany, ale rzędu 1e-08 — wartość na granicy rozdzielczości pojedynczej precyzji.

## Identyczność metryk obwodu w obrębie architektury

Sprawdzone na wszystkich 60 plikach hybrydowych, porównanie dokładne (bit w bit), bez tolerancji.

| Architektura | Plików | Unikalnych wartości wyrażalności | Unikalnych wartości splątania | Zgodne |
|---|---|---|---|---|
| `hybrid_angle_q4_l1` | 10 | 1 | 1 | tak |
| `hybrid_angle_q4_l2` | 10 | 1 | 1 | tak |
| `hybrid_angle_q4_l4` | 10 | 1 | 1 | tak |
| `hybrid_angle_q8_l1` | 10 | 1 | 1 | tak |
| `hybrid_angle_q8_l2` | 10 | 1 | 1 | tak |
| `hybrid_angle_q8_l4` | 10 | 1 | 1 | tak |

## Wiązania rang

Liczba obserwacji uwikłanych w wiązania w próbie połączonej danego testu. Wiązania wymuszają wariant asymptotyczny z poprawką.

| # | Hipoteza | Porównanie | Wariant testu |
|---|---|---|---|
| 27 | H8 | `hybrid_angle_q4_l1 vs classical_bottleneck4` | asymptotic, wiązania: 18 obs. |
| 28 | H8 | `hybrid_angle_q4_l2 vs classical_bottleneck4` | asymptotic, wiązania: 20 obs. |
| 29 | H8 | `hybrid_angle_q4_l4 vs classical_bottleneck4` | asymptotic, wiązania: 19 obs. |
| 30 | H8 | `hybrid_angle_q8_l1 vs classical_bottleneck8` | asymptotic, wiązania: 19 obs. |
| 31 | H8 | `hybrid_angle_q8_l2 vs classical_bottleneck8` | asymptotic, wiązania: 19 obs. |
| 32 | H8 | `hybrid_angle_q8_l4 vs classical_bottleneck8` | asymptotic, wiązania: 20 obs. |

- Poza powyższymi żaden test nie napotkał wiązań; wszystkie testy U poza H8 wykonano w wariancie dokładnym.
- H10 (Wilcoxon dla par): brak par o zerowej różnicy i brak wiązań w wartościach bezwzględnych różnic, więc wariant dokładny.

## Wartości konfiguracji nieużywane przez model

W plikach klasycznych pola `config.num_qubits` = 8 i `config.num_layers_quantum` = 2 niosą wartości domyślne dataclassu, mimo że model klasyczny ich nie używa. W tej analizie są świadomie ignorowane — konfiguracja klasyczna identyfikowana jest przez `model_type` i `bottleneck_dim`.

## Epoki do progu

Ten sam przebieg klasyczny wchodzi do trzech porównań z różnymi progami i otrzymuje w każdym inną liczbę epok. To własność definicji progu, nie usterka danych. W pliku `derived_per_run.csv` służą temu osobne kolumny `epochs_to_thr__<konfiguracja hybrydowa>`; puste pole oznacza, że przebieg nie należy do danego porównania. Wiersze modelu 1 mają wszystkie sześć kolumn pustych, ponieważ model 1 nie wchodzi do żadnego porównania.

## Zakres wartości `best_epoch`

- Zaobserwowane wartości `history.best_epoch`: [1, 2, 3, 4, 5, 6] (indeksowanie od 1, zakres dopuszczalny 1..10).
- Przebiegów z minimum w ostatniej epoce: **0**. W każdym przebiegu minimum straty walidacyjnej wypadło przed dziesiątą epoką.

## Spearman przy n = 6: rozstrzygnięcie zależy od metody wyliczenia p

Przy sześciu punktach rozkład zerowy współczynnika Spearmana jest silnie dyskretny, a przybliżenie rozkładem t, którego używa `scipy.stats.spearmanr`, zaniżało tu p. Poniżej obie wartości oraz wynikające z nich rozstrzygnięcia po korekcie Holma w dwuelementowej grupie `właściwości obwodu`.

| Zależność | rho | p dokładne | p Holm (dokładne) | Decyzja | p z przybliżenia t | p Holm (t) | Decyzja |
|---|---|---|---|---|---|---|---|
| wyrażalność (dywergencja, bity) | +0.828571 | 0.029167 | 0.058333 | brak podstaw | 0.020781 | 0.041563 | odrzucona H0 |
| zdolność splątywania | -0.542857 | 0.148611 | 0.148611 | brak podstaw | 0.132851 | 0.132851 | brak podstaw |

- **Rozstrzygnięcie się odwraca** dla zależności `wyrażalność (dywergencja, bity)`: p po Holmie 0.058333 (dokładne) wobec 0.041563 (przybliżenie t), przy α = 0.05. W `tests.md` jako pierwotne przyjęto p dokładne, więc raportowane jest **brak podstaw do odrzucenia H0**. Wybór jest udokumentowany, nie automatyczny.

## Decyzje leżące blisko progu α

Testy, dla których p po korekcie Holma odlega od α = 0.05 o mniej niż 0,01. Przy takich wartościach rozstrzygnięcie formalne jest wrażliwe na wybór wariantu testu i na pojedynczą obserwację.

| # | Hipoteza | Porównanie | p po Holmie | Rozstrzygnięcie | Odległość od α |
|---|---|---|---|---|---|
| 19 | H6 | `mediana niepewności vs wyrażalność (dywergencja, bity)` | 0.058333 | brak podstaw | +0.008333 |
| 24 | H7 | `hybrid_angle_q8_l1 vs classical_bottleneck8` | 0.048839 | odrzucona H0 | +0.001161 |
| 30 | H8 | `hybrid_angle_q8_l1 vs classical_bottleneck8` | 0.051437 | brak podstaw | +0.001437 |

## Pozostałe odstępstwa wychwycone po drodze

- Brak.
