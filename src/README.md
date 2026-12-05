# Kod źródłowy

Wszystkie warianty aplikacji rozwijaj w jednej gałęzi `main`: `src/desktop/`, `src/android/`, `src/web/`. Twórz wyłącznie potrzebne katalogi; współdzielony kod umieszczaj w `src/common/` tylko wtedy, gdy jest potrzebny. Natywny układ projektu umieść wewnątrz katalogu platformy.

## Referencyjny CLI

`desktop/example_cli.py` zapisuje deterministyczny, jawnie syntetyczny rekord w formacie `config/events.schema.json`. Nie odczytuje urządzeń ani nie wykonuje pomiarów.
