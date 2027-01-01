"""Config flow for Philips TV IR Remote."""

from typing import Any, override

import probatio

from homeassistant.components.infrared import (
    DOMAIN as INFRARED_DOMAIN,
    async_get_emitters,
)
from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlowWithReload,
)
from homeassistant.core import callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.selector import (
    BooleanSelector,
    EntitySelector,
    EntitySelectorConfig,
    IconSelector,
    SelectOptionDict,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
    TextSelector,
)
from homeassistant.util import slugify

from .const import (
    CONF_ADDRESS,
    CONF_CODE,
    CONF_CODES,
    CONF_CUSTOM_KEYS,
    CONF_ICON,
    CONF_INFRARED_ENTITY_ID,
    CONF_KEY,
    CONF_KEYS,
    CONF_NAME,
    CONF_PROTOCOL,
    CONF_RESET,
    DOMAIN,
    KEYS_BY_ID,
    PROTOCOL_LIMITS,
    TvKey,
    get_keys,
)


def _parse_hex(value: str, maximum: int) -> int | None:
    """Read a hexadecimal number such as 0x76 or 76. Return None if it is invalid."""
    try:
        number = int(value.strip(), 16)
    except ValueError:
        return None
    return number if 0 <= number <= maximum else None


def _read_code(user_input: dict[str, Any], errors: dict[str, str]) -> dict[str, Any]:
    """Read the code fields of a form. Add an error for each invalid field."""
    protocol = user_input[CONF_PROTOCOL]
    max_address, max_code = PROTOCOL_LIMITS[protocol]
    address = _parse_hex(user_input[CONF_ADDRESS], max_address)
    code = _parse_hex(user_input[CONF_CODE], max_code)
    if address is None:
        errors[CONF_ADDRESS] = "invalid_address"
    if code is None:
        errors[CONF_CODE] = "invalid_code"
    return {CONF_CODE: code, CONF_PROTOCOL: protocol, CONF_ADDRESS: address}


def _code_values(key: TvKey) -> dict[str, Any]:
    """Return the current values of the code fields."""
    return {
        CONF_CODE: f"0x{key.code:02X}",
        CONF_PROTOCOL: key.protocol,
        CONF_ADDRESS: f"0x{key.address:02X}",
    }


def _code_fields(values: dict[str, Any]) -> dict[Any, Any]:
    """Return the form fields for a code."""
    return {
        probatio.Required(CONF_CODE, default=values[CONF_CODE]): TextSelector(),
        probatio.Required(CONF_PROTOCOL, default=values[CONF_PROTOCOL]): SelectSelector(
            SelectSelectorConfig(
                options=[
                    SelectOptionDict(value="rc6", label="RC-6"),
                    SelectOptionDict(value="rc5", label="RC-5"),
                ],
                mode=SelectSelectorMode.DROPDOWN,
            )
        ),
        probatio.Required(CONF_ADDRESS, default=values[CONF_ADDRESS]): TextSelector(),
    }


class PhilipsTvConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle setup."""

    VERSION = 1

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlowWithReload:
        """Return the settings screen."""
        return PhilipsTvOptionsFlow()

    def _entity_name(self, entity_id: str) -> str:
        ent_reg = er.async_get(self.hass)
        entry = ent_reg.async_get(entity_id)
        return entry.name or entry.original_name or entity_id if entry else entity_id

    @override
    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle emitter selection."""
        emitter_entity_ids = async_get_emitters(self.hass)
        if not emitter_entity_ids:
            return self.async_abort(reason="no_infrared_emitters")

        if user_input is not None:
            emitter_id = user_input[CONF_INFRARED_ENTITY_ID]
            self._async_abort_entries_match({CONF_INFRARED_ENTITY_ID: emitter_id})
            return self.async_create_entry(
                title=f"Philips TV via {self._entity_name(emitter_id)}",
                data=user_input,
            )

        return self.async_show_form(
            step_id="user",
            data_schema=probatio.Schema(
                {
                    probatio.Required(CONF_INFRARED_ENTITY_ID): EntitySelector(
                        EntitySelectorConfig(
                            domain=INFRARED_DOMAIN,
                            include_entities=emitter_entity_ids,
                        )
                    ),
                }
            ),
        )


class PhilipsTvOptionsFlow(OptionsFlowWithReload):
    """Add, edit and remove buttons."""

    _key_id: str

    @property
    def _custom_keys(self) -> dict[str, dict[str, Any]]:
        """Return the buttons that the user added."""
        return self.config_entry.options.get(CONF_CUSTOM_KEYS, {})

    def _save(self, option: str, value: dict[str, Any]) -> ConfigFlowResult:
        """Save one option and keep the others."""
        return self.async_create_entry(
            data={**self.config_entry.options, option: value}
        )

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Choose what to do."""
        menu_options = ["add", "edit"]
        if self._custom_keys:
            menu_options.append("remove")
        return self.async_show_menu(step_id="init", menu_options=menu_options)

    async def async_step_add(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Add a button."""
        errors: dict[str, str] = {}
        if user_input is not None:
            # The ID comes from the name. The remote card uses it to find the
            # buttons that it already has a place for, such as "search".
            key_id = slugify(user_input[CONF_NAME])
            if not user_input[CONF_NAME].strip():
                errors[CONF_NAME] = "invalid_name"
            elif key_id in get_keys(self.config_entry.options):
                errors[CONF_NAME] = "name_exists"
            return self._custom_key_form("add", key_id, user_input, errors)
        return self._custom_key_form("add", None, None, errors)

    async def async_step_custom(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Edit a button that the user added."""
        errors: dict[str, str] = {}
        if user_input is not None and not user_input[CONF_NAME].strip():
            errors[CONF_NAME] = "invalid_name"
        return self._custom_key_form("custom", self._key_id, user_input, errors)

    def _custom_key_form(
        self,
        step_id: str,
        key_id: str | None,
        user_input: dict[str, Any] | None,
        errors: dict[str, str],
    ) -> ConfigFlowResult:
        """Save a button that the user added, or show its form."""
        if user_input is not None:
            code = _read_code(user_input, errors)
            if not errors:
                key = {
                    CONF_NAME: user_input[CONF_NAME].strip(),
                    CONF_ICON: user_input[CONF_ICON],
                    **code,
                }
                return self._save(CONF_CUSTOM_KEYS, {**self._custom_keys, key_id: key})
            values = user_input
        elif key_id is not None:
            current = get_keys(self.config_entry.options)[key_id]
            values = {
                CONF_NAME: current.name,
                CONF_ICON: current.icon,
                **_code_values(current),
            }
        else:
            values = {
                CONF_NAME: "",
                CONF_ICON: "mdi:remote-tv",
                CONF_CODE: "",
                CONF_PROTOCOL: "rc6",
                CONF_ADDRESS: "0x00",
            }
        return self.async_show_form(
            step_id=step_id,
            data_schema=probatio.Schema(
                {
                    probatio.Required(
                        CONF_NAME, default=values[CONF_NAME]
                    ): TextSelector(),
                    **_code_fields(values),
                    probatio.Required(
                        CONF_ICON, default=values[CONF_ICON]
                    ): IconSelector(),
                }
            ),
            errors=errors,
            last_step=True,
        )

    async def async_step_remove(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Remove buttons that the user added."""
        if user_input is not None:
            removed = user_input[CONF_KEYS]
            ent_reg = er.async_get(self.hass)
            for key_id in removed:
                if entity_id := ent_reg.async_get_entity_id(
                    "button", DOMAIN, f"{self.config_entry.entry_id}_{key_id}"
                ):
                    ent_reg.async_remove(entity_id)
            return self._save(
                CONF_CUSTOM_KEYS,
                {k: v for k, v in self._custom_keys.items() if k not in removed},
            )

        return self.async_show_form(
            step_id="remove",
            data_schema=probatio.Schema(
                {
                    probatio.Required(CONF_KEYS, default=[]): SelectSelector(
                        SelectSelectorConfig(
                            options=[
                                SelectOptionDict(value=key_id, label=key[CONF_NAME])
                                for key_id, key in self._custom_keys.items()
                            ],
                            multiple=True,
                            mode=SelectSelectorMode.LIST,
                        )
                    )
                }
            ),
            last_step=True,
        )

    async def async_step_edit(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Choose a button."""
        if user_input is not None:
            self._key_id = user_input[CONF_KEY]
            if self._key_id in self._custom_keys:
                return await self.async_step_custom()
            return await self.async_step_code()

        changed = self.config_entry.options.get(CONF_CODES, {})
        return self.async_show_form(
            step_id="edit",
            data_schema=probatio.Schema(
                {
                    probatio.Required(CONF_KEY): SelectSelector(
                        SelectSelectorConfig(
                            options=[
                                SelectOptionDict(
                                    value=key_id,
                                    label=f"{key.name} (0x{key.code:02X})"
                                    + (" *" if key_id in changed else ""),
                                )
                                for key_id, key in get_keys(
                                    self.config_entry.options
                                ).items()
                            ],
                            mode=SelectSelectorMode.DROPDOWN,
                        )
                    )
                }
            ),
            last_step=False,
        )

    async def async_step_code(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Change the code of the chosen button."""
        original = KEYS_BY_ID[self._key_id]
        current = get_keys(self.config_entry.options)[self._key_id]
        errors: dict[str, str] = {}

        if user_input is not None:
            new = original
            if not user_input[CONF_RESET]:
                code = _read_code(user_input, errors)
                if not errors:
                    new = original._replace(**code)
            if not errors:
                codes = dict(self.config_entry.options.get(CONF_CODES, {}))
                codes.pop(self._key_id, None)
                if new != original:
                    codes[self._key_id] = {
                        CONF_CODE: new.code,
                        CONF_PROTOCOL: new.protocol,
                        CONF_ADDRESS: new.address,
                    }
                return self._save(CONF_CODES, codes)

        values = user_input or {**_code_values(current), CONF_RESET: False}
        return self.async_show_form(
            step_id="code",
            data_schema=probatio.Schema(
                {
                    **_code_fields(values),
                    probatio.Required(
                        CONF_RESET, default=values[CONF_RESET]
                    ): BooleanSelector(),
                }
            ),
            errors=errors,
            description_placeholders={
                "button": original.name,
                "original": f"0x{original.code:02X}",
            },
            last_step=True,
        )
