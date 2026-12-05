# NeuroBrain VTK

Lokalna aplikacja badawcza i dydaktyczna do segmentacji MRI oraz wizualizacji neuroanatomii w przeglądarce. Autor podstawowy: Mateusz Pomianek. Licencja kodu: Apache-2.0. Stan: implementacja prototypu 0.1.0, NOT_VERIFIED.

## Uruchamianie (Linux, Python 3.12)

```bash
python run.py
# lub ./run.sh
```

Otwórz http://127.0.0.1:8080. Podaj lokalną ścieżkę NIfTI lub katalog jednej serii DICOM. Opcjonalnie wskaż maskę NIfTI z całkowitymi etykietami; bez maski aplikacja wywołuje zainstalowany lokalnie FreeSurfer mri_synthseg. DICOM wymaga dcm2niix w PATH. Zależności i modele FreeSurfer instaluj samodzielnie po sprawdzeniu licencji; aplikacja nie pobiera wag. Wczytuj wyłącznie dane, do których masz uprawnienia.

Prototyp zawiera przekroje RAS, nakładkę etykiet, siatki VTK, widoczność i grupy półkul, przezroczystość oraz objętość i pole powierzchni. Włącz opcjonalną parcelację korową SynthSeg (--parc). Rozpoznawanie masek aseg/aparc tylko po potwierdzeniu ich pochodzenia. Grupowanie struktur według półkul i regionów, wyszukiwanie PL/EN/ID; mapowanie płatowe ma charakter konwencji wizualizacyjnej. Oprogramowanie nie służy diagnostyce. Nie wystawiaj portu w sieci. Nie umieszczaj MRI w repozytorium.

[Architektura](ARCHITECTURE.md) | [Roadmapa](ROADMAP.md) | [Runbook](docs/runbook.md) | [Kontrakty](docs/contracts.md).
