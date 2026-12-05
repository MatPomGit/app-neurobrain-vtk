# REPLACE_APP_TITLE

**Rodzaj:** `app-*` (nie `msc-*`) · **Etap:** scaffold · **Status pomiarowy:** NOT_VERIFIED.  
**Autor podstawowy:** Mateusz Pomianek; współautorzy opcjonalnie po potwierdzeniu wkładu.

## Funkcja i odbiorcy

REPLACE: zdefiniuj pojedynczą funkcję aplikacji, odbiorców, środowiska wykonania i granicę odpowiedzialności. Aplikacja nie jest artykułem naukowym.

## Integracja

Interfejsy i formaty danych: [docs/contracts.md](docs/contracts.md). Aparatura: [docs/hardware.md](docs/hardware.md).
Programy badawcze i projekty `msc-*` instalują określone wydanie, nigdy nie kopiują całego źródła.

## Stan

`config/component.json` określa docelową platformę i transport danych; `config/release-gate.json` blokuje wydanie do zakończenia testów.

## Walidacja szkieletu

```bash
python -m pip install -r requirements-ci.txt
python scripts/validate_repository.py --phase scaffold
python -m unittest discover -s tests -v
# Po skonfigurowaniu aplikacji można wykonać smoke test CLI:
python src/desktop/example_cli.py --output outputs/example.synthetic.json
```

Konfiguracja metadanych: `python scripts/init_app.py --help`. Wzorcowe CLI `src/desktop/example_cli.py` emituje wyłącznie zdarzenie syntetyczne; nie jest aplikacją produkcyjną ani adapterem sprzętu.

Rozpocznij od [TEMPLATE_SETUP.md](TEMPLATE_SETUP.md). Strukturę dokumentów oraz automatyczne limity znaków opisuje [standard dokumentacji](docs/documentation.md). Architektura, zagrożenia i ADR pozostają w stanie scaffold do czasu opracowania rzeczywistego projektu. Strona Pages jest opcjonalna i korzysta tylko z odrębnego `site/`; nie jest bazą danych. Jej publikacja wymaga osobnego zatwierdzenia. Zobacz [politykę Pages](docs/pages.md).

## Audyt wzorca i CI

Zobacz [niezależny audyt z 2026-11-19](reviews/2026-11-19-template-audit.md) i plan napraw P0–P2. Repozytoria publiczne mogą korzystać z bezpiecznych GitHub-hosted runners. Podstawowy workflow `.github/workflows/quality.yml` uruchamia walidację i testy, ale nie publikuje pakietów. Kontrolę wydania i ograniczenia dowodowe opisano w [docs/releases.md](docs/releases.md).

## Rozwój

[ROADMAP.md](ROADMAP.md): kryteria M0–M7; zadania: GitHub Issues; wydania: Milestones. Raport: `python scripts/roadmap_progress.py`.

## Uruchamianie Python

`python run.py` tworzy lokalne `.venv`, instaluje zależności runtime z przypiętych manifestów (jeżeli są zadeklarowane) i przekazuje argumenty aplikacji. Kolejny start nie instaluje ponownie niezmienionych zależności. W szablonie dostosuj `ENTRY` i `REQUIREMENTS` do aplikacji. Python 3.11+, ewentualnie Git i dostęp do źródeł pakietów, pozostają wymaganiami wstępnymi. Przy awarii napraw przyczynę i ponów start; nie instaluj globalnie. Do czystego odtworzenia użyj nowego checkoutu lub odtwórz wyłącznie lokalne `.venv` po zabezpieczeniu danych.


Linux: uruchom `run.sh` dwuklikiem (jeśli menedżer plików wykonuje skrypty) albo `./run.sh` w terminalu. Skrypt ma prawo wykonywania w Git i deleguje do `run.py`; argumenty CLI są przekazywane bez zmian. Jeśli menedżer otwiera tekst, wybierz Uruchom lub uruchom w terminalu.
