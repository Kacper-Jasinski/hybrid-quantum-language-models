# Weryfikacja hipotez: 39 testów

## Wersje bibliotek użytych do liczenia

| Składnik | Wersja |
|---|---|
| Python | 3.11.15 |
| numpy | 2.4.4 |
| scipy | 1.17.1 |
| statsmodels | 0.15.0 |
| system | Linux-6.6.114.1-microsoft-standard-WSL2-x86_64-with-glibc2.39 |

Test Jonckheere'a-Terpstry nie ma implementacji w scipy — użyto własnej (`analysis/jonckheere.py`), sprawdzonej zestawem testów jednostkowych (`analysis/test_jonckheere.py`).

## Ustalenia wspólne

- Poziom istotności α = 0.05.
- Korekta Holma (`statsmodels.stats.multitest.multipletests(method='holm')`) o zasięgu **grupy**, nie całości: zachowanie modelu 30 testów, gradient obwodu 6, właściwości obwodu 2, koszt 1.
- Zestawienia modelu 3 prowadzone wyłącznie z modelem 2 o zgodnym wymiarze (q4 z `bottleneck_dim` 4, q8 z `bottleneck_dim` 8). Model 1 nie wchodzi do żadnego testu.
- Testy U: wariant dokładny przy braku wiązań, asymptotyczny z poprawką na wiązania w przeciwnym razie. Dla H8 wymuszono wariant asymptotyczny, ponieważ liczba epok jest liczbą całkowitą z zakresu 1..10 i wiązania są pewne.
- Siła efektu przy testach U: korelacja rangowo-dwuseryjna `r_rb = 2*U1/(n1*n2) - 1`, gdzie U1 to statystyka dla próby wymienionej jako **pierwsza** w kolumnie Porównanie. `r_rb > 0` oznacza, że pierwsza grupa jest stochastycznie większa.
- Brown-Forsythe: `scipy.stats.levene(center='median')` na odchyleniach bezwzględnych od mediany, liczonych wewnątrz każdej konfiguracji osobno. scipy zwraca p dwustronne; przy dwóch grupach F = t², więc p jednostronne = p/2 przy kierunku zgodnym z alternatywą i 1 − p/2 w przeciwnym razie. Kierunek brany ze średnich odchyleń bezwzględnych, ponieważ to te średnie porównuje statystyka F; siła efektu podana jako iloraz **median** odchyleń.
- Spearman przy n = 6: p pierwotne pochodzi z **rozkładu dokładnego**, wyliczonego przez pełną enumerację 720 permutacji rang. p z przybliżenia rozkładem t, które zwraca `scipy.stats.spearmanr`, podane obok w kolumnie Wariant. Przy tej liczności obie wartości różnią się na tyle, że rozstrzygnięcie po korekcie Holma zależy od wyboru — patrz `anomalies.md`.
- Przy teście Kruskala-Wallisa i Jonckheere'a-Terpstry siły efektu nie podaje się.

## Tabela wyników

| # | Hip. | Grupa | Porównanie | Wielkość | n | Test | Statystyka | p surowe | p po Holmie | Rozstrzygnięcie (α=0,05) | Siła efektu | Kierunek zaobserwowany | Wariant |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | H1 | zachowanie modelu | `hybrid_angle_q4_l1 vs classical_bottleneck4` | niepewność | 10 vs 10 | Mann-Whitney U | 99.0000 | 1.083e-05 | 0.00030 | odrzucona H0 | r_rb = +0.9800 | mediana hybrid_angle_q4_l1 = 19.28 > classical_bottleneck4 = 16.49 | exact, brak wiązań |
| 2 | H1 | zachowanie modelu | `hybrid_angle_q4_l2 vs classical_bottleneck4` | niepewność | 10 vs 10 | Mann-Whitney U | 90.0000 | 0.00075 | 0.01730 | odrzucona H0 | r_rb = +0.8000 | mediana hybrid_angle_q4_l2 = 18.85 > classical_bottleneck4 = 16.49 | exact, brak wiązań |
| 3 | H1 | zachowanie modelu | `hybrid_angle_q4_l4 vs classical_bottleneck4` | niepewność | 10 vs 10 | Mann-Whitney U | 27.0000 | 0.96237 | 1.00000 | brak podstaw do odrzucenia H0 | r_rb = -0.4600 | mediana hybrid_angle_q4_l4 = 15.98 < classical_bottleneck4 = 16.49 | exact, brak wiązań |
| 4 | H1 | zachowanie modelu | `hybrid_angle_q8_l1 vs classical_bottleneck8` | niepewność | 10 vs 10 | Mann-Whitney U | 100.0000 | 5.413e-06 | 0.00016 | odrzucona H0 | r_rb = +1.0000 | mediana hybrid_angle_q8_l1 = 17.76 > classical_bottleneck8 = 12.92 | exact, brak wiązań |
| 5 | H1 | zachowanie modelu | `hybrid_angle_q8_l2 vs classical_bottleneck8` | niepewność | 10 vs 10 | Mann-Whitney U | 100.0000 | 5.413e-06 | 0.00016 | odrzucona H0 | r_rb = +1.0000 | mediana hybrid_angle_q8_l2 = 16.2 > classical_bottleneck8 = 12.92 | exact, brak wiązań |
| 6 | H1 | zachowanie modelu | `hybrid_angle_q8_l4 vs classical_bottleneck8` | niepewność | 10 vs 10 | Mann-Whitney U | 96.0000 | 6.495e-05 | 0.00175 | odrzucona H0 | r_rb = +0.9200 | mediana hybrid_angle_q8_l4 = 14.84 > classical_bottleneck8 = 12.92 | exact, brak wiązań |
| 7 | H2 | gradient obwodu | `sześć konfiguracji obwodu` | tempo zanikania | 10 + 10 + 10 + 10 + 10 + 10 | Kruskal-Wallis | 33.7731 | 2.642e-06 | 1.585e-05 | odrzucona H0 | nie podaje się | mediany: q4_l1=-1.409, q4_l2=-0.5306, q4_l4=-0.7562, q8_l1=-1.28, q8_l2=-1.213, q8_l4=-0.07407 | chi2, df=5 |
| 8 | H3 | zachowanie modelu | `hybrid_angle_q4_l1 vs classical_bottleneck4` | najniższa strata wal. | 10 vs 10 | Brown-Forsythe | 5.3177 | 0.01661 | 0.28238 | brak podstaw do odrzucenia H0 | iloraz median |odch.| = 3.2825 | średnie |odch.| hybrid_angle_q4_l1 = 0.07794 > classical_bottleneck4 = 0.03388 | F(1,18); p dwustronne = 0.03322 |
| 9 | H3 | zachowanie modelu | `hybrid_angle_q4_l2 vs classical_bottleneck4` | najniższa strata wal. | 10 vs 10 | Brown-Forsythe | 3.4460 | 0.03993 | 0.53945 | brak podstaw do odrzucenia H0 | iloraz median |odch.| = 2.5290 | średnie |odch.| hybrid_angle_q4_l2 = 0.08291 > classical_bottleneck4 = 0.03388 | F(1,18); p dwustronne = 0.07985 |
| 10 | H3 | zachowanie modelu | `hybrid_angle_q4_l4 vs classical_bottleneck4` | najniższa strata wal. | 10 vs 10 | Brown-Forsythe | 0.0720 | 0.60427 | 1.00000 | brak podstaw do odrzucenia H0 | iloraz median |odch.| = 0.8221 | średnie |odch.| hybrid_angle_q4_l4 = 0.02925 <= classical_bottleneck4 = 0.03388 | F(1,18); p dwustronne = 0.7915 |
| 11 | H3 | zachowanie modelu | `hybrid_angle_q8_l1 vs classical_bottleneck8` | najniższa strata wal. | 10 vs 10 | Brown-Forsythe | 6.3788 | 0.01057 | 0.19034 | brak podstaw do odrzucenia H0 | iloraz median |odch.| = 2.8295 | średnie |odch.| hybrid_angle_q8_l1 = 0.08975 > classical_bottleneck8 = 0.02685 | F(1,18); p dwustronne = 0.02115 |
| 12 | H3 | zachowanie modelu | `hybrid_angle_q8_l2 vs classical_bottleneck8` | najniższa strata wal. | 10 vs 10 | Brown-Forsythe | 12.8193 | 0.00107 | 0.02245 | odrzucona H0 | iloraz median |odch.| = 2.9708 | średnie |odch.| hybrid_angle_q8_l2 = 0.08262 > classical_bottleneck8 = 0.02685 | F(1,18); p dwustronne = 0.002138 |
| 13 | H3 | zachowanie modelu | `hybrid_angle_q8_l4 vs classical_bottleneck8` | najniższa strata wal. | 10 vs 10 | Brown-Forsythe | 2.3448 | 0.07154 | 0.71544 | brak podstaw do odrzucenia H0 | iloraz median |odch.| = 1.6374 | średnie |odch.| hybrid_angle_q8_l4 = 0.04845 > classical_bottleneck8 = 0.02685 | F(1,18); p dwustronne = 0.1431 |
| 14 | H4 | gradient obwodu | `hybrid_angle_q8_l1 vs hybrid_angle_q4_l1` | tempo zanikania | 10 vs 10 | Mann-Whitney U | 84.0000 | 0.99658 | 1.00000 | brak podstaw do odrzucenia H0 | r_rb = +0.6800 | mediana hybrid_angle_q8_l1 = -1.28 > hybrid_angle_q4_l1 = -1.409 | exact, brak wiązań |
| 15 | H4 | gradient obwodu | `hybrid_angle_q8_l2 vs hybrid_angle_q4_l2` | tempo zanikania | 10 vs 10 | Mann-Whitney U | 32.0000 | 0.09516 | 0.47579 | brak podstaw do odrzucenia H0 | r_rb = -0.3600 | mediana hybrid_angle_q8_l2 = -1.213 < hybrid_angle_q4_l2 = -0.5306 | exact, brak wiązań |
| 16 | H4 | gradient obwodu | `hybrid_angle_q8_l4 vs hybrid_angle_q4_l4` | tempo zanikania | 10 vs 10 | Mann-Whitney U | 69.0000 | 0.92843 | 1.00000 | brak podstaw do odrzucenia H0 | r_rb = +0.3800 | mediana hybrid_angle_q8_l4 = -0.07407 > hybrid_angle_q4_l4 = -0.7562 | exact, brak wiązań |
| 17 | H5 | gradient obwodu | `q4: L1 < L2 < L4` | tempo zanikania | 10 + 10 + 10 | Jonckheere-Terpstra | 3.3080 | 0.99953 | 1.00000 | brak podstaw do odrzucenia H0 | nie podaje się | mediany L1=-1.409, L2=-0.5306, L4=-0.7562 | J=237.0, E[J]=150.0, sd=26.300, brak wiązań |
| 18 | H5 | gradient obwodu | `q8: L1 < L2 < L4` | tempo zanikania | 10 + 10 + 10 | Jonckheere-Terpstra | 4.2586 | 0.99999 | 1.00000 | brak podstaw do odrzucenia H0 | nie podaje się | mediany L1=-1.28, L2=-1.213, L4=-0.07407 | J=262.0, E[J]=150.0, sd=26.300, brak wiązań |
| 19 | H6 | właściwości obwodu | `mediana niepewności vs wyrażalność (dywergencja, bity)` | mediana niepewności | 6 architektur | Spearman | 0.8286 | 0.02917 | 0.05833 | brak podstaw do odrzucenia H0 | rho = +0.8286 | rho = +0.8286 | n=6, alternatywa dodatni, p z rozkładu dokładnego (720 permutacji); p z przybliżenia t (scipy) = 0.02078, brak wiązań |
| 20 | H6 | właściwości obwodu | `mediana niepewności vs zdolność splątywania` | mediana niepewności | 6 architektur | Spearman | -0.5429 | 0.14861 | 0.14861 | brak podstaw do odrzucenia H0 | rho = -0.5429 | rho = -0.5429 | n=6, alternatywa ujemny, p z rozkładu dokładnego (720 permutacji); p z przybliżenia t (scipy) = 0.13285, brak wiązań |
| 21 | H7 | zachowanie modelu | `hybrid_angle_q4_l1 vs classical_bottleneck4` | niepewność | 10 vs 10 | Brown-Forsythe | 3.8479 | 0.03273 | 0.49098 | brak podstaw do odrzucenia H0 | iloraz median |odch.| = 3.0185 | średnie |odch.| hybrid_angle_q4_l1 = 1.271 > classical_bottleneck4 = 0.5717 | F(1,18); p dwustronne = 0.06546 |
| 22 | H7 | zachowanie modelu | `hybrid_angle_q4_l2 vs classical_bottleneck4` | niepewność | 10 vs 10 | Brown-Forsythe | 3.5169 | 0.03853 | 0.53945 | brak podstaw do odrzucenia H0 | iloraz median |odch.| = 2.3796 | średnie |odch.| hybrid_angle_q4_l2 = 1.373 > classical_bottleneck4 = 0.5717 | F(1,18); p dwustronne = 0.07706 |
| 23 | H7 | zachowanie modelu | `hybrid_angle_q4_l4 vs classical_bottleneck4` | niepewność | 10 vs 10 | Brown-Forsythe | 0.0031 | 0.52172 | 1.00000 | brak podstaw do odrzucenia H0 | iloraz median |odch.| = 0.9499 | średnie |odch.| hybrid_angle_q4_l4 = 0.5562 <= classical_bottleneck4 = 0.5717 | F(1,18); p dwustronne = 0.9566 |
| 24 | H7 | zachowanie modelu | `hybrid_angle_q8_l1 vs classical_bottleneck8` | niepewność | 10 vs 10 | Brown-Forsythe | 10.2865 | 0.00244 | 0.04884 | odrzucona H0 | iloraz median |odch.| = 8.5459 | średnie |odch.| hybrid_angle_q8_l1 = 1.579 > classical_bottleneck8 = 0.286 | F(1,18); p dwustronne = 0.004884 |
| 25 | H7 | zachowanie modelu | `hybrid_angle_q8_l2 vs classical_bottleneck8` | niepewność | 10 vs 10 | Brown-Forsythe | 18.7014 | 0.00020 | 0.00531 | odrzucona H0 | iloraz median |odch.| = 10.7474 | średnie |odch.| hybrid_angle_q8_l2 = 1.453 > classical_bottleneck8 = 0.286 | F(1,18); p dwustronne = 0.0004083 |
| 26 | H7 | zachowanie modelu | `hybrid_angle_q8_l4 vs classical_bottleneck8` | niepewność | 10 vs 10 | Brown-Forsythe | 4.9750 | 0.01934 | 0.30944 | brak podstaw do odrzucenia H0 | iloraz median |odch.| = 4.4862 | średnie |odch.| hybrid_angle_q8_l4 = 0.7613 > classical_bottleneck8 = 0.286 | F(1,18); p dwustronne = 0.03868 |
| 27 | H8 | zachowanie modelu | `hybrid_angle_q4_l1 vs classical_bottleneck4` | liczba epok do progu | 10 vs 10 | Mann-Whitney U | 70.0000 | 0.04888 | 0.58651 | brak podstaw do odrzucenia H0 | r_rb = +0.4000 | mediana hybrid_angle_q4_l1 = 2 > classical_bottleneck4 = 1.5 | asymptotic, wiązania: 18 obs. |
| 28 | H8 | zachowanie modelu | `hybrid_angle_q4_l2 vs classical_bottleneck4` | liczba epok do progu | 10 vs 10 | Mann-Whitney U | 90.0000 | 0.00022 | 0.00551 | odrzucona H0 | r_rb = +0.8000 | mediana hybrid_angle_q4_l2 = 2 > classical_bottleneck4 = 1 | asymptotic, wiązania: 20 obs. |
| 29 | H8 | zachowanie modelu | `hybrid_angle_q4_l4 vs classical_bottleneck4` | liczba epok do progu | 10 vs 10 | Mann-Whitney U | 36.0000 | 0.96121 | 1.00000 | brak podstaw do odrzucenia H0 | r_rb = -0.2800 | mediana hybrid_angle_q4_l4 = 2 = classical_bottleneck4 = 2 | asymptotic, wiązania: 19 obs. |
| 30 | H8 | zachowanie modelu | `hybrid_angle_q8_l1 vs classical_bottleneck8` | liczba epok do progu | 10 vs 10 | Mann-Whitney U | 80.0000 | 0.00271 | 0.05144 | brak podstaw do odrzucenia H0 | r_rb = +0.6000 | mediana hybrid_angle_q8_l1 = 2 > classical_bottleneck8 = 1 | asymptotic, wiązania: 19 obs. |
| 31 | H8 | zachowanie modelu | `hybrid_angle_q8_l2 vs classical_bottleneck8` | liczba epok do progu | 10 vs 10 | Mann-Whitney U | 85.0000 | 0.00091 | 0.02009 | odrzucona H0 | r_rb = +0.7000 | mediana hybrid_angle_q8_l2 = 2 > classical_bottleneck8 = 1 | asymptotic, wiązania: 19 obs. |
| 32 | H8 | zachowanie modelu | `hybrid_angle_q8_l4 vs classical_bottleneck8` | liczba epok do progu | 10 vs 10 | Mann-Whitney U | 91.0000 | 0.00034 | 0.00816 | odrzucona H0 | r_rb = +0.8200 | mediana hybrid_angle_q8_l4 = 2 > classical_bottleneck8 = 1 | asymptotic, wiązania: 20 obs. |
| 33 | H9 | zachowanie modelu | `hybrid_angle_q4_l1 vs classical_bottleneck4` | stopień przeuczenia | 10 vs 10 | Mann-Whitney U | 37.0000 | 0.17634 | 1.00000 | brak podstaw do odrzucenia H0 | r_rb = -0.2600 | mediana hybrid_angle_q4_l1 = 0.3573 < classical_bottleneck4 = 0.4063 | exact, brak wiązań |
| 34 | H9 | zachowanie modelu | `hybrid_angle_q4_l2 vs classical_bottleneck4` | stopień przeuczenia | 10 vs 10 | Mann-Whitney U | 58.0000 | 0.73558 | 1.00000 | brak podstaw do odrzucenia H0 | r_rb = +0.1600 | mediana hybrid_angle_q4_l2 = 0.49 > classical_bottleneck4 = 0.4063 | exact, brak wiązań |
| 35 | H9 | zachowanie modelu | `hybrid_angle_q4_l4 vs classical_bottleneck4` | stopień przeuczenia | 10 vs 10 | Mann-Whitney U | 29.0000 | 0.06150 | 0.67653 | brak podstaw do odrzucenia H0 | r_rb = -0.4200 | mediana hybrid_angle_q4_l4 = 0.2983 < classical_bottleneck4 = 0.4063 | exact, brak wiązań |
| 36 | H9 | zachowanie modelu | `hybrid_angle_q8_l1 vs classical_bottleneck8` | stopień przeuczenia | 10 vs 10 | Mann-Whitney U | 56.0000 | 0.68474 | 1.00000 | brak podstaw do odrzucenia H0 | r_rb = +0.1200 | mediana hybrid_angle_q8_l1 = 0.2475 > classical_bottleneck8 = 0.2295 | exact, brak wiązań |
| 37 | H9 | zachowanie modelu | `hybrid_angle_q8_l2 vs classical_bottleneck8` | stopień przeuczenia | 10 vs 10 | Mann-Whitney U | 64.0000 | 0.86007 | 1.00000 | brak podstaw do odrzucenia H0 | r_rb = +0.2800 | mediana hybrid_angle_q8_l2 = 0.287 > classical_bottleneck8 = 0.2295 | exact, brak wiązań |
| 38 | H9 | zachowanie modelu | `hybrid_angle_q8_l4 vs classical_bottleneck8` | stopień przeuczenia | 10 vs 10 | Mann-Whitney U | 68.0000 | 0.91725 | 1.00000 | brak podstaw do odrzucenia H0 | r_rb = +0.3600 | mediana hybrid_angle_q8_l4 = 0.285 > classical_bottleneck8 = 0.2295 | exact, brak wiązań |
| 39 | H10 | koszt | `iloraz kubitowy vs głębokościowy` | mediana ilorazu czasu epoki | 10 par | Wilcoxon dla par | 55.0000 | 0.00098 | 0.00098 | odrzucona H0 | mediana różnic par = +1.7679 | mediana ilorazu kubitowego = 3.2643, głębokościowego = 1.4964 | exact |

Łącznie wierszy: **39**. Odrzuceń H0 po korekcie Holma: **13**.

## Liczba testów w grupach

| Grupa | Liczba testów | Odrzuceń H0 po Holmie |
|---|---|---|
| zachowanie modelu | 30 | 11 |
| gradient obwodu | 6 | 1 |
| właściwości obwodu | 2 | 0 |
| koszt | 1 | 1 |
| **razem** | **39** | **13** |
