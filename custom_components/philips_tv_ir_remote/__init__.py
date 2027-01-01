"""Philips TV IR Remote integration."""

from dataclasses import dataclass

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant

PLATFORMS = [Platform.BUTTON, Platform.MEDIA_PLAYER]


@dataclass
class RuntimeData:
    """State shared by all entities of one TV.

    The toggle bit must change on every press. Otherwise the TV treats a second
    press of the same key as the first one still being held down.
    """

    toggle: int = 0


type PhilipsTvConfigEntry = ConfigEntry[RuntimeData]


async def async_setup_entry(hass: HomeAssistant, entry: PhilipsTvConfigEntry) -> bool:
    """Set up a TV from a config entry."""
    entry.runtime_data = RuntimeData()
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: PhilipsTvConfigEntry) -> bool:
    """Unload a config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
