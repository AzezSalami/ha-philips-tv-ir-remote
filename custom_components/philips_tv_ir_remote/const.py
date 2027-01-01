"""Constants and key codes for Philips TV IR Remote."""

from collections.abc import Mapping
from typing import Any, NamedTuple

DOMAIN = "philips_tv_ir_remote"
CONF_INFRARED_ENTITY_ID = "infrared_entity_id"
CONF_ADDRESS = "address"
CONF_CODE = "code"
CONF_CODES = "codes"
CONF_CUSTOM_KEYS = "custom_keys"
CONF_ICON = "icon"
CONF_KEY = "key"
CONF_KEYS = "keys"
CONF_NAME = "name"
CONF_PROTOCOL = "protocol"
CONF_RESET = "reset"

# Highest address and code that each protocol can send.
PROTOCOL_LIMITS = {"rc6": (0xFF, 0xFF), "rc5": (0x1F, 0x7F)}


class TvKey(NamedTuple):
    """One key on the remote."""

    key: str  # Unique ID part. Never change it once the button exists.
    name: str
    code: int
    icon: str
    protocol: str = "rc6"
    address: int = 0x00


# The built-in buttons. Users add their own in the settings of the integration.
KEYS: tuple[TvKey, ...] = (
    TvKey("power", "Power", 0x0C, "mdi:power"),
    TvKey("source", "Source", 0x38, "mdi:import"),
    TvKey("home", "Home", 0x54, "mdi:home"),
    TvKey("back", "Back", 0x0A, "mdi:arrow-left"),
    TvKey("exit", "Exit", 0x9F, "mdi:close"),
    TvKey("up", "Up", 0x58, "mdi:chevron-up"),
    TvKey("down", "Down", 0x59, "mdi:chevron-down"),
    TvKey("left", "Left", 0x5A, "mdi:chevron-left"),
    TvKey("right", "Right", 0x5B, "mdi:chevron-right"),
    TvKey("ok", "OK", 0x5C, "mdi:checkbox-blank-circle-outline"),
    TvKey("volume_up", "Volume up", 0x10, "mdi:volume-plus"),
    TvKey("volume_down", "Volume down", 0x11, "mdi:volume-minus"),
    TvKey("mute", "Mute", 0x0D, "mdi:volume-mute"),
    TvKey("channel_up", "Channel up", 0x20, "mdi:arrow-up-bold"),
    TvKey("channel_down", "Channel down", 0x21, "mdi:arrow-down-bold"),
    TvKey("info", "Info", 0x0F, "mdi:information-outline"),
    TvKey("options", "Options", 0x40, "mdi:dots-horizontal"),
    TvKey("settings", "Settings", 0xBF, "mdi:cog"),
    TvKey("guide", "Guide", 0xCC, "mdi:television-guide"),
    TvKey("list", "List", 0xD2, "mdi:format-list-bulleted"),
    TvKey("smart_tv", "Smart TV", 0xBE, "mdi:apps"),
    TvKey("netflix", "Netflix", 0x76, "mdi:netflix"),
    TvKey("text", "Text", 0x3C, "mdi:text-box-outline"),
    TvKey("subtitle", "Subtitle", 0x4B, "mdi:subtitles-outline"),
    TvKey("picture_format", "Picture format", 0xF5, "mdi:aspect-ratio"),
    TvKey("play", "Play", 0x2C, "mdi:play"),
    TvKey("pause", "Pause", 0x30, "mdi:pause"),
    TvKey("stop", "Stop", 0x31, "mdi:stop"),
    TvKey("rewind", "Rewind", 0x2B, "mdi:rewind"),
    TvKey("fast_forward", "Fast forward", 0x28, "mdi:fast-forward"),
    TvKey("record", "Record", 0x37, "mdi:record"),
    TvKey("red", "Red", 0x6D, "mdi:alpha-r-box"),
    TvKey("green", "Green", 0x6E, "mdi:alpha-g-box"),
    TvKey("yellow", "Yellow", 0x6F, "mdi:alpha-y-box"),
    TvKey("blue", "Blue", 0x70, "mdi:alpha-b-box"),
    *(TvKey(f"num_{n}", str(n), n, f"mdi:numeric-{n}") for n in range(10)),
    # Separate on and off codes in the older RC-5 protocol. Not every TV accepts them.
    TvKey("power_on", "Power on", 0x3F, "mdi:power-on", "rc5"),
    TvKey("power_off", "Power off", 0x3D, "mdi:power-off", "rc5"),
)

KEYS_BY_ID = {key.key: key for key in KEYS}


def get_keys(options: Mapping[str, Any]) -> dict[str, TvKey]:
    """Return all keys, with the changes and additions from the settings."""
    changed = options.get(CONF_CODES, {})
    custom = options.get(CONF_CUSTOM_KEYS, {})
    return {
        key_id: key._replace(**changed.get(key_id, {}))
        for key_id, key in KEYS_BY_ID.items()
    } | {key_id: TvKey(key=key_id, **values) for key_id, values in custom.items()}
