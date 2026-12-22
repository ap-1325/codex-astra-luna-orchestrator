# Raporty z badań i testów

Tutaj zapisujemy wyniki dotyczące Astra Luna Orchestrator i Codex Cloud. Każdy raport opisuje stan z dnia badania. Wersje klienta, dostępne modele i zasady rozliczeń mogą się zmienić.

**Do pracy nad projektem** skorzystaj z [instrukcji dla Codex Cloud i GPT-6 Luna](../guides/praca-w-codex-cloud.md). Zawiera gotowe polecenia do planowania, realizacji i przeglądu zmian.

## 22 grudnia 2026

| Opracowanie | Najważniejszy wniosek |
| --- | --- |
| [Środowisko, GitHub i limity subagentów](2026-12-22/01-srodowisko-i-limity.md) | W badanej rozmowie działał koordynator i maksymalnie trzech subagentów jednocześnie. Konfiguracja CLI inaczej liczy wątki. |
| [Audyt Astra Luna Orchestrator](2026-12-22/02-audyt-orchestratora.md) | Oba warianty instalatora przeszły próby w systemie Linux. Orchestrator rozdziela pracę w sesji i nie tworzy maszyn. |
| [Codex Cloud, uwierzytelnianie i warunki korzystania](2026-12-22/03-codex-cloud-i-zasady.md) | Dwa zadania udało się zlecić z klienta zalogowanego przez ChatGPT. Sam komunikat o zalogowaniu nie gwarantuje dostępu do Cloud. |
| [Próba równoległości dwóch zadań GPT-6 Luna](2026-12-22/04-test-gpt-6-luna.md) | Czasy podane przez agentów pokrywały się przez 15,114 s. Dwa lokalne procesy CLI zużyły łącznie 0,092 s CPU. |
| [Ilu agentów może działać na jednej maszynie](2026-12-22/05-limit-agentow.md) | W badanej rozmowie Cloud działał koordynator i 3 subagentów. W lokalnym CLI przy ustawieniu 16 potwierdziliśmy 17 agentów łącznie. |
| [Maszyny w Codex Cloud i miejsce wykonania poleceń](2026-12-22/06-maszyny-codex-cloud.md) | W próbie 10 wątków potwierdziliśmy 9 równoczesnych zadań Cloud, każde z limitem 4 vCPU i 16 GiB RAM. Górna granica pozostaje nieznana. [Dane z obu prób](2026-12-22/pomiary-maszyn-cloud.json). |
| [Czy jedna maszyna Cloud obsługuje tylko jednego agenta?](2026-12-22/07-jeden-agent-i-wiele-rdzeni-cloud.md) | W jednej rozmowie potwierdziliśmy 4 agentów. W osobnej próbie jeden agent wykorzystał około 3,85 z 4 vCPU przy użyciu czterech procesów Pythona. |
| [Cztery Luny na drugiej maszynie Codex Cloud](2026-12-22/08-cztery-luny-na-drugiej-maszynie-cloud.md) | W osobnym zadaniu Cloud koordynator i 3 subagentów wykonali dwie próby ze wspólnym czasem poleceń 19,664 s i 37,781 s. [Pomiary](2026-12-22/pomiary-4-luna-cloud.json). |
| [Trzy maszyny Cloud po czterech agentów](2026-12-22/09-trzy-maszyny-codex-cloud.md) | 12 aktywnych uczestników przez około 42 s wraz z oczekiwaniem. W osobnej próbie CPU 10 z 12 poleceń zwróciło poprawne pomiary. [Wykres](2026-12-22/rownoleglosc-3-maszyny.svg) i [dane](2026-12-22/pomiary-3-maszyny-cloud.json). |
| [Ile maszyn działa jednocześnie w Codex Cloud?](2026-12-22/10-limit-maszyn-cloud.md) | 64 różne maszyny z jednym agentem GPT-6 Luna na każdej miały 83,735 s wspólnego pomiaru. Górna granica jest nieznana. [Wykres](2026-12-22/limit-maszyn-cloud.svg), [dane](2026-12-22/pomiary-limitu-maszyn.json) i [weryfikacja offline](2026-12-22/sprawdz-limit-maszyn.py). |
| [Warunki OpenAI a równoległa praca w Codex Cloud](2026-12-22/11-warunki-codex-cloud.md) | W warunkach nie znaleźliśmy liczbowego limitu maszyn. Przed trwałą automatyzacją trzeba wyjaśnić zakres programowego odczytu odpowiedzi i sposób korzystania z logowania CLI. |
| [Jeden koordynator GPT-6 Luna zlecający pracę przez CLI](2026-12-22/12-koordynator-cloud-cli.md) | Klient 0.179.0 czeka na zakończenie tury. Dla jednego pliku logowania proponujemy kolejkę szeregową. [Instrukcja dla koordynatora](../guides/koordynator-cloud-cli.md) opisuje również warunki pracy równoległej. |

[Skrypt do powtórzenia próby Cloud](2026-12-22/test-codex-cloud-luna.py) uruchamia zadania dopiero z opcją `--run`. [Instrukcja i zakres pomiarów](2026-12-22/04-test-gpt-6-luna.md#jak-powtórzyć-próbę) wyjaśniają, które wyniki wymagają osobnego monitora.

Do badania limitów dołączyliśmy [instrukcję](2026-12-22/limit-agentow/README.md), [pomiary z siedmiu prób](2026-12-22/limit-agentow/pomiary.json) oraz dwa skrypty do synchronizacji procesów przez [pliki](2026-12-22/limit-agentow/probe.py) lub [gniazdo UNIX](2026-12-22/limit-agentow/probe-socket.py).

## Jak dodawać kolejne raporty

1. Po istotnym badaniu lub teście zapisz po polsku osobny plik w `reports/RRRR-MM-DD/`. Użyj daty badania, kolejnego numeru i krótkiej nazwy bez spacji. Zacznij od [szablonu](SZABLON.md).
2. Podaj pytanie, wersję programu lub commit, warunki próby i odpowiedź. Oddziel pomiary od informacji z dokumentacji i od zaleceń. Zachowaj też nieudane próby, jeśli pomagają rozpoznać problem.
3. Przed dodaniem plików do Git usuń dane kont, identyfikatory wątków i urządzeń, ich skróty, nazwy prywatnych repozytoriów, ścieżki użytkowników, poświadczenia i surowe logi. Sprawdź również załączniki oraz przykłady poleceń.
4. Dodaj link i najważniejszy wynik do indeksu, z najnowszą datą u góry. Sprawdź obliczenia oraz odsyłacze. Zapisz raport i wpis w indeksie w tym samym commicie.
5. Jeśli kolejny pomiar zmienia wniosek, połącz raporty odsyłaczami. Zachowaj pierwotny wynik i opisz, co się zmieniło.

Archiwum jest publiczne. Raporty, szablon i skrypt pozostają w repozytorium źródłowym instalatora.
