"""Media player for the TV. Infrared is one-way, so its state is assumed."""

from homeassistant.components.media_player import (
    MediaPlayerDeviceClass,
    MediaPlayerEntity,
    MediaPlayerEntityFeature,
    MediaPlayerState,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity

from . import PhilipsTvConfigEntry
from .entity import PhilipsTvEntity

PARALLEL_UPDATES = 1


async def async_setup_entry(
    hass: HomeAssistant,
    entry: PhilipsTvConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Create the media player."""
    async_add_entities([PhilipsTvMediaPlayer(entry, "media_player")])


class PhilipsTvMediaPlayer(PhilipsTvEntity, MediaPlayerEntity, RestoreEntity):
    """The TV as a media player."""

    _attr_name = None
    _attr_assumed_state = True
    _attr_device_class = MediaPlayerDeviceClass.TV
    _attr_supported_features = (
        MediaPlayerEntityFeature.TURN_ON
        | MediaPlayerEntityFeature.TURN_OFF
        | MediaPlayerEntityFeature.VOLUME_STEP
        | MediaPlayerEntityFeature.VOLUME_MUTE
        | MediaPlayerEntityFeature.NEXT_TRACK
        | MediaPlayerEntityFeature.PREVIOUS_TRACK
    )

    async def async_added_to_hass(self) -> None:
        """Restore the last assumed state."""
        await super().async_added_to_hass()
        last_state = await self.async_get_last_state()
        if last_state and last_state.state in (
            MediaPlayerState.ON,
            MediaPlayerState.OFF,
        ):
            self._attr_state = MediaPlayerState(last_state.state)

    async def async_turn_on(self) -> None:
        """Send the power key, which toggles the TV."""
        await self._press("power")
        self._attr_state = MediaPlayerState.ON
        self.async_write_ha_state()

    async def async_turn_off(self) -> None:
        """Send the power key, which toggles the TV."""
        await self._press("power")
        self._attr_state = MediaPlayerState.OFF
        self.async_write_ha_state()

    async def async_volume_up(self) -> None:
        """Send volume up."""
        await self._press("volume_up")

    async def async_volume_down(self) -> None:
        """Send volume down."""
        await self._press("volume_down")

    async def async_mute_volume(self, mute: bool) -> None:
        """Send mute, which toggles."""
        await self._press("mute")

    async def async_media_next_track(self) -> None:
        """Send channel up."""
        await self._press("channel_up")

    async def async_media_previous_track(self) -> None:
        """Send channel down."""
        await self._press("channel_down")
