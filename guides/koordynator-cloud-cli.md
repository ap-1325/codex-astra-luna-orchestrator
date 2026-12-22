# Jeden koordynator GPT-6 Luna zleca pracę przez Codex CLI

**Cel.** W jednej rozmowie Cloud podajesz rezultat, repozytorium i zakres uprawnień. Koordynator dzieli pracę, uruchamia kolejne zadania `codex exec --cloud` i odbiera zmiany z GitHuba. Wszystkie zlecenia wskazują `gpt-6-luna`. Nie musisz ręcznie otwierać rozmów wykonawców.

**Z jednym zalogowanym klientem zacznij od kolejki szeregowej.** Koordynator sam uruchomi B po zakończeniu A. Przydziałem środowiska zajmuje się OpenAI. Każde nowe zadanie otrzymuje własny obszar pracy w maszynie wirtualnej. OpenAI nie gwarantuje osobnego fizycznego hosta ani natychmiastowego startu.

> To instrukcja do jednorazowego użycia przy rzeczywistej zmianie. Samo otwarcie tego pliku, instalacja profili lub pobranie repozytorium niczego nie zleca. Przykładów nie uruchamiano. [Analiza klienta i warunków OpenAI](../reports/2026-12-22/12-koordynator-cloud-cli.md) wyjaśnia ograniczenia.

## 1. Przygotuj prywatne środowisko koordynatora

| Element | Co ustalić |
| --- | --- |
| Rozmowa sterująca | Wybierz **Work in → Cloud** i **GPT-6 Luna**. Wróć do prywatnej rozmowy, w której masz dostęp do zalogowanego CLI. Jeśli zaczynasz od nowa, zaloguj się osobiście na zaufanej maszynie sterującej. |
| Klient | Wskaż zaufany plik wykonywalny Codex i prywatny katalog `CODEX_HOME` zalogowanego klienta. Klient musi działać na maszynie sterującej w Cloud. Nie przekazuj zawartości `auth.json`, haseł ani tokenów. |
| Miejsce zlecania | Użyj osobnego, zaufanego katalogu Git pod kontrolą właściciela, poza kodem pobieranym od wykonawców. Trzymaj tam wyłącznie zaufaną konfigurację. Prywatną kolejkę i opisy zadań przechowuj poza repozytorium. |
| Środowisko wykonawcze | Przygotuj [zapisane środowisko Cloud](https://learn.chatgpt.com/docs/environments/cloud-environments#create-and-publish-an-environment) z dostępem do właściwego repozytorium. Wskaż jego identyfikator dla `--env`. Nie umieszczaj w nim profilu CLI koordynatora. |
| Uprawnienia | Ustal dozwolone pliki, bazowy commit, prefiks gałęzi i zgodę na publikowanie zmian. Wykonawcy mają prawo tworzyć tylko uzgodnione gałęzie. Koordynator potrzebuje odczytu ich zmian. Komputer użytkownika nie bierze udziału w wykonaniu. |

**Logowanie.** Uruchomienie nowego zadania Cloud z własnego komputera nie przenosi do niego zalogowanego CLI. To właśnie w środowisku koordynatora musi być dostępny klient zdolny do wysyłania dalszych zleceń. Zachowaj działające logowanie. Nie publikuj obrazu środowiska zawierającego profil klienta. Nowe zadanie nie dziedziczy prywatnego stanu innego zadania.

**Tylko Luna.** Wybór modelu koordynatora należy do właściciela rozmowy. Koordynator jawnie ustawia model każdego nowego wykonawcy. Nie używa nazwanych ról z instalatora, lokalnych subagentów, automatycznego recenzenta ani zastępczych modeli. Gdy nie można wybrać wskazanego modelu, praca czeka na decyzję właściciela. Flaga CLI kontroluje żądany model wątku. Nie stanowi potwierdzenia wewnętrznych operacji dostawcy.

**Zakres zastosowania.** Wzór dotyczy pracy właściciela nad zaufanym, prywatnym projektem. [Instrukcja OpenAI o uwierzytelnianiu w automatyzacji](https://learn.chatgpt.com/docs/non-interactive-mode#authenticate-in-automation) wyklucza opisany tam przepływ z danymi logowania ChatGPT dla publicznych repozytoriów i projektów open source. W tym publicznym repozytorium zamieszczamy opis koordynatora. Nie umieszczaj w nim własnego logowania ani nie uruchamiaj z niego takiego przepływu.

**Dostęp do GitHuba.** Jeżeli środowisko wykonawcy udostępnia [ograniczenie dostępu do wybranych repozytoriów](https://learn.chatgpt.com/docs/environments/cloud-environments#limit-github-repository-access), wybierz tylko właściwy projekt. Po włączeniu tej opcji wtyczka GitHub staje się niedostępna w rozmowie. Narzędzia Git w terminalu Cloud nadal podlegają uprawnieniom użytkownika i ustawieniom sieci. Jeśli nie wolno wysłać gałęzi, pozostaw zadanie do decyzji właściciela.

## 2. Wklej jedno zlecenie do koordynatora

Uzupełnij nawiasy. Poniższy wzór przewiduje zgodę na utworzenie gałęzi roboczych. Użyj go w tej postaci tylko wtedy, gdy chcesz udzielić takiego upoważnienia. Wymaga jednego prywatnego, już zalogowanego klienta. Nie wymaga drugiego konta.

```text
Jesteś koordynatorem jednej partii pracy w Codex Cloud. Pracuj wyłącznie
w Cloud na GPT-6 Luna. Jeśli nie masz tego modelu, zatrzymaj pracę.
Nie twórz lokalnych subagentów. Nie zmieniaj modeli ani uprawnień.

Cel — [jedna konkretna zmiana i jej oczekiwany efekt].
Repozytorium — [właściciel/repozytorium].
Baza — [gałąź oraz pełny SHA dostępny w repozytorium].
Dozwolone pliki — [lista]. Poza zakresem — [wyłączenia].
Partia — [unikalna nazwa]. Maksymalnie [N] nowych zadań łącznie.
Współbieżność — jeden aktywny klient CLI, bez automatycznych ponowień.
Środowisko wykonawcze — [identyfikator zapisanego środowiska Cloud].
Klient — [ścieżka do CLI], [jego prywatny CODEX_HOME], [katalog Git
koordynatora]. Użyj istniejącego logowania. Nie odczytuj poświadczeń.
Zezwalam na uruchomienie tych zadań i wysłanie zmian wyłącznie na nowe
gałęzie robocze pod [prefiks/]. Bez zmian na main, scalania, wdrożeń,
publikowania komentarzy, kupowania kredytów i uruchamiania testów.

1. Ustal najmniejszy sensowny podział pracy. Zapisz prywatnie listę
   zadań, ich zależności, dozwolone pliki i oddzielne gałęzie.
   Nie uruchamiaj próbnych zadań. Przed wysyłką wyklucz istniejącą
   gałąź o tej nazwie i sprawdź, czy push nie uruchomi testów ani wdrożeń.
2. Dla każdej gotowej pozycji zapisz zamiar wysłania przed startem.
   Użyj wskazanego pliku Codex CLI w podanym katalogu Git i CODEX_HOME.
   Wywołaj codex exec --cloud --env [ID środowiska] --model gpt-6-luna -
   z treścią zadania na standardowym wejściu. Pomiń oba strumienie
   wyjścia, zachowaj kod zakończenia. Nie używaj nieoficjalnych API.
   Jeśli brakuje dostępu do Cloud lub wymaganej zgody, wstrzymaj starty.
3. Każdemu wykonawcy przekaż wyłącznie jego cel, repozytorium, bazę,
   gałąź, pliki, warunek odbioru i ograniczenia z tego zlecenia.
   Wymagaj jednego nowego commitu bezpośrednio na wskazanej bazie.
   Zabroń dalszej delegacji. Nie przekazuj swojego logowania.
4. Po zamknięciu klienta sprawdź na GitHubie oczekiwaną gałąź,
   commit bazowy i zakres różnic. Nie pobieraj zbiorczo rozmów.
   Przy kodzie 0 i zgodnym wyniku sam przejdź do następnej gotowej pracy.
   Nie pytaj o kolejną zgodę wewnątrz ustalonego zakresu.
5. Przy limicie, utracie połączenia, niepewnym stanie wysyłki, błędzie
   klienta, braku wyniku lub niezgodnym modelu wstrzymaj nowe starty.
   Nie uruchamiaj zamiennika. Podaj, co trzeba rozstrzygnąć.
6. Zakończ po wyczerpaniu listy, budżetu lub osiągnięciu przeszkody.
   Zwróć listę gałęzi, commitów, zmian do przeglądu, blokad i pozostałej
   pracy. Nie pozostawiaj procesu w tle ani harmonogramu.
```

`N` ogranicza liczbę prób wysłania w całej partii. Koszt zależy również od długości i złożoności zadań. Ustal osobno, ile puli planu lub kredytów możesz wykorzystać. Przykładowo przy dwóch niezależnych poprawkach i jednym kliencie wpisujesz `N = 2`. Każda poprawka otrzymuje własne zadanie Cloud bez ręcznego otwierania drugiej rozmowy.

## 3. Jak koordynator przekazuje pojedynczą pracę

Koordynator zapisuje polecenie wykonawcy w prywatnym pliku tekstowym. Pierwszy wiersz powinien jednoznacznie wskazywać partię i zadanie. Poniżej przykład dla projektu, w którym użytkownik chce uzupełnić dwa rozdziały instrukcji obsługi CSV.

```text
Partia [nazwa], praca A — uzupełnij instrukcję importu CSV.
Pracuj w tym zadaniu Cloud na GPT-6 Luna. Bez innych agentów, bez
kolejnych zleceń Cloud i bez wykonywania kodu projektu lub testów.
Repozytorium [właściciel/repozytorium], baza [pełny SHA].
Jedyna dozwolona nowa gałąź [prefiks/nazwa/import].
Utwórz ją z podanego commitu. Wolno zmienić tylko docs/import.md.
Przeczytaj definicję domyślnego separatora w kodzie importera.
Wstaw jeden zgodny z nią przykład i wskaż, gdzie użytkownik może
zmienić separator. Nie zgaduj, jeśli brakuje podstaw w repozytorium.
Warunek odbioru — przykład i opis odpowiadają tej wersji importera.
Zapisz zmianę w jednym commicie z podaną bazą jako jedynym rodzicem.
Wyślij wyłącznie tę nową gałąź do wskazanego repozytorium. Nie nadpisuj
istniejącej gałęzi, nie scalaj, nie otwieraj PR i nie wdrażaj.
Przy braku uprawnień, konflikcie zasad, niepewnej bazie, istniejącej
gałęzi albo ryzyku wywołania testów lub wdrożenia zatrzymaj pracę.
```

Podstaw pełne ścieżki do zaufanego katalogu Git (`LUNA_CONTROL_DIR`), katalogu zalogowanego klienta (`LUNA_CLI_HOME`), pliku wykonywalnego (`LUNA_BIN`) i prywatnego pliku z opisem (`KARTA`). `LUNA_ENV` oznacza identyfikator opublikowanego środowiska wykonawcy. Nie podstawiaj identyfikatora bieżącej rozmowy, maszyny ani wersji konfiguracji. Dla każdej nowej pracy koordynator wykonuje jedno takie wywołanie na swojej maszynie Cloud.

```sh
(
  umask 077
  cd -- "${LUNA_CONTROL_DIR:?}" || exit 78
  CODEX_HOME="${LUNA_CLI_HOME:?}" \
    "${LUNA_BIN:?}" exec --cloud --env "${LUNA_ENV:?}" \
    --model gpt-6-luna - < "${KARTA:?}" > /dev/null 2>&1
)
```

Wartości mają pochodzić od właściciela. Nie składaj komendy powłoki z tekstu zadania. Końcowy `-` przekazuje treść przez standardowe wejście. `--env` wybiera konfigurację Cloud. Repozytorium, punkt startu i gałąź są częścią polecenia wykonawcy. Sam parametr środowiska nie wymusza ich przestrzegania. Ogranicz uprawnienia GitHuba i chroń główną gałąź niezależnie od treści polecenia.

Ten przykład celowo pomija oba strumienie wyjścia klienta. Koordynator zachowuje kod zakończenia i sprawdza uzgodniony wynik na GitHubie. Nie tworzy archiwum odpowiedzi. Kosztem jest brak szczegółowego komunikatu o błędzie i identyfikatora wątku w rejestrze. W razie problemu właściciel odszukuje konkretną rozmowę w Cloud po czasie i oznaczeniu pracy. Nie zakładaj, że sam kod `0` dowodzi zakończenia zmiany lub użycia danego modelu.

## 4. Jak prowadzić kolejkę

Przykładowy podział po zgodzie na obie zmiany z tej samej bazy.

| Praca | Zmiana | Gałąź pod wspólnym prefiksem | Warunek rozpoczęcia |
| --- | --- | --- | --- |
| A | Przykład importu w `docs/import.md` | `nazwa/import` | Baza i zakres potwierdzone |
| B | Przykład eksportu w `docs/export.md` | `nazwa/eksport` | Niezależna od A, w trybie szeregowym czeka na zwolnienie klienta |
| Odbiór | Porównanie przykładów z kodem i przegląd obu różnic | Bez nowej gałęzi | Wykonuje sam koordynator po A i B |

Jeżeli dalsza praca potrzebuje zmian z A i B, wpisz zależność do planu. Poczekaj na zaakceptowaną wspólną bazę z obydwiema zmianami. Dwie gotowe gałęzie nie tworzą automatycznie takiej bazy. Uzgodniony zakres nie obejmuje scalania.

1. **Zarezerwuj zadanie.** Tylko koordynator zapisuje rejestr. Przed wywołaniem CLI utrwal jednocześnie numer partii i pracy, bazę, gałąź, dozwolone pliki, czas, stan `wysyłanie` i wykorzystanie jednej pozycji z `N`. Jeżeli ten klucz już istnieje, nie zlecaj go powtórnie.
2. **Poczekaj na koniec procesu.** Zostaw klienta pod nadzorem koordynatora. Przy niezerowym kodzie, przerwaniu lub utracie kontaktu oznacz pracę jako `do wyjaśnienia` i wstrzymaj kolejne wysyłki. Sam brak gałęzi nie oznacza, że zadanie nie ruszyło.
3. **Odbierz wynik.** Po kodzie `0` odczytaj z GitHuba ustaloną gałąź i jej końcowy SHA. Sprawdź rodzica commitu, pełną listę zmienionych ścieżek i treść różnic względem bazy. Nie uruchamiaj kodu z gałęzi. Zapisz SHA i stan `do przeglądu`, jeśli wynik spełnia warunki. Przy braku wyniku lub rozbieżności wstrzymaj partię.
4. **Przejdź do następnej gotowej pracy.** Kontynuuj, dopóki są wolne miejsca, pozostał budżet i nie ma blokady. Po wyczerpaniu listy oddaj użytkownikowi linki do zmian oraz opis tego, czego nie zweryfikowano. Odbiór bez testów pozostaje przeglądem treści.
5. **Po przerwaniu najpierw ustal stan.** Porównaj rejestr, konkretne zlecenie w Cloud i gałąź. Przy niejasności zostaw blokadę. Jeśli potrzeba nowej próby, właściciel decyduje o jej zakresie i budżecie. Nie odzyskuj pracy przez ponowne wysłanie całej partii.

[Zapisany stan maszyny Cloud](https://learn.chatgpt.com/docs/environments/cloud-environments#vm-specifications) jest domyślnie możliwy do odzyskania przez maksymalnie siedem dni od rozpoczęcia ostatniej tury lub wznowienia pracy. To osobna kwestia od ważności sesji ChatGPT. Zapisz prywatne podsumowanie przydziałów w miejscu, które przetrwa utratę rozmowy, jeśli planujesz do nich wrócić. Nie dołączaj danych logowania.

## 5. Kiedy można rozdzielać prace równolegle

**Domyślna decyzja dla jednego zalogowanego profilu to jeden aktywny proces wykonawczy CLI.** Rozmowa koordynatora i zdalne zadanie mogą być aktywne równocześnie. Klient `exec --cloud` czeka do końca tury. Dopisanie `&` pozostawia działający proces i nie zwalnia dostępu do pliku logowania.

Przy potrzebie kilku wykonawców równocześnie ustal z OpenAI, czy Twój plan i sposób uwierzytelnienia wspierają kilka niezależnych klientów dla jednego właściciela. [Gotowe pytanie do pomocy OpenAI](../reports/2026-12-22/12-koordynator-cloud-cli.md#pytanie-do-openai) opisuje ten przypadek. To zalecenie projektowe. Nie znaleźliśmy umownego wymogu uzyskania zgody na każdą równoległą rozmowę.

**Wariant warunkowy.** Jeżeli potwierdzono taki sposób pracy, przygotuj tylko obsługiwane, niezależnie uwierzytelnione klienty na zaufanym stanowisku sterującym w Cloud. Każdy ma prywatny katalog `CODEX_HOME`, własny stan logowania i obsługuje jedną pracę naraz. Nie kopiuj pliku `auth.json`, nie współdziel go przez dowiązania i nie twórz dodatkowych kont. Zmiana nazwy profilu nie izoluje poświadczeń. Jeżeli OpenAI wskaże inny mechanizm, zastosuj go zgodnie z dokumentacją.

W tym wariancie w poleceniu z sekcji 2 podaj ścieżki klientów i ich osobne katalogi zamiast danych pojedynczego klienta. Zastąp wiersz o współbieżności poniższym fragmentem.

```text
Współbieżność — maksymalnie [K] wykonawców z potwierdzonymi,
niezależnymi klientami [lista oznaczeń klientów, bez sekretów].
Zachowaj jeden wspólny budżet N i jeden rejestr. Przydzielaj gotowe,
rozłączne prace wyłącznie wolnym klientom. Nie czekaj na zakończenie
wszystkich, jeśli jeden klient zakończył pracę i wynik przeszedł odbiór.
Przy pierwszej blokadzie, odmowie lub niepewnym stanie wstrzymaj nowe
starty w całej partii. Ustal stan już wysłanych zadań.
Nie przenoś zleceń między klientami po odmowie. Bez ponowień.
```

W każdej chwili możesz wysłać najwyżej tyle prac, ile wynosi najmniejsza z czterech liczb — liczba gotowych prac, liczba wolnych zatwierdzonych klientów, pozostałe miejsca do `K` oraz niewykorzystane pozycje z `N`. Wspólny limit planu może zatrzymać pracę wcześniej. Gdy nie masz potwierdzonego rozwiązania dla wielu klientów, pozostań przy `K = 1`.

[Praca w osobnych rozmowach Cloud](praca-w-codex-cloud.md) · [Źródła i ograniczenia projektu](../reports/2026-12-22/12-koordynator-cloud-cli.md)
