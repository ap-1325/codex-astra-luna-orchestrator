# Osobne zadania w Codex Cloud, dostęp i warunki korzystania

**22 grudnia 2026** · Codex CLI `0.172.0-alpha.2` i `0.179.0` · Logowanie przez ChatGPT

**Dwa niezależne zadania udało się uruchomić w Codex Cloud bez wynajmowania serwera u innego dostawcy.** Klient wysłał dwa zlecenia. Codex odpowiadał za środowiska wykonawcze. Nie wykazaliśmy automatycznego tworzenia nowych maszyn po zapełnieniu miejsc dla subagentów.

**Dalszy test.** W [osobnej próbie delegowania](05-limit-agentow.md) zadanie z `codex exec --cloud` zgłosiło brak narzędzia do uruchamiania subagentów. Planując liczbę wykonawców, sprawdź dostępność narzędzia w danym rodzaju sesji.

**Aktualizacja.** Po osobnym zalogowaniu CLI w Cloud udało się zlecić [pracę koordynatora i trzech subagentów na drugiej maszynie Cloud](08-cztery-luny-na-drugiej-maszynie-cloud.md). Komputer użytkownika nie uczestniczył w wykonaniu tej próby.

## Gdzie wykonywana jest praca

| Sposób pracy | Gdzie trafiają polecenia i pliki | Praktyczne znaczenie |
| --- | --- | --- |
| Subagenci w badanej rozmowie | Do wspólnego katalogu na maszynie rozmowy | Współdzielą zasoby i mogą edytować ten sam plik. |
| Lokalny klient Codex z lokalną powłoką | Na komputer uruchamiający powłokę | Lokalne testy i kompilacje obciążają ten komputer. |
| Osobne wywołania `codex exec --cloud` | Każde zadanie ma własny obszar pracy w Cloud | Komputer wysyłający zlecenia obsługuje klienta i odbiera wyniki. [Pomiar](04-test-gpt-6-luna.md) obejmuje również ten koszt. |
| Osobne sesje Agents API z `environment.type = openai_hosted` | Każda sesja ma oddzielny obszar pracy. Jej subagenci dzielą system plików. | To osobna usługa z rozliczeniem API i kontenera. Nie używaliśmy jej w próbie. |

[Dokumentacja środowisk](https://learn.chatgpt.com/docs/environments/cloud-environments#vm-specifications) opisuje maszynę wirtualną dla każdego zadania. Zapisaną konfigurację środowiska można wykorzystać ponownie. Zmiany w katalogu jednego zadania nie przenoszą się samoczynnie do pozostałych.

Według [Centrum pomocy](https://help.openai.com/en/articles/11369540-using-codex-with-your-chatgpt-plan) przyjęte zadania Cloud mogą kontynuować pracę po uśpieniu komputera. W tej próbie klient działał do końca. Jeśli komputer ma później wysyłać kolejne pozycje z lokalnej kolejki, proces zarządzający tą kolejką musi wtedy działać.

## Co się udało, a gdzie wystąpił błąd

| Klient i kontekst | Wynik | Znaczenie |
| --- | --- | --- |
| `0.172.0-alpha.2`, sprawdzenie listy Cloud | `codex cloud list` zwróciło HTTP 401 również po wskazaniu środowiska. | Klient zgłaszał logowanie ChatGPT. Nie potwierdzono dostępu do listy ani utworzenia zadania. |
| `0.179.0`, klient w powłoce środowiska Cloud | Obie próby `codex exec --cloud` zakończyły się komunikatem `missing ChatGPT account ID`. | [Kod klienta](https://github.com/openai/codex/blob/rust-v0.179.0/codex-rs/cloud-config/src/bundle_loader.rs#L277-L290) wymaga identyfikatora konta w tym miejscu. Próby zakończyły się przed utworzeniem wątków. |
| `0.179.0`, oddzielny klient z działającym logowaniem ChatGPT | Dwa różne wątki zakończyły pracę. W obu `/status` pokazało GPT-6 Luna. | Potwierdzono możliwość zlecenia dwóch zadań z tego klienta. [Raport z pomiaru](04-test-gpt-6-luna.md) zawiera czasy i ograniczenia dowodu. |

Zmieniły się zarówno wersja, jak i kontekst logowania. Nie przypisujemy powodzenia samej aktualizacji. Z próby nie wynika też, że działająca sesja Cloud może bez skonfigurowanego klienta zlecać kolejne zadania Cloud.

## Czy po wznowieniu trzeba ponownie zalogować CLI?

**W sprawdzonej sesji logowanie przetrwało wznowienie.** Po uruchomieniu maszyny zlecającej `codex login status` w osobnym profilu potwierdził zalogowanie przez ChatGPT. Ten sam profil pozwolił utworzyć [trzy nowe wątki Cloud](09-trzy-maszyny-codex-cloud.md) bez ponownego logowania. Pliki profilu pozostały na maszynie zlecającej poza repozytorium.

- [Stan maszyny Cloud](https://learn.chatgpt.com/docs/environments/cloud-environments#vm-specifications) jest domyślnie możliwy do odzyskania przez **maksymalnie 7 dni od ostatniego rozpoczęcia tury lub wznowienia zadania**. To okres odzyskiwania stanu. Nie określa ważności logowania.
- [Istniejące zadanie](https://learn.chatgpt.com/docs/environments/cloud-environments#reuse-and-update-saved-state) kontynuuje pracę z własnymi zapisanymi plikami. Nowe zadanie ma własny stan początkowy. Nie należy zakładać, że znajdzie w nim profil utworzony w innym zadaniu.
- [Codex CLI](https://learn.chatgpt.com/docs/auth?surface=cli#login-caching) przechowuje dane logowania i odświeża tokeny podczas używania. Po utracie profilu, wylogowaniu, cofnięciu uprawnień lub nieudanym odświeżeniu może być potrzebne kolejne logowanie. Nie ma gwarancji stałego dostępu po jednej autoryzacji.

Po przerwie sprawdź stan w tym samym profilu. Przy braku dostępu użyj oficjalnej metody logowania. [Dane uwierzytelniające](https://learn.chatgpt.com/docs/auth?surface=cli#credential-storage) przechowuj prywatnie, poza kodem, raportami i współdzielonymi obrazami środowiska. Nie wysyłaj ich do maszyn wykonujących zadania ani do czatu.

## Jak sprawdzić klienta

```sh
codex --version
codex login status
codex exec --help
```

[Wydanie 0.175.0](https://github.com/openai/codex/releases/tag/rust-v0.175.0) wprowadziło `codex exec --cloud` i usunęło starsze `codex cloud exec`. W wersji [0.179.0](https://github.com/openai/codex/releases/tag/rust-v0.179.0) można [wskazać zapisane środowisko](https://github.com/openai/codex/blob/rust-v0.179.0/codex-rs/exec/src/remote.rs#L122-L148) przez `--env`. W badanej próbie użyto pustych katalogów i pominięto tę opcję.

Przy błędzie uwierzytelnienia sprawdź konto w oficjalnym kliencie i dostęp do Cloud w obszarze roboczym. Przy przerwanym połączeniu najpierw sprawdź historię. Powtórzenie przyjętego zlecenia może podwoić zużycie.

## Koszty i warunki korzystania

- **Obsługiwany sposób pracy.** OpenAI opisuje [tryb skryptowy Codex](https://learn.chatgpt.com/docs/non-interactive-mode). Dwa własne zadania programistyczne wysłane oficjalnym klientem mają udokumentowaną ścieżkę wykonania. Sam sukces techniczny nie rozstrzyga zgodności każdego sposobu automatyzacji z umową.
- **Konto indywidualne.** [Warunki użytkowania w Europie](https://openai.com/pl-PL/policies/eu-terms-of-use/) zabraniają m.in. udostępniania konta, obchodzenia limitów oraz automatycznego lub programowego wydobywania danych lub wyników. Przy projektowaniu systemu do masowego zbierania odpowiedzi trzeba odrębnie ocenić jego cel i sposób działania.
- **Nadzór i konta organizacji.** [Warunki usług, pkt 14](https://openai.com/policies/service-terms/) opisują odpowiedzialność za działania agentów i odpowiedni nadzór. W przypadku organizacji znaczenie ma jej umowa i polityka administratora. [OpenAI Services Agreement, pkt 3.3](https://openai.com/policies/services-agreement/) zakazuje omijania limitów użycia.
- **Rozliczenie.** W dniu badania [Centrum pomocy](https://help.openai.com/en/articles/11369540-using-codex-with-your-chatgpt-plan) opisywało standardowe środowiska Cloud bez osobnej opłaty za VM w chwili wprowadzenia usługi. Praca modeli obciąża limity, kredyty lub rozliczenie konta. Przed większą próbą sprawdź [cennik i aktualne limity](https://learn.chatgpt.com/docs/pricing).
- **Stała integracja.** [Zalecenia do CI/CD](https://learn.chatgpt.com/docs/auth/ci-cd-auth) wskazują klucz API jako standardowy wybór dla automatyzacji i opisują szczególne warunki dla uwierzytelnienia ChatGPT na zaufanym wykonawcy. Nie publikuj plików uwierzytelnienia. [Środowiska hostowane przez OpenAI](https://developers.openai.com/api/docs/guides/agents-api/environments/openai-hosted) i [delegowanie w Agents API](https://developers.openai.com/api/docs/guides/agents-api/multi-agent) mają własne zasady rozliczeń.

To podsumowanie techniczne warunków dostępnych w dniu badania. Ocenę konkretnego wdrożenia trzeba odnieść do obowiązującej umowy i zasad organizacji.

**Nowsza analiza.** [Warunki OpenAI po próbie 64 maszyn](11-warunki-codex-cloud.md) omawiają oddzielnie używanie trybu skryptowego, programowy odczyt wyników, ograniczenia profilu CLI oraz warunki dla kont indywidualnych i organizacji.

## Zalecenie dla większej liczby zadań

Zacznij od dwóch niezależnych zleceń, bo taki zakres sprawdzono. Przydziel osobne gałęzie lub zakresy plików, ustal budżet, sprawdzaj zakończenie każdego zlecenia i wstrzymaj kolejkę po odmowie dostępu lub osiągnięciu limitu. Integrację wyników powierz jednemu koordynatorowi. To propozycja organizacji pracy. Badana wersja [Astra Luna Orchestrator](02-audyt-orchestratora.md) nie implementuje takiej kolejki.

[Wróć do indeksu raportów](../README.md)
