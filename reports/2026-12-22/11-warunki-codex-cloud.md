# Czy można równolegle uruchamiać wiele maszyn Codex Cloud?

**Stan na 22 grudnia 2026** · Logowanie przez ChatGPT · Perspektywa użytkownika indywidualnego w Polsce

**Decyzja dla Astra Luna.** Można planować nadzorowaną pracę nad kilkoma niezależnymi zadaniami programistycznymi w ramach dostępnych funkcji i limitów. Nie rekomendujemy wdrażania mechanizmu, który zajmuje kolejne maszyny aż do odmowy albo utrzymuje je w gotowości bez pracy. Przed powtórzeniem większego testu pojemności lub stałym użyciem wielu klientów na jednym profilu warto uzyskać stanowisko OpenAI.

W [zakończonym pomiarze](10-limit-maszyn-cloud.md) 64 środowiska działały jednocześnie przez 83,735 s. **W przejrzanych warunkach nie znaleźliśmy liczbowego limitu równoczesnych maszyn ani gwarancji takiego przydziału.** Samo przyjęcie poleceń przez usługę nie przesądza o zgodności sposobu ich użycia z umową.

**Instrukcja praktyczna.** [Jak zlecać niezależne zadania w Codex Cloud](../../guides/praca-w-codex-cloud.md) opisuje wybór modelu, dostęp do repozytorium, podział plików i odbiór zmian na GitHubie.

**Zlecanie przez koordynatora.** [Analiza klienta CLI](12-koordynator-cloud-cli.md) i [gotowy wzór polecenia](../../guides/koordynator-cloud-cli.md) przedstawiają sposób obsługi zamkniętej kolejki zadań w jednej rozmowie GPT-6 Luna.

## Które dokumenty mają znaczenie

- [Warunki użytkowania w Europie](https://openai.com/pl-PL/policies/eu-terms-of-use/) z 16 stycznia 2026 r. obejmują indywidualne korzystanie z usług m.in. przez mieszkańców EOG. [Warunki szczegółowe](https://openai.com/pl-PL/policies/eu-terms-of-use/#dodatkowe-warunki-dotyczace-konkretnych-uslug) włączają m.in. zasady użytkowania i warunki usług. Dla osób mieszkających poza EOG, Szwajcarią i Wielką Brytanią istnieje [odrębna wersja](https://openai.com/policies/row-terms-of-use/).
- [Warunki świadczenia usług](https://openai.com/pl-PL/policies/service-terms/) z 14 grudnia 2026 r. mają pierwszeństwo przy sprzeczności z umową ogólną. [Punkt 4 o Codex](https://openai.com/pl-PL/policies/service-terms/#codex-i-generowanie-kodu) dotyczy możliwych licencji osób trzecich. [Punkt 14 o funkcjach agentowych](https://openai.com/pl-PL/policies/service-terms/#doty-i-funkcje-agentowe) opisuje odpowiedzialność i nadzór. Żaden z tych punktów nie określa liczby maszyn.
- [Zasady użytkowania](https://openai.com/pl-PL/policies/usage-policies/) obowiązujące od 17 grudnia 2026 r. obejmują wszystkie produkty. [Pomoc dotycząca Codex](https://help.openai.com/en/articles/11369540-using-codex-with-your-chatgpt-plan) wyjaśnia zastosowanie warunków przy logowaniu przez istniejące konto ChatGPT oraz sposób rozliczania zadań Cloud.
- [Informacje o planach Pro](https://help.openai.com/en/articles/9793128-about-chatgpt-pro-tiers) wyraźnie przypominają o zakazie udostępniania poświadczeń, odsprzedaży dostępu i automatycznego wyodrębniania danych. Aktywność w ChatGPT i Codex korzysta ze wspólnej puli. Nowa rozmowa nie odnawia limitu.

## Ocena konkretnego testu

| Obszar | Co wynika ze źródeł | Co to oznacza dla pomiaru |
| --- | --- | --- |
| Równoległość | [Opis Codex](https://openai.com/codex/) przewiduje równoległą pracę wielu agentów. [Dokumentacja Cloud](https://learn.chatgpt.com/docs/environments/cloud-environments#vm-specifications) opisuje zasoby zadania. | Krótkie równoczesne zadania mieszczą się w możliwościach produktu. Brak podanej liczby maksymalnej nie daje nieograniczonego przydziału. |
| Ograniczenia usługi | [Warunki europejskie](https://openai.com/pl-PL/policies/eu-terms-of-use/#korzystanie-z-naszych-uslug) zabraniają zakłócania działania usług, obchodzenia limitów, ograniczeń szybkości i zabezpieczeń. | Zastosowaliśmy jeden profil, jeden model i standardowego klienta. Nie zmienialiśmy limitów, nie rotowaliśmy kont ani adresów i nie ponawialiśmy zleceń po blokadzie limitu. Dodatkową turę zlecono po tym, jak agent błędnie rozpoznał swój model. Brak komunikatu o blokadzie nie dowodzi braku wpływu na usługę. |
| Charakter badania | [Zasady użytkowania](https://openai.com/pl-PL/policies/usage-policies/) w części o trenowaniu i rozwijaniu modeli dopuszczają m.in. tworzenie oprogramowania, ocenę modeli i testy porównawcze w określonych granicach. Zabraniają też niezleconych testów bezpieczeństwa i obchodzenia zabezpieczeń. | Sprawdzaliśmy nakładanie się poleceń we własnych zadaniach. Nie badaliśmy zabezpieczeń ani podatności. Wzmianka o ocenie modeli nie rozstrzyga, czy dozwolone jest szukanie granicy pojemności infrastruktury. Nawet przy bezczynnych procesach maszyny zajmują zasoby. |
| Programowe przetwarzanie wyników | [Warunki europejskie](https://openai.com/pl-PL/policies/eu-terms-of-use/#korzystanie-z-naszych-uslug) zawierają szeroki zakaz automatycznego lub programowego wyodrębniania danych lub Danych Wyjściowych. [Tryb skryptowy Codex](https://learn.chatgpt.com/docs/non-interactive-mode#make-output-machine-readable) wprost dokumentuje odbieranie zdarzeń i odpowiedzi przez `codex exec --json`. | Program zebrał czasy i parametry z odpowiedzi agentów oraz sprawdził historię przez interfejs CLI. Cel był techniczny i ograniczony. Dokumentacja JSON opisuje zastosowanie funkcji. Nie znaleźliśmy wyraźnego wyjątku w umowie dla zbiorczego odczytywania odpowiedzi i historii w takim eksperymencie. To główna niepewność prawna. |
| Konto i dostęp | [Rejestracja i dostęp](https://openai.com/pl-PL/policies/eu-terms-of-use/#rejestracja-i-dostep) oraz [zasady współdzielenia konta](https://help.openai.com/en/articles/10471989-openai-account-sharing-policy) pozwalają jednej osobie korzystać z wielu urządzeń, z zastrzeżeniem limitów. Zabronione jest przekazywanie innym osobom konta i poświadczeń. | Jeden użytkownik zlecał pracę przez jeden profil na maszynie sterującej. Pliku logowania nie przekazywano do środowisk wykonawczych. Użycie wielu maszyn samo w sobie nie jest udostępnieniem konta wielu osobom. |
| Nadzór | [Punkt 14 lit. a–b](https://openai.com/pl-PL/policies/service-terms/#doty-i-funkcje-agentowe) wskazuje na odpowiedzialność użytkownika za działania funkcji agentowych, jasne instrukcje, ograniczenia i nadzór odpowiedni do ryzyka. | Zadania wykonawcze miały jeden odczyt i określony czas oczekiwania. Nie wymagały zmian w projekcie, komunikacji z innymi osobami, zakupów ani kolejnych agentów. Rozszerzenie eksperymentu zakończono na 64 maszynach. |

### Gdzie przebiega granica automatyzacji?

W części „Czego nie wolno robić” [warunki europejskie](https://openai.com/pl-PL/policies/eu-terms-of-use/#korzystanie-z-naszych-uslug) zabraniają użytkownikowi „automatycznie lub za pomocą programu wyodrębniać danych lub Danych Wyjściowych”. W tym zdaniu nie ma minimalnej liczby odpowiedzi ani wymogu dalszej odsprzedaży danych. [Definicja Danych Wyjściowych](https://openai.com/pl-PL/policies/eu-terms-of-use/#tresc) obejmuje odpowiedzi usługi na dane wejściowe.

Praktycznie trzeba rozróżnić obsłużenie wyniku własnego zadania za pomocą udokumentowanego interfejsu JSON, zbiorcze odczytywanie odpowiedzi z wielu rozmów i automatyczne przeglądanie historii przez interfejs tekstowy. Dokumentacja opisuje pierwszy przypadek. Nie znaleźliśmy równie precyzyjnego wyjaśnienia, kiedy pozostałe działania stają się zakazaną ekstrakcją. Samo polecenie `/status` jest udokumentowane. Przy seryjnym odczycie historii zachowalibyśmy szczególną ostrożność.

## Jeden profil CLI i wiele procesów

Wszystkie procesy klienta na maszynie zlecającej wskazywały ten sam prywatny profil. Profil znajdował się poza repozytorium. Klient pozostał zalogowany. Współbieżne używanie tego samego pliku przez wiele procesów rodzi ryzyko konfliktu przy odświeżaniu tokenów.

[Instrukcja CI/CD](https://learn.chatgpt.com/docs/auth/ci-cd-auth#operational-rules-that-matter) mówi wprost, aby nie współdzielić jednego pliku `auth.json` między równoległymi zadaniami ani wieloma maszynami. Opisuje zaawansowany przypadek prywatnych, zaufanych środowisk wykonawczych. Wskazuje również, aby nie stosować tego przepływu w publicznych repozytoriach ani w projektach open source. W naszym teście logowanie nastąpiło na maszynie zlecającej, a pomiary wykonywano poza repozytorium. Nie uruchomiono przepływu CI/CD z repozytorium.

To techniczna instrukcja dla CI/CD. Nie znaleźliśmy w niej umownego zakazu wielu otwartych rozmów Cloud jednej osoby. **Nie przenosilibyśmy jednak układu z wieloma procesami na jednym profilu do stałej automatyzacji.** Do typowych prac w Cloud preferujemy nadzorowane zlecanie niezależnych zadań w oficjalnym interfejsie. W razie automatyzacji trzeba rozdzielić zarządzanie logowaniem od równoległego wykonania zadań.

[Uwierzytelnianie Codex](https://learn.chatgpt.com/docs/auth#openai-authentication) wymaga logowania przez ChatGPT do Codex Cloud. Rekomendacja użycia klucza API w [automatyzacji](https://learn.chatgpt.com/docs/non-interactive-mode#authenticate-in-automation) dotyczy trybów, które obsługują taki klucz. Nie należy zakładać, że klucz zastąpi logowanie do tych samych maszyn Cloud.

## Zasady dla wdrożenia

1. **Przydzielaj rzeczywiste prace.** Utwórz zadanie, gdy ma własny zakres, oczekiwany wynik i osobę odpowiedzialną za przegląd. Zakończ je po wykonaniu pracy. Nie rezerwuj pustych maszyn.
2. **Ustal budżet i obserwuj limity.** Kolejne zadanie nie daje nowej puli. [Zasady rozliczeń](https://learn.chatgpt.com/docs/pricing#included-usage) zależą od planu i mogą się zmienić. Przy odmowie z powodu limitu wstrzymaj kolejne zlecenia. Nie próbuj omijać ograniczeń innym kontem, równoległym klientem ani zmianą uprawnień.
3. **Ogranicz dane.** Do testowania algorytmu rozdzielania pracy używaj [zapisanych przedziałów](pomiary-limitu-maszyn.json) i [lokalnego walidatora](sprawdz-limit-maszyn.py). Chroń profil CLI jak hasło. Nie publikuj plików logowania, surowych historii ani identyfikatorów. Uwzględnij [zasady udostępniania i publikowania](https://openai.com/pl-PL/policies/sharing-publication-policy/).
4. **Przed kolejnym eksperymentem na dużą skalę wyjaśnij zakres z OpenAI.** Konkretne pytania do [pomocy technicznej](https://help.openai.com/en/articles/6614161-how-can-i-contact-support) dotyczą dopuszczalnej liczby jednoczesnych zadań w planie, obsługi wspólnego logowania oraz programowego zbierania czasów i statusów z własnych wątków. Do takiego zapytania nie dołączaj poświadczeń.

Zgodnie z [warunkami europejskimi dotyczącymi zawieszenia](https://openai.com/pl-PL/policies/eu-terms-of-use/#rozwiazanie-i-zawieszenie) OpenAI może m.in. ograniczyć dostęp przy naruszeniu zasad albo ryzyku szkody. Brak ostrzeżenia w badanej serii nie jest zgodą na stałe używanie tej konfiguracji.

## Osobno dla organizacji i API

[OpenAI Services Agreement](https://openai.com/policies/services-agreement/#customer-obligations), w wersji obowiązującej od 1 stycznia 2026 r., obejmuje m.in. API, ChatGPT Business i Enterprise. Punkty 3.1–3.2 dotyczą dostępu i odpowiedzialności. Punkt 3.3 lit. f, h oraz i ogranicza wyodrębnianie danych do sposobów dozwolonych przez usługę i zabrania zakłócania pracy, obchodzenia limitów oraz konfigurowania usługi w celu ich unikania. [Definicja limitów](https://openai.com/policies/services-agreement/#definitions) odsyła do zamówienia i dokumentacji. Organizacja powinna sprawdzić własną umowę i ustawienia administratora. Nie należy przenosić postanowień takiej umowy bezpośrednio na osobisty plan Pro.

Opracowanie techniczne projektu Astra Luna przygotowane przez Codex na podstawie publicznych dokumentów OpenAI. Nie stanowi indywidualnej porady prawnej ani wiążącej interpretacji OpenAI.

[Wyniki 64 maszyn](10-limit-maszyn-cloud.md) · [Wcześniejsza analiza klienta Cloud](03-codex-cloud-i-zasady.md) · [Indeks raportów](../README.md)
