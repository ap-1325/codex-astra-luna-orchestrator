# Cztery Luny na drugiej maszynie Codex Cloud

**22 grudnia 2026** · Codex CLI 0.179.0 · GPT-6 Luna · jedna nowa sesja Cloud

**Wynik pozytywny dla układu 1 + 3.** W osobnym zadaniu Cloud koordynator zgłosił przyjęcie trzech wywołań `collaboration.spawn_agent`. Otrzymaliśmy cztery poprawne wyniki z tego samego środowiska. W powtórce koordynator wznowił tych samych trzech subagentów. W obu próbach polecenia wszystkich czterech uczestników wykonywały się równocześnie przez część czasu.

| Próba | Koordynator | Nowi subagenci | Wznowieni subagenci | Różne procesy | Wspólny czas poleceń | Suma czasu CPU |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Pierwsza | 1 | 3 | 0 | 4 | 19,664 s | 386,944 ms |
| Powtórka | 1 | 0 | 3 | 4 | 37,781 s | 403,392 ms |

**Decyzja dla Astra Luna.** W badanym trybie można zlecić koordynatorowi trzy równoległe podzadania na tej samej maszynie. Przed rozdzieleniem pracy warto sprawdzić dostępność delegowania w danym wątku. W [starszej próbie](05-limit-agentow.md) inny wątek dwukrotnie zgłaszał brak narzędzia. Nowy pomiar zmienia wcześniejsze założenie o planowaniu wyłącznie jednego wykonawcy. Nie ustala maksymalnej liczby agentów na maszynę ani tego, czy wszystkie [dziewięć wcześniej badanych zadań](06-maszyny-codex-cloud.md) mogłoby pracować w takim układzie naraz.

**Dalszy test.** Na [trzech kolejnych maszynach](09-trzy-maszyny-codex-cloud.md) równocześnie pracowały trzy zespoły po czterech agentów. Dostęp do terminala różnił się między uczestnikami.

## Jak rozdzieliliśmy maszyny

Pierwsze środowisko OpenAI Cloud służyło do wysłania zlecenia i sprawdzenia wyników. Nie uruchomiliśmy w nim czterech badanych agentów. Nie korzystaliśmy z komputera ani serwera użytkownika.

Z pustego katalogu poza repozytorium wysłaliśmy jedno nowe zadanie przez `codex exec --cloud --model gpt-6-luna --json --skip-git-repo-check -`. Cztery dalsze tury używały `resume` dla tego samego wątku. Przed uruchomieniem uczestników sprawdziliśmy, czy środowisko zadania zgłasza inny rozruch systemu niż środowisko zlecające. Maszyna docelowa zgłosiła `cpu.max = 400000 100000` i `memory.max = 17179869184`, czyli **4 vCPU i 16 GiB RAM do wspólnego wykorzystania**.

Wszystkie osiem odczytów miało ten sam tymczasowy znacznik rozruchu, różny od znacznika środowiska zlecającego. Znaczniki procesów były różne dla każdego odczytu. Do porównań użyliśmy skrótów z jednorazową losową wartością. Zapisaliśmy wyłącznie wyniki porównania. Dane wskazują na wspólne środowisko wykonawcze, bez rozstrzygania o fizycznym serwerze OpenAI.

## Jak mocne są dowody

| Źródło | Co ustaliliśmy |
| --- | --- |
| Zdarzenia klienta | Jeden identyfikator wątku w pięciu ukończonych turach. Przed próbą i po niej polecenie `/status` pokazało `gpt-6-luna` dla koordynatora. Po ponownym otwarciu wątku wszystkie osiem czasów startu zgadzało się z historią. |
| Odpowiedź koordynatora | Trzy przyjęte i zakończone wywołania delegowania z jawnym argumentem `gpt-6-luna`. W drugiej próbie trzy wywołania `collaboration.followup_task` bez nowych agentów. Koordynator podał stany B, C i D odczytane przez `collaboration.list_agents`. Dla każdego zaobserwował kolejno `completed`, `running`, `completed`. |
| Ograniczenia klienta | Widok `/subagents` wyświetlał jedynie `Main`, także podczas trwania wznowionej tury. Nie uzyskaliśmy niezależnych etykiet modeli dzieci. [Klient Cloud 0.179.0](https://github.com/openai/codex/blob/rust-v0.179.0/codex-rs/app-server-client/src/cloud_backend/events.rs#L156-L185) pomija surowe zdarzenia poleceń w tym strumieniu. |
| Weryfikacja wyników | Dla każdej próby sprawdziliśmy cztery etykiety, zgodność rozruchu, cztery różne procesy, wyniki obliczeń i część wspólną czasów. Źródłem wartości były odpowiedzi przekazane przez koordynatora. Same procesy nie identyfikują agentów. |

## Jak odtworzyć pomiar

1. W kliencie zalogowanym przez ChatGPT utwórz jedno nowe zadanie Cloud na `gpt-6-luna`. Sprawdź model przez `/status`. Uruchomienie i wznowienia mogą zużyć limit planu lub kredyty.
2. Przed pracą porównaj jednorazowe znaczniki rozruchu środowiska zlecającego i docelowego. Zatrzymaj próbę przy zgodności lub braku możliwości sprawdzenia. Użyj jednej nowej losowej wartości dla całego pomiaru.
3. Poproś koordynatora A o trzy natywne wywołania `spawn_agent` z `model="gpt-6-luna"` i `fork_turns="none"`. Każdy z B, C i D ma wykonać tylko własne polecenie. Koordynator wykonuje A bez oczekiwania na zakończenie innych uczestników. Nie zastępuj nieudanego delegowania dodatkowymi procesami koordynatora.
4. W każdym poleceniu zapisz czas monotoniczny i czas CPU procesu. Dla litery uczestnika o kodzie `k` policz sumę `(i + k) % 1009` dla `i` od 0 do 599999. Odczekaj 35 s. Dodaj analogiczną sumę dla `2 * k`. Zapisz czasy końca i wynik. W powtórce wznów istniejących uczestników i ustaw 50 s oczekiwania. Sprawdź stany przed powtórką, w trakcie i po zakończeniu.
5. Oblicz wspólny czas jako najwcześniejszy koniec minus najpóźniejszy start, z dolną granicą zero. [Dane z obu prób](pomiary-4-luna-cloud.json) zawierają czasy względem pierwszego startu w danej próbie. W tabeli zaokrąglamy dopiero końcowe wyniki.

Okna czasowe obejmowały celowe oczekiwanie. Pozwala to sprawdzić współbieżność dłuższych poleceń. Nie mierzyliśmy równoczesnego generowania tokenów ani wydajności czterech ciężkich kompilacji. Osobną [próbę wykorzystania CPU](07-jeden-agent-i-wiele-rdzeni-cloud.md) przeprowadziliśmy wcześniej.

## Przeszkody przed pomiarem

- Domyślne logowanie CLI w środowisku zlecającym nie wystarczyło. Starszy klient zwrócił HTTP 401 przy listowaniu zadań. Wersja 0.179.0 zgłosiła `missing ChatGPT account ID` przed utworzeniem wątku. Użytkownik zalogował się osobiście w osobnym profilu poza repozytorium. [Dokumentacja logowania w środowiskach bez przeglądarki](https://learn.chatgpt.com/docs/auth#login-on-headless-devices).
- W zadaniu docelowym koordynator zgłosił trudność z utworzeniem katalogu i brak własnego odczytu modelu. Po sprawdzeniu `/status` przez klienta i zmianie sposobu pomiaru na polecenia tylko do odczytu test ruszył bez tworzenia skryptów na dysku. W trzech turach przygotowawczych nie zgłoszono uruchomienia subagentów.

[Indeks raportów](../README.md)
