STAN SYSTEMU — v1 (start)
Wklej po CORE PROMPT na początku następnego czatu. Aktualizuję na końcu każdego czatu.
A. Plan rozdziału 1 i postęp
1.1 Przegląd modeli językowych ........ ZAMKNIĘTE (intro)
  1.1.1 N-gramy ........................ ZAMKNIĘTE
  1.1.2 RNN ............................ ZAMKNIĘTE
  1.1.3 LSTM ........................... ZAMKNIĘTE (status: czeka na ocenę promotora — tryb pracy)
  1.1.4 Mechanizm uwagi i Transformer .. ZAMKNIĘTE (jw.)
1.2 Ocena jakości ..................... ← NASTĘPNY PUNKT
  1.2.1 Perplexity ..................... otwarte
  1.2.2 Top-k accuracy ................. otwarte
1.3 Trenowanie sieci
  1.3.1 Funkcja straty ................. otwarte
  1.3.2 Spadek gradientu .............. otwarte
  1.3.3 Krzywa uczenia ................ otwarte
1.4 Podstawy obliczeń kwantowych (1.4.1–1.4.7) ... otwarte
1.5 QML (1.5.1–1.5.4, barren plateaus) ........... otwarte
1.6 Hybrydowe modele NLP (kategoryczne, warstwowe) otwarte
1.7 Hipotezy badawcze (H1–H10) ................... otwarte
Uwaga: numeracja 1.1.4 — w pierwotnym planie Transformer był 1.1.5 (po GRU). GRU pominięte (tylko wzmianka w 1.1.3), więc Transformer = 1.1.4. Zweryfikuj finalną numerację w dokumencie.
B. Nagłówek kolumn CSV (do pliku metryk)
ID,sekcja,popr_gram,popr_styl,popr_term,popr_struktura,popr_logika,popr_cytow,słowa,popr_na_100,trafność,bloom_śr,inicjatywa,kompletność,jakość_pytań,obciążenie,samoocena_zroz,samoocena_jakość
Metryki: brak zarejestrowanych akapitów (sekcje 1.1–1.1.4 powstały przed wdrożeniem systemu — wyłączone z meta-analizy lub do ewentualnej oceny ślepej retrospektywnej).
C. Harmonogram spaced repetition
Pojęcia z 1.1.1–1.1.4 (do wplecenia w nadchodzące sesje; format: pojęcie | następna powtórka | osiągnięty poziom Blooma):
założenie Markowa ............... 1.2 | 2 (rozumienie)
MLE / estymacja częstościowa .... 1.2 | 2
przekleństwo wymiarowości ....... 1.2 | 2
smoothing (Laplace/Kneser-Ney) .. 1.3 | 1 (pamiętanie)
embedding / generalizacja sem. .. 1.2 | 2
stan ukryty RNN ................. 1.2 | 3 (zastosowanie)
parameter sharing ............... 1.3 | 2
zanikający/eksplodujący gradient. 1.2 | 3
softmax ......................... 1.2 | 3
LSTM: stan komórki + bramki ..... 1.3 | 2
karuzela stałego błędu (CEC) .... 1.3 | 2
self-attention / Q,K,V .......... 1.4 | 2
positional encoding ............. 1.5 | 1
TECHNIKA PISANIA: proza nie listy .......... bieżąco | —
TECHNIKA PISANIA: przejścia między akapitami bieżąco | —
TECHNIKA PISANIA: pojęcie pogrubione + ang. . bieżąco | —
Pierwsza okazja do interleavingu: przy 1.2 wpleść pytania syntetyzujące (np. „jak softmax z RNN łączy się z perplexity?").
D. Otwarte wątki / decyzje

Diagramy do wygenerowania: rys. 1.1 (RNN — kod gotowy, do uruchomienia), rys. 1.2 (komórka LSTM — kod do napisania).
Cytowania do weryfikacji w oryginałach (strony/lata): Devlin et al. 2019, Su et al. 2024 (RoPE — wersja arXiv 2021 vs Neurocomputing 2024), wszystkie cytowania z 1.1.3/1.1.4 wniesione w tamtym czacie.
Rozdział metodologiczny (meta-analiza nauki): zaprojektowany, do napisania później; logi zaczynamy zbierać od 1.2.
Wątek ESG/koszt tokenów: do rozważenia jako podrozdział metodologiczny/dyskusja; tylko jako szacunek z analizą wrażliwości.
Ocena ślepa: zapisuję pierwsze wersje akapitów od 1.2 z anonimowym ID do osobnego pliku.

E. Przypomnienia

✅ Mail do promotora o trybie 1.1.3/1.1.4 — WYSŁANY.
⏳ Odczytać rzeczywiste zużycie tokenów z konta po każdym podrozdziale i zapisać.
⏳ Zaplanować sekcję raportowania AI (obszar 10 zarządzenia) w strukturze pracy.
⏳ Zacząć plik CSV z metrykami i plik z pierwszymi wersjami akapitów (ID A-01…).