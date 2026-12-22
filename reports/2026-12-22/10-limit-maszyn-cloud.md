# Ile maszyn może działać jednocześnie w Codex Cloud?

**22 grudnia 2026** · Codex CLI 0.179.0 · GPT-6 Luna · Jeden agent na maszynę

**Potwierdziliśmy 64 różne maszyny wykonawcze z jednoczesnymi pomiarami przez 83,735 s.** Próby zakończyliśmy na prośbę użytkownika po osiągnięciu tej liczby. Usługa nie zgłosiła limitu równoczesnych maszyn. Górna granica pozostaje nieznana. Maszyna zlecająca w OpenAI Cloud pozostaje poza wynikiem.

![Liczba jednoczesnych pomiarów i tur w próbie 64 maszyn oraz wyniki czterech serii](limit-maszyn-cloud.svg)

[Pełny wykres](limit-maszyn-cloud.svg) · [Dane liczbowe](pomiary-limitu-maszyn.json) · [Weryfikacja offline](sprawdz-limit-maszyn.py) · [Warunki korzystania i zalecenie dla projektu](11-warunki-codex-cloud.md)

## Co sprawdziliśmy

Pytanie dotyczyło liczby środowisk, w których w tym samym czasie działa polecenie. W każdym zadaniu był tylko jeden agent. Nie uruchamialiśmy subagentów. [Wcześniejszy wynik dziewięciu maszyn](06-maszyny-codex-cloud.md) pochodził z próby dziesięciu wątków. [Próba trzech zespołów](09-trzy-maszyny-codex-cloud.md) dotyczyła innego układu. Wyniku 64 nie można mnożyć przez cztery.

| Wątki w serii | Nowe | Wznowione | Poprawne pomiary | Szczyt maszyn | Wspólny czas pomiarów | Wspólny czas tur z pomiarem |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 12 | 12 | 0 | 12/12 | 12 | 29,862 s | 41,389 s |
| 24 | 12 | 12 | 24/24 | 24 | 59,327 s | 69,293 s |
| 40 | 16 | 24 | 40/40 | 40 | 66,055 s | 75,459 s |
| 64 | 24 | 40 | 64/64 po jednej poprawce | 64 | **83,735 s** | 91,450 s |

W czterech seriach na **64 wątki** przypadło **141 tur**. Poprawne pomiary otrzymaliśmy w 140 turach. Przy 76 wznowieniach między seriami zgadzały się zarówno wątki, jak i znaczniki rozruchu. To obserwacja z krótkiego badania. Nie zakładamy, że maszyna zawsze przetrwa wznowienie.

### Dlaczego potrzebna była jedna poprawka

W ostatniej serii agent D12 zgłosił, że uważa się za inny model i zakończył turę bez uruchomienia polecenia. Klient w tym wątku pokazał w `/status` dokładnie `gpt-6-luna`. Po przekazaniu tej informacji ponowna tura w tym samym wątku zwróciła poprawny wynik. Pierwsze 63 pomiary miały wspólne 89,207 s. Po dołączeniu odczytu D12 wspólny czas wszystkich 64 wyniósł **83,735 s**, od 10:57:34,141 do 10:58:57,876 UTC.

D12 liczy się raz. Dane są w wierszu D12, a szczegóły jego pierwszej tury w `recheck.first_attempt`. W tabeli i na wykresie uwzględniamy tury z pomiarem. Odróżniamy odmowę samego agenta od odrzucenia kolejnego zadania przez usługę.

## Jak mierzyliśmy

1. Na maszynie zlecającej działał oficjalny klient z logowaniem ChatGPT. Nowe wątki uruchamiano z `--cloud --model gpt-6-luna`. [Wznowienie korzysta z ustawień wątku](https://github.com/openai/codex/blob/rust-v0.179.0/codex-rs/exec/src/remote.rs#L246-L273). Sprawdzenia historii potwierdziły ustawienie modelu w każdym wątku i obie granice czasowe każdego z 140 poprawnych pomiarów. Klient potwierdza nazwę modelu w wątku. Nie mamy dostępu do wewnętrznych zapisów obsługi zapytań przez OpenAI.
2. Zlecenia wysyłano w odstępach około 1,3 s w pierwszej serii i 1,2 s w kolejnych. Każda maszyna odczytała przydział procesora i pamięci, utworzyła jednorazowy znacznik rozruchu i zmierzyła czas krótkiego oczekiwania. Kolejne serie używały 65, 100, 100 i 135 s, a poprawka 95 s. Zmienna długość oczekiwania wyklucza interpretowanie różnic w tabeli jako wzrostu szybkości.
3. W żadnej serii znaczniki rozruchu nie powtórzyły się w obrębie grupy. Żaden nie zgadzał się ze znacznikiem maszyny zlecającej. Wszystkie odczyty dały `cpu.max = 400000 100000` oraz `memory.max = 17179869184`, czyli **4 vCPU i 16 GiB RAM na maszynę**. Suma limitów 64 środowisk to **256 vCPU i 1024 GiB (1 TiB) RAM**. Każde zadanie miało własny przydział. Test nie mierzył dostępności pełnej mocy w obciążeniu ciągłym.
4. Otwarcie tury i jej zakończenie obserwowano w zdarzeniach klienta. [Klient Cloud w tej wersji](https://github.com/openai/codex/blob/rust-v0.179.0/codex-rs/app-server-client/src/cloud_backend/events.rs#L156-L186) pomija surowe zdarzenia wykonania poleceń. Czasy z maszyn i parametry pochodzą z odpowiedzi agentów. Ponowne otwarcie historii potwierdza treść odpowiedzi. Nie stanowi niezależnego pomiaru infrastruktury.
5. Przyjęliśmy zgodność zegarów UTC. Jeśli początek to `a`, koniec to `b`, a czas monotoniczny to `d`, użyliśmy przedziału od `max(a, b − d) + 1 ms` do `min(b, a + d) − 1 ms`. Zawężenie uwzględnia odstęp między odczytami i rozdzielczość zegara. Nie usuwa możliwej różnicy zegarów między maszynami. W ostatniej serii przed zawężeniem wynik wynosił 83,737 s. Szczyt wyznacza największa grupa pokrywających się przedziałów.

## Co z tego wynika dla projektu

**64 to potwierdzona dolna granica w tym badaniu.** Nie wyznaczyliśmy maksymalnej wielkości grupy, liczby fizycznych serwerów, tempa generowania odpowiedzi ani liczby wydajnych kompilacji równoległych. Polecenia przez większość czasu czekały. Wszystkie serie korzystały z jednej puli użycia. [Dokumentacja środowisk](https://learn.chatgpt.com/docs/environments/cloud-environments#vm-specifications) opisuje zasoby zadania, a [cennik](https://learn.chatgpt.com/docs/pricing#included-usage) wyjaśnia wspólne limity. [Interfejs limitów CLI](https://learn.chatgpt.com/docs/app-server) zwrócił wykorzystanie planu bez pola określającego maksymalną liczbę maszyn.

Nie ustawiamy 64 jako domyślnej wielkości grupy w Astra Luna. Do testów samego sterowania wystarcza odtworzenie zebranych przedziałów. [Osobna analiza warunków OpenAI](11-warunki-codex-cloud.md) opisuje wątpliwości dotyczące programowego zbierania wyników, równoległych klientów korzystających z jednego profilu i powtarzania sztucznego obciążenia.

## Jak sprawdzić wynik bez wysyłania zleceń

W katalogu głównym repozytorium wykonaj polecenie poniżej. Skrypt wymaga tylko standardowej biblioteki Pythona 3.9 lub nowszego. Nie łączy się z siecią i nie odczytuje profilu CLI.

```sh
python3 reports/2026-12-22/sprawdz-limit-maszyn.py
```

Skrypt oblicza szczyty i części wspólne z publicznych danych. Czasy są w mikrosekundach względem początku serii, chyba że nazwa pola podaje inną jednostkę. Identyfikatory, ich skróty, dane konta i surowe logi pominięto. Niezależnie można odtworzyć arytmetykę. Sprawdzenie tożsamości maszyn i modelu odbyło się przed usunięciem danych prywatnych z załącznika.

Raport projektu Astra Luna opracował Codex na podstawie pomiarów zleconych przez użytkownika.

[Indeks raportów](../README.md)
