# Model zagrożeń NeuroBrain VTK

Stan: projekt kontroli i częściowa implementacja; brak niezależnej weryfikacji. Dane MRI, maski i geometria mogą być danymi osobowymi (również geometria twarzy). Nie dodawaj ich do Git, artefaktów CI ani publicznych raportów. Aplikacja dla jednego zaufanego użytkownika lokalnego, bez uwierzytelniania; bind 127.0.0.1, bez reverse proxy. Nie używaj na współdzielonym komputerze bez izolacji konta. Ścieżki w UI dają dostęp do plików czytelnych dla procesu. Brak gwarancji ochrony przed innymi lokalnymi procesami lub złośliwą stroną; konieczny przegląd origin/WebSocket przed pracą z danymi identyfikowalnymi. Aplikacja nie wysyła MRI do API; zależności są instalowane osobno.

Kontrole: ograniczenie liczby wokseli i etykiet; subprocess z listą argumentów, bez shell; timeout, brak surowych logów; prywatny katalog tymczasowy; brak automatycznego pobierania modeli. Kontrola PHI DICOM, defacing, limity RAM/VRAM, obsługa awarii, przegląd licencji i testy sieciowe nadal wymagane. Nie używać klinicznie.

E4: wejście ograniczone do jawnego katalogu danych (domyślnie katalog domowy), bez ścieżek względnych; limity rozmiaru i sceny, anulowanie grupy procesu oraz czyszczenie stanu. To nie jest izolacja systemowa ani autoryzacja WebSocket. Dane identyfikowalne pozostają niedopuszczone do czasu kontroli bezpieczeństwa.

Kontrola drzewa DICOM przed konwersją odrzuca dowiązania, pliki specjalne oraz nadmierny rozmiar i liczbę wpisów. Nie zabezpiecza przed równoczesną podmianą plików przez lokalny proces (TOCTOU); źródło musi pozostawać stabilne i zaufane.

Tryb atlasu: wszystkie trzy ścieżki pod NEUROBRAIN_DATA_ROOT; słownik JSON ograniczony rozmiarem i walidowany. Interpreter z konfiguracji lokalnej, nie z UI. Worker dostaje kopie NIfTI w prywatnym tmp, bez oryginalnych nagłówków i nazw, ograniczenie czasu i anulowanie. Brak trwałego archiwum transformacji, ograniczenie pamięci systemowej i audyt izolacji nadal otwarte.
