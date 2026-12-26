# MPO Kraków Harmonogram (Home Assistant)

Własna integracja pobierająca harmonogram wywozu odpadów bezpośrednio z nowego API MPO Kraków (`harmonogram.mpo.krakow.pl`).

## Konfiguracja

Integracja jest konfigurowana w całości przez interfejs graficzny Home Assistanta (nie wymaga edycji pliku `configuration.yaml`).

1. Przejdź do **Ustawienia** -> **Urządzenia oraz usługi**.
2. Kliknij przycisk **+ Dodaj integrację** w prawym dolnym rogu.
3. Wyszukaj i wybierz **MPO Kraków Harmonogram**.
4. Wpisz nazwę ulicy (bez przedrostka *ul.*) oraz numer budynku (np. `22 e`) i zatwierdź.

> **Uwaga:** Jeśli korzystałeś z poprzedniej wersji integracji, usuń sekcję `mpo_krakow:` ze swojego pliku `configuration.yaml` przed aktualizacją.

