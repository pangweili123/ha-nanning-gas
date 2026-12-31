"""Home Assistant lifecycle for private, independently configured meters."""
import json
from pathlib import Path

import voluptuous as vol

from homeassistant.config_entries import SOURCE_IMPORT
from homeassistant.const import Platform
from homeassistant.helpers.storage import Store
from .const import DOMAIN

# A legacy YAML key acts only as an opt-in marker. Credentials are never
# consumed from YAML or echoed in validation errors. Keep other domains intact.
CONFIG_SCHEMA = vol.Schema(
    {vol.Optional(DOMAIN): lambda _ignored: {}}, extra=vol.ALLOW_EXTRA
)

PLATFORMS = (Platform.SENSOR, Platform.BUTTON)


def store(hass, profile, part="auth"):
    return Store(hass, 1, f"{DOMAIN}.{part}.{profile}", private=True, atomic_writes=True)


async def save_verified(hass, storage, payload):
    """Store may log a write failure without raising. Verify before publishing."""
    await storage.async_save(payload)
    def matches():
        path = Path(hass.config.path(".storage", storage.key))
        return (not path.stat().st_mode & 0o077 and
                json.loads(path.read_bytes()).get("data") == payload)
    try:
        ok = await hass.async_add_executor_job(matches)
    except (OSError, ValueError, AttributeError):
        ok = False
    if not ok:
        raise OSError("Private store verification failed")


async def async_setup(hass, config):
    # Only provision an explicitly migrated legacy meter. New meters use the UI.
    if DOMAIN in config and await store(hass, "legacy").async_load():
        if not any(e.unique_id == "legacy" for e in hass.config_entries.async_entries(DOMAIN)):
            hass.async_create_task(hass.config_entries.flow.async_init(
                DOMAIN, context={"source": SOURCE_IMPORT}, data={}
            ))
    return True


async def async_setup_entry(hass, entry):
    from .coordinator import Meter
    from homeassistant.exceptions import ConfigEntryNotReady
    profile = entry.unique_id
    auth = await store(hass, profile).async_load()
    if not auth:
        raise ConfigEntryNotReady("缺少本户的授权记录，请检查私有存储")
    coord = Meter(hass, entry, auth, store(hass, profile, "history"))
    entry.runtime_data = coord
    await coord.load()
    await coord.async_refresh()
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    coord.start()
    return True


async def async_unload_entry(hass, entry):
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def async_remove_entry(hass, entry):
    # Credentials are removed with a meter. Do not erase recorder statistics.
    await store(hass, entry.unique_id).async_remove()
    await store(hass, entry.unique_id, "history").async_remove()
