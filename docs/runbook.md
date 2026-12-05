# Instrukcja operacyjna (runbook)

**Stan: NOT_CONFIGURED.** Ten plik nie opisuje działającego serwisu ani dostępu do hosta.

## Po pierwszym uruchomieniu aplikacji

Podaj zweryfikowane polecenia instalacji, uruchomienia i zatrzymania **jedynie na posiadanym lub zatwierdzonym środowisku**, identyfikator wersji, porty i logi bez danych wrażliwych. Opisz kryteria zdrowia aplikacji, typowe objawy usterek, diagnostykę tylko do odczytu, sposób backupu/odtworzenia, rollback, aktualizację zależności i właściciela kontaktu. Jeśli program jest aplikacją lokalną, nie twórz fikcyjnej procedury usługi systemowej.

Przed każdą operacją modyfikującą środowisko sprawdź uprawnienia, właściwy SHA, izolację, możliwe działania uboczne i dostępność zasobów. Nie przerywaj obliczeń innych osób i nie udostępniaj prywatnych logów. Brak środowiska oznacza `NOT_RUN`.

Zobacz [instalację](installation.md), [wdrożenie](architecture/deployment.md), [wydania](releases.md) i [obsługę incydentów](security/incident-response.md).

## Uruchamianie Python

`python run.py` tworzy lokalne `.venv`, instaluje zależności runtime z przypiętych manifestów (jeżeli są zadeklarowane) i przekazuje argumenty aplikacji. Kolejny start nie instaluje ponownie niezmienionych zależności. W szablonie dostosuj `ENTRY` i `REQUIREMENTS` do aplikacji. Python 3.11+, ewentualnie Git i dostęp do źródeł pakietów, pozostają wymaganiami wstępnymi. Przy awarii napraw przyczynę i ponów start; nie instaluj globalnie. Do czystego odtworzenia użyj nowego checkoutu lub odtwórz wyłącznie lokalne `.venv` po zabezpieczeniu danych.


Linux: uruchom `run.sh` dwuklikiem (jeśli menedżer plików wykonuje skrypty) albo `./run.sh` w terminalu. Skrypt ma prawo wykonywania w Git i deleguje do `run.py`; argumenty CLI są przekazywane bez zmian. Jeśli menedżer otwiera tekst, wybierz Uruchom lub uruchom w terminalu.
