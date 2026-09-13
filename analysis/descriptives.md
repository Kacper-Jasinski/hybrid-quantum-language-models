# Statystyki opisowe

Wszystkie wartości z `experiments/results/` (90 przebiegów, 9 konfiguracji × 10 ziaren).
Mediana, kwartyle i rozstęp międzykwartylowy liczone przez `numpy.percentile` z interpolacją liniową (domyślną).

Model 1 = klasyczny bez wąskiego gardła, model 2 = klasyczny z wąskim gardłem, model 3 = hybrydowy. Model 1 występuje wyłącznie w tabelach opisowych i nie wchodzi do żadnego z 39 testów.


## Niepewność

Wielkość: `test_metrics_best_epoch.perplexity`

| Konfiguracja | Model | n | Mediana | Q1 | Q3 | IQR |
|---|---|---|---|---|---|---|
| `classical` | 1 | 10 | 8.1544 | 8.0789 | 8.2556 | 0.1767 |
| `classical_bottleneck4` | 2 | 10 | 16.4918 | 16.0635 | 16.7538 | 0.6903 |
| `classical_bottleneck8` | 2 | 10 | 12.9245 | 12.8057 | 13.0474 | 0.2417 |
| `hybrid_angle_q4_l1` | 3 | 10 | 19.2816 | 18.7918 | 21.2008 | 2.4091 |
| `hybrid_angle_q4_l2` | 3 | 10 | 18.8461 | 17.9245 | 19.4540 | 1.5295 |
| `hybrid_angle_q4_l4` | 3 | 10 | 15.9795 | 15.4866 | 16.1802 | 0.6936 |
| `hybrid_angle_q8_l1` | 3 | 10 | 17.7566 | 16.5709 | 18.3953 | 1.8243 |
| `hybrid_angle_q8_l2` | 3 | 10 | 16.1951 | 14.9084 | 17.4789 | 2.5704 |
| `hybrid_angle_q8_l4` | 3 | 10 | 14.8383 | 14.0773 | 15.2009 | 1.1236 |

## Najniższa strata walidacyjna

Wielkość: `history.best_val_loss`

| Konfiguracja | Model | n | Mediana | Q1 | Q3 | IQR |
|---|---|---|---|---|---|---|
| `classical` | 1 | 10 | 1.9933 | 1.9868 | 1.9991 | 0.0123 |
| `classical_bottleneck4` | 2 | 10 | 2.7250 | 2.6928 | 2.7373 | 0.0445 |
| `classical_bottleneck8` | 2 | 10 | 2.4788 | 2.4578 | 2.4987 | 0.0409 |
| `hybrid_angle_q4_l1` | 3 | 10 | 2.8864 | 2.8485 | 3.0057 | 0.1571 |
| `hybrid_angle_q4_l2` | 3 | 10 | 2.8656 | 2.7952 | 2.8957 | 0.1005 |
| `hybrid_angle_q4_l4` | 3 | 10 | 2.6791 | 2.6721 | 2.7014 | 0.0292 |
| `hybrid_angle_q8_l1` | 3 | 10 | 2.8016 | 2.7425 | 2.8688 | 0.1263 |
| `hybrid_angle_q8_l2` | 3 | 10 | 2.7061 | 2.6411 | 2.7719 | 0.1308 |
| `hybrid_angle_q8_l4` | 3 | 10 | 2.6011 | 2.5670 | 2.6385 | 0.0716 |

## Stopień przeuczenia

Wielkość: `history.val_loss[best_epoch-1] - history.train_loss[best_epoch-1]`, znak dodatni = przeuczenie

| Konfiguracja | Model | n | Mediana | Q1 | Q3 | IQR |
|---|---|---|---|---|---|---|
| `classical` | 1 | 10 | 0.3053 | -0.2025 | 0.3285 | 0.5310 |
| `classical_bottleneck4` | 2 | 10 | 0.4063 | 0.3668 | 0.4628 | 0.0960 |
| `classical_bottleneck8` | 2 | 10 | 0.2295 | 0.2147 | 0.2650 | 0.0503 |
| `hybrid_angle_q4_l1` | 3 | 10 | 0.3573 | 0.1688 | 0.4447 | 0.2759 |
| `hybrid_angle_q4_l2` | 3 | 10 | 0.4900 | 0.3114 | 0.5972 | 0.2858 |
| `hybrid_angle_q4_l4` | 3 | 10 | 0.2983 | 0.2473 | 0.4081 | 0.1608 |
| `hybrid_angle_q8_l1` | 3 | 10 | 0.2475 | 0.1256 | 0.3511 | 0.2256 |
| `hybrid_angle_q8_l2` | 3 | 10 | 0.2870 | 0.1302 | 0.3866 | 0.2565 |
| `hybrid_angle_q8_l4` | 3 | 10 | 0.2850 | 0.2074 | 0.5136 | 0.3062 |

## Średni czas epoki [s]

Wielkość: średnia z `history.epoch_times`

| Konfiguracja | Model | n | Mediana | Q1 | Q3 | IQR |
|---|---|---|---|---|---|---|
| `classical` | 1 | 10 | 13.9870 | 12.1244 | 14.6051 | 2.4807 |
| `classical_bottleneck4` | 2 | 10 | 12.5263 | 12.5154 | 12.5336 | 0.0182 |
| `classical_bottleneck8` | 2 | 10 | 12.5283 | 12.5207 | 12.5412 | 0.0204 |
| `hybrid_angle_q4_l1` | 3 | 10 | 41.7562 | 41.3602 | 41.7954 | 0.4352 |
| `hybrid_angle_q4_l2` | 3 | 10 | 51.0483 | 50.9993 | 53.8438 | 2.8444 |
| `hybrid_angle_q4_l4` | 3 | 10 | 71.3077 | 71.2468 | 71.4026 | 0.1558 |
| `hybrid_angle_q8_l1` | 3 | 10 | 110.6365 | 110.5567 | 110.9190 | 0.3623 |
| `hybrid_angle_q8_l2` | 3 | 10 | 166.5158 | 162.0230 | 169.0730 | 7.0500 |
| `hybrid_angle_q8_l4` | 3 | 10 | 265.6773 | 265.5214 | 278.0935 | 12.5721 |

## Tempo zanikania normy gradientu

Współczynnik kierunkowy prostej OLS dopasowanej do ln(norma) względem numeru epoki (1..10), na szeregu `history.grad_norms["quantum.qlayer.weights"]`. Wartość mniejsza oznacza szybsze zanikanie. Klucze `pre_quantum.weight` i `pre_quantum.bias` to warstwa klasyczna i nie wchodzą.

| Konfiguracja | n użytych / 10 | Mediana | Q1 | Q3 | IQR |
|---|---|---|---|---|---|
| `hybrid_angle_q4_l1` | 10 / 10 | -1.40918 | -1.43205 | -1.38032 | 0.05173 |
| `hybrid_angle_q4_l2` | 10 / 10 | -0.53062 | -1.22024 | 0.04747 | 1.26771 |
| `hybrid_angle_q4_l4` | 10 / 10 | -0.75621 | -0.84829 | -0.57361 | 0.27468 |
| `hybrid_angle_q8_l1` | 10 / 10 | -1.27956 | -1.38188 | -1.20505 | 0.17682 |
| `hybrid_angle_q8_l2` | 10 / 10 | -1.21336 | -1.25245 | -1.01450 | 0.23795 |
| `hybrid_angle_q8_l4` | 10 / 10 | -0.07407 | -0.70778 | -0.00587 | 0.70191 |

## Liczba epok do progu

Próg liczony osobno dla każdego porównania jako maksimum z 20 wartości `best_val_loss` (10 hybrydowych + 10 klasycznych dopasowanych). Dla przebiegu: numer pierwszej epoki, w której `val_loss` spada do progu lub niżej. Przebieg klasyczny wchodzi do trzech porównań z różnymi progami, więc ma w każdym inną wartość.

| Porównanie | Próg | Konfiguracja | n | Mediana | Q1 | Q3 | IQR |
|---|---|---|---|---|---|---|---|
| `hybrid_angle_q4_l1` | 3.027780 | `hybrid_angle_q4_l1` | 10 | 2.00 | 2.00 | 2.00 | 0.00 |
| `hybrid_angle_q4_l1` | 3.027780 | `classical_bottleneck4` | 10 | 1.50 | 1.00 | 2.00 | 1.00 |
| `hybrid_angle_q4_l2` | 3.075423 | `hybrid_angle_q4_l2` | 10 | 2.00 | 2.00 | 2.00 | 0.00 |
| `hybrid_angle_q4_l2` | 3.075423 | `classical_bottleneck4` | 10 | 1.00 | 1.00 | 1.00 | 0.00 |
| `hybrid_angle_q4_l4` | 2.839257 | `hybrid_angle_q4_l4` | 10 | 2.00 | 2.00 | 2.00 | 0.00 |
| `hybrid_angle_q4_l4` | 2.839257 | `classical_bottleneck4` | 10 | 2.00 | 2.00 | 2.00 | 0.00 |
| `hybrid_angle_q8_l1` | 2.942824 | `hybrid_angle_q8_l1` | 10 | 2.00 | 1.00 | 2.00 | 1.00 |
| `hybrid_angle_q8_l1` | 2.942824 | `classical_bottleneck8` | 10 | 1.00 | 1.00 | 1.00 | 0.00 |
| `hybrid_angle_q8_l2` | 2.832860 | `hybrid_angle_q8_l2` | 10 | 2.00 | 1.25 | 2.00 | 0.75 |
| `hybrid_angle_q8_l2` | 2.832860 | `classical_bottleneck8` | 10 | 1.00 | 1.00 | 1.00 | 0.00 |
| `hybrid_angle_q8_l4` | 2.717879 | `hybrid_angle_q8_l4` | 10 | 2.00 | 2.00 | 2.00 | 0.00 |
| `hybrid_angle_q8_l4` | 2.717879 | `classical_bottleneck8` | 10 | 1.00 | 1.00 | 1.00 | 0.00 |

## Architektury obwodu

Jedna para wartości na architekturę. Wartość jest identyczna we wszystkich 10 ziarnach, ponieważ policzono ją raz i wstrzyknięto z cache — nie uśredniano po ziarnach. Wyrażalność jest dywergencją Kullbacka-Leiblera: kod liczy ją logarytmem naturalnym, więc wartość surowa jest w natach, a kolumna w bitach to wartość surowa razy 1/ln2. Niższa dywergencja oznacza wyższą wyrażalność.

| Architektura | Kubity | Głębokość | Wyrażalność [naty] | Wyrażalność [bity] | Zdolność splątywania | Mediana niepewności |
|---|---|---|---|---|---|---|
| `hybrid_angle_q4_l1` | 4 | 1 | 0.692363 | 0.998868 | 0.844451 | 19.2816 |
| `hybrid_angle_q4_l2` | 4 | 2 | 0.0204291 | 0.029473 | 0.874831 | 18.8461 |
| `hybrid_angle_q4_l4` | 4 | 4 | 0.00643652 | 0.00928594 | 0.874767 | 15.9795 |
| `hybrid_angle_q8_l1` | 8 | 1 | 0.202483 | 0.292121 | 0.936607 | 17.7566 |
| `hybrid_angle_q8_l2` | 8 | 2 | 0.0685126 | 0.0988428 | 0.992407 | 16.1951 |
| `hybrid_angle_q8_l4` | 8 | 4 | 0.000363482 | 0.000524393 | 0.992263 | 14.8383 |

## Ilorazy czasu epoki (per ziarno)

Iloraz kubitowy: q8/q4 przy tej samej głębokości (L = 1, 2, 4) — trzy wartości na ziarno, do testu wchodzi ich mediana. Iloraz głębokościowy: L4/L2 przy tej samej liczbie kubitów (q = 4, 8) — dwie wartości na ziarno, do testu wchodzi ich mediana. Krok L2/L1 podany osobno i **do testu nie wchodzi**.

| Ziarno | Kubitowy L1 | L2 | L4 | **Mediana kub.** | Głęb. q4 | q8 | **Mediana głęb.** | L2/L1 q4 | L2/L1 q8 | Mediana L2/L1 |
|---|---|---|---|---|---|---|---|---|---|---|
| 4 | 2.6859 | 2.9549 | 3.9600 | **2.9549** | 1.3010 | 1.7435 | **1.5223** | 1.3300 | 1.4632 | 1.3966 |
| 7 | 2.6446 | 3.3253 | 3.7130 | **3.3253** | 1.3989 | 1.5619 | **1.4804** | 1.2222 | 1.5368 | 1.3795 |
| 13 | 2.6446 | 3.2327 | 3.7199 | **3.2327** | 1.3998 | 1.6108 | **1.5053** | 1.2198 | 1.4911 | 1.3555 |
| 21 | 2.6864 | 2.9257 | 4.1844 | **2.9257** | 1.2864 | 1.8398 | **1.5631** | 1.3440 | 1.4637 | 1.4039 |
| 42 | 2.6825 | 2.9420 | 4.3748 | **2.9420** | 1.2935 | 1.9235 | **1.6085** | 1.3350 | 1.4641 | 1.3996 |
| 99 | 2.8107 | 3.3259 | 3.7142 | **3.3259** | 1.4054 | 1.5694 | **1.4874** | 1.2160 | 1.4389 | 1.3274 |
| 314 | 2.6562 | 3.2958 | 3.7282 | **3.2958** | 1.3959 | 1.5791 | **1.4875** | 1.2213 | 1.5154 | 1.3684 |
| 1001 | 2.3154 | 3.3088 | 3.7221 | **3.3088** | 1.3977 | 1.5723 | **1.4850** | 1.0643 | 1.5209 | 1.2926 |
| 1999 | 2.6508 | 3.1795 | 3.7304 | **3.1795** | 1.3984 | 1.6407 | **1.5195** | 1.2210 | 1.4646 | 1.3428 |
| 2026 | 2.6503 | 3.3208 | 3.7213 | **3.3208** | 1.3990 | 1.5677 | **1.4834** | 1.2241 | 1.5338 | 1.3789 |

- Po dziesięciu ziarnach, mediana kubitowego: mediana 3.2643, Q1 3.0110, Q3 3.3178, IQR 0.3068.

- Po dziesięciu ziarnach, mediana głębokościowego: mediana 1.4964, Q1 1.4856, Q3 1.5216, IQR 0.0360.

- Po dziesięciu ziarnach, mediana kroku L2/L1: mediana 1.3737, Q1 1.3460, Q3 1.3923, IQR 0.0463.
