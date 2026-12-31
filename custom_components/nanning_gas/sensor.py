"""Keep original IDs and statistics; additional volume displays stay metric."""
from homeassistant.components.sensor import SensorEntity
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, VERSION
from .coordinator import STATUS
from .language import LABELS, EN_STATUS

# title, unit, icon
FIELDS = {
    "effeGas": ("燃气余额", "元", "wallet"),
    "gas": ("累计用气量", "m³", "counter"),
    "dataTime": ("数据更新时间", None, "clock-outline"),
    "volume_m3": ("累计用气量（公制）", "m³", "meter-gas-outline"),
    "status": ("数据状态", None, "pulse"),
    "last_success": ("最近成功查询", None, "cloud-check-outline"),
    "last_balance": ("上次有效余额", "元", "wallet-outline"),
    "last_meter": ("最近有效抄表", None, "clock-check-outline"),
    "stale": ("抄表时效", None, "timer-alert-outline"),
    "failures": ("连续失败次数", None, "counter"),
    "days_left": ("预计剩余天数", "天", "calendar-clock"),
    "topup_amount": ("最近余额净增估算", "元", "cash-plus"),
    "topup_time": ("发现余额净增的抄表时间", None, "calendar-plus"),
}
for period, label in (("today", "今日"), ("yesterday", "昨日"), ("month", "本月"),
                      ("last_month", "上月"), ("avg7", "近7天日均"), ("avg30", "近30天日均")):
    FIELDS[period + "_gas"] = (label + "用气量", "m³", "fire")
    FIELDS[period + "_cost"] = (label + "费用估算", "元", "cash")
HISTORY = {"status", "failures", "last_success", "last_balance", "last_meter", "stale",
           "topup_time", "topup_amount"}


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities(GasSensor(entry.runtime_data, key) for key in FIELDS)


class MeterEntity(CoordinatorEntity):
    def __init__(self, coord, key, label, icon):
        super().__init__(coord)
        self.key = key
        if coord.english:
            label = LABELS[key]
        self._attr_name = f"{coord.title} {label}"
        self._attr_unique_id = f"{coord.prefix}_{key}"
        self._attr_icon = f"mdi:{icon}"
        meter_id = "gas_meter" if coord.profile == "legacy" else coord.profile
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, meter_id)},
            name=coord.title,
            manufacturer="Nanning Gas",
            model="IC card gas meter",
            sw_version=VERSION,
        )

    @property
    def suggested_object_id(self):
        return self.unique_id.lower()


class GasSensor(MeterEntity, SensorEntity):
    def __init__(self, coord, key):
        label, unit, icon = FIELDS[key]
        super().__init__(coord, key, label, icon)
        if coord.profile != "legacy":
            unit = {"元": "CNY", "天": "d"}.get(unit, unit)
        self._attr_native_unit_of_measurement = unit
        if key == "gas":
            self._attr_device_class = "gas"
            self._attr_state_class = "total_increasing"
        elif key == "effeGas":
            self._attr_state_class = "measurement"
        if unit:
            self._attr_suggested_display_precision = 1 if key == "days_left" else 2

    @property
    def available(self):
        return self.key in HISTORY or (self.coordinator.code == "ok" and super().available)

    @property
    def extra_state_attributes(self):
        if self.key != "last_meter":
            return None
        readings = {}
        for item in reversed(self.coordinator.samples):
            readings.setdefault(item["time"][:10], item)
            if len(readings) == 7:
                break
        return {"recent": list(readings.values())}

    @property
    def native_value(self):
        c, key = self.coordinator, self.key
        s = c.latest or {}
        if key == "status":
            return (EN_STATUS if c.english else STATUS)[c.code]
        if key == "failures":
            return c.failures
        if key == "stale":
            if not s:
                return None
            if c.english:
                return "Stale" if c.stale else "Current"
            return "已过期" if c.stale else "有效"
        if key == "last_success":
            return c.record.get("last_success")
        if key in ("effeGas", "last_balance"):
            return s.get("balance")
        if key in ("gas", "volume_m3"):
            return s.get("gas")
        if key in ("dataTime", "last_meter"):
            return s.get("time")
        return c.metrics.get(key)
