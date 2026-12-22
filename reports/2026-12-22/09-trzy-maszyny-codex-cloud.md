# Trzy maszyny Codex Cloud po czterech agentów

**22 grudnia 2026** · Codex CLI 0.179.0 · GPT-6 Luna · 3 koordynatorów i 9 subagentów

**W trzech oddzielnych zadaniach Cloud działały zespoły po czterech agentów.** W próbie korekty danych do testów wspólny czas aktywności wszystkich 12 uczestników wyniósł około **42 s**. Obejmował oczekiwanie na przekazanie zadania. W osobnym pomiarze uzyskaliśmy **10 poprawnych wyników obliczeń z 12**, ze wspólnym przedziałem około **1,47 s** po odjęciu oczekiwania. Dwóm subagentom terminal odmówił wykonania polecenia.

![Wspólny czas aktywności dwunastu agentów i osobny pomiar dziesięciu obliczeń na trzech maszynach](rownoleglosc-3-maszyny.svg)

[Pełny wykres](rownoleglosc-3-maszyny.svg) · [Dane i wyniki walidacji](pomiary-3-maszyny-cloud.json) · [Wcześniejsza próba jednej maszyny](08-cztery-luny-na-drugiej-maszynie-cloud.md)

## Decyzja dla Astra Luna

Można rozdzielić niezależne prace na trzy zespoły. Każdy ma koordynatora A i subagentów B, C, D. **Przed przydzieleniem pracy wymagającej terminala trzeba sprawdzić, którzy wykonawcy mogą uruchamiać polecenia.** W tym teście obaj uczestnicy z odmową wykonali później zadanie bez terminala. Sam stan `completed` oznacza koniec pracy agenta. Jakość i kompletność wyniku wymagają osobnego sprawdzenia.

Nie ustaliliśmy maksymalnej liczby maszyn ani stałego limitu agentów na maszynę. Nie ma podstaw, żeby przemnożyć wynik przez liczbę wątków z [wcześniejszej próby dziewięciu równoczesnych zadań](06-maszyny-codex-cloud.md).

**Kolejny pomiar.** W [teście 64 maszyn](10-limit-maszyn-cloud.md) na każdej działał jeden agent. Nie sprawdzaliśmy 64 zespołów po czterech agentów.

## Uruchomienie i weryfikacja

Maszyna zlecająca w OpenAI Cloud obsługiwała klienta, zbierała odpowiedzi i sprawdzała wyniki. Nie wliczamy jej do trzech maszyn testowych. Nie korzystaliśmy z serwera użytkownika. Osobny profil CLI zachował zalogowanie po wznowieniu zadania. [Stan maszyny i ważność logowania](03-codex-cloud-i-zasady.md#czy-po-wznowieniu-trzeba-ponownie-zalogować-cli) opisaliśmy oddzielnie.

1. Z pustych katalogów uruchomiliśmy trzy nowe wątki przez `codex exec --cloud --model gpt-6-luna --json --skip-git-repo-check -`. Kolejne tury wznawiały te same wątki. Zlecenia zużywają limit planu lub kredyty zgodnie z warunkami konta.
2. Otrzymaliśmy trzy różne jednorazowe znaczniki rozruchu, każdy inny niż znacznik maszyny zlecającej. Każde środowisko zgłosiło `cpu.max = 400000 100000` i `memory.max = 17179869184`. Daje to **4 vCPU i 16 GiB RAM na maszynę**. Suma przydziałów wynosi 12 vCPU i 48 GiB RAM w odrębnych środowiskach. Nie wnioskujemy o liczbie serwerów fizycznych.
3. Dla każdego koordynatora przed testem i po nim `/status` pokazało `gpt-6-luna`. Każdy koordynator zgłosił przyjęcie trzech wywołań `spawn_agent` z jawnym modelem `gpt-6-luna`. Potem korzystali z `followup_task` dla tych samych wykonawców.
4. Zdarzenia CLI potwierdziły trzy różne wątki nadrzędne i ich ciągłość. Po ponownym otwarciu historii znaleźliśmy 33 z 33 sprawdzanych znaczników czasu. Odczyty maszyn, stany dzieci i wyniki poleceń pochodzą z odpowiedzi koordynatorów. Modeli dzieci nie dało się osobno odczytać z klienta. [Kod CLI](https://github.com/openai/codex/blob/rust-v0.179.0/codex-rs/app-server-client/src/cloud_backend/events.rs#L156-L185) pomija surowe zdarzenia poleceń w tym strumieniu.

## Praca zespołów bez terminala

Każdy z 12 uczestników przygotował własny zestaw danych do testu przecięcia czterech przedziałów półotwartych. Pierwszy przypadek miał dać dokładnie zadany przedział. W drugim przesunięcie tylko najpóźniejszego początku miało wyzerować długość przecięcia przy zachowaniu dodatnich długości wszystkich przedziałów.

| Etap | Poprawne zestawy po etapie | Co wykazała walidacja |
| --- | ---: | --- |
| Pierwsza odpowiedź | 9/12 | W M1A i M3C początek był zbyt wczesny. W M3D koniec był błędny, a zmieniony przedział miał ujemną długość. |
| Wspólna korekta | 11/12 | M3C ponownie uzyskał przedział od 33 do 38 zamiast od 34 do 38. |
| Poprawka M3C | 12/12 | Po wskazaniu dokładnej rozbieżności M3C zmienił początek na 34. Pozostałe zestawy zachowaliśmy. |

W trakcie wspólnej korekty dziewięciu wykonawców zgłosiło gotowość. Każdy z trzech koordynatorów odnotował stany swoich dzieci kolejno jako `completed`, `running`, `completed`. Najpóźniejszy początek w grupie 12 uczestników wypadł o 10:13:47 UTC, a najwcześniejszy koniec o 10:14:29 UTC. Zegary podały czas z dokładnością wyświetlania do sekundy. **42 s opisuje nakładanie się zadań**, w tym oczekiwanie na instrukcję korekty. Nie mierzyliśmy jednoczesnego generowania tokenów.

## Polecenia w terminalu

| Próba | M1 | M2 | M3 | Łącznie | Wspólny przedział obliczeń |
| --- | ---: | ---: | ---: | ---: | ---: |
| Pierwsza | 2/4 | 2/4 | 4/4 | 8/12 | 0,986 s |
| Powtórka w pamięci | 3/4 | 3/4 | 4/4 | 10/12 | 1,467 s |

W obu próbach polecenie agenta M1C wymagało zatwierdzenia, którego tryb sesji nie dopuszczał. M2D zgłosił odrzucenie polecenia przed startem. W pierwszej próbie M2B przekroczył czas oczekiwania, a wiersz M1D nie zawierał kompletu odczytów. W powtórce użyliśmy nowych obliczeń i samych zegarów bez odczytu plików systemowych. Nie zmienialiśmy uprawnień.

W drugiej próbie suma czasów CPU dziesięciu procesów wyniosła **16,514 s** w przedziale od pierwszego startu do ostatniego końca długości **1,925 s**. Odpowiada to średnio **8,58 vCPU** łącznie podczas tej części próby. To krótkie obciążenie obliczeniowe, z którego nie można przewidzieć przyspieszenia pracy nad kodem.

<details>
<summary>Jak odtworzyć obliczenia z załącznika</summary>

- W każdym zadaniu wybierz inną etykietę M1A–M3D. Dla maszyny o numerze `m` i litery o numerze `a` (A = 1, D = 4) oblicz `k = m * k_multiplier + a`. Wynikiem jest suma `(i * k + addend) % 1009` dla `i` od zera do `iterations - 1`. Parametry obu prób są w załączniku.
- Każde polecenie czekało do wspólnej chwili UTC. Od czasu obliczeń odejmujemy etap oczekiwania. Pola `start_us` i `end_us` są odczytami UTC w mikrosekundach względem planowanego startu. Pomiędzy nimi zmierzyliśmy długość obliczeń `d` zegarem monotonicznym. W pierwszej próbie potwierdziliśmy też zgodność znaczników rozruchu. W drugiej sprawdziliśmy zgodność wątku oraz różnicę między UTC a czasem monotonicznym przy końcu każdego pomiaru. Różnice względem odczytu wstępnego na odpowiedniej maszynie nie przekroczyły 0,559 ms.
- Przy porównywaniu maszyn zakładamy zgodność zegarów UTC. W jednym pomiarze odstęp pomiędzy odczytami UTC był o 10,923 ms dłuższy od zmierzonego czasu monotonicznego. Dla każdego wiersza zawęziliśmy obliczenia do przedziału od `end_us - d` do `start_us + d`. Chroni to przed zawyżeniem czasu przez odstępy między odczytami. Wspólny przedział wyliczyliśmy od najpóźniejszego takiego początku do najwcześniejszego końca. Czasy procesów mogą obejmować krótkie przerwy planisty systemu.
- Przy walidacji zestawów sprawdź dodatnie długości i granice, różne początki i końce, wymagane przecięcia, zmianę wyłącznie jednego początku oraz obie oczekiwane długości. W danych rozdzielono pierwszą odpowiedź, korektę zespołu i ostatnią pojedynczą poprawkę.

</details>

[Indeks raportów](../README.md)
