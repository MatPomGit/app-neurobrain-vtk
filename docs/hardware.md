# Integracja sprzętowa i ograniczenia

Gdy `hardware_required=false`, zanotuj `NOT_APPLICABLE`. Jeśli aplikacja wymaga rzeczywistej aparatury, źródłem prawdy jest [Devices](https://github.com/MatPomGit/devices): `inventory.yaml`, specyfikacje `devices/<model>/device.yaml`, kontrakty połączeń, kalibracja i sondy diagnostyczne. Powiąż `equipment_id` z odpowiednim rekordem i przypiętym SHA. Wskaż SDK, transport, tryb połączenia, wersję, synchronizację, procedurę przerwania i ograniczenia licencji oraz pomiarów.

Nie duplikuj kart i sond ani nie kopiuj prywatnego inwentarza, identyfikatorów sprzętowych czy danych sieciowych. Korzystaj z uprawnionej lokalnej kopii Devices tylko przy rzeczywistej integracji. Instalacja offline, symulacja, mock i publiczne CI nie wymagają prywatnego repozytorium. Brak sprzętu lub dostępu oznacza NOT_RUN/UNAVAILABLE, nie PASS. Nie publikuj tych informacji w site/.
