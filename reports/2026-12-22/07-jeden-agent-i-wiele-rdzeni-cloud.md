# Czy jedna maszyna Cloud obsługuje tylko jednego agenta?

**22 grudnia 2026** · Codex Cloud · 4 vCPU i 16 GiB RAM · Codex CLI 0.179.0 w analizie kodu klienta

**Na jednej maszynie w badanej rozmowie pracowali koordynator i trzej subagenci.** W osobnych zadaniach utworzonych przez `codex exec --cloud` potwierdziliśmy po jednym wykonawcy. Nie ustaliliśmy stałego limitu agentów przypisanego do każdej maszyny Cloud.

**Późniejsze sprawdzenie.** W [nowym zadaniu na drugiej maszynie Cloud](08-cztery-luny-na-drugiej-maszynie-cloud.md) koordynator uruchomił trzech subagentów i wznowił ich w powtórce. Wynik ten uzupełnia wcześniejsze dane o osobnych zadaniach.

Również pojedynczy agent może zlecić pracę wielu procesom. W próbie na tej maszynie cztery procesy Pythona wykorzystały łącznie około **3,85 z 4 vCPU**. W tym celu wystarczyło jedno polecenie w terminalu.

## Co decyduje o liczbie agentów

| Pytanie | Potwierdzony wynik |
| --- | --- |
| Ilu agentów działało w jednej badanej rozmowie Cloud? | [Koordynator i 3 subagentów](05-limit-agentow.md). Dwukrotnie sprawdziliśmy odmowę utworzenia kolejnego subagenta. Wszyscy korzystali z tego samego środowiska. |
| Ilu wykonawców działało w oddzielnych zadaniach Cloud? | [9 równocześnie w próbie 10 wątków](06-maszyny-codex-cloud.md). Później potwierdziliśmy [64 równoczesne maszyny z jednym agentem na każdej](10-limit-maszyn-cloud.md). W jednym z wcześniejszych wątków agent dwa razy zgłosił brak narzędzia delegowania. Nie sprawdziliśmy dostępności tego narzędzia we wszystkich zadaniach. |
| Czy można wymusić więcej miejsc przez ustawienia własnego klienta? | W sprawdzonej wersji CLI lokalne ustawienie liczby subagentów nie jest przesyłane jako parametr rozpoczęcia zadania Cloud. |
| Czy liczba vCPU wskazuje limit subagentów? | vCPU opisują czas procesora dostępny dla programów. Liczbę agentów ograniczają narzędzia i zasady danej sesji. |

[Dokumentacja OpenAI](https://learn.chatgpt.com/docs/agent-configuration/subagents?surface=web#availability) opisuje delegowanie w obsługiwanych rozmowach ChatGPT. W większości trybów należy wyraźnie o nie poprosić. [Subagenci Cloud](https://learn.chatgpt.com/docs/agent-configuration/subagents?surface=web#approvals-and-sandbox-controls) działają w środowisku zarządzanym przez usługę i korzystają z narzędzi dostępnych dla rozmowy nadrzędnej. Każdy wykonuje własne wywołania modelu, co zwiększa zużycie tokenów.

### Dlaczego lokalna konfiguracja nie rozstrzyga o zadaniu Cloud

Prześledziliśmy tworzenie wątku w kodzie Codex CLI 0.179.0.

1. [Walidacja opcji](https://github.com/openai/codex/blob/rust-v0.179.0/codex-rs/exec/src/launch_flags.rs#L23-L39) odrzuca zarówno `--subagents`, jak i `--no-subagents` przy `--cloud`. Obie opcje dotyczą nowego lokalnego wywołania `exec`.
2. [Uruchomienie zdalne](https://github.com/openai/codex/blob/rust-v0.179.0/codex-rs/exec/src/remote.rs#L263-L281) ustawia model w `ThreadStartParams` i pozostawia pozostałe pola domyślne. Wybór środowiska odbywa się osobno. Nie ma tu przekazania `agents.max_concurrent_threads_per_session`.
3. [Obsługa żądania Cloud](https://github.com/openai/codex/blob/rust-v0.179.0/codex-rs/app-server-client/src/cloud_backend/requests.rs#L187-L218) odrzuca dodatkowe niestandardowe parametry po odczytaniu obsługiwanych pól. Komunikat klienta wyjaśnia, że rozmowa zaczyna się z ustawieniami serwera.

Te obserwacje opisują konkretnego klienta. Nie dają wglądu w wewnętrzny limit usługi. Z wyniku 9 zadań i 4 miejsc w jednej rozmowie nie można wyliczyć, że konto obsłuży 36 agentów.

## Jak jeden agent wykorzystał procesor maszyny Cloud

W terminalu tej rozmowy uruchomiliśmy jeden skrypt sterujący. Skrypt nie tworzył subagentów ani nowych zadań Cloud. Nie korzystał z komputera użytkownika ani z modeli. Parametry maszyny odczytaliśmy z `cpu.max` i `memory.max`. Wyniki wyniosły odpowiednio `400000 100000` i `17179869184`.

Skrypt kompilował w pamięci cztery śledzone pliki Pythona z [wersji repozytorium `ede3f5d`](https://github.com/ap-1325/codex-astra-luna-orchestrator/commit/ede3f5db46dcfb6dd296c9c065adfecaec289044) przy użyciu CPython 3.12.14. Nie wykonywał kodu tych plików. Powtórzenia wydłużyły krótką operację na tyle, by zmierzyć czas. Każda próba obejmowała 400 przejść po czterech plikach, czyli 1600 kompilacji. Przy czterech procesach na każdy przypadało 100 przejść. Wykonaliśmy po trzy próby w obu wariantach.

| Kolejność | Procesy wykonawcze | Czas rzeczywisty w s | Łączny czas CPU w s | Średnie użycie vCPU |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 1 | 2,181388 | 2,177910 | 0,9984 |
| 2 | 4 | 0,618653 | 2,382306 | 3,8508 |
| 3 | 4 | 0,678018 | 2,506538 | 3,6969 |
| 4 | 1 | 2,130624 | 2,127130 | 0,9984 |
| 5 | 1 | 2,164513 | 2,154281 | 0,9953 |
| 6 | 4 | 0,702283 | 2,773168 | 3,9488 |

Średnie użycie vCPU wyliczyliśmy, dzieląc sumę czasów CPU procesów potomnych przez czas rzeczywisty próby. Pomiar obejmuje uruchomienie interpreterów i odczyt plików. Każdy proces zakończył się poprawnie.

**Mediana czasu** spadła z 2,165 s przy jednym procesie do 0,678 s przy czterech. Iloraz median przed zaokrągleniem wyniósł 3,19. Mediana średniego wykorzystania CPU przy czterech procesach wyniosła 3,85 vCPU. Wynik dotyczy powtarzanej kompilacji w pamięci. Przy pracy zależnej od sieci, dysku, odpowiedzi modelu lub kolejności zmian przyspieszenie może być inne. Nie mierzyliśmy szybkości wnioskowania GPT-6 Luna.

<details>
<summary>Jak odtworzyć próbę w terminalu Cloud</summary>

W katalogu głównym wskazanej wersji repozytorium na Linuksie uruchom poniższe polecenie. Wymaga Pythona 3 i Gita. Przez kilka sekund może wykorzystywać do czterech procesorów logicznych. Sam skrypt nie wywołuje modelu ani nie zmienia plików.

```sh
python3 -B - <<'PY'
import resource
import subprocess
import sys
import time

files = subprocess.check_output(
    ["git", "ls-files", "*.py"], text=True
).splitlines()
assert len(files) == 4
worker = """
import sys
from pathlib import Path
sources = [(f, Path(f).read_bytes()) for f in sys.argv[2:]]
for _ in range(int(sys.argv[1])):
    for name, source in sources:
        compile(source, name, "exec", dont_inherit=True, optimize=0)
"""

def cpu():
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    return usage.ru_utime + usage.ru_stime

for count in (1, 4, 4, 1, 1, 4):
    start_cpu = cpu()
    start = time.perf_counter()
    command = [sys.executable, "-B", "-c", worker, str(400 // count), *files]
    processes = [subprocess.Popen(command) for _ in range(count)]
    return_codes = [p.wait() for p in processes]
    elapsed = time.perf_counter() - start
    used = cpu() - start_cpu
    if any(return_codes):
        raise SystemExit(return_codes)
    print(count, f"{elapsed:.6f}", f"{used:.6f}", f"{used / elapsed:.4f}", flush=True)
PY
```

</details>

## Wniosek dla Astra Luna

Jednemu wykonawcy w zadaniu Cloud można powierzyć równoległą kompilację lub testy, o ile narzędzia projektu pozwalają bezpiecznie podzielić pracę. W projekcie z odpowiednim plikiem Makefile polecenie `make -j4` pozwala wykonywać do czterech zadań budowania jednocześnie. Trzeba uwzględnić pamięć i zależności między zadaniami.

Subagenci są przydatni, gdy potrzeba kilku niezależnych analiz lub decyzji. Przy planowaniu oddzielnych zadań Cloud nadal liczymy jednego wykonawcę na zadanie, dopóki w konkretnym trybie nie potwierdzimy dostępności delegowania. Nie zmienialiśmy ustawień projektu ani środowiska.

[Indeks raportów](../README.md)
