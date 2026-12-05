# Zależności i łańcuch dostaw

Zapisz każdy runtime, SDK, manager pakietów, licencję, pakiet i przypiętą wersję/SHA/digest. Plik blokady odpowiedni do platformy jest częścią projektu produkcyjnego.
Repozytoria prywatne i Github Packages mają odrębne reguły uwierzytelniania. Dostęp GitHub App do kodu nie oznacza automatycznego dostępu do prywatnych pakietów.
Repozytoria nadrzędne `arc-*` powinny odczytywać zdalny HEAD każdej zależności w trybie audytu bieżącego, ale odtwarzać badanie `msc-*` na historycznie przypiętych wersjach.
Wymagana osobna weryfikacja licencji SDK, modeli i assetów, także Unity oraz rozszerzeń natywnych.

Opcjonalny adapter ANTsPy: antspyx 0.6.3 (Apache-2.0 według upstream; pełny audyt zależności pozostaje otwarty), odrębne requirements-atlas.txt i środowisko Python 3.12 z SciPy 1.15.3. Nie jest częścią podstawowego launchera. Piny bezpośrednie, nie pełny lock z hashami. Dokumentacja API: https://antspyx.readthedocs.io/en/stable/registration.html ; dystrybucja: https://pypi.org/project/antspyx/0.6.3/. Licencje template/atlasu niezależne od silnika; dane dostarcza użytkownik po weryfikacji praw.
