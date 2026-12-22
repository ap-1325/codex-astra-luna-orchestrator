# Równoległa praca w Codex Cloud z GPT-6 Luna

**Instrukcja dla jednej osoby korzystającej z ChatGPT i GitHuba** · 22 grudnia 2026 r.

Jeśli chcesz przekazać jeden cel i zlecić koordynatorowi samodzielne uruchamianie kolejnych zadań, skorzystaj z [instrukcji dla koordynatora GPT-6 Luna i Codex CLI](koordynator-cloud-cli.md). Poniżej opisujemy ręczne otwieranie niezależnych rozmów.

**Jedno niezależne zadanie, jedna rozmowa Cloud, jedna gałąź do przeglądu.** Pracę planujesz z GPT-6 Luna. Otwierasz tylko te zadania, które mają już cel, zakres plików i warunek odbioru. Na GitHubie przeglądasz wyniki i decydujesz o scaleniu.

Przy małej poprawce wystarczy jedna rozmowa. Gdy pracę warto podzielić, pierwsza rozmowa służy do koordynacji. Niezależne zadania mogą działać w tym samym czasie, nawet po uśpieniu Twojego komputera. Przydziałem maszyn zajmuje się [Codex Cloud](https://learn.chatgpt.com/docs/cloud).

## 1. Przygotuj dostęp

1. Korzystaj z [własnego konta ChatGPT](https://help.openai.com/en/articles/10471989-openai-account-sharing-policy). Jeśli pracujesz z innymi osobami, każda korzysta z własnego dostępu. W aplikacji lub na stronie wybierz **Work in → Cloud** i środowisko projektu. Możesz użyć istniejącego środowiska lub przygotować [wspólną konfigurację dla kolejnych zadań](https://learn.chatgpt.com/docs/environments/cloud-environments#create-and-publish-an-environment). Każde zadanie ma własny obszar pracy. Ponowne otwarcie rozmowy pozwala kontynuować tę samą pracę.
2. Udostępnij tylko potrzebne repozytorium i usługi. Do samego przeglądu wystarczy odczyt. Pozostaw wyłączony dostęp do lokalnego komputera, jeśli całość ma działać w Cloud. Sekrety potrzebne aplikacji umieszczaj w [ustawieniach środowiska](https://learn.chatgpt.com/docs/environments/cloud-environments#configure-environment-variables-and-network-secrets) z ograniczeniem docelowych domen. Nie przekazuj agentom hasła, pliku logowania ani tokenów w treści zlecenia.
3. **Przed wysłaniem pierwszego polecenia wybierz GPT-6 Luna** w każdej rozmowie, także tej służącej do planowania. Jeżeli wymagasz wyłącznie tego modelu, a nie ma go na liście, wstrzymaj zlecenie. Dopisek w samym poleceniu nie zmienia wybranego modelu.
4. Sprawdź **Settings → Usage** i ustal budżet na tę zmianę. Jeśli pracujesz wyłącznie w ramach abonamentu, sprawdź też ustawienia dodatkowych opłat. Każde zadanie korzysta ze wspólnej puli planu.

**Modele w tym repozytorium.** [Ustawienia instalatora](../.codex/config.toml), [profil Plus](../.codex/config.plus.toml) i [reguły delegowania](../.agents/skills/astra-orchestrator/SKILL.md) zawierają przypisania Astry i GPT-5.6 Luna. Instalacja tych profili nie zapewnia pracy wyłącznie na GPT-6 Luna. W opisanym wariancie jawnie wybierasz model i polecasz pracę bez subagentów. Instalator sam nie zleca zadań Cloud.

## 2. Rozdziel pracę według plików i zależności

Wypełnij pola w nawiasach i wklej polecenie do rozmowy koordynatora.

```text
Pracuj wyłącznie w Codex Cloud. Nie uruchamiaj subagentów ani kolejnych
zadań. Przygotuj plan bez edycji plików i bez publikowania na GitHubie.

Cel użytkownika — [co ma działać inaczej po zmianie].
Repozytorium i baza — [właściciel/repozytorium, gałąź i commit].
Ograniczenia — [czego nie zmieniać, do czego nie sięgać].

Podziel pracę tylko tam, gdzie zadania mają niezależne wyniki.
Dla każdego podaj pliki do edycji, zależności, proponowaną gałąź
i konkretny warunek odbioru. Oznacz, co może zacząć się teraz,
a co czeka na wcześniejszą zmianę. Jeśli wystarczy jeden wykonawca,
przygotuj jedno zlecenie. Zakończ po przekazaniu planu.
```

**Przykład z tego repozytorium.** Załóżmy, że chcesz wyjaśnić w obu instalatorach, co zrobi Enter przy pytaniu o aktualizację. Zachowaj domyślne zachowanie i wybierz na GitHubie jeden commit bazowy dla obu zmian.

| Zadanie | Kiedy zacząć | Pliki i gałąź | Warunek odbioru |
| --- | --- | --- | --- |
| A · Linux i macOS | Od razu | `setup.sh` na `docs/update-shell` | Komunikat wyjaśnia, że Enter zachowuje obecny składnik. Logika zapisu pozostaje bez zmian. |
| B · Windows | Równolegle z A | `setup.ps1` na `docs/update-powershell` | Ten sam sens komunikatu. Domyślna odpowiedź nadal oznacza odmowę aktualizacji. |
| C · Dokumentacja | Po uzgodnieniu i scaleniu A i B | `README.md` na `docs/update-guide` z nowej bazy | Przykład w dokumentacji odpowiada zaakceptowanym komunikatom. |

W tym przykładzie wystarczą **dwa równoległe zadania**. Po scaleniu obu zmian koordynator może zaktualizować swój katalog i wykonać C. Gdy dwa zadania wymagają edycji tego samego pliku, powierz go jednej osobie lub wykonaj zmiany kolejno.

## 3. Zleć zadania w Cloud

Dla każdego gotowego zlecenia wybierz **Work in → Cloud**, to samo środowisko i model **GPT-6 Luna**. Wklej tylko potrzebny zakres. Wskaż wspólny commit bazowy. Agent w innej rozmowie nie widzi automatycznie lokalnych zmian pozostałych wykonawców.

```text
Pracuj wyłącznie w Codex Cloud, samodzielnie, bez subagentów,
uruchamiania innych zadań i dostępu do mojego komputera.

Repozytorium — [właściciel/repozytorium].
Baza — [gałąź i commit]. Własna gałąź — [nazwa].
Cel — [jedna konkretna zmiana].
Możesz edytować — [pliki]. Pozostałe pliki tylko odczytuj.
Warunek odbioru — [obserwowalny rezultat].
Ograniczenia — [np. zachowaj format danych i domyślne zachowanie].

Jeżeli baza się nie zgadza, brakuje uprawnień lub potrzebujesz
zmiany poza zakresem, opisz przeszkodę i zatrzymaj tę część pracy.
Nie zmieniaj zabezpieczeń ani konfiguracji konta.

Przygotuj zmianę i pokaż różnice do przeglądu. Podaj zmienione pliki,
decyzje, ograniczenia i pozostałe ryzyko. Nie publikuj, nie scalaj
i nie wdrażaj bez mojego polecenia. Po wykonaniu zadania zakończ pracę.
```

Po przejrzeniu zmian można wydać w **tej samej rozmowie** osobną dyspozycję, np. „Opublikuj zaakceptowaną zmianę na wskazanej gałęzi i otwórz roboczy pull request do `main`. Podaj odnośnik. Nie scalaj”. Jeśli chcesz od razu zlecić także utworzenie pull requestu, zaznacz to w szablonie i podaj gałąź docelową.

## 4. Odbierz i zintegruj wyniki

- Prowadź prostą listę na GitHubie lub w rozmowie koordynatora. Wystarczą nazwa zadania, gałąź, stan, zależności i link do zmiany. Zachowuj tylko informacje potrzebne do pracy. Nie pobieraj zbiorczo historii rozmów ani surowych odpowiedzi agentów.
- Przejrzyj różnice w plikach i porównaj je z warunkiem odbioru. Upewnij się, że zmiany mieszczą się w zakresie, nie ujawniają sekretów i pasują do pozostałych zadań. Poprawki kieruj do pierwotnego wątku. Status zakończenia sam nie potwierdza jakości.
- Scalaj zaakceptowane zmiany zgodnie z ochroną gałęzi i regułami projektu. Jeśli zmieniła się baza innego zadania, przed scaleniem obejrzyj jego aktualny zestaw zmian. Zadanie zależne uruchom dopiero ze wskazaniem nowej bazy.
- Po odebraniu wyniku zakończ zadanie. Nie wysyłaj poleceń podtrzymujących maszynę. Następne zadanie zleć, kiedy ma gotowy zakres i możesz przejrzeć rezultat.

### Polecenie dla koordynatora przed scaleniem

```text
Przejrzyj [odnośniki do zmian] względem [zaakceptowany plan i baza].
Pracuj w Cloud, tylko do odczytu, bez subagentów. Dla każdej zmiany
wskaż spełniony warunek odbioru lub konkretną lukę wraz z plikiem.
Sprawdź zależności między zmianami i zaproponuj kolejność scalania.
Jeśli nie masz dostępu do różnic, zaznacz to. Nie publikuj komentarzy,
nie zatwierdzaj i nie scalaj zmian.
```

## 5. Co zrobić przy blokadzie

| Sytuacja | Działanie |
| --- | --- |
| Usługa zgłasza limit, odrzuca zlecenie z powodu wykorzystania planu lub wskazuje czas oczekiwania | Wstrzymaj nowe zlecenia objęte limitem. Postępuj według komunikatu. Nie przenoś tej samej pracy na inne konta ani klientów, żeby ominąć blokadę. |
| Połączenie przerwało się po wysłaniu zadania | Najpierw otwórz listę rozmów. Jeśli zadanie istnieje, wróć do niego. Unikaj wysyłania duplikatu. |
| Agent nie ma dostępu do repozytorium lub potrzebuje dodatkowych uprawnień | Zweryfikuj zakres i ustawienia środowiska. Rozszerz dostęp tylko wtedy, gdy jest potrzebny i masz do tego uprawnienia. |
| Sesja logowania wygasła | Użyj oficjalnego logowania do ChatGPT w zaufanym kliencie. Nie kopiuj profilu pomiędzy maszynami. |
| Potrzebujesz stałej automatyzacji wielu klientów lub centralnego pobierania odpowiedzi | Przed wdrożeniem ustal z [zespołem pomocy OpenAI](https://help.openai.com/en/articles/6614161-how-can-i-contact-support) właściwy interfejs, dozwolony zakres przetwarzania danych i sposób uwierzytelnienia dla swojego planu. |

## Pojedyncze zlecenie przez oficjalny CLI

Ten wariant jest opcjonalny. Użyj go, jeśli masz już zalogowany profil CLI na zaufanej maszynie sterującej w Cloud i znasz identyfikator zapisanego środowiska. W zaufanym katalogu Git ustaw zmienną `ID_SRODOWISKA` na ten identyfikator. Uruchom [klienta 0.179.0](https://github.com/openai/codex/blob/rust-v0.179.0/codex-rs/exec/src/remote.rs#L122-L148) poleceniem poniżej, a następnie wklej uzupełnione zlecenie.

```sh
codex exec --cloud --env "${ID_SRODOWISKA:?Wskaż środowisko Cloud}" --model gpt-6-luna -
```

W terminalu Linuksa zakończ wprowadzanie tekstu przez **Ctrl+D** na początku pustego wiersza. Klient działa na maszynie zlecającej, a polecenia agenta wykonuje środowisko Cloud. Jeśli nie znasz identyfikatora lub nie masz zaufanego katalogu, wybierz środowisko w aplikacji. Nie uruchamiaj grupy procesów z tym samym plikiem `auth.json`. Nie umieszczaj go w repozytorium, automatyzacji publicznego projektu ani obrazie środowiska.

## Co wynika z warunków OpenAI

W [poprzedniej serii](../reports/2026-12-22/10-limit-maszyn-cloud.md) użyliśmy oficjalnego klienta i jednego konta. **Nie odnotowaliśmy obchodzenia ograniczeń.** Usługa nie zgłosiła przekroczenia limitu maszyn. Wynik 64 maszyn nie jest zaleceniem, gwarancją zasobów ani określonym w umowie progiem bezpieczeństwa.

[Warunki europejskie](https://openai.com/pl-PL/policies/eu-terms-of-use/#korzystanie-z-naszych-uslug) zabraniają zakłócania usług, obchodzenia ograniczeń i automatycznego lub programowego wyodrębniania danych lub wyników. [Warunki funkcji agentowych](https://openai.com/pl-PL/policies/service-terms/#doty-i-funkcje-agentowe) wskazują na odpowiedzialność użytkownika i nadzór odpowiedni do ryzyka.

[Tryb skryptowy](https://learn.chatgpt.com/docs/non-interactive-mode#make-output-machine-readable) jest udokumentowany. [Reguła dotycząca współdzielenia pliku logowania](https://learn.chatgpt.com/docs/auth/ci-cd-auth#operational-rules-that-matter) pochodzi z instrukcji technicznej CI/CD. Dlatego zalecamy równoległe rozmowy w aplikacji, a przy pracy przez CLI pojedyncze zlecenia bez współbieżnego dostępu do pliku logowania. [Codex Cloud wymaga logowania przez ChatGPT](https://learn.chatgpt.com/docs/auth#openai-authentication). Zadania korzystają ze [wspólnej puli planu](https://learn.chatgpt.com/docs/pricing#included-usage).

Osobne gałęzie, jeden wykonawca na rozmowę i sposób odbioru to zalecenia dla projektu. Przewodnik zakłada konto indywidualne w Polsce i ogranicza ryzyko. Nie gwarantuje zgodności każdego wdrożenia z umową. W organizacji sprawdź również umowę i zasady administratora.

[Analiza warunków i źródła](../reports/2026-12-22/11-warunki-codex-cloud.md) · [Jak działa instalator](../reports/2026-12-22/02-audyt-orchestratora.md) · [Strona projektu](../README.md)
