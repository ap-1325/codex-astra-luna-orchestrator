# Próba równoległego wykonania dwóch zadań GPT-6 Luna w Codex Cloud

**22 grudnia 2026 r.** · Codex CLI 0.179.0 · Logowanie przez ChatGPT

**Oba zadania zakończyły się poprawnie.** Codex utworzył dwa odrębne wątki Cloud. Polecenie `/status` pokazało w obu `GPT-6-Luna`. Przedziały czasowe zwrócone przez agentów pokrywały się przez **15,114 s**.

## Pomiary w chmurze

Czas w UTC. Do czasu klienta wlicza się również połączenie z usługą i oczekiwanie na odpowiedź.

| Zadanie | Początek pomiaru | Koniec pomiaru | Okno pomiaru | Czas klienta | Kod wyjścia |
| --- | --- | --- | ---: | ---: | ---: |
| A | 07:59:07,822 | 07:59:27,822 | 20,000 s | 49,900 s | 0 |
| B | 07:59:12,708 | 07:59:32,709 | 20,001 s | 54,808 s | 0 |

Drugi pomiar rozpoczął się 4,886 s po pierwszym. Wspólny czas to różnica między wcześniejszym końcem a późniejszym początkiem, czyli `27,822 − 12,708 = 15,114 s`. Wynik zakłada zgodność zegarów środowisk.

Do każdego zadania trafiło tylko jedno polecenie odczytu. Skrypt zmierzył 20-sekundowy przedział i obliczył skrót SHA-256 z losową wartością wspólną dla tej próby oraz identyfikatorem rozruchu jądra Linux. Do odpowiedzi trafiło 20 znaków skrótu. Skrypt nie zwracał surowego identyfikatora systemu.

Dla A i B klient zarejestrował różne identyfikatory wątków. Skróty rozruchu także się różniły. W publicznej wersji zachowujemy wynik porównania i pomijamy obie pary wartości.

Różne skróty są zgodne z wykonaniem na odrębnych maszynach wirtualnych. Dane pochodzą z odpowiedzi agentów, widocznych także po ponownym otwarciu historii. [Kod CLI 0.179.0](https://github.com/openai/codex/blob/rust-v0.179.0/codex-rs/app-server-client/src/cloud_backend/events.rs#L156-L186) pomija w tym trybie zdarzenia wykonania poleceń. Brakuje niezależnego zapisu terminala i identyfikatorów maszyn od dostawcy. [Dokumentacja Codex Cloud](https://learn.chatgpt.com/docs/environments/cloud-environments#vm-specifications) opisuje osobną maszynę wirtualną dla każdego zadania.

## Obciążenie komputera wysyłającego zadania

Próba trwała **54,811 s**. System zgłaszał 16 procesorów logicznych. Zebrano 325 próbek pamięci. Mierzono procesy testu, bez pozostałych programów urządzenia.

| Miara | Wynik |
| --- | ---: |
| Łączny czas CPU dwóch klientów CLI | 0,092 s |
| Średnie użycie jednego rdzenia przez oba procesy CLI | 0,17% |
| Średni udział obu procesów CLI w mocy 16 procesorów logicznych | 0,010% |
| Średnia suma RSS obu klientów | 121,16 MiB |
| Najwyższa zaobserwowana suma RSS obu klientów | 134,13 MiB |
| Najwyższa zaobserwowana suma PSS obu klientów | 79,97 MiB |
| Czas CPU samego skryptu pomiarowego | 6,172 s |
| Średni udział obu procesów CLI i skryptu w mocy 16 procesorów logicznych | 0,71% |
| Najwyższa zaobserwowana suma RSS klientów i skryptu | 157,73 MiB |

RSS mierzy pamięć rezydentną i może podwójnie uwzględniać współdzielone strony. PSS rozdziela je proporcjonalnie. Pomiar PSS odbywał się co piątą próbkę. Skrypt pomiarowy regularnie sprawdzał drzewo procesów, co zwiększyło jego zużycie CPU.

### Metoda pomiaru na komputerze

Osobny monitor w Pythonie mierzył czas całej próby zegarem monotonicznym. Łączny czas CPU klientów obliczył z różnicy odczytów `resource.getrusage(resource.RUSAGE_CHILDREN)` przed i po próbie. Własny czas CPU zmierzył funkcją `time.process_time()`. Biblioteka `psutil` sprawdzała procesy klientów i ich potomków w odstępach około 0,15 s. Wartości maksymalne dotyczą punktów pomiaru. Krótsze skoki mogły wypaść między próbkami.

- Dla obu klientów łącznie udział jednego rdzenia wynosił `100 × 0,092 / 54,811 ≈ 0,17%`.
- Dla dwóch klientów i monitora udział całej dostępnej mocy CPU wynosił `100 × (0,092 + 6,172) / (54,811 × 16) ≈ 0,71%`.

Monitor zużył więcej czasu CPU niż oba procesy CLI łącznie. W pomiarze nie uwzględniono CPU maszyn Cloud.

## Jak powtórzyć próbę

W pierwotnej próbie dwa procesy wystartowały w osobnych, pustych katalogach. Każdy otrzymał własne polecenie na wejściu standardowym. Oba zwróciły zdarzenia `thread.started`, `turn.started`, `turn.completed` i kod wyjścia 0. Użyte wywołanie wyglądało tak.

```sh
codex exec --cloud --model gpt-6-luna --json --skip-git-repo-check -
```

[Pomocniczy skrypt w Pythonie](test-codex-cloud-luna.py) odtwarza próbę dwóch wątków i porównanie czasów oraz skrótów. Przygotowano go osobno. Nie zawiera monitora CPU i pamięci, który zebrał dane do powyższej tabeli. Do uruchomienia z katalogu głównego repozytorium wystarczy Python 3.9 lub nowszy i klient Codex z obsługą `exec --cloud`.

**Kontrola klienta bez wysyłania zadań**

```sh
python3 reports/2026-12-22/test-codex-cloud-luna.py
```

**Dwie próby Cloud z użyciem limitu planu lub kredytów**

```sh
python3 reports/2026-12-22/test-codex-cloud-luna.py --run
```

Przełącznik `--run` zleca dwa zadania po pozytywnym sprawdzeniu klienta. Skrypt nie ponawia zleceń i w obu wybiera `gpt-6-luna`. Po próbie sprawdź model w historii Cloud za pomocą `/status`. Jeśli masz prywatnie zapisany identyfikator, możesz otworzyć wątek poleceniem `codex resume --cloud <ID_WĄTKU>`. Przy przekroczeniu czasu oczekiwania sprawdź historię, zanim ponowisz próbę.

| Kod skryptu z `--run` | Interpretacja |
| --- | --- |
| 0 | Dwa różne wątki, wyniki z terminali, różne skróty rozruchu oraz co najmniej sekunda wspólnego czasu pomiarów. |
| 1 | Nie powiodło się lokalne sprawdzenie klienta. |
| 2 | Nie potwierdzono dwóch oddzielnych, zakończonych wątków. |
| 3 | Wątki się zakończyły, ale dane nie wystarczają do potwierdzenia równoległości i odrębności według kryteriów skryptu. |

W badanej wersji klienta dostępne były odpowiedzi agentów bez zdarzeń wykonania poleceń. Przy takich danych pomocniczy skrypt zwraca **3**, nawet gdy oba procesy CLI zakończyły się kodem **0**. Pozwala to odróżnić ukończenie zleceń od siły dowodu na sposób ich wykonania.

## Zakres wniosku

W [dalszym badaniu](06-maszyny-codex-cloud.md) zwiększyliśmy liczbę niezależnych wątków i dodaliśmy pomiar parametrów środowiska każdego zadania.

Klient potwierdził ukończenie dwóch odrębnych zadań Cloud. Czasy zwrócone przez agentów wskazują na równoległe wykonywanie poleceń, ale brakuje niezależnego pomiaru z obu terminali. Sprawdzono tylko dwa lekkie zadania. Nie mierzono przepustowości dużych kompilacji, maksymalnej liczby maszyn, automatycznego skalowania ani pracy po rozłączeniu. Limit subagentów jednej sesji pozostał bez zmian.

Nie użyto osobnego klucza API. Liczniki tokenów zwrócone przez klienta miały wartość zero, więc nie da się na tej podstawie ustalić faktycznego zużycia planu. [OpenAI rozlicza pracę modeli według zasad danego konta](https://help.openai.com/en/articles/11369540-using-codex-with-your-chatgpt-plan).

[Uwierzytelnianie i warunki korzystania](03-codex-cloud-i-zasady.md) · [Indeks raportów](../README.md)
