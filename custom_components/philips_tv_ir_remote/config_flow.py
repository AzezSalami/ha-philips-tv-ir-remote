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
    SelectOptionDict,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
    TextSelector,
)

from .const import (
    CONF_ADDRESS,
    CONF_CODE,
    CONF_CODES,
    CONF_INFRARED_ENTITY_ID,
    CONF_KEY,
    CONF_PROTOCOL,
    CONF_RESET,
    DOMAIN,
    KEYS_BY_ID,
    PROTOCOL_LIMITS,
    get_keys,
)


def _parse_hex(value: str, maximum: int) -> int | None:
    """Read a hexadecimal number such as 0x76 or 76. Return None if it is invalid."""
    try:
        number = int(value.strip(), 16)
    except ValueError:
        return None
    return number if 0 <= number <= maximum else None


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
    """Change the code behind a button."""

    _key_id: str

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Choose a button."""
        if user_input is not None:
            self._key_id = user_input[CONF_KEY]
            return await self.async_step_code()

        changed = self.config_entry.options.get(CONF_CODES, {})
        return self.async_show_form(
            step_id="init",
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
                protocol = user_input[CONF_PROTOCOL]
                max_address, max_code = PROTOCOL_LIMITS[protocol]
                address = _parse_hex(user_input[CONF_ADDRESS], max_address)
                code = _parse_hex(user_input[CONF_CODE], max_code)
                if address is None:
                    errors[CONF_ADDRESS] = "invalid_address"
                if code is None:
                    errors[CONF_CODE] = "invalid_code"
                if address is not None and code is not None:
                    new = original._replace(
                        code=code, protocol=protocol, address=address
                    )
            if not errors:
                codes = dict(self.config_entry.options.get(CONF_CODES, {}))
                codes.pop(self._key_id, None)
                if new != original:
                    codes[self._key_id] = {
                        CONF_CODE: new.code,
                        CONF_PROTOCOL: new.protocol,
                        CONF_ADDRESS: new.address,
                    }
                return self.async_create_entry(data={CONF_CODES: codes})

        values = user_input or {
            CONF_CODE: f"0x{current.code:02X}",
            CONF_PROTOCOL: current.protocol,
            CONF_ADDRESS: f"0x{current.address:02X}",
            CONF_RESET: False,
        }
        return self.async_show_form(
            step_id="code",
            data_schema=probatio.Schema(
                {
                    probatio.Required(
                        CONF_CODE, default=values[CONF_CODE]
                    ): TextSelector(),
                    probatio.Required(
                        CONF_PROTOCOL, default=values[CONF_PROTOCOL]
                    ): SelectSelector(
                        SelectSelectorConfig(
                            options=[
                                SelectOptionDict(value="rc6", label="RC-6"),
                                SelectOptionDict(value="rc5", label="RC-5"),
                            ],
                            mode=SelectSelectorMode.DROPDOWN,
                        )
                    ),
                    probatio.Required(
                        CONF_ADDRESS, default=values[CONF_ADDRESS]
                    ): TextSelector(),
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
