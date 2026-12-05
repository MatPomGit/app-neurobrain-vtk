# ROADMAP

**Plan 1.1.0 | 2026-12-03.** Dwa zastosowania: utrzymanie szablonu oraz plan pierwszego stabilnego wydania w repozytorium potomnym. Zadania: GitHub Issues; wydania: Milestones. Nie twórz BACKLOG.md ani TODO.md. SemVer jest niezależny od dojrzałości.

Projekt zatwierdzony 2026-12-05. Stan: prototyp, kryteria pozostają otwarte do uzyskania dowodów. Zadania szczegółowe w Issues.

Zaznacz `[x]` wyłącznie po potwierdzeniu kryterium, dodając na końcu ` | evidence: https://github.com/OWNER/REPO/pull/123` (również issue, commit lub actions/runs). Dowód musi potwierdzać kryterium; sam link nie jest dowodem. Cofnij zaznaczenie, jeśli dowód utracił ważność. Szablon nie jest dowodem działania pakietu.

`python scripts/roadmap_progress.py` oblicza postęp jako udział spełnionych kryteriów oraz najwyższy kolejny w pełni ukończony etap od M0. Jest to miara realizacji kryteriów, nie nakładu pracy ani jakości. M8 oznacza utrzymanie po M7; dalsze wydania planuj w Issues/Milestones.

## M0 Koncepcja

- [ ] M0.1 Uzgodniono cel, odbiorców i zakres
- [ ] M0.2 Uzgodniono kryteria akceptacji MVP

## M1 Architektura

- [ ] M1.1 Walidacja struktury przechodzi
- [ ] M1.2 Wskazano istniejące interfejsy, właściciela kontraktu oraz piny zależności LIB, jeśli są używane

## M2 MVP

- [ ] M2.1 Działa minimalny przepływ użytkownika
- [ ] M2.2 Test dymny rzeczywistego MVP przechodzi

## M3 Implementacja

- [ ] M3.1 Zaimplementowano funkcje zakresu wydania
- [ ] M3.2 Testy jednostkowe i przypadki brzegowe przechodzą

## M4 Walidacja

- [ ] M4.1 Testy integracyjne i regresyjne na deklarowanych platformach przechodzą; dane syntetyczne i urządzenia mają osobne dowody
- [ ] M4.2 Zweryfikowano bezpieczeństwo, licencje i zależności

## M5 Użyteczność

- [ ] M5.1 Instalacja i przykład działają w czystym środowisku
- [ ] M5.2 Dokumentacja odpowiada rzeczywistemu API lub interfejsowi

## M6 Stabilizacja

- [ ] M6.1 Zweryfikowano kontrakt, SemVer i migracje
- [ ] M6.2 Bramki wydania oraz niezależny review zakończone

## M7 Wydanie stabilne

- [ ] M7.1 Autoryzowane stabilne wydanie z identyfikowalnym artefaktem jest dostępne
- [ ] M7.2 Odbiorca instaluje przypięty artefakt i odtwarza główny scenariusz bez kopiowania kodu do repozytorium badawczego

## Kolejność T01–T10

| Etap | Zakres | Stan |
|---|---|---|
| T01 | Wymagania, technologie i licencje | Projekt zatwierdzony; licencje do weryfikacji |
| T02 | Import MRI i MPR | Kod prototypu, testy otwarte |
| T03 | SynthSeg i QC | Adapter, runtime niezweryfikowany |
| T04 | Siatki 3D i geometria | Kod prototypu, testy otwarte |
| T05 | Trame i VTK.js | Kod prototypu, test przeglądarki otwarty |
| T06 | Atlasy i hierarchia | --parc, hierarchia aparc, opcjonalny adapter SyN i osobny tryb atlasu; testy nowego adaptera i walidacja rzeczywistych atlasów otwarte |
| T07 | Synchronizacja 3D–MRI | Plan |
| T08 | Morfometria i eksport | Objętość i pole zaimplementowane, eksport plan |
| T09 | Walidacja naukowa | Plan |
| T10 | Dokumentacja i wydanie | Plan |
