# Środowisko, dostęp do GitHuba i limity subagentów

**22 grudnia 2026** · Codex Cloud · Linux x86-64

**W badanej rozmowie dostępne były cztery miejsca na aktywnych agentów łącznie z koordynatorem.** Można więc było prowadzić trzy podzadania jednocześnie. W plikach konfiguracyjnych instalatora liczba `4` ma inne znaczenie.

**Późniejsza weryfikacja z tego samego dnia.** [Test granicy współbieżności](05-limit-agentow.md) obejmuje dwie odmowy przy próbie dołączenia czwartego subagenta, ponowne wykorzystanie miejsca i oddzielne pomiary w lokalnym CLI.

## Gdzie wykonuje się praca

Polecenia powłoki w badanej rozmowie wykonywały się w środowisku Codex Cloud z Debianem 13. Limit CPU odpowiadał 4 vCPU, limit pamięci wynosił 16 GiB, a system plików przestrzeni roboczej miał 32 GiB. Były dostępne m.in. Bash, Git, Python, Node.js i klient Dockera. Parametry można sprawdzić w Linuksie poleceniami odczytu.

```sh
cat /etc/os-release
uname -m
cat /sys/fs/cgroup/cpu.max /sys/fs/cgroup/memory.max
df -h .
```

W tej sesji agenci korzystali z tego samego katalogu i widzieli wzajemnie swoje zmiany. Równoległe kompilacje współdzielą więc CPU, pamięć i miejsce na dysku. Osobny klient, z którego wysłano [dwa zadania Cloud](04-test-gpt-6-luna.md), miał własne zasoby. Podane tam użycie CPU dotyczy właśnie tego klienta.

## Jak sprawdziliśmy dostęp do GitHuba

Lista repozytoriów zwrócona przez integrację obejmowała 10 pozycji w chwili sprawdzenia. W publicznym raporcie podajemy nazwę tylko badanego projektu [ap-1325/codex-astra-luna-orchestrator](https://github.com/ap-1325/codex-astra-luna-orchestrator). Dla niego potwierdziliśmy odczyt zawartości i sprawdziliśmy uprawnienia do zapisu.

Przy ponownej weryfikacji warto rozróżnić trzy pytania.

1. **Co widzi integracja?** Pobierz wszystkie strony listy repozytoriów i sprawdź widoczność oraz uprawnienia konkretnego projektu.
2. **Co widzi powłoka?** Sprawdź bieżący katalog, `git status -sb` i `git ls-remote --heads origin main` w kopii repozytorium. Integracja i Git mogą korzystać z różnych mechanizmów uwierzytelnienia.
3. **Co wolno zmienić?** Sprawdź reguły gałęzi i zakres zlecenia. Odczyt listy nie potwierdza możliwości zapisu do każdej gałęzi ani dostępu do plików na prywatnym komputerze.

## Jak liczyć agentów

| Warstwa | Co liczy | Co ustalono |
| --- | --- | --- |
| Badana rozmowa | Wszystkich aktywnych agentów, w tym koordynatora | 4 miejsca łącznie, do 3 subagentów naraz |
| Profile Pro i Plus w repozytorium | Równocześnie otwarte wątki potomne, bez koordynatora | `max_concurrent_threads_per_session = 4` w obu plikach |
| Osobne zadania Cloud | Niezależne wątki z własnymi przestrzeniami roboczymi | W teście zakończyły się dwa. Górnej granicy nie zbadano. |
| Użycie planu | Pracę modeli rozliczaną według zasad konta | Zwiększenie liczby wątków nie zwiększa przydziału planu. |

W kliencie obsługującym konfigurację projektu można zmienić ustawienie w zaufanym projekcie w pliku `.codex/config.toml`. Przykład odtwarza wartość z repozytorium.

```toml
[agents]
max_concurrent_threads_per_session = 4
```

Starsza nazwa to `agents.max_threads`. [Schemat konfiguracji](https://learn.chatgpt.com/docs/config-schema.json) podaje minimum 1 i pozostawia domyślną wartość mechanizmowi obsługującemu agentów. Brak podanej górnej granicy w schemacie nie gwarantuje dowolnej liczby działających wątków. Nie ustaliliśmy jednego maksimum dla wszystkich klientów i planów.

W ustawieniach badanego środowiska Cloud nie znaleźliśmy obsługiwanej opcji zwiększenia czterech miejsc tej rozmowy. Zmiana zasobów maszyny, zmiennej środowiskowej lub instrukcji w `AGENTS.md` nie zapewnia dodatkowych miejsc. Dalsza delegacja również musi mieścić się w dostępnym limicie.

## Jak zorganizować większą pracę

Koordynator może równolegle zlecić rozpoznanie kodu, weryfikację dokumentacji i przygotowanie testu. Potem przydziela wykonawcom rozłączne pliki, integruje zmiany i przekazuje je do sprawdzenia. Gdy zabraknie miejsc, kolejne zadania czekają na zwolnienie wątku. Jeżeli potrzebne są oddzielne katalogi i zasoby obliczeniowe, warto rozważyć [osobne zadania Cloud](03-codex-cloud-i-zasady.md).

## Źródła

- [Ustawienia subagentów i sposób liczenia wątków](https://learn.chatgpt.com/docs/agent-configuration/subagents#global-settings)
- [Zasoby maszyn Codex Cloud](https://learn.chatgpt.com/docs/environments/cloud-environments#vm-specifications)
- [Audyt profili i sposobu delegowania w tym repozytorium](02-audyt-orchestratora.md)

[Wróć do indeksu raportów](../README.md)
