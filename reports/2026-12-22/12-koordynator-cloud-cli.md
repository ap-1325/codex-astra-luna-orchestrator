# Czy jeden koordynator może sam zlecać pracę w Codex Cloud przez CLI?

**22 grudnia 2026** · [Codex CLI 0.179.0](https://github.com/openai/codex/releases/tag/rust-v0.179.0) · GPT-6 Luna · Logowanie przez ChatGPT

**Wniosek.** Jeden koordynator w Cloud może za pomocą kolejnych wywołań `codex exec --cloud` tworzyć nowe zadania we wskazanym środowisku. Dla jednego istniejącego logowania plikowego rekomendujemy jedno aktywne wywołanie naraz. Nie znaleźliśmy w tym wydaniu udokumentowanego polecenia, które zleca pracę, potwierdza jej przyjęcie i odłącza klienta przed jej zakończeniem. Wariant z kilkoma niezależnymi klientami wymaga osobnej oceny sposobu logowania i zasad planu.

[Instrukcja z poleceniem dla koordynatora i wzorem zlecenia](../../guides/koordynator-cloud-cli.md) obejmuje podział pracy, budżet, przekazanie zadań, odbiór zmian i przerwanie partii.

## Co sprawdziliśmy

Przejrzeliśmy publiczny kod wydania, instrukcje OpenAI i warunki dla użytkownika indywidualnego w Polsce. Pytanie dotyczy jednej osoby, zaufanego środowiska sterującego w Codex Cloud, rzeczywistej pracy nad prywatnym repozytorium i wyłącznie GPT-6 Luna. To analiza dokumentacji i kodu. Nie uruchamialiśmy klienta, nowych zadań ani testów.

## Co robi klient

| Etap | Zachowanie w wersji 0.179.0 | Konsekwencja dla koordynatora |
| --- | --- | --- |
| Wybór trybu | [Lista dozwolonych poleceń](https://github.com/openai/codex/blob/rust-v0.179.0/codex-rs/cli/src/main.rs#L1130-L1140) obejmuje tryb interaktywny, `agents`, `resume` i `exec`. [Opcje Cloud](https://github.com/openai/codex/blob/rust-v0.179.0/codex-rs/utils/cli/src/cloud_options.rs#L30-L84) ograniczają lokalne ustawienia. | Do pracy z poleceniem przekazanym przez standardowe wejście służy `exec --cloud`. Lokalny `app-server` nie uzyskuje tej funkcji przez dopisanie `--cloud`. |
| Utworzenie pracy | [Wybór środowiska](https://github.com/openai/codex/blob/rust-v0.179.0/codex-rs/exec/src/remote.rs#L122-L148) obsługuje identyfikator zapisanego środowiska. [Wybór modelu](https://github.com/openai/codex/blob/rust-v0.179.0/codex-rs/exec/src/lib.rs#L744-L776) uwzględnia jawne wskazanie w wywołaniu. | Za każdym razem podaj `--env` i `--model gpt-6-luna`. [Nowy wątek](https://github.com/openai/codex/blob/rust-v0.179.0/codex-rs/exec/src/remote.rs#L243-L294) otrzymuje model przy tworzeniu. Przy wznowieniu obowiązują zapisane ustawienia. |
| Wysłanie | [Zdarzenie otwarcia wątku występuje przed rozpoczęciem tury](https://github.com/openai/codex/blob/rust-v0.179.0/codex-rs/exec/src/remote.rs#L295-L350). Przy niektórych błędach klient zaleca sprawdzenie wątku przed ponowieniem. | Nawet po uzyskaniu identyfikatora wątku nie ma jeszcze pewności, że wystartowała praca. Zerwanie połączenia może też nastąpić już po przyjęciu zlecenia. Zablokuj automatyczne ponowienie. |
| Oczekiwanie | Wywołanie przechodzi do `finish_turn`. [Obsługa przerwania](https://github.com/openai/codex/blob/rust-v0.179.0/codex-rs/exec/src/lib.rs#L1618-L1653) może wysłać `turn/interrupt`. [Utrata połączenia lub oczekiwanie na użytkownika](https://github.com/openai/codex/blob/rust-v0.179.0/codex-rs/exec/src/lib.rs#L1798-L1838) mogą zakończyć klienta błędem. | Nie stosuj `Ctrl+C`, zabijania procesu ani zamykania potoku do zwalniania klienta. Gdy potrzebna jest zgoda użytkownika, otwórz właściwe zadanie w Cloud. |
| Odbiór | [Struktury zdarzeń](https://github.com/openai/codex/blob/rust-v0.179.0/codex-rs/exec/src/exec_events.rs#L10-L65) podają m.in. identyfikator wątku i użycie tokenów. `thread.started` i `turn.completed` nie potwierdzają nazwy faktycznie użytego modelu. | Wymuś jawny wybór Luny w zleceniu i wstrzymaj pracę przy rozbieżności. Nie obiecuj dowodu użycia modelu na podstawie kodu wyjścia, samoopisu agenta ani tych dwóch zdarzeń. |

Polecenie [`codex agents --cloud`](https://github.com/openai/codex/blob/rust-v0.179.0/codex-rs/cli/src/main.rs#L1214-L1226) otwiera interaktywny widok sesji. Klient odrzuca polecenie początkowe w tym trybie. Nie znaleźliśmy w nim funkcji przyjmowania listy prac dla wielu maszyn.

[Dokumentacja Cloud](https://learn.chatgpt.com/docs/cloud) przypisuje osobny obszar roboczy każdemu zadaniu. [Specyfikacja środowisk](https://learn.chatgpt.com/docs/environments/cloud-environments#vm-specifications) opisuje maszynę wirtualną dla zadania. To usługa przydziela zasoby. Liczba wywołań CLI, liczba aktywnych maszyn wirtualnych i liczba fizycznych hostów to różne wielkości.

## Gdzie przebiega granica równoległości

W [poprzednim badaniu](10-limit-maszyn-cloud.md) wiele równoległych procesów klienta korzystało z jednego profilu. Wynik 64 jednoczesnych środowisk dotyczy konkretnego pomiaru. Nie pozwala określić ani limitu planu, ani dopuszczalnej skali stałej automatyzacji.

[Instrukcja utrzymywania logowania w CI/CD](https://learn.chatgpt.com/docs/auth/ci-cd-auth#operational-rules-that-matter) przestrzega przed udostępnianiem jednego `auth.json` równoległym zadaniom lub maszynom. Klient sam odświeża zapisane poświadczenia. Instrukcja dotyczy specjalnego przypadku zaufanej, prywatnej infrastruktury. W projekcie przyjmujemy tę samą ostrożność dla koordynatora. **Jedno wywołanie na plik to nasz wybór techniczny. Warunki użytkowania nie podają takiego limitu rozmów Cloud.**

[Zalecenia dla niezależnych zadań wsadowych](https://learn.chatgpt.com/docs/environments/network-file-systems#run-independent-batch-jobs) omawiają oddzielny stan klienta i lokalne bazy danych. Nie określają uprawnień do wielu logowań w danym planie. [Logowanie do Cloud](https://learn.chatgpt.com/docs/auth#openai-authentication) wymaga ChatGPT. Ogólna rekomendacja użycia klucza API w automatyzacji nie potwierdza dostępu do tych samych maszyn Cloud.

## Warunki OpenAI i decyzje projektowe

- **Cel i nadzór.** [Warunki świadczenia usług, pkt 14](https://openai.com/pl-PL/policies/service-terms/#doty-i-funkcje-agentowe) przewidują odpowiedzialność użytkownika, ograniczenia i nadzór odpowiedni do ryzyka. Wybraliśmy jedną ograniczoną partię rzeczywistych zadań. Właściciel określa zakres zapisu i podejmuje decyzję o scaleniu. System nie przydziela pracy samemu sobie w nieskończoność.
- **Limity.** [Warunki europejskie](https://openai.com/pl-PL/policies/eu-terms-of-use/#korzystanie-z-naszych-uslug) zabraniają zakłócania usługi i obchodzenia ograniczeń. Obowiązuje wspólny budżet, zatrzymanie nowych zleceń po odmowie i brak przełączania kont lub klientów w celu ominięcia limitu. [Zasady korzystania z planu](https://help.openai.com/en/articles/11369540-using-codex-with-your-chatgpt-plan) i [rozliczenia](https://learn.chatgpt.com/docs/pricing#included-usage) trzeba odnieść do konkretnego konta.
- **Wyniki.** Te same warunki europejskie szeroko ograniczają programowe wyodrębnianie danych i Danych Wyjściowych. [Tryb nieinteraktywny](https://learn.chatgpt.com/docs/non-interactive-mode#make-output-machine-readable) dokumentuje automatyczną obsługę zdarzeń CLI. Projekt korzysta z kodu zakończenia i przeglądu konkretnych zmian projektu na GitHubie. Pomija zbiorcze pobieranie rozmów i automatyczną obsługę interfejsu tekstowego. To ogranicza zakres przetwarzania. Nie rozstrzyga prawnie każdego przypadku użycia.
- **Dostęp.** [Instrukcja uwierzytelniania](https://learn.chatgpt.com/docs/non-interactive-mode#authenticate-in-automation) wyklucza zastosowanie opisanego tam zaawansowanego przepływu z poświadczeniami ChatGPT do publicznych repozytoriów i projektów open source. Publiczne materiały opisują projekt. Nie zawierają poświadczeń, aktywnego mechanizmu uruchamiania ani dostępu do konta.
- **Zakres wniosku.** Korzystanie z oficjalnego klienta nie przesądza o zgodności każdego sposobu automatyzacji. Nie znaleźliśmy wyraźnej gwarancji dla scenariusza, w którym agent z osobistego planu sam obsługuje wiele równoczesnych klientów Cloud. Zasady dla organizacji mogą wynikać z odrębnej umowy. [Szersza analiza warunków](11-warunki-codex-cloud.md) opisuje różnice.

## Pytanie do OpenAI

Poniższy tekst można przekazać [pomocy OpenAI](https://help.openai.com/en/articles/6614161-how-can-i-contact-support) po uzupełnieniu planu i rzeczywistej potrzeby. Nie dołączaj plików logowania ani identyfikatorów prywatnych zadań.

> Korzystam samodzielnie z planu [plan]. Chcę, aby jedna rozmowa GPT-6 Luna w Codex Cloud przyjmowała ode mnie zamkniętą listę prac nad prywatnym repozytorium i uruchamiała w tym celu oficjalne polecenie `codex exec --cloud --env … --model gpt-6-luna -`. Każde zadanie ma własną gałąź do mojego przeglądu. Koordynator sprawdza kod zakończenia i zmiany w repozytorium, bez zbiorczego pobierania historii rozmów. Po komunikacie o limicie zatrzymuje nowe zlecenia. Czy takie zlecanie z Cloud do Cloud jest obsługiwane w moim planie? Czy mogę mieć do [K] jednoczesnych wykonawców? Jaki oficjalny mechanizm pozwala na równoległe wysyłanie prac bez współdzielenia pliku logowania i jakie obowiązują ograniczenia dotyczące odczytu statusów oraz wyników?

Opracowanie techniczne na podstawie publicznych materiałów OpenAI. Wiążącej interpretacji dla danego konta może udzielić OpenAI.

[Instrukcja użytkowa](../../guides/koordynator-cloud-cli.md) · [Indeks raportów](../README.md)
