import logging
import voluptuous as vol

from homeassistant import config_entries
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .const import API_URL, CONF_HOUSE_NUMBER, CONF_PROPERTY_ID, CONF_STREET, DOMAIN

_LOGGER = logging.getLogger(__name__)

STEP_USER_DATA_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_STREET): str,
        vol.Required(CONF_HOUSE_NUMBER): str,
    }
)


def find_exact_property_id(search_data: list, house_number: str) -> int | None:
    """Dopasowuje dokładny numer domu (np. rozróżnia '22' od '22 e')."""
    if not isinstance(search_data, list) or len(search_data) == 0:
        return None

    target_num = house_number.lower().replace(" ", "")
    for item in search_data:
        item_num = str(item.get("house_number", "")).lower().replace(" ", "")
        if item_num == target_num:
            return item.get("id")

    return search_data[0].get("id")


class MpoKrakowConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Obsługa konfiguracji MPO Kraków przez UI."""

    VERSION = 1

    async def async_step_user(self, user_input=None):
        errors = {}

        if user_input is not None:
            street = user_input[CONF_STREET].strip()
            house_number = user_input[CONF_HOUSE_NUMBER].strip()

            await self.async_set_unique_id(
                f"{street.lower()}_{house_number.lower().replace(' ', '')}"
            )
            self._abort_if_unique_id_configured()

            session = async_get_clientsession(self.hass)
            try:
                params = {"action": "search", "q": f"{street} {house_number}"}
                async with session.get(API_URL, params=params, timeout=15) as resp:
                    resp.raise_for_status()
                    search_data = await resp.json(content_type=None)

                property_id = find_exact_property_id(search_data, house_number)
                if not property_id:
                    errors["base"] = "address_not_found"
                else:
                    return self.async_create_entry(
                        title=f"{street} {house_number}",
                        data={
                            CONF_STREET: street,
                            CONF_HOUSE_NUMBER: house_number,
                            CONF_PROPERTY_ID: property_id,
                        },
                    )
            except Exception as err:
                _LOGGER.error("Błąd połączenia z API MPO Kraków: %s", err)
                errors["base"] = "cannot_connect"

        return self.async_show_form(
            step_id="user",
            data_schema=STEP_USER_DATA_SCHEMA,
            errors=errors,
        )
