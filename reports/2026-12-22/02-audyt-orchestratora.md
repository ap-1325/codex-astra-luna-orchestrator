# Jak działa Astra Luna Orchestrator

**22 grudnia 2026** · [Badana wersja z 7 września 2026](https://github.com/ap-1325/codex-astra-luna-orchestrator/tree/f1de1b8729c8ccfb7978321b4764c58bd34c8493) · Linux

**Repozytorium instaluje konfigurację Codex i instrukcje podziału pracy.** Za uruchamianie agentów odpowiada klient Codex. W badanej wersji nie ma serwera, kolejki zadań Cloud ani mechanizmu przydzielania nowych maszyn.

## Od instalacji do wykonania zadania

1. [Instalator powłoki](../../setup.sh) lub [instalator PowerShell](../../setup.ps1) pyta o istniejący katalog projektu, plan i trzy składniki do skopiowania. Pro korzysta z [config.toml](../../.codex/config.toml), Plus z [config.plus.toml](../../.codex/config.plus.toml). W obu przypadkach klient w projekcie docelowym czyta `.codex/config.toml`. Konfiguracja projektu wymaga zaufania do katalogu.
2. [AGENTS.md](../../AGENTS.md) wskazuje [instrukcję astra-orchestrator](../../.agents/skills/astra-orchestrator/SKILL.md). Dla prac obejmujących kilka plików, niezależne zadania lub weryfikację wymaga ona faktycznego delegowania pracy. Małe, samodzielne poprawki może wykonać koordynator.
3. Koordynator określa cel, zakres plików i kryteria odbioru. Rozdziela niezależne zadania, zbiera wyniki, integruje zmiany i odpowiada za końcowe sprawdzenie. Przy wspólnym katalogu najlepiej wskazać jednego autora zmian na plik.

## Modele zapisane w profilach

| Rola | Pro | Plus | Zadanie |
| --- | --- | --- | --- |
| Koordynator | GPT-6 Astra, `low` | GPT-5.6 Luna, `max` | Podział pracy i integracja |
| [explorer](../../.codex/agents/explorer.toml) | GPT-5.6 Luna, `medium` | GPT-5.6 Luna, `medium` | Rozpoznanie kodu |
| [researcher](../../.codex/agents/researcher.toml) | GPT-5.6 Luna, `medium` | GPT-5.6 Luna, `medium` | Weryfikacja dokumentacji |
| [worker](../../.codex/agents/worker.toml) | GPT-5.6 Luna, `medium` | GPT-5.6 Luna, `medium` | Wprowadzanie zmian |
| [tester](../../.codex/agents/tester.toml) | GPT-5.6 Luna, `medium` | GPT-5.6 Luna, `medium` | Odtwarzanie błędów i testy |
| [reviewer](../../.codex/agents/reviewer.toml) | GPT-6 Astra, `low` | GPT-6 Astra, `low` | Niezależny przegląd zmian |

Każda nazwana rola ma jawnie wybrany model. Sama zmiana `default_subagent_model` nie zmieni tych przypisań. Instrukcja delegowania również wskazuje modele wprost. Przy migracji trzeba sprawdzić oba miejsca oraz dostępność modelu w kliencie. W [późniejszym teście Cloud](04-test-gpt-6-luna.md) jawnie wybrano GPT-6 Luna dla obu zadań. Profile powyżej pozostały bez zmian.

**Uprawnienia wymagają osobnej weryfikacji.** Według [dokumentacji ról](https://learn.chatgpt.com/docs/agent-configuration/subagents#custom-agent-file-schema) pole `sandbox_mode` w pliku roli nie nadpisuje ustawień sesji nadrzędnej. Samo wpisanie `read-only` nie wystarcza do zapewnienia technicznej blokady zapisu.

## Co rzeczywiście sprawdziliśmy

| Próba | Wynik | Granica wniosku |
| --- | --- | --- |
| Świeża instalacja Pro i Plus przez `setup.sh` | W obu przypadkach powstało osiem oczekiwanych plików. Wybrany profil trafił pod właściwą nazwę. | PowerShell oceniono z kodu. Środowisko testowe nie miało `pwsh`. |
| Ponowna instalacja i odmowa nadpisania | Zachowano istniejącą konfigurację i dodatkowy plik projektu. | Sprawdzono konkretny scenariusz odmowy. |
| Odczyt konfiguracji przez Codex CLI `0.172.0-alpha.2` | W zaufanych katalogach testowych wywołania `config/read` i `skills/list` potwierdziły profile oraz aktywną instrukcję. | Odczyt nie wysyłał zadań do modelu. |
| Delegowanie w rozmowie podczas pierwotnego audytu | Uruchomiono trzy podzadania GPT-5.6 Luna do eksploracji, badań i testów. | Wywołano je narzędziem rozmowy. Nie sprawdzono automatycznego wyboru ról w nowo zainstalowanym projekcie. |
| [Analizator tokenów](../../scripts/token_usage.py) na syntetycznych plikach JSONL | Format Markdown i JSON działał. Suma wyniosła 120 + 70 = 190 tokenów, a po doliczeniu 11 tokenów przez `--include-guardian` wyniosła 201. | Dane testowe sprawdzają rachunek. Nie służą do wyceny sesji. |

Narzędzie grupuje lokalne logi według sesji, roli i modelu. Domyślnie pomija wątki automatycznej kontroli w sumie. [Przewodnik pomiaru użycia](../../guides/token-usage.md) opisuje sposób pracy z faktycznymi logami. Do publicznego raportu wystarczą wartości zbiorcze.

## Jak sprawdzić instalację ponownie

Uruchom `sh setup.sh` z katalogu źródłowego i wskaż pusty katalog tymczasowy poza repozytorium. Zaznacz wszystkie trzy składniki. Powtórz próbę dla drugiego planu w nowym katalogu. Porównaj plik konfiguracji z wybranym profilem oraz sprawdź obecność pięciu ról, instrukcji i `AGENTS.md`. Przy ponownej instalacji odmów zastąpienia zmodyfikowanego pliku i porównaj jego treść.

Po dodaniu archiwum powtórzyliśmy obie próby instalacji w Linuksie. Do katalogów docelowych nie trafiły ani `reports/`, ani `.codex/config.plus.toml`. Instrukcja zapisywania raportów jest ograniczona do źródeł instalatora.

[Limity równoległości](01-srodowisko-i-limity.md) · [Osobne zadania Cloud](03-codex-cloud-i-zasady.md) · [Indeks raportów](../README.md)
