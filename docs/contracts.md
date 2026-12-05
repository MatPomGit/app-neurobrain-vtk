# Kontrakty danych

NIfTI 3D z jawnie określonymi mm i spójnymi qform/sform. Affine IJK -> RAS mm. Maska: integer 0..65535, 0 tło; niepusta. Objętość etykiety = liczba wokseli × abs(det(affine[0:3,0:3])). Powierzchnia: natywna siatka Flying Edges w RAS mm, nie siatka uproszczona. MPR: ortogonalna siatka RAS, interpolacja liniowa MRI i nearest-neighbour maski. Zgodność anatomii wymaga potwierdzenia przez użytkownika.

prepare(source, mask, ...) zwraca tablicę MRI, maskę w siatce wyświetlania, affine, listę rekordów {id, name, group, color, volume_mm3, surface_mm2} i dict id -> vtkPolyData. Nie ma jeszcze stabilnego API eksportu. Etykiety dowolnych masek pozostają generyczne, chyba że potwierdzono konwencję aseg. Dalsza parcelacja i atlas stanowią odrębną warstwę. Brak estymacji ICV w tym prototypie.

Dopasowanie odrzuca maskę z foreground poza polem MRI lub utratą całej etykiety. To kontrola geometryczna, nie walidacja rejestracji. Opcjonalny argument report przyjmuje słownik wyników QC bez identyfikatorów; cancel przyjmuje Event. MPR zachowuje względne proporcje fizyczne i kierunki RAS. Limity wejścia i sceny opisuje runbook.
