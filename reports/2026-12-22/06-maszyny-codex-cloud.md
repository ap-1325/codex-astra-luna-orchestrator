# Maszyny w Codex Cloud i miejsce wykonania poleceń

**22 grudnia 2026** · Codex CLI 0.179.0 · GPT-6 Luna · Logowanie przez ChatGPT

**Na badanym koncie potwierdziliśmy co najmniej cztery równoległe zadania w Codex Cloud.** W ramach jednej badanej rozmowy koordynator i trzy Luny współdzielili zasoby jednej maszyny. Każdy z tych subagentów korzystał z tego samego limitu CPU i RAM.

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
3. Dla przedziałów podanych przez agentów od najwcześniejszego końca odjęliśmy najpóźniejszy początek. Porównanie zakłada zgodność zegarów środowisk.

[Wersja 0.179.0 klienta Cloud](https://github.com/openai/codex/blob/rust-v0.179.0/codex-rs/app-server-client/src/cloud_backend/events.rs#L156-L186) pomija surowe zdarzenia poleceń. Czasy odebrane przez klienta i liczba wątków są bezpośrednimi obserwacjami. Parametry i czasy sond pochodzą z odpowiedzi agentów. Różne odciski rozruchu wskazują na różne środowiska. Nie stanowią niezależnego pomiaru liczby hostów fizycznych.

## Wyniki

| Seria | Różne wątki | Zakończone z kodem 0 | Wspólny czas tur | Wspólny czas sond | Różne odciski rozruchu |
| --- | ---: | ---: | ---: | ---: | ---: |
| 4 nowe | 4 | 4 | 28,226 s | 20,054 s | 4 |

Wszystkie cztery zadania w pierwszej serii zwróciły takie same wartości. Limit CPU odpowiadał 4 vCPU, limit RAM wyniósł 16 GiB, system plików miał 31,45 GiB, a skrypt nie wykrył urządzenia NVIDIA ani węzła renderowania GPU. Cztery takie środowiska dają sumarycznie limity odpowiadające **16 vCPU i 64 GiB pamięci**. Każde ma oddzielne pliki i własny limit. Jedno zadanie nie może samo wykorzystać całej tej sumy.

W serii czterech nowych zadań cztery procesy klienta na komputerze wysyłającym zużyły łącznie 0,459 s CPU w czasie 60,601 s, czyli średnio około 0,76% jednego rdzenia. Pomiar dotyczy tych procesów. Nie obejmuje innych programów komputera ani CPU w chmurze.

Weryfikacja modelu opiera się na jawnym argumencie `--model gpt-6-luna`. Dodatkowe sprawdzenie przez `/status` nie zwróciło nazwy modelu dla tych czterech wątków. Dla większej próby planowaliśmy 6 wznowionych i 4 nowe wątki. Najpierw komputer z klientem był offline. Po odzyskaniu łączności minął czas oczekiwania na potwierdzenie uruchomienia zlecenia. Nie uzyskaliśmy danych pozwalających potwierdzić wykonanie 10 zadań. Błąd komunikacji z urządzeniem nie jest dowodem na osiągnięcie limitu usługi.

**Decyzja dla projektu.** Przy niezależnych zadaniach możemy zaplanować czterech wykonawców Cloud w czterech osobnych wątkach i obserwować bieżące limity planu. W [próbie delegowania](05-limit-agentow.md) wątek z `codex exec --cloud` zgłaszał brak narzędzia do tworzenia subagentów. Nie zakładamy, że każda kolejna VM da cztery dodatkowe miejsca na agentów.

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
