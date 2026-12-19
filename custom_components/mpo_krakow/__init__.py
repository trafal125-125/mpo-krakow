import voluptuous as vol
from homeassistant.core import HomeAssistant
import homeassistant.helpers.config_validation as cv
from homeassistant.helpers.discovery import async_load_platform
from homeassistant.helpers.typing import ConfigType

DOMAIN = "mpo_krakow"

CONF_STREET = "street"
CONF_HOUSE_NUMBER = "house_number"

CONFIG_SCHEMA = vol.Schema(
    {
        DOMAIN: vol.Schema(
            {
                vol.Required(CONF_STREET): cv.string,
                vol.Required(CONF_HOUSE_NUMBER): cv.string,
            }
        )
    },
    extra=vol.ALLOW_EXTRA,
)

async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    if DOMAIN not in config:
        return True

    conf = config[DOMAIN]
    hass.async_create_task(
        async_load_platform(hass, "sensor", DOMAIN, conf, config)
    )
    return True
