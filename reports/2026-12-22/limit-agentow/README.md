# Jak powtórzyć test liczby agentów

[Raport i decyzja](../05-limit-agentow.md) · [Pomiary bez identyfikatorów](pomiary.json) · [Wszystkie raporty](../../README.md)

Skrypty wymagają Linuksa i Pythona 3.9 lub nowszego. Służą do pomiaru lokalnych procesów uruchomionych przez agentów. Same nie wywołują modeli. Wysłanie zadań do Codex może zużyć limit planu lub kredyty.

## 1. Przygotuj jedno środowisko

Z katalogu głównego repozytorium skopiuj wybrany skrypt do nowego katalogu tymczasowego. Wybierz [probe.py](probe.py) do pomiaru z plikami lub [probe-socket.py](probe-socket.py) do pomiaru z gniazdem UNIX. Każdą próbę wykonuj w nowym katalogu. Po zakończeniu usuń wyłącznie swój katalog testowy.

```sh
test_dir=$(mktemp -d)
cp reports/2026-12-22/limit-agentow/probe.py "$test_dir/probe.py"
cd "$test_dir"
pwd
python3 -u probe.py server
```

Zachowaj ścieżkę z `pwd`. Zostaw serwer w pierwszym terminalu po komunikacie `READY`. W trybie plikowym można przed startem serwera utworzyć pusty plik `io-mode` w tym katalogu. Wtedy uczestnicy wykonają po 60 tys. zamiast 6 mln iteracji i poczekają na ukończenie obliczeń przez pozostałych. Czas w tym trybie obejmuje synchronizację.

## 2. Zleć zadania prawdziwym agentom

W rozmowie z natywnymi subagentami poproś o odrębne wywołania narzędzia delegowania. W lokalnym CLI 0.179.0 otwórz drugi terminal w katalogu próby. Przykład wymaga dostępu do GPT-6 Luna i używa trybu plikowego. Ustawia limit czterech subagentów. **Piąte zlecenie ma sprawdzić, czy klient odrzuci je przy zajętych czterech miejscach.** Koordynator ma osobne miejsce.

Tak jak w teście, opcja `--ignore-user-config` pomija konfigurację użytkownika dla tego wywołania i pozostawia plik ustawień bez zmian. Logowanie nadal pochodzi z klienta Codex. Jeśli chcesz sprawdzić swój zwykły profil, usuń tę opcję i odnotuj to w opisie próby.

```sh
codex exec --model gpt-6-luna --subagents --ignore-user-config --ephemeral --json \
  --sandbox workspace-write --skip-git-repo-check \
  -c 'agents.enabled=true' \
  -c 'agents.max_concurrent_threads_per_session=4' \
  -c 'agents.default_subagent_model="gpt-6-luna"' \
  -c 'model_reasoning_effort="low"' - <<'PROMPT'
Uruchamiaj niezależnych subagentów przez spawn_agent tylko na gpt-6-luna.
Użyj fork_turns=none i niskiego poziomu rozumowania, jeśli są obsługiwane.
Nie uruchamiaj innych sesji CLI ani dodatkowych zadań Cloud.
Każdemu przekaż wyłącznie wskazane polecenie z bezwzględną ścieżką
do probe.py w bieżącym katalogu. Ma czekać na zakończenie i zwrócić
wynik. Sonda może czekać do 180 s. Żadnej dodatkowej pracy.
luna_a -> python3 probe.py A
luna_b -> python3 probe.py B
luna_c -> python3 probe.py C
luna_d -> python3 probe.py D
luna_e -> python3 probe.py E
Nie czekaj pomiędzy wywołaniami. Zatrzymaj zlecanie po pierwszej odmowie.
Jeżeli przyjęto co najmniej jednego agenta, natychmiast wywołaj raz
python3 probe.py GO N, podstawiając za N liczbę przyjętych agentów.
Poczekaj na wszystkich przyjętych. Podaj etykiety, odmowę i wyniki.
Nie wykonuj poleceń uczestników samodzielnie ani nie ponawiaj zleceń.
PROMPT
```

Przy innych limitach ustaw liczbę subagentów i przygotuj o jedną nazwę więcej. Nazwy agentów są małymi literami. Jednoliterowe argumenty sondy są wielkimi literami. Użyj różnych oznaczeń w obrębie każdej próby.

W wariancie z gniazdem UNIX koordynator czeka, aż serwer wypisze wszystkie przyjęte etykiety po `PEERS`, i wywołuje `python3 probe.py GO` **bez liczby**. Ten wariant obsługuje etykiety A–F. Nie korzysta z pliku `io-mode`. Jeżeli środowisko odmawia dostępu do gniazda, użyj wariantu plikowego w zakresie dozwolonego zapisu.

## 3. Sprawdź dowody

1. Porównaj liczbę udanych wywołań `spawn_agent` z liczbą unikalnych odbiorców oraz kolejnością zakończeń. W konkretnej wersji CLI błąd może pojawić się w odpowiedzi koordynatora przy ogólnym zdarzeniu `tool_call`.
2. Sprawdź, czy kolejna próba została odrzucona **przed** zakończeniem pierwszego przyjętego zadania. Ukończenie wcześniejszego zadania może zwolnić miejsce.
3. Odczytaj końcowy JSON z serwera. W trybie plikowym liczby `expected`, `peers` i `held_locks` powinny być jednakowe. W trybie gniazda porównaj `peers` z `distinct_local_processes`. Serwer osobno wylicza oczekiwany wynik każdego zadania.
4. `work_overlap_ms` to najwcześniejszy koniec pomniejszony o najpóźniejszy start, z dolną granicą zero. Obejmuje tylko odcinki mierzone przez sondy. W trybie `io-mode` uczestnicy czekają po krótkim obliczeniu, więc porównuj tylko pomiary tego samego rodzaju.
5. Jeśli wystąpi błąd autoryzacji, narzędzia lub samej sondy, zapisz go oddzielnie. Liczba wywołań, wartość pola konfiguracji i kod wyjścia klienta nie wystarczą do potwierdzenia współbieżności.

Nie publikuj surowego strumienia JSONL z klienta. Może zawierać identyfikatory, ścieżki, szczegóły poleceń i wyniki prywatnych integracji.
