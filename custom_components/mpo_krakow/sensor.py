from datetime import datetime, timedelta
import logging

from homeassistant.components.sensor import SensorEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.typing import ConfigType, DiscoveryInfoType
from homeassistant.helpers.update_coordinator import (
    CoordinatorEntity,
    DataUpdateCoordinator,
    UpdateFailed,
)

from . import CONF_HOUSE_NUMBER, CONF_STREET

_LOGGER = logging.getLogger(__name__)
SCAN_INTERVAL = timedelta(hours=6)

API_URL = "https://harmonogram.mpo.krakow.pl/api.php"

# Mapowanie kluczy z JSON-a MPO na czytelne nazwy i ikony w Home Assistant
FRAKCJE_MAP = {
    "f_black": {"name": "Zmieszane", "icon": "mdi:trash-can"},
    "f_yellow": {"name": "Metale i tworzywa sztuczne", "icon": "mdi:recycle"},
    "f_blue": {"name": "Papier", "icon": "mdi:newspaper"},
    "f_green": {"name": "Szkło", "icon": "mdi:bottle-wine"},
    "f_brown": {"name": "Bio", "icon": "mdi:leaf"},
    "f_garden": {"name": "Zielone (worek)", "icon": "mdi:grass"},
    "f_barrel": {"name": "Odpady kuchenne (beczka)", "icon": "mdi:bucket"},
}


async def async_setup_platform(
    hass: HomeAssistant,
    config: ConfigType,
    async_add_entities: AddEntitiesCallback,
    discovery_info: DiscoveryInfoType | None = None,
) -> None:
    if discovery_info is None:
        return

    street = discovery_info[CONF_STREET].strip()
    house_number = discovery_info[CONF_HOUSE_NUMBER].strip()
    session = async_get_clientsession(hass)

    async def async_update_data():
        try:
            # 1. Wyszukanie punktu odbioru
            search_query = f"{street} {house_number}"
            params_search = {"action": "search", "q": search_query}
            async with session.get(API_URL, params=params_search, timeout=15) as resp:
                resp.raise_for_status()
                search_data = await resp.json(content_type=None)

            property_id = find_exact_property_id(search_data, house_number)
            if not property_id:
                raise UpdateFailed(
                    f"Nie znaleziono dokładnego adresu dla: {street} {house_number}"
                )

            # 2. Pobranie harmonogramu dla znalezionego property_id
            params_schedule = {"action": "schedule", "property_id": property_id}
            async with session.get(API_URL, params=params_schedule, timeout=15) as resp:
                resp.raise_for_status()
                schedule_data = await resp.json(content_type=None)

            return parse_mpo_data(schedule_data)

        except Exception as err:
            raise UpdateFailed(f"Błąd pobierania danych z MPO Kraków: {err}") from err

    coordinator = DataUpdateCoordinator(
        hass,
        _LOGGER,
        name=f"mpo_krakow_{street}_{house_number}",
        update_method=async_update_data,
        update_interval=SCAN_INTERVAL,
    )

    await coordinator.async_refresh()

    entities = [
        MpoWasteSensor(coordinator, key, meta, street, house_number)
        for key, meta in FRAKCJE_MAP.items()
    ]
    async_add_entities(entities, True)


def find_exact_property_id(search_data: list, house_number: str) -> int | None:
    """Dopasowuje dokładny numer domu (np. rozróżnia '85' od '85 a' i '85 e')."""
    if not isinstance(search_data, list):
        return None

    target_num = house_number.lower().replace(" ", "")
    for item in search_data:
        item_num = str(item.get("house_number", "")).lower().replace(" ", "")
        if item_num == target_num:
            return item.get("id")

    # Fallback: jeśli nie ma idealnego dopasowania, weź pierwszy wynik
    if len(search_data) > 0:
        return search_data[0].get("id")
    return None


def parse_mpo_data(raw_data: dict) -> dict[str, dict | None]:
    """Przetwarza tablicę 'pickups' z MPO na najbliższe daty dla każdej frakcji."""
    today = datetime.now().date()
    pickups = raw_data.get("pickups", [])
    result = {}

    for key in FRAKCJE_MAP:
        upcoming_dates = []
        for entry in pickups:
            if entry.get(key) == 1:
                date_str = entry.get("pickup_date", "")
                try:
                    parsed_date = datetime.strptime(date_str, "%Y-%m-%d").date()
                    if parsed_date >= today:
                        upcoming_dates.append(parsed_date)
                except ValueError:
                    continue

        if upcoming_dates:
            nearest = min(upcoming_dates)
            days_left = (nearest - today).days
            result[key] = {
                "date": nearest.isoformat(),
                "days": days_left,
            }
        else:
            result[key] = None

    return result


class MpoWasteSensor(CoordinatorEntity, SensorEntity):
    def __init__(
        self,
        coordinator: DataUpdateCoordinator,
        frakcja_key: str,
        meta: dict,
        street: str,
        house_number: str,
    ) -> None:
        super().__init__(coordinator)
        self._key = frakcja_key
        self._attr_name = f"MPO {meta['name']}"
        self._attr_icon = meta["icon"]
        slug = f"{street}_{house_number}_{frakcja_key}".lower().replace(" ", "_")
        self._attr_unique_id = f"mpo_krakow_{slug}"

    @property
    def native_value(self) -> str:
        if not self.coordinator.data:
            return "Błąd danych"
        info = self.coordinator.data.get(self._key)
        if not info:
            return "Brak w harmonogramie"
        days = info["days"]
        if days == 0:
            return "Dziś"
        if days == 1:
            return "Jutro"
        return f"Za {days} dni"

    @property
    def extra_state_attributes(self) -> dict:
        if not self.coordinator.data:
            return {}
        info = self.coordinator.data.get(self._key)
        if not info:
            return {}
        return {
            "data_odbioru": info["date"],
            "dni_do_odbioru": info["days"],
        }
