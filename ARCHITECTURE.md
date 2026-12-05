# Architektura NeuroBrain VTK

Stan: pierwsza implementacja, NOT_VERIFIED. Modularny monolit, pojedynczy lokalny użytkownik. Python + Trame Vue3 + VTK.js. Bez FastAPI, baz danych i własnych modeli. Bez PyVista w pierwszej implementacji: bezpośredni VTK eliminuje zbędny wrapper. Źródła MRI pozostają lokalne; przeglądarka dostaje geometrię i obrazy przez loopback.

```mermaid
flowchart TD
 A[MRI NIfTI lub DICOM] --> B[imaging]
 B --> C[SynthSeg lub maska użytkownika]
 C --> D[pipeline]
 D --> E[geometry: natywne siatki i morfometria]
 D --> F[slices: RAS MPR i maska]
 E --> G[Trame VTK.js]
 F --> G
```

| Moduł | Odpowiedzialność |
|---|---|
| src/web/neurobrain/imaging.py | Walidacja NIfTI, dcm2niix, affine i resampling |
| segmentation.py | Adapter zewnętrznego mri_synthseg, CPU/GPU, robust |
| geometry.py | Flying Edges, transformacja affine, pole, decymacja |
| labels.py | Etykiety aseg/aparc, PL/EN, wersjonowane grupy półkul i regionów |
| pipeline.py | Jedno zadanie w lokalnym katalogu tymczasowym |
| atlas.py / atlas_worker.py | Opcjonalna rejestracja lokalnego atlasu przez izolowany ANTsPy; pojedyncza warstwa atlasowa |
| slices.py | Przekroje PNG z nakładkami |
| src/web/app.py | UI i stan wizualizacji, praca asynchroniczna |

Kontrakty: [docs/contracts.md](docs/contracts.md). Długie zadanie działa w wątku, UI blokuje ponowne rozpoczęcie i prezentuje status nieoznaczony procentowo. Anulowanie kooperacyjne z zatrzymaniem grupy procesu zewnętrznego; cache aktualnych przekrojów i kontrola budżetu sceny. Brak trwałego cache, historii sesji i eksportu. Przechowywanie w pamięci, pliki tymczasowe usuwane po zakończeniu zadania. Dane DICOM i NIfTI wciąż mogą identyfikować pacjenta; konwersja bez sidecar nie stanowi anonimizacji.

Plan: wybór serii DICOM, pełna interpretacja QC, niezależna walidacja i równoczesne warstwy atlasów, synchronizacja kursora i pickingu 3D, clipping, kolory indywidualne, eksport, metryki walidacji, provenance i wersjonowany cache. Parcelacja --parc i hierarchia aparc nie są rejestracją atlasu ani pomiarem granic cytoarchitektonicznych. Brak deklaracji klinicznych.

Testy syntetyczne: tests/test_neurobrain_runtime.py. Patrz [runbook](docs/runbook.md), [roadmapa](ROADMAP.md) i [model zagrożeń](docs/security/threat-model.md).

Atlas: osobnicze MRI jako fixed, template atlasu jako moving, forward transforms SyN i genericLabel; ortogonalne siatki RAS przeliczane jawnie do ITK LPS. Wynik w siatce fixed, osobny tryb zamiast predykcji; tymczasowe transformacje nie są jeszcze eksportowane. Nie deklaruje się zgodności anatomicznej na podstawie samego zakończenia rejestracji.
