# Maszyny w Codex Cloud i miejsce wykonania poleceń

**22 grudnia 2026** · Codex CLI 0.179.0 · GPT-6 Luna · Logowanie przez ChatGPT

**Potwierdziliśmy co najmniej 9 równoczesnych agentów w osobnych zadaniach Codex Cloud.** Wszystkie 10 wątków zakończyło turę. W szczycie 9 z nich pracowało w tym samym czasie. Nie ustaliliśmy górnego limitu dla konta. W [pojedynczej badanej rozmowie Cloud](05-limit-agentow.md) limit wyniósł 4 aktywnych agentów łącznie. Koordynator i trzej subagenci współdzielili zasoby jednej maszyny.

**Późniejszy pomiar.** W [czterech nowych seriach](10-limit-maszyn-cloud.md) doszliśmy do 64 odrębnych maszyn jednocześnie z jednym agentem na każdej. Wynik dziewięciu maszyn poniżej dotyczy pierwotnej próby.

## Co działa na którym komputerze

| Tryb | Gdzie działają polecenia, testy i kompilacje | Skąd pochodzą zasoby |
| --- | --- | --- |
| Zwykłe `codex exec` w teście lokalnym | Na komputerze, na którym uruchomiono klienta | Lokalny CPU, RAM i dysk. Żądania do GPT-6 Luna obsługuje OpenAI. |
| `codex exec --cloud` | W środowisku zadania Cloud | Infrastruktura OpenAI. Komputer wysyłający zlecenie utrzymuje klienta i odbiera wynik. |
| Subagenci w badanej rozmowie Cloud | W tej samej przestrzeni roboczej co koordynator | Wspólny budżet zasobów. Bez dodatkowej maszyny dla każdego subagenta. |
| Kilka osobnych zadań Cloud | W osobnych przestrzeniach roboczych | Każde zadanie ma środowisko oparte na maszynie wirtualnej. Brak gwarancji osobnego serwera fizycznego. |

Słowo „lokalny” odnosi się do miejsca uruchomienia klienta. Jeśli CLI działa na własnym serwerze, to tam wykonują się jego lokalne polecenia. [Poprzednia próba 16 subagentów](05-limit-agentow.md) używała komputera klienta. Ustalenie to dotyczy narzędzi wykonawczych. Nie uruchamialiśmy lokalnej kopii modelu GPT-6 Luna.

W zadaniu chmurowym można osobno udostępnić narzędzia z połączonego komputera. Wtedy wywołania takich narzędzi mogą wykonać się na nim. W tym pomiarze agentom zlecono wyłącznie odczyt parametrów z terminali Cloud.

## Zasoby jednej maszyny Cloud

Według [tabeli OpenAI](https://learn.chatgpt.com/docs/environments/cloud-environments#vm-specifications) są to wartości domyślne na zadanie.

| Plan | vCPU | RAM | Dysk |
| --- | ---: | ---: | ---: |
| Plus, Edu Plus | 2 | 8 GiB | 8 GiB |
| Pro, Business, Enterprise | 4 | 16 GiB | 32 GiB |
| Edu, Edu Pro | 4 | 16 GiB | 32 GiB |

W Enterprise można uzgodnić większe maszyny i niestandardowe parametry. Przydział sprzętu nie wystarcza do ustalenia planu konkretnego użytkownika.

**Odczyt w bieżącej rozmowie.** Koordynator i niezależny subagent GPT-6 Luna odczytali te same limity w Linuksie Debian 13 na x86-64. Narzędzie `lscpu` wskazało wirtualizację KVM oraz nazwę procesora AMD EPYC 9V74. To odczyt z gościa wirtualnego. Nie gwarantuje modelu fizycznego hosta ani wyłączności jego rdzeni. System pokazywał pięć procesorów logicznych. Wartość `cpu.max = 400000 100000` ogranicza łączny czas CPU do odpowiednika czterech procesorów przy pełnym obciążeniu. `memory.max = 17179869184` oznacza 16 GiB RAM. System plików przestrzeni roboczej pokazywał około 31,45 GiB pojemności, w tym około 29,83 GiB wolnego miejsca w chwili odczytu. Nie wykryliśmy urządzeń NVIDIA ani węzłów renderowania GPU. Nie pozwala to określić sprzętu, na którym OpenAI wykonuje obliczenia modelu.

## Jak mierzyliśmy równoległość

Każdy klient dostał osobny pusty katalog i jedną instrukcję odczytu. Nowe wątki wystartowały poleceniem `codex exec --cloud --model gpt-6-luna --json --skip-git-repo-check -`. Nie udostępnialiśmy repozytorium ani klucza API.

1. Po stronie klienta zmierzyliśmy jednym zegarem monotonicznym momenty odebrania zdarzeń `turn.started` i `turn.completed`. Ich część wspólna opisuje czas równocześnie otwartych tur.
2. Każdy agent miał wykonać w terminalu Cloud jedno polecenie odczytujące zegar UTC, limity CPU i RAM, pojemność systemu plików oraz obecność urządzeń GPU. Z identyfikatora rozruchu i wspólnej losowej wartości danej próby powstawał skrót. Zachowujemy tylko liczbę różnych skrótów.
3. Po uporządkowaniu początków i końców policzyliśmy, ile przedziałów pokrywało się w każdej chwili. Dla największej grupy od najwcześniejszego końca odjęliśmy najpóźniejszy początek. Zrobiliśmy to osobno dla tur i dla odczytów w terminalach. Porównanie czasów z terminali zakłada zgodność zegarów środowisk.

[Wersja 0.179.0 klienta Cloud](https://github.com/openai/codex/blob/rust-v0.179.0/codex-rs/app-server-client/src/cloud_backend/events.rs#L156-L186) pomija surowe zdarzenia poleceń. Czasy odebrane przez klienta i liczba wątków są bezpośrednimi obserwacjami. Parametry i czasy sond pochodzą z odpowiedzi agentów. Różne odciski rozruchu wskazują na różne środowiska. Nie stanowią niezależnego pomiaru liczby hostów fizycznych.

## Wyniki

| Seria | Zakończone tury | Najwięcej tur naraz | Czas przy tej liczbie tur | Jednoczesne pomiary w terminalach | Ich wspólny czas | Różne odciski rozruchu |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 4 nowe wątki | 4 z 4 | 4 | 28,226 s | 4 | 20,054 s | 4 |
| 6 wznowionych i 4 nowe | 10 z 10 | 9 | 20,643 s | 9 | 11,291 s | 9 |

**Skąd wynik 9 przy 10 wątkach?** Klient potwierdził 10 różnych wątków. Sześć identyfikatorów zgadzało się z wcześniejszymi próbami. Wątek G zakończył turę po około 3,3 s. W jego historii po poleceniu widnieje `UNAVAILABLE`. Nie otrzymaliśmy z niego ani czasu, ani parametrów maszyny. Ostatni wątek H rozpoczął turę 9,827 s po zakończeniu G. Wszystkie procesy klienta zwróciły kod 0. Nie zaobserwowaliśmy komunikatu o przekroczeniu limitu. Brakuje podstaw, aby uznać 9 za maksymalną liczbę agentów.

Dziewięć pozostałych zadań (A–F, H–J) miało wspólny czas pomiaru od 09:21:49,333 do 09:22:00,624 UTC. Każde polecenie obejmowało 45 s oczekiwania, a w pierwszej serii 25 s. Badamy możliwość prowadzenia zadań jednocześnie. Nie mierzyliśmy czasu wykonywania obliczeń modelu, wydajności kompilacji ani trwałej dostępności tych zasobów.

**Zasoby.** Wszystkie 4 pomiary pierwszej serii i 9 z drugiej dały te same wartości. Limit CPU odpowiadał 4 vCPU, limit RAM wyniósł 16 GiB, system plików miał 31,45 GiB. Skrypt nie wykrył urządzenia NVIDIA ani węzła renderowania GPU. Limity dziewięciu środowisk sumują się do **36 vCPU i 144 GiB RAM**. Każde zadanie może korzystać tylko z własnego przydziału. To suma limitów, bez pomiaru równoczesnej pracy pod pełnym obciążeniem.

**Weryfikacja modelu.** Przy tworzeniu zadań przekazywaliśmy `--model gpt-6-luna`. Wznowienia korzystały z modelu zapisanego w wątku. Po próbie otworzyliśmy historię wszystkich 10 wątków bez zlecania kolejnych tur. W każdym klient wyświetlił `gpt-6-luna`. Dla 9 poprawnych odczytów w historii znaleźliśmy także odpowiedni znacznik początku pomiaru. Dane o modelu pochodzą z interfejsu klienta.

### Obciążenie komputera wysyłającego polecenia

| Liczba klientów CLI | Czas od uruchomienia do końca serii | Łączny czas CPU klientów | Średnie użycie w przeliczeniu na rdzeń |
| ---: | ---: | ---: | ---: |
| 4 | 60,601 s | 0,459 s | 0,0076 |
| 10 | 257,224 s | 585,916 s | 2,28 |

Czas CPU to różnica odczytów `getrusage(RUSAGE_CHILDREN)` w procesie sterującym przed uruchomieniem klientów i po ich zakończeniu. Suma czasu CPU wielu procesów może przekroczyć czas rzeczywisty. Pomiar obejmuje lokalnych klientów i rozliczone procesy potomne, bez CPU maszyn Cloud.

Różnica między próbami była duża. W większej serii pierwsze zdarzenie `thread.started` nadeszło dopiero po 164,144 s. Nie zmierzyliśmy, która operacja zużyła ten czas CPU. Próby różniły się też użyciem wznowionych wątków i stanem połączenia. Nie da się na tej podstawie przewidzieć stałego kosztu jednego klienta.

Pierwsze podejście do większej próby przerwał brak połączenia z komputerem klienta. Później samo sprawdzenie logowania przekroczyło 10 s przed wysłaniem zadań. Po potwierdzeniu, że nie zlecono pracy, wydłużyliśmy czas na sprawdzenie klienta. Tabela obejmuje ukończone serie.

### Decyzja dla projektu

[Kolejny test na jednej maszynie](07-jeden-agent-i-wiele-rdzeni-cloud.md) pokazuje, jak pojedynczy agent wykorzystał niemal cały przydział CPU i dlaczego lokalna konfiguracja klienta nie określa liczby agentów w zadaniu Cloud.

**Aktualizacja rekomendacji.** W [późniejszej próbie na drugiej maszynie](08-cztery-luny-na-drugiej-maszynie-cloud.md) udało się użyć koordynatora i trzech subagentów w jednym wątku. Poniższe założenie o jednym wykonawcy można zmienić po potwierdzeniu delegowania w danym wątku.

- W tej rozmowie rozdzielamy pracę pomiędzy maksymalnie 3 aktywnych subagentów.
- Do niezależnych zadań przez `codex exec --cloud` planujemy jednego wykonawcę na wątek. W [próbie delegowania](05-limit-agentow.md) agent w osobnym zadaniu zgłosił brak narzędzia do tworzenia subagentów. Nie ma podstaw do mnożenia liczby maszyn przez 4.
- Przy wysyłaniu z własnego komputera zaczynamy od 4 klientów. Jeżeli potrzeba więcej niezależnych zadań, zwiększamy liczbę stopniowo, obserwując CPU klienta i dostępny limit konta. W pomiarze potwierdziliśmy 9 równoległych zadań. Nie wyznaczamy na tej podstawie stałego limitu w konfiguracji.
- Jeśli celem jest odciążenie własnego komputera, można zlecić zadania bezpośrednio w interfejsie Cloud. Według [Centrum pomocy OpenAI](https://help.openai.com/en/articles/11369540-using-codex-with-your-chatgpt-plan) zadania Cloud mogą kontynuować pracę po uśpieniu komputera. To nie obejmuje narzędzi wymagających połączenia z nim.

W [teście trzech maszyn jednocześnie](09-trzy-maszyny-codex-cloud.md) sprawdziliśmy bezpośrednio układ 3 × 4 i osobno policzyliśmy poprawne wyniki pracy z terminalem i bez niego.

## Jak samodzielnie sprawdzić przydział

W terminalu każdego zadania Cloud wystarczy odczytać limity. Poniższe polecenia niczego nie instalują ani nie tworzą kolejnych zadań.

```sh
cat /sys/fs/cgroup/cpu.max
cat /sys/fs/cgroup/memory.max
df -h /workspace
```

Dla dwóch liczb w `cpu.max` podziel pierwszą przez drugą. Na przykład `400000 / 100000 = 4`. Liczba w `memory.max` jest w bajtach. Wartość `max` oznacza brak dodatkowego ograniczenia na tym poziomie cgroup. Sama liczba procesorów online nie wystarcza do ustalenia przydziału.

Aby porównać liczbę agentów z liczbą środowisk, otwórz oddzielne zadania w trybie Cloud. Zapisz wyniki osobno dla każdego zadania. Użycie modeli podlega rozliczeniom konta. Sprawdź, czy przedziały pracy zachodzą na siebie. Samo otwarcie kilku kart nie potwierdza równoczesnej pracy.

## Zasady korzystania i rozliczenia

- [OpenAI opisuje równoległą pracę wielu agentów](https://openai.com/codex/) i [uruchamianie kolejnych zadań z tej samej konfiguracji](https://learn.chatgpt.com/docs/cloud). Każde nowe zadanie ma własny stan roboczy. Ponowne otwarcie tego samego zadania kontynuuje jego stan. W sprawdzonych dokumentach nie znaleźliśmy stałej liczby równoczesnych maszyn gwarantowanej na konto.
- [Centrum pomocy](https://help.openai.com/en/articles/11369540-using-codex-with-your-chatgpt-plan) informuje, że przy wprowadzeniu usługi standardowe środowiska nie miały oddzielnej opłaty za VM. Użycie modeli obciąża limity planu, kredyty lub właściwe rozliczenie. Kolejna maszyna nie dodaje kolejnej puli limitu. Sprawdź aktualny [cennik](https://learn.chatgpt.com/docs/pricing) i warunki konta.
- W przypadku indywidualnego użytkownika w Polsce [europejskie warunki użytkowania](https://openai.com/pl-PL/policies/eu-terms-of-use/) zabraniają m.in. udostępniania konta i poświadczeń, obchodzenia limitów oraz automatycznego lub programowego wyodrębniania danych lub wyników. Obsługa [trybu skryptowego Codex](https://learn.chatgpt.com/docs/non-interactive-mode) nie daje ogólnej zgody na masowe pozyskiwanie danych.
- Organizacje muszą uwzględnić swoją umowę i ustawienia administratora. [OpenAI Services Agreement, pkt 3.3](https://openai.com/policies/services-agreement/) zabrania m.in. konfigurowania usługi w celu ominięcia limitów. [Warunki usług, pkt 14](https://openai.com/policies/service-terms/) opisują nadzór i odpowiedzialność za działania agentów.

**Zalecenie.** Do niezależnych prac programistycznych można wykorzystać kilka oficjalnych zadań Cloud, o ile pozwalają na to warunki konta. Dla każdego ustal zakres pracy. Przy odmowie z powodu limitu wstrzymaj kolejne zlecenia. Do integracji wyników stosuj osobne gałęzie i przegląd zmian. To techniczne podsumowanie dokumentacji z dnia pomiaru.

## Materiały

- [Dokumentacja lokalnego CLI](https://learn.chatgpt.com/docs/codex/cli) oraz [miejsce wykonywania kroków lokalnych i chmurowych](https://learn.chatgpt.com/docs/enterprise/chatgpt-work-overview#execution-isolation-files-and-device-access)
- [Infrastruktura i zakres izolacji](https://learn.chatgpt.com/docs/enterprise/chatgpt-work-cloud-security#where-cloud-tasks-run)
- [Odczyty i czasy bez identyfikatorów](pomiary-maszyn-cloud.json) oraz [wcześniejsza próba dwóch zadań](04-test-gpt-6-luna.md)

[Indeks raportów](../README.md)
