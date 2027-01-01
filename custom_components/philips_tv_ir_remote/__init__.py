"""Philips TV IR Remote integration."""

from dataclasses import dataclass
from pathlib import Path

from homeassistant.components.frontend import add_extra_js_url
from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.typing import ConfigType
from homeassistant.loader import async_get_integration

from .const import DOMAIN

PLATFORMS = [Platform.BUTTON, Platform.MEDIA_PLAYER]

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

CARD_FILE = "philips-tv-ir-remote-card.js"


@dataclass
class RuntimeData:
    """State shared by all entities of one TV.

    The toggle bit must change on every press. Otherwise the TV treats a second
    press of the same key as the first one still being held down.
    """

    toggle: int = 0


type PhilipsTvConfigEntry = ConfigEntry[RuntimeData]


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Serve the remote card and load it on every dashboard."""
    url = f"/{DOMAIN}/{CARD_FILE}"
    path = Path(__file__).parent / "frontend" / CARD_FILE
    await hass.http.async_register_static_paths([StaticPathConfig(url, str(path))])
    # The version makes browsers fetch the card again after an update.
    integration = await async_get_integration(hass, DOMAIN)
    add_extra_js_url(hass, f"{url}?v={integration.version}")
    return True


async def async_setup_entry(hass: HomeAssistant, entry: PhilipsTvConfigEntry) -> bool:
    """Set up a TV from a config entry."""
    entry.runtime_data = RuntimeData()
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: PhilipsTvConfigEntry) -> bool:
    """Unload a config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
