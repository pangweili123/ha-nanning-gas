"""No raw credentials in entry data, flow defaults, titles or unique identifiers."""
import asyncio
from uuid import uuid4

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.helpers import selector
from . import store, save_verified
from .api import Failure, fetch
from .const import DOMAIN, DEFAULT_NAME, DEFAULT_SCAN_INTERVAL

SECRET = selector.TextSelector(selector.TextSelectorConfig(type=selector.TextSelectorType.PASSWORD))
KEYS = ("user_id", "ic_card_code", "access_token")
LEVELS = ("low", "medium", "high", "critical")
DEFAULTS = (30, 20, 10, 5)


class GasFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return Settings()

    async def async_step_import(self, user_input):
        await self.async_set_unique_id("legacy")
        self._abort_if_unique_id_configured()
        if not await store(self.hass, "legacy").async_load():
            return self.async_abort(reason="missing")
        return self.async_create_entry(title=DEFAULT_NAME, data={})

    async def async_step_user(self, user_input=None):
        return await self._form(user_input, None)

    async def async_step_reconfigure(self, user_input=None):
        return await self._form(user_input, self._get_reconfigure_entry())

    async def _form(self, values, entry):
        editing = entry is not None
        errors = {}
        schema = {}
        if not editing:
            default = DEFAULT_NAME if self.hass.config.language.startswith("zh") else "Nanning Gas"
            schema[vol.Required("name", default=default)] = str
            schema[vol.Required("user_id")] = SECRET
            schema[vol.Required("ic_card_code")] = SECRET
        else:
            schema[vol.Optional("user_id")] = SECRET
        schema[vol.Required("access_token")] = SECRET
        if values is not None:
            name = entry.title if editing else values["name"].strip()
            if not name or len(name) > 40:
                errors["name"] = "invalid_name"
            if not editing:
                schema = dict(self.add_suggested_values_to_schema(
                    vol.Schema(schema), {"name": values["name"]}
                ).schema)
            profile = entry.unique_id if editing else uuid4().hex
            auth_store = store(self.hass, profile)
            auth = (await auth_store.async_load() or {}).copy() if editing else {}
            for key in KEYS:
                if key in values and values[key].strip():
                    auth[key] = values[key].strip()
            if any(not auth.get(k) or not auth[k].isascii() or not auth[k].isprintable() for k in KEYS):
                errors["base"] = "invalid"
            if not values.get("access_token", "").strip():
                errors["access_token"] = "required"
            if not errors:
                # Serialize checks so two submitted forms cannot bind the same card.
                lock = self.hass.data.setdefault(DOMAIN + "_add_lock", asyncio.Lock())
                async with lock:
                    for other in self.hass.config_entries.async_entries(DOMAIN):
                        if other.unique_id == profile:
                            continue
                        previous = await store(self.hass, other.unique_id).async_load()
                        if previous and previous["ic_card_code"] == auth["ic_card_code"]:
                            errors["base"] = "duplicate"
                        elif not editing and name == other.title:
                            errors["name"] = "duplicate_name"
                    if not errors:
                        try:
                            await self.hass.async_add_executor_job(fetch, auth)
                        except Failure as err:
                            errors["base"] = err.code
                        else:
                            if not editing:
                                await self.async_set_unique_id(profile)
                                self._abort_if_unique_id_configured()
                            try:
                                await save_verified(self.hass, auth_store, auth)
                            except OSError:
                                errors["base"] = "storage"
                            else:
                                if editing:
                                    return self.async_update_reload_and_abort(entry)
                                return self.async_create_entry(title=name, data={})
        return self.async_show_form(step_id="reconfigure" if editing else "user",
                                    data_schema=vol.Schema(schema), errors=errors)


class Settings(config_entries.OptionsFlowWithReload):
    async def async_step_init(self, user_input=None):
        errors = {}
        data = self.config_entry.options if user_input is None else user_input
        if user_input:
            levels = [user_input[k] for k in LEVELS]
            if all(100000 > x > 0 for x in levels) and all(a > b for a, b in zip(levels, levels[1:])):
                return self.async_create_entry(title="", data=user_input)
            errors["base"] = "levels"
        fields = {
            vol.Required("scan_interval", default=data.get("scan_interval", DEFAULT_SCAN_INTERVAL)):
                vol.All(vol.Coerce(int), vol.Range(min=300, max=86400)),
            vol.Required("notify", default=data.get("notify", True)): bool,
        }
        for k, default in zip(LEVELS, DEFAULTS):
            fields[vol.Required(k, default=data.get(k, default))] = vol.Coerce(float)
        return self.async_show_form(step_id="init", data_schema=vol.Schema(fields), errors=errors)
