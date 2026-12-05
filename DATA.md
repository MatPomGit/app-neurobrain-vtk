# Dane, atlasy i prawa do zasobów

Wersja 1.0.0 | 2026-12-05

## Format i geometria

| Artefakt | Format | Semantyka |
|---|---|---|
| Źródło | DICOM lub NIfTI | Oryginał niezmienny, kopia robocza za zgodą. |
| MRI robocze | .nii.gz, float32 tam, gdzie konieczne | Pełna affine RAS+ w mm, zachowanie orientacji i fizycznego położenia. |
| Maska | .nii.gz, uint16/uint32 zależnie od label IDs | 0 = tło; integer label map, oddzielna warstwa na ontologię. |
| Transformacje | JSON dla affine, ITK .mat/.h5 oraz pola .nii.gz dla warp | Kierunek, moving/fixed, jednostki, konwencja, wersja. |
| Atlas probabilistyczny | 4D NIfTI + LUT JSON | Jawny próg i reguła winner-takes-all; pliki źródłowe zachowane. |
| Siatka | .vtp pełna / display | RAS mm, trójkąty, ID etykiety, bbox i parametry. |
| Eksport | GLB, glTF, OBJ+MTL, STL, .vtk/.vtp | GLTF w metrach, jawna transformacja RAS do Y-up i weryfikacja roundtrip; STL bez koloru/jednostek, sidecar JSON; OBJ jednostki w sidecar. |
| Dane tabelaryczne | CSV UTF-8 / JSON | ID, nazwy, strona, metryka, wartość/null, jednostka, QC, provenance. |

Workspace: `session/<uuid>/{input,prepared,segmentation,atlases,meshes,metrics,qc,tmp,exports}/` + `manifest.json`. Ścieżki względne, bez danych osobowych. Oryginały nie są wymagane w cache po zamknięciu sesji. Manifest zawiera hash wejścia i zasobów, affine, algorytmy i wersje, parametry, stan, czasy, informacje o sprzęcie, status QC i ścieżki. Identyfikator nadawany losowo; hash nie jest metodą anonimizacji.

## Import

DICOM: grupować SeriesInstanceUID z kontrolą StudyInstanceUID, FrameOfReferenceUID, wymiarów, PixelSpacing, ImageOrientationPatient i ImagePositionPatient; kolejność przez projekcję pozycji na normalną płaszczyzny, nie numer pliku. Wykryć duplikaty, brak przekrojów, nierównomierne odstępy, mixed orientation, motion/localizer, mozaiki i enhanced multiframe. Nietypowe serie obsługiwać tylko po teście konwertera, inaczej jawne odrzucenie. dcm2niix odpowiada za dekodowanie i przeliczenie geometrii LPS→RAS; nie powtarzać transformacji. Import T1 to wybór użytkownika i kontrola metadanych, nie klasyfikator kontrastu. Nie przechowywać prywatnych tagów i pełnych sidecar bez potrzeby.

NIfTI: 3D, poprawny nagłówek, finite invertible affine, dodatnia wielkość woksela i znane jednostki; qform/sform porównać w narożnikach FOV, przy sprzeczności wymagane rozstrzygnięcie zamiast cichej preferencji. Dane nonfinite, zero variance, nieprawidłowe rozmiary i brak wiarygodnej orientacji blokują segmentację. Reorientacja przez permutację/flip nie wymaga interpolacji. Oblique/shear obsłużyć przez pełną affine lub jawnie odrzucić shear w MVP; nie przyjmować diagonalnej macierzy. Rejestracja ANTs w LPS, konwersja RAS/LPS w jednym adapterze. Sprawdzić znak osi oraz znacznik asymetryczny, w tym qfac i kierunek transformacji.

## Ontologia struktur

| Grupa | Przykłady | Pochodzenie |
|---|---|---|
| I | półkule, płaty, móżdżek, pień, istota szara i biała, komory | główne maski predykcyjne; półkule/grupy płatów są zbiorem etykiet, płaty wymagają parcelacji; zakres istoty szarej/białej jawnie zdefiniowany |
| II | hipokamp, amygdala, wzgórze, caudate, putamen, pallidum, accumbens | predykcja SynthSeg, L/R jeśli dostępne; nie bezpośrednia obserwacja histologiczna |
| III | zakręty, bruzdy, ROI DK/DKT, Destrieux, AAL/HO | parcelacja modelowa lub rejestracja atlasu; etykiety nie są automatycznie równoważne |
| opcjonalne | pola Brodmanna | tylko z odpowiedniego atlasu cytoarchitektonicznego i rejestracji, probabilistyczne przybliżenie, nie rozpoznanie w T1 |

Stabilny LUT: `scheme, version, label_id, parent, groups, hemisphere, name_pl, name_en, color_rgb, provenance, source_url`. Grupa może zawierać etykiety z tej samej warstwy i oblicza union bez podwójnego liczenia. Struktury różnej ontologii przełączane jako osobne warstwy. Nazwy i mapowanie płatowe podlegają przeglądowi eksperta, nie inferencji z podobieństwa nazw. DK, DKT i Destrieux mają różne definicje. W T01 odczytać dokładną LUT wybranej wersji SynthSeg i potwierdzić dostępność wymaganych klas, a dla brakujących klas pokazać status niedostępny; nie zastępować ich zgadywanymi label IDs.

## Atlasy i licencje

| Zasób | Źródło i użycie | Status prawny |
|---|---|---|
| DK / Destrieux | [FreeSurfer cortical parcellation](https://surfer.nmr.mgh.harvard.edu/fswiki/CorticalParcellation); 34 / 74 regiony na półkulę; tylko zgodny model lub import | warunki dystrybucji FreeSurfer i konkretnego pliku; brak automatycznego bundlingu |
| DKT | [Mindboggle](https://mindboggle.info/data), FastSurfer | licencja konkretnego modelu i danych; odrębne od kodu |
| AAL/AAL2/AAL3 | [GIN/CNRS](https://www.gin.cnrs.fr/en/tools/aal/) | źródło publicznie dostępne; dokładne warunki wybranego archiwum do sprawdzenia przed użyciem i dystrybucją |
| Harvard–Oxford | [FSL datasets](https://fsl.fmrib.ox.ac.uk/fsl/docs/other/datasets.html) | [warunki FSL/atlasu](https://fsl.fmrib.ox.ac.uk/fsl/docs/license.html), weryfikacja konkretnego pakietu; nie zakładać licencji permissive |
| MNI ICBM152 | [McGill nonlinear 2009](https://nist.mni.mcgill.ca/icbm-152-nonlinear-atlases-2009/) | warunki McGill i obowiązek zachowania noty prawnej; zweryfikować dokładny wariant i licencję pobranego pliku |

MNI152 jest rodziną template, a nie atlasem ROI. Wybrać wersję template zgodną z wybranym atlasem (np. symetryczny/asymetryczny, liniowy/nieliniowy, 1/2 mm). Nie zakładać zgodności na podstawie samego określenia „MNI”. Dokumentować moving/fixed, interpolator i QC deformacji (Jacobian, anatomia). Pierwsza integracja po MVP: jeden atlas wolumetryczny z legalnie pobranym, zgodnym template; drugi tylko jako import użytkownika po spełnieniu tego samego kontraktu.

## Zbiory do walidacji

| Zbiór | Dane referencyjne i zastosowanie | Dostęp i ograniczenia |
|---|---|---|
| [Mindboggle-101](https://doi.org/10.7910/DVN/HMQKCK) | 101 ręcznie etykietowanych MRI, DKT; podzbiór OASIS-TRT-20 także podkorowe, powtarzalność | publiczna dokumentacja/pobranie; różne warunki na pliki i źródłowe MRI, nie polegać wyłącznie na ogólnym CC0 w metadanych Dataverse. Nie redystrybuować bez sprawdzenia. |
| [MICCAI 2012 Multi-Atlas Labeling Challenge](https://www.neuromorphometrics.com/2012_MICCAI_Challenge_Data.html) | 30 skanów, 25 osób, pięć powtórzeń; manualne etykiety OASIS, anatomia korowa i podkorowa | CC BY-NC wg dokumentacji/publikacji; sprawdzić warunki dostępu OASIS i aktualny dostęp do etykiet; sprawdzić powiązanie z treningiem modeli. |
| [IBSR v2.0](https://www.nitrc.org/projects/ibsr/) | 18 skanów MRI z referencyjnymi segmentacjami, tkanki i podkorowe w zakresie udostępnionych masek | zasób NITRC; dostęp i warunki konkretnego archiwum do potwierdzenia, mała i starsza próba. |

Nie zakładać niezależności tych zbiorów od treningu SynthSeg/FastSurfer ani między sobą (OASIS). Ustalić identyfikatory źródłowe, grupować powtórzenia tej samej osoby, oddzielić zbiór techniczny od testowego. Gdy nie można wykluczyć overlap, opisać wynik jako benchmark zgodności, nie niezależną walidację zewnętrzną. Pobranie zbiorów nie jest częścią tego etapu; nie deklaruje się faktycznej dostępności każdego pliku.

## Ochrona danych

Przetwarzać lokalnie i na podstawie uprawnień badawczych, minimalizować metadane, kontrolować logi i kopie zapasowe. Pseudonimizacja DICOM z mapą UID i usunięciem PHI w oparciu o [DICOM PS3.15, Annex E](https://dicom.nema.org/medical/dicom/current/output/html/part15.html), w tym prywatne tagi, pola tekstowe, burned-in i recognizable visual features. Sidecar NIfTI/DICOM, nagłówki, nazwy katalogów oraz screenshoty też mogą zawierać PHI. Nie deklarować zgodności z pełnym profilem DICOM bez jego testów. Defacing jako oddzielny krok przed udostępnianiem, wymaga testu wpływu na mózg i segmentację; czasem pozostają cechy identyfikujące. Nie nazywać danych anonimowymi tylko po wyczyszczeniu nagłówka. Domyślnie eksport siatek mózgu, bez twarzy; nawet geometria mózgu może stanowić dane osobowe. Instytucjonalna ocena podstawy prawnej, retencji, dostępu i ewentualnej DPIA pozostaje po stronie administratora. Bez zdalnych usług i telemetryki.

Rejestr licencji: identyfikator zasobu, wersja, SHA256, URL, data pobrania, licencja kodu, wag, atlasu, danych, wymagane noty, możliwość redystrybucji, zatwierdzenie. Status UNKNOWN blokuje bundling i użycie, jeśli nie ma potwierdzenia uprawnienia. Do repozytorium tylko syntetyczne fantomy i autorskie LUT z udokumentowanym pochodzeniem; realne dane i wagi poza Git.

## Źródła

- Klein, A., & Tourville, J. (2012). 101 labeled brain images and a consistent human cortical labeling protocol. *Frontiers in Neuroscience, 6*, 171. https://doi.org/10.3389/fnins.2012.00171
- Desikan, R. S., et al. (2006). An automated labeling system for subdividing the human cerebral cortex on MRI scans into gyral based regions of interest. *NeuroImage, 31*, 968–980. https://doi.org/10.1016/j.neuroimage.2006.01.021
- Destrieux, C., et al. (2010). Automatic parcellation of human cortical gyri and sulci using standard anatomical nomenclature. *NeuroImage, 53*, 1–15. https://doi.org/10.1016/j.neuroimage.2010.06.010
- Li, X., et al. (2016). The first step for neuroimaging data analysis: DICOM to NIfTI conversion. *Journal of Neuroscience Methods, 264*, 47–56. https://doi.org/10.1016/j.jneumeth.2016.03.001