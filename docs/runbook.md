# Runbook

Linux x86_64, Python 3.12. Uruchom python run.py; launcher tworzy .venv i instaluje przypięte zależności bez sudo. Użyj lokalnej przeglądarki na 127.0.0.1:8080. Zakończ serwer Ctrl+C. Nie używaj tuneli, proxy publicznego ani hosta 0.0.0.0.

Przed automatyczną segmentacją sprawdź licencję i lokalną instalację FreeSurfer oraz dostępność mri_synthseg w PATH. Dla DICOM zainstaluj dcm2niix. Wybierz katalog jednej serii; wiele wyników konwersji powoduje odrzucenie. Dane wejściowe nie są zmieniane. Maskę spoza MRI wolno resamplować tylko po potwierdzeniu wspólnego układu fizycznego; resampling nie jest rejestracją.

Testy: po uruchomieniu środowiska .venv/bin/python -m unittest discover -s tests -p test_neurobrain_runtime.py -v. Status NOT_RUN do czasu rzeczywistego wykonania na HEAD. Brak FreeSurfer oznacza brak automatycznej segmentacji, nie zastępuj jej danymi fikcyjnymi. Błędy wejścia są raportowane w UI; nie kopiuj ścieżek i danych do Issues. Po awarii procesu sprawdź własne katalogi tymczasowe neurobrain-* i usuń je dopiero po upewnieniu się, że nie należą do aktywnego zadania. Nie usuwaj danych źródłowych.

Rollback: zamknij serwer i wróć do poprzedniego zatwierdzonego commitu; .venv można odtworzyć z manifestu po zabezpieczeniu danych. Brak publikacji i automatycznego wydania.

Wejście: bezwzględna ścieżka pod katalogiem domowym lub pod jawnym NEUROBRAIN_DATA_ROOT; nie wskazuj całego katalogu głównego danych. Limity prototypu: 512 na oś, 256³ wokseli, 256 etykiet, 1 mln wielokątów sceny; złożone powierzchnie mogą zostać odrzucone. QC pokazuje wyniki silnika bez progów akceptacji. Anuluj zatrzymuje lokalny proces narzędzia lub kończy etap obliczeniowy kooperacyjnie. Wyczyść sesję usuwa stan aplikacji, nie pliki źródłowe. Do czasu testu origin/WebSocket i izolacji używaj tylko danych syntetycznych lub legalnych nieidentyfikowalnych danych. 

Katalog DICOM: maksymalnie 20 000 wpisów i 4 GiB plików; bez dowiązań w drzewie i plików specjalnych. Nie modyfikuj katalogu podczas konwersji. Smoke Chromium (wyłącznie izolowane środowisko testowe): zainstaluj requirements-ci.txt, uruchom python -m playwright install chromium i python tests/browser_smoke.py. Test tworzy fantom w tmp, uruchamia rzeczywisty serwer i przeglądarkę, sprawdza MPR/VTK i czyszczenie, bez zapisu screenshotów i artefaktów.

Parcelacja: opcja --parc wymaga kompatybilnego SynthSeg 2 (FreeSurfer >=7.3.2; https://surfer.nmr.mgh.harvard.edu/fswiki/SynthSeg). Aplikacja odrzuci wynik bez rozpoznanych ID aparc, jeśli żądano parcelacji. Zaznacz aseg/aparc wyłącznie dla zgodnej maski. Hierarchia umożliwia przełączanie grup i izolowanie regionów; pole wyszukiwania filtruje listę, nie zmienia widoczności geometrii. Nazwy i przypisania wymagają niezależnej kontroli neuroanatomicznej.
