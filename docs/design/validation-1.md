# Plan walidacji naukowej i technicznej

Wersja 1.0.0 | 2026-12-05 | Protokół projektowany, brak wykonanych badań i wyników.

## 1. Poziomy dowodu

- Techniczny: poprawność importu, affine, maski, siatki, renderowania, eksportu, bezpieczeństwa i powtarzalności. Fantomy dają znaną prawdę geometryczną; nie dowodzą trafności neuroanatomicznej.
- Neuroanatomiczny: porównanie maski z referencyjnym oznaczeniem eksperckim przy uzgodnionych definicjach ROI, przegląd anatomii i błędów; oszacowanie niepewności i ograniczeń domeny. Nie utożsamiać zgodności z manualnym oznaczeniem z prawdą histologiczną.
- Kliniczny: odrębne badanie ze zdefiniowanym zastosowaniem, populacją, kryteriami klinicznymi, niezależnym odniesieniem i analizą ryzyka. Poza zakresem. Żadna bramka techniczna nie daje uprawnienia do diagnostyki.

## 2. Próbki i procedura

1. Fantomy: kulista maska, prostopadłościan, asymetryczne L/R, cienka struktura, dwa komponenty, pusta etykieta, oblique i affine z ujemnym wyznacznikiem, anisotropic grid; dodać uszkodzony nagłówek, brak warstwy DICOM, konflikt qform/sform, nieznane ID. W repozytorium tylko dane syntetyczne oznaczone jako takie.
2. Pilot techniczny: 5 legalnie dostępnych T1 o różnych geometrach, poza zbiorem finalnym; zamrozić wersje modelu, progi, reguły QC, mapowanie etykiet. Użyć jawnego testu porównania maski i oryginału, nie stroić modelu.
3. Test neuroanatomiczny: dążyć do co najmniej 20 niezależnych osób z dostępnymi maskami referencyjnymi (MALC/IBSR/Mindboggle, DATA.md). To cel wykonalności, nie wynik obliczenia mocy ani reprezentatywna próba kliniczna. Nie liczyć ponownych akwizycji jako nowych osób; nie łączyć duplikatów. Weryfikować overlap z treningiem; gdy nieznany, raportować benchmark zgodności. Stratyfikować kontrast, rozdzielczość i zbiór, jeśli liczebność na to pozwala. Brak uzgodnionej referencji = ROI niewalidowany.
4. Zestawić wspólną ontologię, np. łączyć tylko zgodnie z uprzednio zatwierdzonymi definicjami; DKT i DK nie są zamienne. Nie przenosić manualnych masek poprzez deformację do predykcji, by sztucznie zwiększyć overlap. Porównać w jednej natywnej przestrzeni fizycznej przy nearest neighbor dla etykiet. Zanotować rozdzielczość oraz transformacje. Osobno zbadać wersję maski przed/po resamplingu.
5. Uruchomić identyczne parametry na wszystkich przypadkach. Raportować każdy błąd importu, segmentacji, QC i brak metryki; denominator wszystkich prób i osobno przypadków analizowalnych. Ręczna ocena minimum dwóch niezależnych kompetentnych osób, jeśli dostępne: widoki MPR z maską, L/R, brzeg, małe ROI, artefakty; 0 poprawny, 1 niewielki błąd, 2 istotny błąd, 3 nieocenialny. Ocena niezależna przed uzgodnieniem; kappa ważona i odsetek zgodności, raport rozbieżności. Jeśli eksperci niedostępni, status neuroanatomiczny PARTIAL/BLOCKED, bez wymyślonych ocen.
6. Powtarzalność: trzy przebiegi tej samej konfiguracji CPU i GPU, porównanie wyników, osobno powtórne MRI tej samej osoby, jeśli dostępne. Nie oczekiwać identyczności powtórnych akwizycji. Zapisać wersje sterownika, modelu, wątków, systemu i seed tam, gdzie obsługiwany. Nie twierdzić o determinizmie GPU na podstawie samego ustawienia seed.

## 3. Metryki

Dla binarnych zbiorów A (predykcja), B (referencja):

- Dice = 2|A∩B|/(|A|+|B|); Jaccard = |A∩B|/|A∪B|. Obie puste: NA, jedna pusta: 0. Jaccard i Dice są matematycznie zależne, nie stanowią niezależnych dowodów.
- Odległości powierzchniowe w mm (nie w indeksach woksela), z uwzględnieniem affine. HD95: maksimum 95. percentyli odległości kierunkowych A→B oraz B→A; ASSD: średnia z dwóch średnich kierunkowych ważonych powierzchnią elementów. Jedna/pusta powierzchnia: NA z przyczyną. Zamrozić implementację i sampling, sprawdzić analityczny przypadek przesunięcia. Dla anisotropii EDT z sampling dla osi ortogonalnych, dla shear/oblique zastosować geometrię fizyczną i odległość do trójkątów; jawnie podać metodę.
- Objętość V = liczba woksli etykiety × |det(Affine[0:3,0:3])| mm³. Objętość względna = V/ICV ×100%; błąd podpisany = (Vpred−Vref)/Vref×100%; absolutny błąd procentowy = wartość bezwzględna. Vref=0: NA. Używać masek, nie siatek renderowanych.
- Pole powierzchni = suma 0.5‖(b−a)×(c−a)‖ dla trójkątów pełnej siatki w mm². Jest estymacją granicy etykiety, nie polem pial ani grubością kory. Dla grupy liczyć granicę unii, nie sumę granic wewnętrznych.
- ICV: użyć jawnego wyniku/definicji SynthSeg zawierającej CSF (weryfikacja dokumentacji i LUT wersji), lub sumy rozłącznej maski obejmującej określone tkanki i CSF, jeśli zwalidowana; rozróżnić ICV od eTIV i objętości samego mózgu; brak wiarygodnego ICV → NA, bez dzielenia przez dowolną sumę ROI. Zaznaczyć rozbieżność między estymatorem silnika a liczeniem na siatce natywnej.
- Asymetria = 100×(L−R)/((L+R)/2), znak dodatni lewostronny, zakres [−200,200]%; tylko homologiczne ROI tej samej ontologii; zero mianownika/brak danych → NA.
- Zgodność siatki: liczba wierzchołków/trójkątów, komponenty, krawędzie brzegowe i non-manifold, degeneracje, self-intersections jeśli możliwa wiarygodna detekcja, normalne, błąd odległości i pola względem pełnej siatki. Test maska→mesh→raster na tej samej siatce jako pomocniczy, granice woksli są dyskretne.

Statystyka: per osoba i ROI, mediany i IQR, średnie i SD, rozkłady błędów i 95% CI bootstrap na poziomie osoby (np. 2000 replik, seed), bez pseudoreplikacji przez ROI. Macro-average per osoba i grupa; małe ROI raportować osobno. Bland–Altman dla wolumetrii (różnica vs średnia, bias i granice zgodności) z uwzględnieniem grupowania powtórzeń. Nie agregować wyłącznie objętościowo ważonych Dice, które maskują błędy małych jąder. Nie interpretować niskich HD95 przy pustych maskach jako sukcesu.

## 4. Proponowane bramki odbioru

Progi poniżej są celami inżynieryjnymi, nie normami klinicznymi, nie są wynikami pomiaru ani gwarancjami modelu. Po pilocie zamrozić progi przed testem; zmiana uzasadniona w protokole, bez dobierania do finalnych wyników.

| ID | Test | Cel / decyzja |
|---|---|---|
| V01 | Affine i L/R, fantom | 100% znaczników poprawnie zlokalizowanych; roundtrip współrzędnych ≤ 1e-5 mm; MPR/pick ≤ połowy przekątnej woksela + tolerancja numeryczna. |
| V02 | Import i nieprawidłowe wejścia | 100% zdefiniowanych błędnych przypadków odrzuconych lub jawnie oznaczonych; oryginalny hash niezmienny. |
| V03 | Segmentacja / LUT | maska integer, poprawna geometria, 100% etykiet przypisanych lub jawnie unknown; brak niejawnego flip; udokumentowany QC, brak fałszywego COMPLETE. |
| V04 | Fantom wolumetrii i powierzchni | V dla maski prostopadłościanu zgodna z liczbą woksli dokładnie (tolerancja float); pole dla analitycznej triangulowanej bryły ≤ 1e-6 względnie; przy kuli cyfrowej oceniać konwergencję i dyskretyzację, nie żądać idealnego pola. |
| V05 | Siatka pełna i LOD | dla poprawnie zamkniętego fantomu 0 krawędzi non-manifold i brzegowych, poprawny winding; proponowany budżet LOD: HD95 ≤ 0.5 mm, maks. odległość ≤ 1 mm, pole różnica ≤ 3%, zachowanie komponentów; niespełnienie → pełna siatka. |
| V06 | Neuroanatomia | proponowany próg eksploracyjny mediany Dice ≥ 0.85 dla dużych ROI, ≥ 0.75 dla małych, HD95 ≤ 3 mm, mediana abs błędu objętości ≤ 15%; grupy ROI zdefiniować przed testem; raport wszystkich ROI, progi indywidualnie uzgodnić z ekspertem. Niezgodność → jawne ograniczenie danego ROI, nie uniwersalny PASS. |
| V07 | Powtarzalność | 3 przebiegi na tym samym wejściu: cel Dice ≥ 0.99 i różnica objętości ≤ 1% między przebiegami, jawne odchylenia CPU/GPU; bitwise hash tam, gdzie deterministyczne. |
| V08 | Eksport | roundtrip bbox i znaczników ≤ 0.1 mm, poprawne jednostki/metadane; VTK i GLB zachowują geometrię i ID, STL nie wymaga koloru. CSV/JSON zgodne, missing != 0. |
| V09 | UI | wszystkie scenariusze MVP, test klawiatury, poprawne etykiety, brak mylenia atlasu z predykcją, brak zablokowania GUI podczas zadania. |
| V10 | Prywatność | zero połączeń zewnętrznych w analizie offline, brak PHI w logach, sesja usuwalna, próby path traversal i nieprawidłowego Origin blokowane, tmp sprzątane po anulowaniu. |
| V11 | Wydajność | cele poniżej; raport rzeczywistych percentyli i peak RAM/VRAM, nie podawać szacunków jako wyników. |
| V12 | Atlas | zgodny template i LUT, jawny kierunek warp, brak foldingu w analizowanym obszarze lub odrzucenie rejestracji, QC landmarków i overlay. Nie przypisywać Brodmanna bez udokumentowanej mapy. |

## 5. Benchmark i wydajność

