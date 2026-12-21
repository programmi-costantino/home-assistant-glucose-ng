from __future__ import annotations
import logging
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.helpers import selector
from .const import (
    DOMAIN, CONF_SHARED_SECRET, CONF_NAME, DEFAULT_NAME,
    CONF_URL_PREFIX, DEFAULT_URL_PREFIX,
    CONF_LOW, CONF_HIGH, CONF_RATE_DROP,
    DEFAULT_LOW, DEFAULT_HIGH, DEFAULT_RATE_DROP,
    CONF_MAX_PAYLOAD_KB, DEFAULT_MAX_PAYLOAD_KB,
    MIN_MAX_PAYLOAD_KB, MAX_MAX_PAYLOAD_KB,
)

_LOGGER = logging.getLogger(__name__)

_PAYLOAD_SELECTOR = selector.NumberSelector(
    selector.NumberSelectorConfig(
        min=MIN_MAX_PAYLOAD_KB,
        max=MAX_MAX_PAYLOAD_KB,
        step=1,
        mode=selector.NumberSelectorMode.BOX,
        unit_of_measurement="KB",
    )
)

DATA_SCHEMA = vol.Schema({
    vol.Required(CONF_SHARED_SECRET): str,
    vol.Optional(CONF_NAME, default=DEFAULT_NAME): str,
    vol.Optional(CONF_URL_PREFIX, default=DEFAULT_URL_PREFIX): str,
    vol.Optional(CONF_LOW, default=DEFAULT_LOW): vol.Coerce(float),
    vol.Optional(CONF_HIGH, default=DEFAULT_HIGH): vol.Coerce(float),
    vol.Optional(CONF_RATE_DROP, default=DEFAULT_RATE_DROP): vol.Coerce(float),
    vol.Optional(CONF_MAX_PAYLOAD_KB, default=DEFAULT_MAX_PAYLOAD_KB): _PAYLOAD_SELECTOR,
})


def _valid_payload_kb(value) -> int | None:
    """Return value as an int number of KB, or None if out of the allowed range."""
    try:
        kb = int(float(value))
    except (TypeError, ValueError):
        return None
    if MIN_MAX_PAYLOAD_KB <= kb <= MAX_MAX_PAYLOAD_KB:
        return kb
    return None


class ConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: config_entries.ConfigEntry):
        return OptionsFlowHandler()

    async def async_step_user(self, user_input=None):
        errors: dict[str, str] = {}
        if user_input is not None:
            try:
                low = float(user_input.get(CONF_LOW, DEFAULT_LOW))
                high = float(user_input.get(CONF_HIGH, DEFAULT_HIGH))
                url_prefix = user_input.get(CONF_URL_PREFIX, DEFAULT_URL_PREFIX).strip().strip("/")
                max_kb = _valid_payload_kb(user_input.get(CONF_MAX_PAYLOAD_KB, DEFAULT_MAX_PAYLOAD_KB))

                if not url_prefix:
                    errors[CONF_URL_PREFIX] = "prefix_required"
                elif low >= high:
                    errors["base"] = "range_invalid"
                elif max_kb is None:
                    errors[CONF_MAX_PAYLOAD_KB] = "payload_invalid"
                else:
                    _LOGGER.debug(
                        "Creating config entry: name=%s, url_prefix=%s, low=%.1f, high=%.1f",
                        user_input.get(CONF_NAME), url_prefix, low, high,
                    )
                    return self.async_create_entry(
                        title="Home Assistant Glucose NG",
                        data={
                            CONF_SHARED_SECRET: user_input[CONF_SHARED_SECRET],
                            CONF_NAME: user_input.get(CONF_NAME, DEFAULT_NAME),
                            CONF_URL_PREFIX: url_prefix,
                            CONF_LOW: low,
                            CONF_HIGH: high,
                            CONF_RATE_DROP: float(user_input.get(CONF_RATE_DROP, DEFAULT_RATE_DROP)),
                            CONF_MAX_PAYLOAD_KB: max_kb,
                        },
                    )
            except Exception as exc:
                _LOGGER.exception("Config flow error: %s", exc)
                errors["base"] = "invalid"

        return self.async_show_form(
            step_id="user",
            data_schema=DATA_SCHEMA,
            errors=errors,
        )

    async def async_step_import(self, user_input=None):
        return await self.async_step_user(user_input)


class OptionsFlowHandler(config_entries.OptionsFlow):
    """
    Lets the user change, after setup:
      - the shared secret (leave empty to keep the current one)
      - the maximum accepted payload size
    Changes are written to the config entry data; the update listener in
    __init__.py then reloads the entry so the new values take effect at once.
    """

    async def async_step_init(self, user_input=None):
        entry = self.config_entry
        errors: dict[str, str] = {}
        current_kb = int(entry.data.get(CONF_MAX_PAYLOAD_KB, DEFAULT_MAX_PAYLOAD_KB))

        if user_input is not None:
            new_secret = (user_input.get(CONF_SHARED_SECRET) or "").strip()
            max_kb = _valid_payload_kb(user_input.get(CONF_MAX_PAYLOAD_KB, current_kb))

            if max_kb is None:
                errors[CONF_MAX_PAYLOAD_KB] = "payload_invalid"
            elif new_secret and any(
                other.entry_id != entry.entry_id
                and other.data.get(CONF_SHARED_SECRET) == new_secret
                for other in self.hass.config_entries.async_entries(DOMAIN)
            ):
                errors[CONF_SHARED_SECRET] = "secret_in_use"
            else:
                new_data = {**entry.data, CONF_MAX_PAYLOAD_KB: max_kb}
                if new_secret:
                    new_data[CONF_SHARED_SECRET] = new_secret
                    _LOGGER.info("Shared secret updated for entry '%s'", entry.title)
                self.hass.config_entries.async_update_entry(entry, data=new_data)
                return self.async_create_entry(title="", data={})

        schema = vol.Schema({
            vol.Optional(CONF_SHARED_SECRET, default=""): selector.TextSelector(
                selector.TextSelectorConfig(type=selector.TextSelectorType.PASSWORD)
            ),
            vol.Optional(CONF_MAX_PAYLOAD_KB, default=current_kb): _PAYLOAD_SELECTOR,
        })
        return self.async_show_form(step_id="init", data_schema=schema, errors=errors)
