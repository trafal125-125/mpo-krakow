from datetime import timedelta

DOMAIN = "mpo_krakow"

CONF_STREET = "street"
CONF_HOUSE_NUMBER = "house_number"
CONF_PROPERTY_ID = "property_id"

SCAN_INTERVAL = timedelta(hours=6)
API_URL = "https://harmonogram." + "mpo.krakow.pl/api.php"

FRAKCJE_MAP = {
    "f_black": {"name": "Zmieszane", "icon": "mdi:trash-can"},
    "f_yellow": {"name": "Metale i tworzywa sztuczne", "icon": "mdi:recycle"},
    "f_blue": {"name": "Papier", "icon": "mdi:newspaper"},
    "f_green": {"name": "Szkło", "icon": "mdi:bottle-wine"},
    "f_brown": {"name": "Bio", "icon": "mdi:leaf"},
    "f_garden": {"name": "Zielone (worek)", "icon": "mdi:grass"},
    "f_barrel": {"name": "Odpady kuchenne (beczka)", "icon": "mdi:bucket"},
}
