# Ilu agentów może działać na jednej maszynie

**22 grudnia 2026** · GPT-6 Luna jako model wykonawców · Codex Cloud i lokalny Codex CLI 0.179.0

**W badanej rozmowie Cloud działał koordynator i 3 subagentów. W lokalnym CLI na jednym komputerze potwierdziliśmy pracę koordynatora i 16 subagentów.** Daje to odpowiednio 4 i 17 aktywnych agentów w jednej sesji. Nie znaleźliśmy uniwersalnego limitu przypisanego do fizycznej maszyny.

## Decyzja dla orchestratora

W [kolejnej próbie kilku zadań Cloud](06-maszyny-codex-cloud.md) sprawdziliśmy liczbę jednocześnie otwartych wątków i zasoby poszczególnych środowisk. Poniższe wyniki dotyczą limitu wewnątrz jednej sesji.

- **W tej rozmowie Cloud przydzielamy do 3 równoczesnych podzadań.** Dalsze zadania czekają na wolne miejsce. Koordynator zajmuje czwarte.
- **W projekcie zostawiamy domyślną wartość 4 dla lokalnych subagentów.** Przy niezależnych zadaniach można użyć 10. Ustawienie 16 sprawdziliśmy dla lekkiej pracy z plikami. Nie mierzyliśmy na nim dużych kompilacji, czasu przeglądu kodu ani jakości odpowiedzi.
- **Dla osobnego zadania z `codex exec --cloud` planujemy początkowo jednego wykonawcę.** W badanym wątku delegowanie było niedostępne według dwóch odpowiedzi modelu. Zanim pomnożymy liczbę maszyn przez liczbę agentów, trzeba potwierdzić dostępność delegowania w danym rodzaju sesji.

**Późniejszy wynik dla osobnego zadania.** W [kolejnym wątku Cloud](08-cztery-luny-na-drugiej-maszynie-cloud.md) udało się uruchomić i ponownie wykorzystać trzech subagentów przy jednym koordynatorze. Wcześniejsza niedostępność dotyczyła konkretnej próby.

## Próby, w których osiągnięto granicę

| Środowisko | Przyjęte podzadania | Razem z koordynatorem | Odmowa przy próbie dołączenia | Wspólny czas pracy sond |
| --- | ---: | ---: | --- | ---: |
| Rozmowa Cloud, pierwsza runda | 3 | 4 | 4. subagent | 457,335 ms |
| Rozmowa Cloud, druga runda | 3 | 4 | 4. subagent | 447,713 ms |
| Lokalny CLI, ustawienie 4 | 4 | 5 | 5. subagent | 300,480 ms |
| Lokalny CLI, ustawienie 10 | 10 | 11 | 11. subagent | 396,510 ms |
| Lokalny CLI, ustawienie 16 | 16 | 17 | 17. subagent | 26,302 ms z oczekiwaniem na pozostałych |

W rozmowie Cloud każde z dwóch wywołań ponad limit zwróciło bezpośrednio `agent thread limit reached`. W CLI zapisaliśmy udane wywołania `spawn_agent`, kolejną próbę bez utworzenia nowego wątku oraz ten sam komunikat w odpowiedzi koordynatora. W udanych próbach kolejna odmowa nastąpiła przed wspólnym startem obliczeń. We wszystkich pięciu wierszach przyjęci uczestnicy zakończyli pracę.

**Co oznacza 17?** W ostatnim wierszu sami ustawiliśmy limit 16 podzadań. Na jednym komputerze działało 16 wykonawców i koordynator. Jest to najwyższa przetestowana konfiguracja. Nie sprawdzaliśmy sesji z 17 lub większą liczbą dozwolonych podzadań. Nie uruchamialiśmy też wielu klientów lokalnych w celu sumowania ich pojemności.

## Jak potwierdziliśmy współbieżność

W obu środowiskach każdy subagent otrzymał inną etykietę i jedno polecenie do wykonania. Proces kontrolny czekał na zgłoszenia i rozdzielał losowe parametry dopiero po próbie przekroczenia limitu. Niezależnie przeliczał wyniki. Koordynator sterował próbą, a do pomiaru czasu wchodziły wyłącznie polecenia wykonawców.

### Rozmowa w Codex Cloud

Maszyna miała limit 4 vCPU i 16 GiB RAM. Trzy procesy połączyły się z jednym lokalnym gniazdem UNIX. Serwer sprawdził przez `SO_PEERCRED`, że połączenia należały do trzech różnych procesów tego samego użytkownika. W pierwszej rundzie przyjął A, B i C. Próba uruchomienia D nie powiodła się. Po zakończeniu rundy uruchomiliśmy ponownie A i B, dołączyliśmy D i otrzymaliśmy odmowę dla E. Tym samym sprawdziliśmy, że zwolnione miejsce można wykorzystać ponownie.

Suma czasu CPU uczestników pierwszej rundy wyniosła 1 811,928 ms w oknie 680,971 ms. W drugiej rundzie było to 1 396,438 ms w oknie 483,863 ms. Daje to odpowiednio 2,66 i 2,89 procesora logicznego średnio podczas krótkich obliczeń.

### Lokalny CLI

Komputer klienta miał 16 procesorów logicznych. Każdy wykonawca zgłaszał się w tym samym katalogu tymczasowym i trzymał osobną blokadę pliku. Pomiar wymagał jednoczesnego utrzymania wszystkich blokad. W powtórkach dla 10 i 16 subagentów potwierdziliśmy dodatkowo liczbę różnych wątków oraz kolejność zdarzeń klienta.

| Ustawienie | Jednocześnie utrzymywane blokady | Czas całej próby CLI | Czas CPU drzewa procesów CLI | Najwyższa zaobserwowana suma RSS |
| --- | ---: | ---: | ---: | ---: |
| 4 | 4 | 21,668 s | brak pomiaru | brak pomiaru |
| 10 | 10 | 44,827 s | 19,987 s | 1 313,93 MiB |
| 16 | 16 | 65,611 s | 27,384 s | 1 923,60 MiB |

Czas klienta obejmuje zlecanie, oczekiwanie i zakończenie pracy. Miernik próbkował pamięć procesów klienta i ich potomków co około 0,3 s. RSS może wielokrotnie liczyć współdzielone strony. Krótkie skoki między próbkami mogły zostać pominięte.

Przy ustawieniach 4 i 10 każdy uczestnik wykonał 6 mln iteracji. W próbie z 10 wykonawcami same obliczenia zużyły 3 315,355 ms CPU w oknie 691,152 ms, średnio około 4,8 procesora logicznego. Dla 16 wykonawców obniżyliśmy priorytet procesów i zastosowaliśmy 60 tys. iteracji z synchronizacją przez pliki. **Wynik dla 16 potwierdza jednoczesną obecność wykonawców.** Z tych różnych obciążeń nie można wyliczyć przyspieszenia pracy przez dodanie agentów.

Wspólny czas to najwcześniejszy koniec minus najpóźniejszy start, z dolną granicą zero. Użyliśmy jednego zegara monotonicznego na każdej maszynie. Obliczenia wykonano przed zaokrągleniem czasów do tysięcznych części milisekundy. Przy odtwarzaniu z tabeli może wystąpić różnica 0,001 ms.

## Czego dowiedzieliśmy się z nieudanych prób

| Scenariusz | Obserwacja i wniosek |
| --- | --- |
| Nowy wątek przez `codex exec --cloud` | `/status` potwierdziło GPT-6 Luna. Model dwukrotnie, także po wznowieniu tej samej sesji, zgłosił brak narzędzia delegowania. Nie uzyskaliśmy niezależnego wykazu narzędzi wszystkich środowisk Cloud. |
| Połączenie `--cloud` i `--subagents` | CLI 0.179.0 odrzucił je przed utworzeniem wątku. [Kod walidacji opcji](https://github.com/openai/codex/blob/rust-v0.179.0/codex-rs/exec/src/launch_flags.rs#L23-L38) ogranicza tę flagę do nowego lokalnego wywołania. |
| Lokalny CLI 0.172.0-alpha.2 uruchomiony z powłoki Cloud | Wystąpił błąd HTTP 401 przed startem subagentów. Z tej próby nie wynika żaden limit liczbowy. |
| Wstępne próby na komputerze klienta | Dodatkowe reguły sesji, nazwa agenta z wielką literą i odmowa dostępu do gniazda w trybie tylko do odczytu zakłóciły osobne próby. Do pomiaru użyliśmy katalogów tymczasowych, małych liter w nazwach agentów, `--ignore-user-config` i trybu `workspace-write`. Plików ustawień nie zmienialiśmy. |
| Pierwsza próba z limitem 10 | Zapisano 11 różnych wątków w całej sesji, ale tylko 10 jednoczesnych blokad. Przed ostatnim uruchomieniem pojawiło się już zdarzenie aktywności wcześniejszego subagenta. Zapis zdarzeń był skrócony. W powtórce odnotowano 10 uruchomień, odmowę, sygnał wspólnego startu i 10 zakończeń. |
| Pierwsza próba z limitem 16 | Koordynator zażądał 17 uczestników. Zarejestrowano 16 wątków, 16 poprawnych wyników i 16 zakończeń, bez potwierdzonej odmowy. Po 230 s przerwano oczekiwanie na klienta. Dopiero powtórka zakończyła się prawidłowo z potwierdzoną odmową dla 17. subagenta. |

## Jak interpretować konfigurację

W [profilach projektu](02-audyt-orchestratora.md) ustawiono `agents.max_concurrent_threads_per_session = 4`. Klient [dodaje miejsce koordynatora](https://github.com/openai/codex/blob/rust-v0.179.0/codex-rs/core/src/config/mod.rs#L3071-L3084) podczas przeliczania tej wartości na wewnętrzny limit V2. Przy obliczaniu liczby miejsc dla subagentów [odejmuje jedno miejsce](https://github.com/openai/codex/blob/rust-v0.179.0/codex-rs/core/src/config/mod.rs#L1935-L1949). [Test jednostkowy Codex](https://github.com/openai/codex/blob/rust-v0.179.0/codex-rs/core/src/config/agent_config_tests.rs#L1250-L1271) pokazuje to dla 7 podzadań i 8 miejsc łącznie.

W dwóch wersjach CLI przez `config/read` sprawdziliśmy wartości 0, 1, 3, 4, 7, 16, 32 i 64 w tymczasowych profilach. Obie odrzuciły zero i odczytały wszystkie pozostałe wartości. **32 i 64 przeszły wyłącznie sprawdzenie konfiguracji.** [Dokumentacja](https://learn.chatgpt.com/docs/agent-configuration/subagents#global-settings) opisuje ustawienie na sesję. [Kod zarządzania aktywnymi zadaniami](https://github.com/openai/codex/blob/rust-v0.179.0/codex-rs/core/src/agent/control/execution.rs#L27-L54) oraz [reguły hosta](https://github.com/openai/codex/blob/rust-v0.179.0/codex-rs/core/src/agent/host/admission.rs#L15-L26) wyjaśniają, dlaczego samo wpisanie wyższej liczby nie gwarantuje miejsca w zarządzanej rozmowie.

[Dane z siedmiu pomiarów](limit-agentow/pomiary.json) · [Instrukcja i skrypty](limit-agentow/README.md) · [Wcześniejszy test dwóch zadań Cloud](04-test-gpt-6-luna.md) · [Indeks](../README.md)
