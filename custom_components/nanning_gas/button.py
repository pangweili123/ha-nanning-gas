from homeassistant.components.button import ButtonEntity
from .sensor import MeterEntity


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([Refresh(entry.runtime_data, "refresh", "立即查询", "refresh")])


class Refresh(MeterEntity, ButtonEntity):
    @property
    def available(self):
        return self.hass.loop.time() >= self.coordinator._limited_until if self.hass else True

    async def async_press(self):
        await self.coordinator.manual()
