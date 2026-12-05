# Wymagania i UX

Wersja 1.0.0 | 2026-12-05 | M = MVP; R = rozszerzenie 1.0; O = opcjonalne po 1.0. Kryteria ilościowe: VALIDATION.md.

## Wymagania funkcjonalne

| ID | Priorytet | Wymaganie i obserwowalny rezultat |
|---|---|---|
| F01 | M | Import pojedynczego MRI T1 NIfTI .nii/.nii.gz lub katalogu jednej serii DICOM; wybór serii, raport walidacji; nie mieszać akwizycji. |
| F02 | M | Import maski integer z jawną tablicą etykiet; zgodność affine i kształtu albo jawne dopasowanie przez najbliższego sąsiada po potwierdzeniu. |
| F03 | M | Kontrola modality, jednostek, orientacji, rozdzielczości, braków warstw, oblique, qform/sform i intensywności; wejście zachowane bez modyfikacji. |
| F04 | M | Automatyczna segmentacja SynthSeg z przełącznikiem CPU/GPU, profilem standard/robust, raportem QC i możliwością anulowania. |
| F05 | M | Półkule jako grupy, móżdżek, pień, istota biała i szara w zakresie etykiet silnika, komory; obustronne hipokampy, amygdala, wzgórza, jądra ogoniaste, skorupy, gałki blade i jądra półleżące. Nieobecne etykiety jawnie oznaczone. |
| F06 | R | Parcelacja korowa i grupy płatowe na podstawie wersjonowanego słownika; DK lub DKT zgodnie z silnikiem, Destrieux jako późniejszy import; atlas AAL/Harvard–Oxford opcjonalnie po rejestracji. |
| F07 | M | Odrębne siatki dla etykiet i stabilne ID, kolor, nazwy PL/EN, jednostki i pochodzenie; kontrola pustych masek i topologii. |
| F08 | M | Obrót, zoom, pan, reset, widoki A/P/L/R/S/I, wybór obiektu, ukrywanie, izolacja, półkula, podstawowa hierarchia i legenda. |
| F09 | R | Wyszukiwanie, wielozaznaczenie grup, indywidualny kolor i opacity, przekroje/clipping, konfiguracje widoku. |
| F10 | M | MRI w płaszczyznach axial/sagittal/coronal w przestrzeni fizycznej; skala szarości, window/level, orientacja, maska i regulacja alpha. |
| F11 | R | Jeden punkt RAS w 3D i MPR, crosshair; aktualizacja na kliknięcie powierzchni lub piksela, informacja o etykiecie pod kursorem. |
| F12 | R | Objętość masek, powierzchnia siatek referencyjnych, ICV z jawnej definicji, objętości względne i asymetria z informacją o brakach. |
| F13 | R | CSV/JSON z jednostkami i provenance; GLB/glTF/OBJ/STL/VTP i VTK z manifestem współrzędnych. |
| F14 | M | Postęp etapowy, czas, log bez PHI, QC: PASS/WARN/FAIL, wyraźne oznaczenie wyniku niezweryfikowanego. |
| F15 | M | Usuwanie sesji, cache, automatyczne sprzątanie tmp; eksport danych identyfikowalnych dopiero po ostrzeżeniu. |
| F16 | O | T2/FLAIR jako samodzielny kontrast po walidacji danego profilu (w R można dopuścić eksperymentalny import bez deklaracji dokładności). Pola Brodmanna wyłącznie jako przybliżony atlas, nie jako wynik bezpośredniej segmentacji. |

## Wymagania niefunkcjonalne

| ID | Kryterium |
|---|---|
| N01 | Lokalność: loopback, brak telemetryki i połączeń z internetem podczas analizy; offline test sieciowy. |
| N02 | Prywatność: katalogi 0700, pliki 0600, identyfikator losowy, szyfrowanie dysku zalecane, brak PHI w logach/nazwach. Dane MRI nawet po usunięciu metadanych mogą umożliwiać identyfikację. |
| N03 | Powtarzalność: hash danych, wersje silnika/modelu/atlasu, parametry, transformacje, backend CPU/GPU; wynik identycznego zadania może być odczytany z cache. |
| N04 | Wydajność: cele w VALIDATION; jeden worker, budżet pamięci, ograniczenie liczby trójkątów na scenę i stopniowe ładowanie; awaria GPU nie usuwa wyników. |
| N05 | Dostępność: klawiatura, focus, etykiety tekstowe, kontrast UI WCAG 2.2 AA jako cel, niezależne oznaczenia L/R i stanów, brak kodowania wyłącznie kolorem. |
| N06 | Zgodność: Linux x86_64, przeglądarki Chromium/Firefox; CPU bez CUDA obowiązkowy. ARM64 jest poza gwarantowanym MVP. |
| N07 | Integralność: nienadpisywanie oryginału, atomowy zapis, walidacja formatów, nie wykonywać treści z plików wejściowych. |
| N08 | Ograniczenia: dorosłe T1 jako główna populacja, patologia/rozległe zmiany, skrajna rozdzielczość i pediatria poza deklarowanym zakresem do walidacji. |
| N09 | Użytek badawczy: trwały komunikat o braku walidacji klinicznej; użytkownik może obejrzeć maskę, wykryć błąd i wykluczyć wynik. |

## Makieta interfejsu (desktop, stan docelowy)

```text
┌───────────────────────────────────────────────────────────────────────────────────┐
│ NeuroBrain 3D │ Import │ Segmentuj │ Anuluj │ Eksport │ QC: do oceny │ Ustawienia  │
├───────────────────┬───────────────────────────────────────────┬───────────────────┤
│ STRUKTURY         │ MODEL 3D / widoki A P L R S I              │ WŁAŚCIWOŚCI        │
│ [Szukaj …]        │                                           │ Hipokamp lewy      │
│ ▾ □ Mózg          │             indywidualna scena            │ Left hippocampus   │
│   ▾ □ Lewa        │          (obrót / pan / zoom)             │ Źródło: predykcja  │
│     □ Kora        │                + crosshair                │ [kolor] [alpha]    │
│     ■ Hipokamp    │                                           │ [Izoluj] [Ukryj]   │
│   ▾ □ Prawa       │                                           │ QC: do oceny      │
│   □ Móżdżek       ├─────────────┬──────────────┬──────────────┤ Objętość: — mm³   │
│   □ Pień          │ AXIAL       │ SAGITTAL     │ CORONAL      │ Pole: — mm²       │
│   □ Komory        │ MRI + maska │ MRI + maska  │ MRI + maska  │ ICV: — mm³        │
│ [Atlas: natywny]  │ [slider]    │ [slider]     │ [slider]     │ Asymetria: —      │
├───────────────────┴─────────────┴──────────────┴──────────────┴───────────────────┤
│ Segmentacja: etap 2/4 · postęp nieokreślony │ czas │ log techniczny │ lokalnie     │
└───────────────────────────────────────────────────────────────────────────────────┘
```

Na małym ekranie panele boczne jako szuflady, MPR jako zakładki; UI naukowe przede wszystkim dla desktopu. Dane ilościowe wyświetlać dopiero po obliczeniu. Nie tworzyć fikcyjnych procentów postępu. Hierarchia ma checkboxy trójstanowe; przełączenie grupy zmienia stan liści, grupy nie generują dodatkowej nakładającej się siatki, chyba że jest to osobny świadomie wybrany widok. Kolorowanie: grupy barwne z palety inspirowanej Okabe–Ito (np. #0072B2, #E69F00, #009E73, #CC79A7, #56B4E9, #D55E00, #F0E442); przy wielu etykietach nie gwarantuje rozróżnienia samą barwą. Zaznaczenie z obrysem, ID, nazwą, wskazaniem L/R; tryb kontrastowy i możliwość zmiany kolorów. Stosować nazwę atlasu i wersję w legendzie, kolory nie są normą anatomiczną.

## Scenariusze

1. Badacz importuje T1, wybiera serię, przegląda QC, uruchamia CPU/GPU, sprawdza maski w MPR, izoluje hipokamp. Błędy wejścia blokują start; ostrzeżenie QC pozwala oglądać wynik z flagą.
2. Student ładuje legalną gotową maskę, wybiera półkulę i płat, przegląda nazwy w dwóch językach oraz przybliżenie atlasowe z odrębnym oznaczeniem pochodzenia.
3. Badacz zatwierdza wizualny QC, eksportuje metryki i siatki z manifestem; odrzuca eksport bez jawnego wyboru przy ostrzeżeniu QC; usuwa sesję.
4. Użytkownik anuluje segmentację lub napotyka brak GPU: poprzedni poprawny wynik pozostaje dostępny; ponowny przebieg CPU wymaga jawnego potwierdzenia, nie zmienia źródła danych.