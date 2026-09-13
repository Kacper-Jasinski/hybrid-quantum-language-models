# Weryfikacja pochodzenia danych

Sesja weryfikacyjna. Ustalenia faktograficzne o pochodzeniu plików w `experiments/results/`.
Nie zmieniano niczego w `experiments/` ani w plikach analizy z poprzedniej sesji; nie uruchamiano
żadnego treningu. Katalog `experiments/10eq8l1/` czytany **wyłącznie jako dowód o pochodzeniu**,
żadna jego wartość nie weszła do wyliczenia.

Stan repozytorium w chwili weryfikacji: HEAD = `34cc22b`, gałąź `main`, drzewo robocze zgodne
z HEAD w zakresie `src/`, `scripts/`, `data/`, `experiments/`.

**Ograniczenie zasięgu przeszukania.** `git fsck` zgłasza dwa uszkodzone obiekty:
`.git/objects/5f/e93e863795ac0cfc064dd27482fe33aff907b1` i
`.git/objects/df/d44ae02c0335e027c483ccd509d44e71ee3b8b` — oba puste, nieczytelne. Nie wiem, co
zawierały. Przeszukanie objęło 74 commity (osiągalne z gałęzi i tagów, osiągalne z reflogu oraz
wiszące wraz z przodkami); jeżeli te dwa obiekty były commitami z kodem, pozostają poza zasięgiem.

---

## 1. Rozjazd kodu i danych

### 1a. Commity wytwarzające elementy schematu

Przeszukano 74 commity. Elementy schematu występują wyłącznie w trzech z nich:

| Element pliku wyniku | Commit | Kotwica |
|---|---|---|
| blok `runtime` (11 kluczy) | `da90003` | `da90003:src/hqml/experiments/run_experiments.py:141` |
| `test_metrics_best_epoch` | `da90003` | `da90003:src/hqml/experiments/run_experiments.py:154`, ocena w `:137` |
| `test_metrics_final_epoch` | `da90003` | `da90003:src/hqml/experiments/run_experiments.py:155`, ocena w `:131` |
| siatka `q8·L4` | `da90003` | `da90003:src/hqml/experiments/run_experiments.py:197` |
| `history.grad_details` | `44ed75a`, `8544a7d` | `44ed75a:src/hqml/training/trainer.py:242-244`, `:258` |
| `config.dropout` | `cf73ba9`, `da90003` | `cf73ba9:src/hqml/config/experiment_config.py:40` |
| `config.optimizer_name` | `cf73ba9`, `da90003` | `cf73ba9:src/hqml/config/experiment_config.py:41` |
| `config.max_chars` | `cf73ba9`, `da90003` | `cf73ba9:src/hqml/config/experiment_config.py:42` |
| `config.train_split` | `cf73ba9`, `da90003` | `cf73ba9:src/hqml/config/experiment_config.py:43` |
| `config.val_split` | `cf73ba9`, `da90003` | `cf73ba9:src/hqml/config/experiment_config.py:44` |
| `config.test_split` | `cf73ba9`, `da90003` | `cf73ba9:src/hqml/config/experiment_config.py:45` |
| `config.corpus_source` | `cf73ba9`, `da90003` | `cf73ba9:src/hqml/config/experiment_config.py:46` |
| `config.activation_before_quantum` | `cf73ba9`, `da90003` | `cf73ba9:src/hqml/config/experiment_config.py:47` |

`trainer.py` w `44ed75a` i `8544a7d` jest identyczny (`git diff 44ed75a 8544a7d -- src/hqml/training/trainer.py` pusty).

### 1b. Czy istnieje jeden commit z kompletem

**Nie istnieje.** Przeszukanie wszystkich 74 commitów dało wynik rozłączny: `da90003` ma
`runtime`, `test_metrics_best_epoch`, `test_metrics_final_epoch` i `q8·L4`, a nie ma `grad_details`;
`44ed75a` i `8544a7d` mają `grad_details` i nie mają żadnego z pozostałych czterech. Żaden inny
commit nie ma niczego z tej listy.

Minimalny zestaw: **`da90003` (dla `run_experiments.py`, `experiment_config.py`, `constants.py`)
oraz `44ed75a` (dla `trainer.py`)**.

Taki stan **nigdy nie istniał w historii jako commit**. Gałęzie są rozłączne:
`git merge-base feature/barren-plateau-analysis feature/experiment-grid-v2` = `4d263ce`;
`git merge-base --is-ancestor da90003 feature/barren-plateau-analysis` zwraca fałsz. Reflog pokazuje,
że `feature/barren-plateau-analysis` została utworzona z `ed77b7f` (HEAD gałęzi `main`), nie z
`da90003`: wpis `refs/heads/feature/barren-plateau-analysis@{2026-05-23 22:23:09}: branch: Created from HEAD`.
Ponadto `8544a7d:src/hqml/config/constants.py:16` niesie `MAX_CHARS = 20_000`, a dane niosą 60000 —
gałąź barren nie zawiera nawet zmiany stałej, której dane wymagają. `git stash list` jest pusty.

Czy odpowiadające drzewo robocze kiedykolwiek istniało: **tak, poza historią Git** — dane w
`experiments/results/` są jego produktem. Nie zostało zacommitowane w żadnej postaci.

### 1c. Rozbieżności HEAD wobec bloku `config` w danych

Porównano wszystkie 24 klucze `config` z 90 plików wobec dataclassu i stałych w HEAD.

**Pola nieobecne w dataclassie HEAD (8):** `dropout`, `optimizer_name`, `max_chars`, `train_split`,
`val_split`, `test_split`, `corpus_source`, `activation_before_quantum`. Dataclass w HEAD ma 16 pól
(`HEAD:src/hqml/config/experiment_config.py`), dane niosą 24.

**Rozbieżność wartości stałej:** `HEAD:src/hqml/config/constants.py:16` → `MAX_CHARS = 20_000`;
`config.max_chars` = 60000 we wszystkich 90 plikach. Źródło wartości: `da90003:src/hqml/config/constants.py:17`.

**Stała nieobecna w HEAD:** `TEST_SIZE` — `HEAD:src/hqml/config/constants.py` nie zawiera jej wcale
(0 trafień), `da90003:src/hqml/config/constants.py:16` definiuje ją jako `round(1.0 - TRAIN_SIZE - VAL_SIZE, 10)`.

**Innych rozbieżności wartości nie ma.** Wszystkie 16 pól obecnych w HEAD ma w danych wartości zgodne
z domyślnymi z `HEAD:src/hqml/config/constants.py`: `epochs` 10 (`:37`), `learning_rate` 0.0003 (`:38`),
`embedding_dim` 128 (`:33`), `hidden_dim` 256 (`:34`), `block_size` 32 (`:31`), `batch_size` 16 (`:32`),
`num_layers_classical` 2 (`:35`), `quantum_device` `"default.qubit"` (`:46`).

### 1d. Siatka q8·L4 w HEAD

**HEAD nie generuje tej konfiguracji.** `HEAD:src/hqml/experiments/run_experiments.py:162` →
`for num_layers_quantum in [1, 2]:`. Siatka HEAD daje 80 konfiguracji: 10 klasycznych + 2×10 z wąskim
gardłem + 3×10 dla q4 + 2×10 dla q8. Lista architektur do metryk obwodu w HEAD również pomija q8·L4:
`HEAD:src/hqml/experiments/run_experiments.py:195` → `[(4, 1), (4, 2), (4, 4), (8, 1), (8, 2)]`.

Konfigurację q8·L4 generuje wyłącznie `da90003:src/hqml/experiments/run_experiments.py:197`
(`[1, 2, 4]`), z odpowiadającą listą metryk w `da90003:...:231` (`[(4,1),(4,2),(4,4),(8,1),(8,2),(8,4)]`).

### 1e. Daty i skupienia

Pliki `experiments/results/`: od `2026-04-16 03:53:55` (`classical_seed_42.json`) do
`2026-04-17 03:38:23` (`hybrid_angle_q8_l4_seed1001.json`).

| Commit | Data | Wobec pierwszego pliku | Wobec ostatniego pliku |
|---|---|---|---|
| `4d263ce` ostatni commit kodu przed danymi | 2026-04-15 12:23:17 | −0,65 dnia | −1,64 dnia |
| `cf73ba9` pola `config` | 2026-05-23 22:20:06 | +37,77 dnia | +36,78 dnia |
| `da90003` `runtime`, oceny, q8·L4 | 2026-05-23 22:21:21 | +37,77 dnia | +36,78 dnia |
| `44ed75a` `grad_details` | 2026-05-23 22:23:36 | +37,77 dnia | +36,78 dnia |
| `8544a7d` `reevaluate`, `cross_seed` | 2026-05-23 22:24:04 | +37,77 dnia | +36,78 dnia |
| `34cc22b` HEAD | 2026-07-20 01:50:35 | +94,91 dnia | +93,93 dnia |

**Skupienia `mtime`.** Kryterium: czas bezczynności = odstęp między kolejnymi plikami minus
`history.total_training_time_seconds` późniejszego przebiegu. Bezczynność powyżej 300 s występuje
**dokładnie raz**, przed przebiegiem nr 40:

- **skupienie A: 2026-04-16 03:53:55 → 06:01:42, n = 39 przebiegów** (`classical_seed_42` … `hybrid_angle_q4_l1_seed314`)
- przerwa **8305 s = 2 h 18 min**
- **skupienie B: 2026-04-16 08:28:06 → 2026-04-17 03:38:23, n = 51 przebiegów** (`hybrid_angle_q4_l1_seed1001` … `hybrid_angle_q8_l4_seed1001`)

Liczebności 39 i 51 zgadzają się co do jedności z 39 liniami `Skipping (already done)` i 51 liniami
`Running` w `experiments/run.log`. Poza tą jedną granicą bezczynność mieści się w przedziale
3,2–61,5 s (mediana 16,3 s) i jest narzutem oceny końcowej, nie przerwą.

**WERDYKT: USTALONE** — żaden z 74 przeszukanych commitów nie zawiera kompletu elementów schematu, minimalny zestaw `da90003` + `44ed75a` leży na dwóch rozłącznych gałęziach utworzonych z różnych baz i zacommitowanych 36,8 dnia po ostatnim pliku wyniku, więc drzewo robocze, które wytworzyło dane, nigdy nie zostało zapisane w historii.

---

## 2. Identyczność serii: `10eq8l1` wobec `results`

### 2a. Porównanie szeregów, dokładne, bez tolerancji

80 plików `.json` w `10eq8l1`, wszystkie 80 mają odpowiednik o tej samej nazwie w `results/`
(`results/` ma 90 — nadmiarowe 10 to `hybrid_angle_q8_l4_*`, nieobecne w `10eq8l1`).

| Pole | Par porównanych | Identyczne bit w bit | Różne |
|---|---|---|---|
| `history.train_loss` (10 wartości) | 80 | **80** | 0 |
| `history.val_loss` (10 wartości) | 80 | **80** | 0 |
| `history.best_val_loss` | 80 | **80** | 0 |
| `history.best_epoch` | 80 | **80** | 0 |
| `history.grad_norms` (cały słownik) | 50 | **50** | 0 |
| `10eq8l1.test_metrics` wobec `results.test_metrics_final_epoch` | 80 | **80** | 0 |
| `history.epoch_times` | 80 | 0 | **80, różne od pozycji 0** |
| `history.total_training_time_seconds` | 80 | 0 | **80** |

Względna różnica czasu epoki (800 porównań): mediana 2,53 %, minimum 0,0044 %, maksimum 24,58 %.

Przykład, `hybrid_angle_q4_l1_seed42.json`:
`train_loss[0]` = `3.6247525779782652` w obu; `grad_norms["quantum.qlayer.weights"][0]` =
`0.31160199642181396` w obu; `epoch_times[0:3]` = `[40.6365, 41.5317, 41.546]` w `10eq8l1` wobec
`[41.9142, 41.089, 41.2743]` w `results`.

Ponadto **80 plików `.pt` w `10eq8l1/` jest bajt w bajt identycznych z odpowiednikami w
`experiments/checkpoints/`** (`cmp` na 80 parach: 80 identycznych, 0 różnych), przy różnych `mtime`
(patrz 2c) — punkty kontrolne zostały nadpisane i zapisane ponownie z tą samą treścią.

### 2b. Klucze

`10eq8l1`, wszystkie 80 plików, klucze najwyższego poziomu:
`circuit_metrics`, `config`, `history`, `num_parameters`, `test_metrics`.
**Brak `runtime`. Brak `test_metrics_best_epoch` i `test_metrics_final_epoch`.**
`history` w `10eq8l1`: `best_epoch`, `best_val_loss`, `epoch_times`, `grad_norms`,
`total_training_time_seconds`, `train_loss`, `val_loss` — **brak `grad_details`**.
Blok `config` ma 16 pól.

`results/`, wszystkie 90 plików: `circuit_metrics`, `config`, `history`, `num_parameters`,
`runtime`, `test_metrics_best_epoch`, `test_metrics_final_epoch`; `history` dodatkowo z `grad_details`;
`config` z 24 polami.

### 2c. Znaczniki czasu

| Katalog | n | Najwcześniejszy plik | Najpóźniejszy plik | `mtime` katalogu |
|---|---|---|---|---|
| `experiments/10eq8l1/` (`.json`) | 80 | 2026-04-15 13:07:25 | 2026-04-16 02:25:58 | 2026-04-16 03:45:37 |
| `experiments/10eq8l1/` (`.pt`) | 80 | 2026-04-15 13:05:32 | 2026-04-16 02:04:10 | — |
| `experiments/results/` | 90 | 2026-04-16 03:53:55 | 2026-04-17 03:38:23 | 2026-04-17 03:38:23 |
| `experiments/checkpoints/` | 90 | 2026-04-16 03:51:56 | 2026-04-17 03:02:11 | 2026-04-17 02:57:46 |
| `experiments/circuit_metrics/` | 6 | 2026-04-15 13:03:30 | 2026-04-16 03:51:25 | 2026-04-16 03:51:25 |

Seria `10eq8l1` w całości poprzedza serię `results/`. `mtime` katalogu `10eq8l1` (03:45:37) wypada
8 minut przed pierwszym plikiem `results/`, czyli pliki zostały tam przeniesione bezpośrednio przed
startem drugiej serii, z zachowaniem pierwotnych `mtime`.

### 2d. Rozstrzygnięcie między trzema możliwościami

Dowód rozstrzyga **na rzecz pierwszej możliwości: potok był w praktyce deterministyczny**.

- Przeciwko kopiowaniu: gdyby `10eq8l1` powstał przez skopiowanie plików `results/` albo odwrotnie,
  `epoch_times` byłyby identyczne. Są różne we wszystkich 80 parach, od pozycji 0, z medianą różnicy
  2,53 %. Czasu zegarowego nie da się odtworzyć kopiowaniem. Dodatkowo `mtime` plików `.pt`
  w `checkpoints/` (2026-04-16 03:51:56 → 04-17 03:02:11) są późniejsze niż w `10eq8l1/`
  (2026-04-15 13:05:32 → 04-16 02:04:10), a treść bajtowa identyczna — pliki zostały zapisane
  ponownie, nie skopiowane.
- Przeciwko trzeciej: teza o ponownym trenowaniu jest wsparta, nie obalona. Drugi przebieg wytworzył
  `runtime`, `grad_details` i ocenę z punktu kontrolnego, których pierwszy nie ma, oraz nowe
  `epoch_times`.
- Za pierwszą: dwa niezależne uruchomienia, różniące się kodem (`grad_details` dołożone) i czasem
  wykonania, dały bit w bit identyczne straty treningowe i walidacyjne (800 wartości), identyczne
  normy gradientu (500 wartości), identyczne metryki testowe i identyczne wagi w 80 punktach
  kontrolnych. To jest empiryczny dowód powtarzalności numerycznej tego potoku na tej maszynie —
  mimo braku wymuszenia determinizmu (2e).

Sprzeczność postawiona w zadaniu opierała się na przesłance „dwa niezależne treningi na GPU bez
wymuszonego determinizmu nie dają strat identycznych do ostatniej cyfry". Przesłanka ta jest w tym
przypadku fałszywa: dały.

### 2e. Ustawienia determinizmu i zasięg ziarna

Przeszukano 74 commity oraz drzewo robocze (`src/`, `scripts/`, `tests/`):

| Wzorzec | Trafień w commitach | Trafień w drzewie roboczym |
|---|---|---|
| `torch.use_deterministic_algorithms` | 0 | 0 |
| `torch.backends.cudnn.deterministic` | 0 | 0 |
| `torch.backends.cudnn.benchmark` | 0 | 0 |
| `CUBLAS_WORKSPACE_CONFIG` | 0 | 0 |
| `PYTHONHASHSEED` | 0 | 0 |

Funkcja ziarna (`HEAD:src/hqml/experiments/run_experiments.py:36-40`, identycznie w `da90003:45-49`)
ustawia **cztery** generatory: `random.seed` (`:36`), `np.random.seed` (`:37`), `torch.manual_seed`
(`:38`), `torch.cuda.manual_seed_all` (`:40`, warunkowo pod `torch.cuda.is_available()`).

Nie ustawia: determinizmu jąder CUDA i cuDNN (żadnej z pozycji tabeli powyżej), ziarna procesów
roboczych `DataLoader` (`HEAD:src/hqml/data/dataloader.py` nie przekazuje ani `generator`, ani
`worker_init_fn`; `num_workers = 0` w `:9`, więc procesów roboczych nie ma), ani `PYTHONHASHSEED`.

**WERDYKT: USTALONE** — `10eq8l1` i `results/` to dwa odrębne wykonania tego samego potoku, nie kopia: wszystkie wielkości numeryczne są identyczne bit w bit, a wszystkie 80 szeregów czasu zegarowego różne, co dowodzi powtarzalności numerycznej mimo braku jakiegokolwiek wymuszenia determinizmu w kodzie.

---

## 3. Wznowienia procesu i czasy epok

### 3a. Podział Skipping / Running

`experiments/run.log`: 39 linii `Skipping (already done)` (indeksy 1–39), 51 linii `Running`
(indeksy 40–90).

| Konfiguracja | Skipping | Running | Podział |
|---|---|---|---|
| `classical` | 10 | 0 | cała pominięta |
| `classical_bottleneck4` | 10 | 0 | cała pominięta |
| `classical_bottleneck8` | 10 | 0 | cała pominięta |
| `hybrid_angle_q4_l1` | 9 | 1 | **rozdzielona** |
| `hybrid_angle_q4_l2` | 0 | 10 | cała wykonana |
| `hybrid_angle_q4_l4` | 0 | 10 | cała wykonana |
| `hybrid_angle_q8_l1` | 0 | 10 | cała wykonana |
| `hybrid_angle_q8_l2` | 0 | 10 | cała wykonana |
| `hybrid_angle_q8_l4` | 0 | 10 | cała wykonana |

**Podział biegnie wewnątrz konfiguracji, nie wzdłuż nich.** Konfiguracja `hybrid_angle_q4_l1` jest
przecięta: ziarna 42, 21, 4, 1999, 2026, 7, 13, 99, 314 pominięte, ziarno **1001 wykonane** jako
pierwszy przebieg drugiego uruchomienia.

### 3b. Liczba odrębnych uruchomień procesu

W `run.log` widać **jedno** uruchomienie: nagłówek startowy występuje raz
(`run.log:1` `Quantum device: default.qubit`, `:2` `PyTorch device: cuda`, `:3` `Vocab size: 94`,
`:4` `Pre-computing circuit metrics...`, `:11` `Circuit metrics done.`). Log nie zawiera **żadnego
znacznika czasu bezwzględnego** — 0 dopasowań wzorca daty i wzorca `gg:mm:ss` w 2498 liniach.
`mtime` pliku: 2026-04-17 03:38:23.

Z `mtime` plików wyników wynikają **dwa** uruchomienia (sekcja 1e): skupienie A z 39 przebiegami
(03:53:55 → 06:01:42) i skupienie B z 51 przebiegami (08:28:06 → 03:38:23 następnego dnia), rozdzielone
bezczynnością 8305 s. `run.log` jest logiem uruchomienia B. **Logu uruchomienia A w repozytorium nie ma.**

### 3c. Weryfikacja wskazanego wzorca

Wszystkie cztery obserwacje potwierdzone, z jednym uzupełnieniem.

| Obserwacja | Stan faktyczny | Ocena |
|---|---|---|
| ziarna 4, 21, 42 wolniejsze w `q4_l2` (≈55,1 s wobec 51,0 s) | 54,77 / 55,38 / 55,06 s wobec 50,85–51,06 s | potwierdzone |
| te same ziarna wolniejsze w `q8_l4` (282, 298, 312 s wobec ≈265,5 s) | 282,18 / 298,09 / 311,61 s wobec 265,19–265,83 s | potwierdzone |
| te same ziarna szybsze w `q8_l2` (≈162,0 s wobec 164,8–169,8 s) | 161,84 / 162,02 / 162,00 s — **ale również ziarno 1999 = 162,02 s**; pozostałe 164,83–169,79 s | potwierdzone z uzupełnieniem: szybkie są **cztery** pierwsze przebiegi bloku, nie trzy |
| `classical` dwumodalny: 12,12 s dla ziaren 13, 99, 314, 1001 wobec 14,2–14,7 s | 12,12 / 12,12 / 12,13 / 12,12 s wobec 14,21–14,74 s; **ziarno 7 = 13,77 s jest przejściowe** (min 12,10, maks 14,31) | potwierdzone z uzupełnieniem |
| oba modele z wąskim gardłem praktycznie stałe, IQR ≈ 0,02 s | IQR średnich: `bottleneck4` 0,020 s, `bottleneck8` 0,024 s | potwierdzone |
| `q4_l1` ziarno 1001 = 47,97 s wobec ≈41,7 s | 47,97 s wobec 41,18–41,82 s | potwierdzone |
| `q8_l1` ziarno 99 = 117,54 s wobec ≈110,6 s | 117,54 s wobec 110,48–111,06 s | potwierdzone |

Uwaga do `q8_l2`: przebiegi „szybkie" są w istocie odniesieniem (161,8–162,0 s), a pozostałe sześć
jest podwyższonych. Kierunek odchylenia zależy od wyboru punktu odniesienia; mediana konfiguracji
(166,52 s) leży pomiędzy dwoma reżimami.

### 3d. Rozróżnienie dwóch przyczyn

Pełne szeregi `history.epoch_times` przebiegów odstających:

| Przebieg | Szereg [s] | Mediana | CV | Epoki >110 % mediany | Sygnatura |
|---|---|---|---|---|---|
| `classical_seed_7` | 14,28 14,22 14,21 14,31 14,23 14,27 14,27 **13,62 12,10 12,16** | 14,22 | 6,43 % | brak | **przejście reżimu w trakcie przebiegu** |
| `hybrid_angle_q4_l1_seed1001` | 49,88 48,68 48,57 48,02 47,33 47,45 47,10 47,29 47,99 47,35 | 47,72 | 1,82 % | brak | **równomierne przesunięcie wszystkich 10 epok** |
| `hybrid_angle_q4_l2_seed42` | **57,85 57,92 57,86 57,81** 52,19 51,90 51,87 52,02 51,93 **59,28** | 55,00 | 5,95 % | brak | przejście reżimu + skok w epoce 10 |
| `hybrid_angle_q4_l2_seed21` | **58,05 57,76 57,91 57,83 58,03** 55,31 51,91 52,07 51,75 53,17 | 56,53 | 5,15 % | brak | przejście reżimu w trakcie przebiegu |
| `hybrid_angle_q4_l2_seed4` | **59,49 56,92 57,06 56,92 56,83 56,95** 51,03 50,80 50,87 50,85 | 56,87 | 6,27 % | brak | przejście reżimu w trakcie przebiegu |
| `hybrid_angle_q8_l1_seed99` | 111,13 113,56 **137,82 136,19 121,42** 110,65 110,65 111,65 110,67 111,67 | 111,66 | 9,16 % | 3, 4 (ciągłe) | **skok zlokalizowany** |
| `hybrid_angle_q8_l2_seed2026` | 161,12 162,61 162,64 **195,25 196,33** 163,76 163,71 162,21 163,76 163,70 | 163,70 | 8,19 % | 4, 5 (ciągłe) | **skok zlokalizowany** |
| `hybrid_angle_q8_l2_seed7` | 162,38 163,72 163,71 162,20 163,66 163,75 162,20 **191,10 202,08** 163,07 | 163,68 | 8,47 % | 8, 9 (ciągłe) | **skok zlokalizowany** |
| `hybrid_angle_q8_l4_seed42` | 267,30 273,54 272,34 274,32 **322,65 330,70 344,37 344,32 343,84 342,71** | 326,67 | 11,21 % | brak | **narastanie do końca przebiegu** |
| `hybrid_angle_q8_l4_seed21` | **341,86 342,21 343,54 333,41** 287,22 268,10 265,81 265,63 265,62 267,56 | 277,66 | 12,39 % | 1, 2, 3, 4 (ciągłe) | **opadanie do reżimu podstawowego** |
| `hybrid_angle_q8_l4_seed4` | 293,09 275,70 269,48 266,33 272,15 277,03 282,43 282,66 300,94 302,01 | 279,73 | 4,49 % | brak | fluktuacja bez ustalonego poziomu |

Wszystkie zaobserwowane skoki są **ciągłe** — zajmują sąsiadujące epoki, nie są rozrzucone.

Rozstrzygnięcie dla przypadków z 3c:

- **`q4_l1` ziarno 1001**: sygnatura pierwsza (odrębny reżim). Wszystkie dziesięć epok przesunięte
  o +14,9 % wobec pozostałych dziewięciu przebiegów konfiguracji, CV 1,82 %, brak pojedynczych skoków.
- **`q4_l2` ziarna 42, 21, 4**: sygnatura mieszana — nie równomierne przesunięcie ani izolowany skok,
  lecz **przejście z reżimu podwyższonego do podstawowego w trakcie przebiegu**, kolejno w epoce 5, 6 i 7.
  Przejście przesuwa się w czasie zegarowym, nie w numerze epoki.
- **`q8_l4` ziarna 42, 21, 4**: również przejście reżimu, tym razem narastanie (ziarno 42, od epoki 5)
  i opadanie (ziarno 21, od epoki 5), z fluktuacją w ziarnie 4.
- **`q8_l1` ziarno 99**: sygnatura druga (obciążenie przejściowe). Skok w epokach 3–5, maksimum
  137,82 s przy medianie 111,66 s, powrót do 110,65 s.
- **`q8_l2` ziarna 2026 i 7**: sygnatura druga. Skoki zlokalizowane w epokach 4–5 i 8–9.
- **`classical` dwumodalność**: przejście reżimu w trakcie ósmej epoki przebiegu `classical_seed_7`,
  z 14,2 s na 12,1 s, utrzymane we wszystkich późniejszych przebiegach.

### 3e. Rekonstrukcja zegarowa

**Pliki wyników nie niosą żadnego pola ze znacznikiem czasu.** Wszystkich kluczy skalarnych
i listowych jest 58; jedyne zawierające słowo `time` to `history.epoch_times`
i `history.total_training_time_seconds`, a oba są czasami trwania, nie momentami. Jedyną kotwicą
zegarową jest `mtime` pliku wyniku, równy chwili zapisu JSON, czyli końcowi przebiegu.
Start zrekonstruowano jako `mtime − history.total_training_time_seconds`.

Tabela 51 przebiegów uruchomienia B, posortowana po czasie startu (odchylenie od mediany własnej
konfiguracji; oznaczono `<<<` przy |odchyleniu| > 3 %):

| # | run_id | Start | Koniec | Trwanie [s] | Śr. epoka [s] | Odchylenie |
|---|---|---|---|---|---|---|
| 40 | `hybrid_angle_q4_l1_seed1001` | 04-16 08:20:07 | 08:28:06 | 480 | 47,97 | +14,9 % `<<<` |
| 41 | `hybrid_angle_q4_l2_seed42` | 04-16 08:28:24 | 08:37:35 | 551 | 55,06 | +7,9 % `<<<` |
| 42 | `hybrid_angle_q4_l2_seed21` | 04-16 08:37:53 | 08:47:07 | 554 | 55,38 | +8,5 % `<<<` |
| 43 | `hybrid_angle_q4_l2_seed4` | 04-16 08:47:23 | 08:56:31 | 548 | 54,77 | +7,3 % `<<<` |
| 44 | `hybrid_angle_q4_l2_seed1999` | 04-16 08:56:47 | 09:05:17 | 510 | 50,96 | −0,2 % |
| 45 | `hybrid_angle_q4_l2_seed2026` | 04-16 09:05:33 | 09:14:04 | 510 | 51,05 | −0,0 % |
| 46 | `hybrid_angle_q4_l2_seed7` | 04-16 09:14:20 | 09:22:50 | 511 | 51,06 | +0,0 % |
| 47 | `hybrid_angle_q4_l2_seed13` | 04-16 09:23:06 | 09:31:36 | 510 | 50,99 | −0,1 % |
| 48 | `hybrid_angle_q4_l2_seed99` | 04-16 09:31:52 | 09:40:21 | 509 | 50,85 | −0,4 % |
| 49 | `hybrid_angle_q4_l2_seed314` | 04-16 09:40:37 | 09:49:08 | 510 | 51,04 | −0,0 % |
| 50 | `hybrid_angle_q4_l2_seed1001` | 04-16 09:49:24 | 09:57:55 | 511 | 51,05 | +0,0 % |
| 51 | `hybrid_angle_q4_l4_seed42` | 04-16 09:58:18 | 10:10:10 | 712 | 71,23 | −0,1 % |
| 52 | `hybrid_angle_q4_l4_seed21` | 04-16 10:10:32 | 10:22:25 | 712 | 71,24 | −0,1 % |
| 53 | `hybrid_angle_q4_l4_seed4` | 04-16 10:22:47 | 10:34:40 | 713 | 71,26 | −0,1 % |
| 54 | `hybrid_angle_q4_l4_seed1999` | 04-16 10:35:02 | 10:46:55 | 713 | 71,26 | −0,1 % |
| 55 | `hybrid_angle_q4_l4_seed2026` | 04-16 10:47:18 | 10:59:12 | 714 | 71,41 | +0,1 % |
| 56 | `hybrid_angle_q4_l4_seed7` | 04-16 10:59:35 | 11:11:29 | 714 | 71,42 | +0,2 % |
| 57 | `hybrid_angle_q4_l4_seed13` | 04-16 11:11:51 | 11:23:45 | 714 | 71,37 | +0,1 % |
| 58 | `hybrid_angle_q4_l4_seed99` | 04-16 11:24:08 | 11:36:03 | 715 | 71,46 | +0,2 % |
| 59 | `hybrid_angle_q4_l4_seed314` | 04-16 11:36:25 | 11:48:18 | 712 | 71,24 | −0,1 % |
| 60 | `hybrid_angle_q4_l4_seed1001` | 04-16 11:48:40 | 12:00:34 | 714 | 71,35 | +0,1 % |
| 61 | `hybrid_angle_q8_l1_seed42` | 04-16 12:00:57 | 12:19:23 | 1106 | 110,64 | +0,0 % |
| 62 | `hybrid_angle_q8_l1_seed21` | 04-16 12:19:47 | 12:38:14 | 1107 | 110,69 | +0,1 % |
| 63 | `hybrid_angle_q8_l1_seed4` | 04-16 12:38:37 | 12:57:03 | 1106 | 110,61 | −0,0 % |
| 64 | `hybrid_angle_q8_l1_seed1999` | 04-16 12:57:27 | 13:15:53 | 1106 | 110,63 | −0,0 % |
| 65 | `hybrid_angle_q8_l1_seed2026` | 04-16 13:16:17 | 13:34:42 | 1105 | 110,52 | −0,1 % |
| 66 | `hybrid_angle_q8_l1_seed7` | 04-16 13:35:07 | 13:53:31 | 1105 | 110,48 | −0,1 % |
| 67 | `hybrid_angle_q8_l1_seed13` | 04-16 13:53:55 | 14:12:20 | 1105 | 110,54 | −0,1 % |
| 68 | `hybrid_angle_q8_l1_seed99` | 04-16 14:12:44 | 14:32:19 | 1175 | 117,54 | +6,2 % `<<<` |
| 69 | `hybrid_angle_q8_l1_seed314` | 04-16 14:32:43 | 14:51:13 | 1110 | 110,99 | +0,3 % |
| 70 | `hybrid_angle_q8_l1_seed1001` | 04-16 14:51:37 | 15:10:07 | 1111 | 111,06 | +0,4 % |
| 71 | `hybrid_angle_q8_l2_seed42` | 04-16 15:10:39 | 15:37:39 | 1620 | 162,00 | −2,7 % |
| 72 | `hybrid_angle_q8_l2_seed21` | 04-16 15:38:10 | 16:05:10 | 1620 | 162,02 | −2,7 % |
| 73 | `hybrid_angle_q8_l2_seed4` | 04-16 16:05:42 | 16:32:40 | 1618 | 161,84 | −2,8 % |
| 74 | `hybrid_angle_q8_l2_seed1999` | 04-16 16:33:11 | 17:00:12 | 1620 | 162,02 | −2,7 % |
| 75 | `hybrid_angle_q8_l2_seed2026` | 04-16 17:00:43 | 17:28:58 | 1695 | 169,51 | +1,8 % |
| 76 | `hybrid_angle_q8_l2_seed7` | 04-16 17:29:30 | 17:57:48 | 1698 | 169,79 | +2,0 % |
| 77 | `hybrid_angle_q8_l2_seed13` | 04-16 17:58:20 | 18:25:48 | 1648 | 164,83 | −1,0 % |
| 78 | `hybrid_angle_q8_l2_seed99` | 04-16 18:26:22 | 18:54:33 | 1691 | 169,12 | +1,6 % |
| 79 | `hybrid_angle_q8_l2_seed314` | 04-16 18:55:05 | 19:23:07 | 1682 | 168,20 | +1,0 % |
| 80 | `hybrid_angle_q8_l2_seed1001` | 04-16 19:23:40 | 19:51:49 | 1689 | 168,92 | +1,4 % |
| 81 | `hybrid_angle_q8_l4_seed42` | 04-16 19:52:51 | 20:44:47 | 3116 | 311,61 | +17,3 % `<<<` |
| 82 | `hybrid_angle_q8_l4_seed21` | 04-16 20:45:35 | 21:35:16 | 2981 | 298,09 | +12,2 % `<<<` |
| 83 | `hybrid_angle_q8_l4_seed4` | 04-16 21:36:02 | 22:23:04 | 2822 | 282,18 | +6,2 % `<<<` |
| 84 | `hybrid_angle_q8_l4_seed1999` | 04-16 22:23:50 | 23:08:08 | 2658 | 265,83 | +0,1 % |
| 85 | `hybrid_angle_q8_l4_seed2026` | 04-16 23:08:57 | 23:53:14 | 2657 | 265,75 | +0,0 % |
| 86 | `hybrid_angle_q8_l4_seed7` | 04-16 23:54:01 | 00:38:13 | 2652 | 265,19 | −0,2 % |
| 87 | `hybrid_angle_q8_l4_seed13` | 04-17 00:39:00 | 01:23:15 | 2655 | 265,50 | −0,1 % |
| 88 | `hybrid_angle_q8_l4_seed99` | 04-17 01:24:03 | 02:08:17 | 2654 | 265,43 | −0,1 % |
| 89 | `hybrid_angle_q8_l4_seed314` | 04-17 02:09:04 | 02:53:20 | 2656 | 265,61 | −0,0 % |
| 90 | `hybrid_angle_q8_l4_seed1001` | 04-17 02:54:07 | 03:38:23 | 2656 | 265,59 | −0,0 % |

Analiza na poziomie pojedynczych epok. Każdej z 900 epok przypisano czas zakończenia (start przebiegu
plus suma wcześniejszych epok) oraz iloraz wobec bazy konfiguracji (10. percentyl czasów epok tej
konfiguracji). Epoki przekraczające bazę o ponad 5 % układają się w **cztery ciągłe okna zegarowe**:

| Okno | Zakres zegarowy | Długość | Epok podwyższonych | Obejmuje |
|---|---|---|---|---|
| 1 | 04-16 03:51 → 04:05 | 14,1 min | 58 | `classical` ziarna 42, 21, 4, 1999, 2026 (całe) i 7 (epoki 1–8) |
| 2 | 04-16 08:20 → 08:53 | 32,2 min | 27 | `q4_l1` ziarno 1001 (całe) oraz `q4_l2` ziarna 42, 21, 4 (części) |
| 3 | 04-16 14:18 → 14:23 | 4,3 min | 3 | `q8_l1` ziarno 99 (epoki 3–5) |
| 4 | 04-16 17:12 → 22:23 | 311,0 min | 28 | `q8_l2` ziarna 2026, 7, 99, 314, 1001 oraz `q8_l4` ziarna 42, 21, 4 (części) |

**Odpowiedź wprost: podwyższone czasy skupiają się w ciągłych oknach zegarowych, nie idą za
konfiguracją ani za ziarnem.** Trzy niezależne przesłanki:

1. Okna 2 i 4 **przecinają granicę konfiguracji**. Okno 2 obejmuje koniec bloku `q4_l1` i początek
   bloku `q4_l2`. Okno 4 obejmuje drugą połowę bloku `q8_l2` i początek bloku `q8_l4`. Przyczyna
   związana z konfiguracją nie może działać na dwie konfiguracje i milczeć wewnątrz jednej z nich.
2. Okna 1, 2 i 4 **kończą się w środku przebiegu** — odpowiednio w epoce 8 przebiegu `classical_seed_7`,
   w epoce 6 przebiegu `q4_l2_seed4` i w epoce 5 przebiegu `q8_l4_seed21`. Przyczyna związana z ziarnem
   albo konfiguracją nie może ustać w połowie przebiegu, bo te wielkości są w przebiegu stałe.
3. Te same ziarna 42, 21, 4 poza oknami nie odstają: w `q4_l4` (okno 10:10–10:34) mają odchylenia
   −0,1 %, w `q8_l1` (12:00–12:57) od −0,0 % do +0,1 %. Gdyby przyczyna leżała w ziarnie, odstępstwo
   powtarzałoby się we wszystkich konfiguracjach.

### 3f. Przypisanie odstępstw do kategorii

| Odstępstwo | Kategoria | Podstawa |
|---|---|---|
| `classical` ziarna 42, 21, 4, 1999, 2026 oraz 7 (epoki 1–8) | **granica uruchomienia procesu** | okno 1 zaczyna się w chwili startu uruchomienia A (pierwszy plik 03:53:55, pierwsza epoka kończy się 03:51:46) i wygasa po 14,1 min |
| `q4_l1` ziarno 1001 | **granica uruchomienia procesu** | pierwszy przebieg uruchomienia B, start 08:20:07, po przerwie 8305 s; początek okna 2 |
| `q4_l2` ziarna 42, 21, 4 | **granica uruchomienia procesu** | ciągłe przedłużenie okna 2, wygasa 33 min po starcie uruchomienia B |
| `q8_l1` ziarno 99 | **okno zegarowe** | okno 3, izolowane 4,3 min w środku bloku, poprzedzający i następny przebieg bez odstępstwa |
| `q8_l2` ziarna 2026, 7 (i podwyższenie 99, 314, 1001) | **okno zegarowe** | okno 4, skoki zlokalizowane w różnych epokach różnych przebiegów |
| `q8_l4` ziarna 42, 21, 4 | **okno zegarowe** | okno 4, narastanie i opadanie przecinające granice przebiegów, wygasa w epoce 5 ziarna 21 |

Kategoria „niewyjaśnione": **brak przypadków**.

### 3g. Ustalenie negatywne

**Repozytorium nie zawiera żadnego zapisu obciążenia maszyny w trakcie przebiegów.** Nie ma logu
wykorzystania procesora graficznego, nie ma zapisu innych procesów działających równolegle, nie ma
notatki o warunkach wykonania. Cały zbiór plików poza `.git` i `.venv` to 218 plików `.json`, 170 `.pt`,
41 `.py`, 41 `.pyc`, 14 `.md`, 9 `.txt`, 1 `.csv` (wytworzony przez analizę z poprzedniej sesji),
1 `.log` (`experiments/run.log`, bez znaczników czasu) oraz pliki konfiguracyjne. Przeszukanie kodu
pod kątem `nvidia-smi`, `pynvml`, `gpustat`, `psutil`, `memory_allocated`, `max_memory`, `utilization`,
`get_device_name`, `get_device_properties` daje zero trafień. Jedyne, co pliki wyników notują
o sprzęcie, to `runtime.pytorch_device` = `"cuda"`. Model urządzenia, wersja sterownika, procesor
i pamięć nie są nigdzie zapisane.

W konsekwencji przypisania z 3f wskazują **zgodność czasową**, a nie zidentyfikowaną przyczynę.
Repozytorium nie pozwala orzec, co konkretnie spowalniało maszynę w oknach 1–4.

**WERDYKT: USTALONE** — proces wznawiano dokładnie raz, granica przecina konfigurację `hybrid_angle_q4_l1`, a wszystkie odstępstwa czasowe układają się w cztery ciągłe okna zegarowe przecinające granice konfiguracji i kończące się w środku przebiegów, co wyklucza przyczynę związaną z konfiguracją lub ziarnem; samej przyczyny zewnętrznej repozytorium nie identyfikuje, bo nie zawiera żadnego zapisu obciążenia maszyny.

---

## 4. Pochodzenie hiperparametrów

### 4a. Skąd pochodzą wartości

Wszystkie siedem wartości wprowadzono **jednym commitem**, `9c14fbc` z 2026-03-09 18:58:21,
o temacie „Add Trainer, training script, tests and update test docstrings". Diff `constants.py`
w tym commicie:

```
-BLOCK_SIZE = 4
+BLOCK_SIZE = 64
+BATCH_SIZE = 32
+EMBEDDING_DIM = 128
+HIDDEN_DIM = 256
+NUM_LAYERS = 2
+DROPOUT = 0.1
+EPOCHS = 10
+LEARNING_RATE = 3e-4
```

Commit dodaje jednocześnie `src/hqml/training/trainer.py` (130 linii), `train_lstm.py` i testy —
jest to commit wprowadzający pętlę uczenia, nie commit strojenia.

**Śladów strojenia brak.** W repozytorium nie ma pliku `.ipynb`, ani żadnego pliku o nazwie
zawierającej `sweep`, `tune`, `tuning`, `search`, `optuna`, `grid`. Przeszukanie treści plików
`.py`, `.md`, `.txt`, `.toml` pod kątem `optuna`, `ray.tune`, `GridSearch`, `RandomSearch`,
`hyperopt`, `wandb`, `sweep`, `lr_find` oraz wyrażeń o przeszukiwaniu współczynnika uczenia daje
**zero trafień**. Nie ma logu strojenia ani commita pokazującego próbowanie wariantów.

### 4b. Czy wartości bywały inne

Przeszukano `constants.py` we wszystkich 74 commitach. Odrębne wartości w całej historii:

| Stała | Wartości kiedykolwiek obecne | Zmiany |
|---|---|---|
| `LEARNING_RATE` | `3e-4` **i tylko ta** | brak — niezmienna od `9c14fbc` (2026-03-09) |
| `HIDDEN_DIM` | `256` **i tylko ta** | brak |
| `EMBEDDING_DIM` | `128` **i tylko ta** | brak |
| `DROPOUT` | `0.1` **i tylko ta** | brak |
| `NUM_LAYERS` | `2` **i tylko ta** | brak |
| `BLOCK_SIZE` | `4`, `64`, `8`, `32` | `4`→`64` w `9c14fbc`; `64`→`8` w `54190d7` (2026-04-12); `8`→`32` w `4d263ce` (2026-04-15) |
| `BATCH_SIZE` | `32`, `8`, `16` | `32`→`8` w `54190d7`; `8`→`16` w `4d263ce` |
| `EPOCHS` | `10`, `3`, `5` | `10`→`3` w `54190d7`; `3`→`5` w `211e274` (2026-04-14); `5`→`10` w `4d263ce` |
| `MAX_CHARS` | brak, `20_000`, `60_000` | wprowadzona jako `20_000` w `54190d7`; `20_000`→`60_000` w `cf73ba9` (2026-05-23) |

Cztery wartości ze wskazanej siódemki — `learning_rate`, `hidden_dim`, `embedding_dim`, `dropout` —
**nigdy nie miały innej wartości**. Trzy pozostałe — `block_size`, `batch_size`, `epochs` — zmieniały
się, ale wyłącznie commitami o uzasadnieniu wydajnościowym i organizacyjnym: `54190d7` nosi temat
„Tune hyperparams and add adjoint diff for **experiment feasibility**" i obniża wszystkie trzy
jednocześnie razem z wprowadzeniem obcięcia korpusu, `211e274` „Revise experiment design per thesis
scoper review", `4d263ce` „Revise experiment grid to match academic standards and optimization
improvements" podnosi je z powrotem. Żaden nie zmienia `learning_rate`.

### 4c. Rozstrzygnięcie: dla którego modelu dobrano wartości

Chronologia rozstrzyga:

| Zdarzenie | Commit | Data |
|---|---|---|
| klasyczny `CharLSTM` | `659e719` | 2026-02-19 |
| **wprowadzenie wszystkich siedmiu hiperparametrów** | `9c14fbc` | **2026-03-09** |
| `quantum_layer.py` — pierwszy obwód | `3658a19` | 2026-03-23 |
| `HybridCharLSTM` — pierwszy model hybrydowy | `05063b4` | 2026-04-01 |

Hiperparametry ustalono **14 dni przed powstaniem jakiegokolwiek obwodu kwantowego i 23 dni przed
powstaniem modelu hybrydowego**. Nie mogły zostać dobrane pod model hybrydowy, bo ten wtedy nie
istniał. Wartość `learning_rate` = 3e-4 przy `HIDDEN_DIM` = 256 i `EMBEDDING_DIM` = 128 jest typowym
zestawem domyślnym, ale repozytorium nie zawiera żadnego zapisu uzasadniającego jej wybór.

Nie ma także śladu strojenia pod model klasyczny: między `659e719` (model klasyczny) a `9c14fbc`
(hiperparametry) nie ma commita z eksperymentem, a wartości pojawiają się od razu w postaci
ostatecznej, razem z kodem pętli uczenia.

**Odpowiedź: wartości przyjęto raz dla wszystkich modeli, bez strojenia jakiegokolwiek z nich.**
Późniejsze zmiany `block_size`, `batch_size` i `epochs` były podyktowane wykonalnością czasową
symulacji, nie jakością modelu. Zarzut nienastrojonego modelu odniesienia jest o tyle nietrafny,
że nienastrojony jest **każdy** z trzech modeli, na tych samych wartościach — ale też o tyle
trafny, że dla żadnego z nich nie ma dowodu doboru.

### 4d. Zanik wag i grupy parametrów

`weight_decay`: **zero trafień** w 74 commitach (`src`, `scripts`, `tests`) i zero w drzewie roboczym.
Optymalizator we wszystkich wersjach `run_experiments.py` konstruowany jednakowo:
`torch.optim.Adam(model.parameters(), lr=config.learning_rate)`
(`HEAD:src/hqml/experiments/run_experiments.py:97-99`, `da90003:...:112-114`) — jeden iterator
parametrów, bez grup. `param_groups` i `add_param_group`: zero trafień w `src`, `scripts`, `tests`.

**WERDYKT: USTALONE** — `learning_rate`, `hidden_dim`, `embedding_dim` i `dropout` nigdy nie miały innej wartości niż wprowadzone commitem `9c14fbc` z 2026-03-09, czyli 23 dni przed powstaniem modelu hybrydowego, a w repozytorium nie ma żadnego skryptu, notatnika ani logu strojenia, więc wartości przyjęto raz dla wszystkich modeli bez dowodu doboru dla któregokolwiek z nich.

---

## 5. Koszt oceny końcowej

### 5a. Liczba przejść

`evaluate_full` (`HEAD:src/hqml/training/evaluator.py:104-111`) wywołuje kolejno `evaluate()`,
`top_k_accuracy(1)` i `top_k_accuracy(5)`. Każda z tych metod przechodzi po zbiorze raz:
pętla `for x, y in self.dataloader` występuje w `evaluate()` w `:39` i w `top_k_accuracy()` w `:82`,
po jednej w każdej. **Jedno wywołanie `evaluate_full` = 3 przejścia po zbiorze.**

Zbiór: `test_loader` — `Evaluator(model, test_loader, device)`, `da90003:src/hqml/experiments/run_experiments.py:130`.

W jednym przebiegu `evaluate_full` wołane jest **dwa razy**, na dwóch różnych stanach modelu:
- `da90003:...:131` — na modelu po dziesiątej epoce, obecnym w pamięci → `test_metrics_final_epoch`;
- `da90003:...:137` — po `torch.load(checkpoint_path)` i `load_state_dict` (`:134-135`), czyli na
  stanie z punktu kontrolnego → `test_metrics_best_epoch`.

**Razem 6 przejść po zbiorze testowym na przebieg.**

### 5b. Liczba wykonań obwodu w ocenie końcowej

Zbiór testowy: `runtime.num_test_sequences` = 5968 we wszystkich 90 plikach, `config.block_size` = 32.
Przy `drop_last = True` (`HEAD:src/hqml/data/dataloader.py:10`) i `batch_size` = 16 zbiór dzieli się
na 373 pełne partie, więc wszystkie 5968 sekwencji wchodzi.

- jedno przejście: 5968 × 32 = **190 976** wykonań obwodu
- ocena końcowa (6 przejść): 6 × 190 976 = **1 145 856** wykonań obwodu na przebieg hybrydowy
- bilans uczenia: 1 725 952 × 10 = **17 259 520** wykonań
- **udział oceny końcowej: 1 145 856 / 17 259 520 = 6,639 %**

Dla porównania zmierzony udział zegarowy jest mniejszy, ponieważ ocena biegnie pod `torch.no_grad()`
i nie ma przebiegu wstecznego. Narzut zegarowy poza trenowaniem, wyliczony jako odstęp między
zapisami kolejnych plików wyników minus `total_training_time_seconds` (obejmuje 6 przejść oceny,
zapis JSON, wczytanie punktu kontrolnego i konstrukcję obiektów):

| Konfiguracja | Mediana narzutu [s] | Mediana czasu trenowania [s] | Udział |
|---|---|---|---|
| `hybrid_angle_q4_l1` | 13,0 | 418 | 3,10 % |
| `hybrid_angle_q4_l2` | 16,3 | 510 | 3,19 % |
| `hybrid_angle_q4_l4` | 22,5 | 713 | 3,15 % |
| `hybrid_angle_q8_l1` | 23,4 | 1106 | 2,11 % |
| `hybrid_angle_q8_l2` | 31,8 | 1665 | 1,91 % |
| `hybrid_angle_q8_l4` | 47,2 | 2657 | 1,78 % |

### 5c. Czy walidacja jest już wliczona

**Jest wliczona.** Bilans 1 725 952 wykonań na epokę powstaje jako (47 968 + 5 968) × 32, gdzie
47 968 to `runtime.num_train_sequences`, a 5 968 to `runtime.num_val_sequences`. Suma 53 936 obejmuje
oba zbiory, więc przejście walidacyjne jest już w tej liczbie.

Rozbicie na epokę:
- trening: 47 968 × 32 = **1 534 976** wykonań = 88,94 % bilansu epoki
- walidacja: 5 968 × 32 = **190 976** wykonań = 11,06 % bilansu epoki
- w skali dziesięciu epok walidacja to 1 909 760 wykonań

Osobnym narzutem, spoza bilansu uczenia, jest **wyłącznie ocena końcowa** z punktu 5b:
1 145 856 wykonań, czyli 6,639 % bilansu. Łącznie przebieg hybrydowy wykonuje
17 259 520 + 1 145 856 = **18 405 376** wykonań obwodu.

**WERDYKT: USTALONE** — `evaluate_full` wykonuje 3 przejścia po zbiorze testowym i jest wołane dwukrotnie na przebieg, co daje 1 145 856 wykonań obwodu, czyli 6,639 % bilansu uczenia; walidacja jest już zawarta w bilansie 1 725 952 na epokę i stanowi w nim 11,06 %.

---

## 6. Ustalenie dodatkowe: HEAD odpowiada serii `10eq8l1`, nie `results`

Ustalenie nie było przedmiotem pytania, a zmienia obraz z sekcji 1.

Powszechny opis „kod w HEAD rozjechał się z danymi" jest niepełny. Kod w HEAD odpowiada dokładnie
**pierwszej** serii przebiegów, tej z `experiments/10eq8l1/`:

| Cecha | HEAD | seria `10eq8l1` | seria `results/` |
|---|---|---|---|
| liczba konfiguracji siatki | 80 (`HEAD:...run_experiments.py:162` → `[1, 2]`) | **80** | 90 |
| klucze najwyższego poziomu | `config`, `history`, `circuit_metrics`, `test_metrics`, `num_parameters` (`HEAD:...run_experiments.py:117-123`) | **te same 5** | 7 |
| klucze `history` | 7, z `grad_norms`, bez `grad_details` (`HEAD:...trainer.py:205-213`) | **te same 7** | 8 |
| pól w `config` | 16 (`HEAD:src/hqml/config/experiment_config.py`) | **16** | 24 |
| architektury metryk obwodu | 5, bez q8·L4 (`HEAD:...run_experiments.py:195`) | **brak q8·L4** | 6 |

Zgodność jest zupełna w czterech pozycjach na pięć. Jedyna rozbieżność między HEAD a serią `10eq8l1`
to `MAX_CHARS`: HEAD ma `20_000` (`HEAD:src/hqml/config/constants.py:16`), a seria `10eq8l1` powstała
przy 60 000 znakach — wynika to z tego, że jej straty są bit w bit identyczne ze stratami serii
`results/`, gdzie `runtime.num_train_sequences` = 47 968 = int(60 000 × 0,8) − 32.

Wniosek: w historii Git nie ma zapisanego drzewa dla **żadnej** z dwóch serii. Dla `10eq8l1` brakuje
jednej zmiany (stała `MAX_CHARS`), dla `results/` brakuje dwóch rozłącznych zestawów zmian z dwóch
gałęzi. HEAD jest bliżej serii odrzuconej niż serii, na której stoi praca.

Trzy dalsze fakty tego samego rodzaju:

1. **Pięć z sześciu plików metryk obwodu pochodzi z pierwszej serii.**
   `experiments/circuit_metrics/circuit_q4_l1.json` … `circuit_q8_l2.json` mają `mtime`
   2026-04-15 13:03:30 – 13:05:02, czyli sprzed startu serii `10eq8l1` (pierwszy plik 13:05:32).
   Tylko `circuit_q8_l4.json` powstał później, 2026-04-16 03:51:25, w chwili startu serii `results/`.
   Wartości wyrażalności i zdolności splątywania użyte w pracy zostały więc wyliczone raz, na potrzeby
   serii odrzuconej, i wstrzyknięte do serii bieżącej z cache.
2. **Logu pierwszego uruchomienia serii `results/` nie ma.** `experiments/run.log` zawiera jeden
   nagłówek startowy i opisuje wyłącznie uruchomienie B (51 przebiegów). Przebieg 39 przebiegów
   uruchomienia A nie ma zapisu.
3. **Dwa obiekty w bazie Git są uszkodzone** (puste pliki obiektów `5fe93e86…` i `dfd44ae0…`).
   Nie wiem, czym były. Jeżeli któryś był commitem z kodem, przeszukanie z sekcji 1 jest o tyle niepełne.

**WERDYKT: USTALONE** — kod w HEAD odtwarza schemat serii `10eq8l1` w czterech cechach na pięć i różni się od niej wyłącznie stałą `MAX_CHARS`, podczas gdy od serii `results/` dzielą go dwa rozłączne zestawy zmian, więc HEAD jest zapisem stanu poprzedzającego dane użyte w pracy, a nie stanem, który je wytworzył.
