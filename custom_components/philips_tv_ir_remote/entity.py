"""Base entity for Philips TV IR Remote."""

from infrared_protocols.commands.rc5 import RC5Command
from infrared_protocols.commands.rc6 import RC6Command

from homeassistant.components.infrared import InfraredEmitterConsumerEntity
from homeassistant.helpers.device_registry import DeviceInfo

from . import PhilipsTvConfigEntry
from .const import CONF_INFRARED_ENTITY_ID, DOMAIN, get_keys

# Send each press twice, as real remotes do, so a weak signal is less likely missed.
REPEAT_COUNT = 1


class PhilipsTvEntity(InfraredEmitterConsumerEntity):
    """Entity that sends key presses through an infrared emitter."""

    _attr_has_entity_name = True

    def __init__(self, entry: PhilipsTvConfigEntry, suffix: str) -> None:
        """Initialize the entity."""
        self._infrared_emitter_entity_id = entry.data[CONF_INFRARED_ENTITY_ID]
        self._runtime_data = entry.runtime_data
        self._keys = get_keys(entry.options)
        self._attr_unique_id = f"{entry.entry_id}_{suffix}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name="Philips TV",
            manufacturer="Philips",
        )

    async def _press(self, key_id: str) -> None:
        """Send one key press."""
        key = self._keys[key_id]
        self._runtime_data.toggle ^= 1
        command_class = RC5Command if key.protocol == "rc5" else RC6Command
        await self._send_command(
            command_class(
                address=key.address,
                command=key.code,
                toggle=self._runtime_data.toggle,
                repeat_count=REPEAT_COUNT,
            )
        )
