"""Buttons for every key on the remote."""

from homeassistant.components.button import ButtonEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import PhilipsTvConfigEntry
from .const import TvKey, get_keys
from .entity import PhilipsTvEntity

PARALLEL_UPDATES = 1


async def async_setup_entry(
    hass: HomeAssistant,
    entry: PhilipsTvConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Create one button per key."""
    async_add_entities(
        PhilipsTvButton(entry, key) for key in get_keys(entry.options).values()
    )


class PhilipsTvButton(PhilipsTvEntity, ButtonEntity):
    """A key on the remote."""

    def __init__(self, entry: PhilipsTvConfigEntry, key: TvKey) -> None:
        """Initialize the button."""
        super().__init__(entry, key.key)
        self._key_id = key.key
        self._attr_name = key.name
        self._attr_icon = key.icon
        # Tells the remote card which key this is, even if the entity is renamed.
        self._attr_translation_key = key.key

    async def async_press(self) -> None:
        """Send the key."""
        await self._press(self._key_id)
