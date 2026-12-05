# Analiza i decyzje technologiczne

Wersja 1.0.0 | 2026-12-05 | Przegląd dokumentacji i repozytoriów, bez lokalnych benchmarków.

## Metoda oceny

Priorytety: dopasowanie naukowe (35%), prostota integracji (25%), lokalność i CPU/GPU (15%), dojrzałość/dokumentacja (15%), licencje (10%). Kryteria są jakościowe, bez pozornej precyzji punktowej. Wszystkie narzędzia poniżej mogą działać lokalnie na Linuxie przy odpowiedniej instalacji; narzędzia webowe wymagają przeglądarki, nie chmury. Status aktywności jest oceną jakościową na podstawie dostępnych repozytoriów/dokumentacji, nie audytem częstotliwości commitów. Czasy są orientacyjne i zależą od danych, konfiguracji i sprzętu. Kod, wagi, atlasy, przykładowe dane oraz zależności mają odrębne warunki prawne; licencja kodu nie stanowi automatycznie licencji na wszystkie zasoby.

## Przetwarzanie obrazów

| Narzędzie | Funkcja i ograniczenie dokładności | Dojrzałość / dokumentacja / integracja | Zasoby i czas | Licencja kodu | Decyzja |
|---|---|---|---|---|---|
| [NiBabel](https://nipy.org/nibabel/) | NIfTI, affine, formaty FreeSurfer; nie pełny konwerter DICOM | aktywny, dojrzały, dobre API Python | CPU, IO zwykle sekundy | MIT | tak |
| [pydicom](https://github.com/pydicom/pydicom) | metadane DICOM, walidacja, pseudonimizacja; dekodery zależne od transfer syntax | aktywny, dobre API Python | CPU, IO zależne od serii | MIT | tak, metadane |
| [dcm2niix](https://github.com/rordenlab/dcm2niix) | specjalistyczna konwersja MRI; nierówne odstępy i nietypowe serie wymagają kontroli | dojrzały, rozwijany, CLI | CPU, IO zwykle sekundy–minuty | BSD-2-Clause, zależności osobno | tak |
| [SimpleITK](https://github.com/SimpleITK/SimpleITK) | N4, filtry, rejestracja; LPS, ryzyko niejawnej konwersji | aktywny, rozbudowana dokumentacja, Python | CPU, sekundy–minuty lub dłużej | Apache-2.0 | nie; pokrywa się z ANTsPy/SciPy |
| [ANTsPy](https://github.com/ANTsX/ANTsPy) | SyN, rejestracja, N4; błąd zależy od protokołu, deformacji i template | aktywny, dojrzała podstawa ANTs, API Python | CPU wielowątkowy, minuty–dziesiątki minut, RAM zależny od rozdzielczości | Apache-2.0 | po MVP |
| [SciPy](https://github.com/scipy/scipy) | interpolacja, odległości, filtry, metryki; świadomie używać fizycznej geometrii | aktywny, dojrzały, bogata dokumentacja | CPU, sekundy–minuty | BSD-3-Clause | tak |

## Segmentacja

| Narzędzie | Funkcjonalność i ograniczenia | Dojrzałość / integracja | CPU/GPU i czas | Licencja | Decyzja |
|---|---|---|---|---|---|
| [FreeSurfer](https://surfer.nmr.mgh.harvard.edu/fswiki/Home) | kompleksowa anatomia, DK/Destrieux, powierzchnie korowe; wymagania jakości T1, koszt obliczeń | wieloletnia walidacja, aktywna dokumentacja, CLI | pełny recon-all zwykle wiele godzin, CPU; mri_synthseg osobno | [własna licencja](https://surfer.nmr.mgh.harvard.edu/fswiki/License), klucz; nie zakładać swobodnej redystrybucji | dystrybucja SynthSeg, nie recon-all |
| [SynthSeg](https://surfer.nmr.mgh.harvard.edu/fswiki/SynthSeg) | odporna na kontrast i rozdzielczość segmentacja całego mózgu; `--parc`, `--qc`, `--vol`, `--robust`; ograniczona ontologia, niedoskonałość przy patologii | recenzowane badania; CLI w utrzymywanej dystrybucji, osobny upstream ma starsze zależności TensorFlow | CPU/GPU; dokumentacja podaje ok. 2 min CPU i 6 s GPU dla podstawowego modelu, nie gwarancja dla robust/parc ani całego pipeline | [upstream Apache-2.0](https://github.com/BBillot/SynthSeg); sprawdzić wagi i dystrybucję FS | główny |
| [FastSurfer](https://deep-mi.org/FastSurfer/stable/) | T1, 95 klas wg DKT i podkorowe; moduły powierzchniowe; zależność od domeny i jakości T1 | aktywne wydania, dobre instrukcje, PyTorch/CLI | GPU poniżej minuty dla podstawowego modelu w opisanym benchmarku, CPU ok. 20 min wg opisu Helmholtz; powierzchnie dłużej | Apache-2.0, licencja FreeSurfer dla surface i wybranych funkcji, sprawdzić checkpointy | jedyny wariant zastępczy |
| [FSL](https://fsl.fmrib.ox.ac.uk/fsl/docs/) | FAST tkanki, FIRST wybrane podkorowe, FLIRT/FNIRT; brak jednolitej pełnej parcelacji w jednym kroku | dojrzały, bogata dokumentacja, CLI | CPU, minuty–godziny zależnie od modułu; GPU nie jest ogólnym backendem | [głównie niekomercyjna](https://fsl.fmrib.ox.ac.uk/fsl/docs/license.html) | nie |
| [MONAI](https://github.com/Project-MONAI/MONAI) | framework treningu i inferencji medycznej, dokładność zależy od checkpointu i danych; nie gotowy atlas całego mózgu | aktywny, szeroka dokumentacja, Python/PyTorch | CPU/GPU, czas zależny od modelu | Apache-2.0; bundle osobno | nie |
| [nnU-Net](https://github.com/MIC-DKFZ/nnUNet) | samokonfigurująca segmentacja nadzorowana; wymaga odpowiednich wag lub treningu | aktywny, duża literatura, CLI/Python | GPU preferowane, CPU inferencja zależna od modelu; trening kosztowny | Apache-2.0, wagi osobno | nie |

### Porównanie klas metod

Klasyczne thresholding/Otsu, GMM/EM, MRF i morfologia pozwalają rozdzielić część klas tkankowych, ale intensywność nie definiuje jednoznacznie jąder i zakrętów. Przydatne do QC i masek syntetycznych, nie jako pełny silnik. Rejestracja atlasowa przenosi regiony populacyjne do indywidualnej anatomii; błąd wynika z doboru template, deformacji i rozbieżności ontologii. Multi-atlas zmniejsza zależność od pojedynczego atlasu, lecz zwiększa koszt i wymogi licencji. Głębokie modele są szybsze, ale predykcja zależy od danych treningowych, kontrastu, populacji i jakości wejścia. SynthSeg ogranicza część problemów domain shift przez trening syntetyczny; nie znosi ryzyka systematycznego błędu. FastSurfer jest lepszym kandydatem, gdy priorytetem stają się powierzchnie korowe i DKT na T1, a nie odporność na kontrasty.

## Atlasy (szczegółowe pochodzenie i licencje w DATA.md)

| Atlas | Charakterystyka / ograniczenie | Użycie i koszt |
|---|---|---|
| Desikan–Killiany (DK) | 34 regiony korowe na półkulę, zakręty; nie cytoarchitektura | parcelacja modelowa, jeżeli LUT ją potwierdzi; CPU/GPU silnika |
| Destrieux | 74 regiony korowe na półkulę, zakręty i bruzdy; wymaga zgodnego modelu/surface | import gotowych etykiet lub osobna przyszła decyzja, bez rekonstruowania przez samą zmianę LUT |
| AAL/AAL3 | wolumetryczne regiony na referencyjnym mózgu MNI, także podkorowe; granice po rejestracji są przybliżeniem | opcjonalny import po MVP, CPU ANTsPy |
| Harvard–Oxford | probabilistyczne regiony korowe/podkorowe, zależność od progu | opcjonalny import po MVP, CPU ANTsPy |
| MNI/ICBM152 | template i przestrzeń odniesienia, nie pojedyncza parcelacja | właściwa wersja template, CPU ANTsPy |

Atlasy są zasobami naukowymi, a nie aktywnie rozwijanymi silnikami. Ich dojrzałość wynika z publikacji, udokumentowanych definicji, wersji i sposobu walidacji; aktualność katalogu pobierania nie oznacza aktualizacji granic atlasu.

## Geometria

| Narzędzie | Funkcjonalność / ograniczenia | Dojrzałość / integracja | Zasoby | Licencja | Decyzja |
|---|---|---|---|---|---|
| [VTK](https://github.com/Kitware/VTK) | Flying Edges, filtry, triangulacja, VTP/VTK; topologia zależy od danych i filtrów | aktywny, dojrzały, Python bindings | CPU geometrii, GPU renderowania, sekundy–minuty | BSD-3-Clause | tak |
| [PyVista](https://github.com/pyvista/pyvista) | warstwa Python nad VTK, siatki i sceny; nie odrębny algorytm | aktywny, dobre przykłady, Python | jak VTK | MIT | tak, wrapper |
| [scikit-image](https://github.com/scikit-image/scikit-image) | Marching Cubes Lewiner, proste metryki; kontrola affine po ekstrakcji | aktywny, dojrzały, Python | CPU, sekundy–minuty | BSD-3-Clause i noty plikowe | alternatywa porównawcza, bez zależności produkcyjnej |
| [Trimesh](https://github.com/mikedh/trimesh) | GLB/glTF, konwersja; możliwe zmiany osi i jednostek, trzeba walidować | aktywny, Python, dokumentacja | CPU, sekundy–minuty | MIT | adapter eksportu w T08, bez drugiego pipeline |

## Interfejs i backend

| Narzędzie | Dopasowanie / ograniczenie | Dojrzałość / integracja | Zasoby i czas | Licencja | Decyzja |
|---|---|---|---|---|---|
| [Trame](https://github.com/Kitware/trame) | Python UI, stan, WebSocket; ograniczenia picking/clip zależne od widgetów | aktywny, dokumentacja Kitware | CPU backend, GPU klienta w local view | Apache-2.0, trame-vtk BSD-3 | tak |
| [VTK.js](https://github.com/Kitware/vtk-js) | WebGL, obrazowanie i siatki; limit pamięci klienta, transparentność wymaga testu | aktywny, dojrzały ekosystem, integracja przez Trame | GPU klienta, ms na klatkę zależne od sceny | BSD-3-Clause | tak, pod Trame |
| [Three.js](https://github.com/mrdoob/three.js) | świetna grafika ogólna, wymaga własnego MPR i synchronizacji | aktywny, bogate API JS | GPU klienta | MIT | nie |
| [Dash](https://github.com/plotly/dash) | dashboardy, callbacks; nietypowa integracja medycznego 3D | aktywny, dobre Python API | CPU + GPU klienta dla wykresów WebGL | MIT | nie |
