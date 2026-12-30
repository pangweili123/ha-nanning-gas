"""One schedule, history and notification ledger per meter."""
import asyncio
from datetime import datetime, timedelta
import logging

from homeassistant.components import persistent_notification as pn
from homeassistant.helpers.event import async_track_time_change
from homeassistant.helpers.start import async_at_started
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from . import save_verified
from .alerts import decide
from .api import Failure, fetch, now_local, validate, FMT
from .const import DOMAIN, DEFAULT_SCAN_INTERVAL
from .metrics import compute
from .language import EN_STATUS, english_notice

_LOGGER = logging.getLogger(__name__)
RETRIES = (30, 60, 120, 240, 300)
STATUS = {
    "ok": "正常", "stale": "超过 36 小时未抄表", "network": "网络连接失败",
    "auth": "授权失效，请重新配置", "service": "燃气服务异常",
    "limited": "查询受限，稍后重试", "invalid": "返回数据不完整",
    "rollback": "抄表时间回退", "anomaly": "累计读数异常，请核对燃气表",
    "storage": "历史记录保存失败",
}


class Meter(DataUpdateCoordinator[dict]):
    def __init__(self, hass, entry, auth, history):
        seconds = max(300, min(86400, int(entry.options.get("scan_interval", DEFAULT_SCAN_INTERVAL))))
        super().__init__(hass, _LOGGER, name=DOMAIN, config_entry=entry,
                         update_interval=timedelta(seconds=seconds))
        self.profile = entry.unique_id
        self.prefix = DOMAIN if self.profile == "legacy" else f"{DOMAIN}_{self.profile[:10]}"
        self.title = entry.title
        self.english = not hass.config.language.startswith("zh")
        self.messages = EN_STATUS if self.english else STATUS
        self._auth = auth
        self._store = history
        self._lock = asyncio.Lock()
        self._failure = None
        self.failures = 0
        self._started = False
        self._notified = None
        self._manual = 0
        self._limited_until = 0
        self.thresholds = tuple(entry.options.get(k, d) for k, d in
                                (("low", 30), ("medium", 20), ("high", 10), ("critical", 5)))

    async def load(self):
        self.record = await self._store.async_load() or {"samples": []}
        self.samples = self.record["samples"]
        self._compute(now_local())

    @property
    def latest(self):
        return self.samples[-1] if self.samples else None

    def _compute(self, now):
        self._day = now.date()
        self.metrics = compute(self.samples, self._day)
        if self.metrics["topup_time"]:
            self.record["topup"] = {k: self.metrics[k] for k in ("topup_time", "topup_amount")}
        elif self.record.get("topup"):
            self.metrics.update(self.record["topup"])

    @property
    def stale(self):
        return not self.latest or now_local() - datetime.fromisoformat(self.latest["time"]) > timedelta(hours=36)

    @property
    def code(self):
        return self._failure or ("stale" if self.stale else "ok")

    def start(self):
        entry = self.config_entry
        entry.async_on_unload(async_at_started(self.hass, self._begin))

    async def _begin(self, hass):
        self._started = True
        self.config_entry.async_on_unload(async_track_time_change(
            hass, self._tick, minute=list(range(0, 60, 5)), second=2
        ))
        await self._tick(None)

    async def _tick(self, _event):
        async with self._lock:
            if self._shutdown_requested:
                return
            now = now_local()
            if self._day != now.date():
                self._compute(now)
            try:
                await self._notify(now)
            except OSError:
                pn.async_create(self.hass, self.messages["storage"], title=self.title,
                                notification_id=self.prefix + "_problem")
                self._notified = "storage"
            self.async_update_listeners()

    async def _notify(self, now):
        if not self._started or self._shutdown_requested or self.hass.is_stopping:
            return
        code = self.code
        problem_id = self.prefix + "_problem"
        if code == "ok":
            if self._notified != "ok":
                pn.async_dismiss(self.hass, problem_id)
                self._notified = "ok"
        else:
            if code != self._notified and (self.failures >= 3 or code in
                   ("auth", "stale", "rollback", "anomaly", "storage", "limited")):
                pn.async_create(self.hass, self.messages[code], title=self.title, notification_id=problem_id)
                self._notified = code
            return
        if not self.config_entry.options.get("notify", True):
            return
        current = self.latest
        state, action = decide(now, current["balance"], current["time"],
                               self.metrics["topup_amount"], self.metrics["topup_time"],
                               self.record.get("alerts", {}), self.thresholds)
        if state != self.record.get("alerts"):
            # Store first so a restart cannot repeat this notification.
            updated = {**self.record, "alerts": state}
            await save_verified(self.hass, self._store, updated)
            self.record = updated
        if action:
            message = english_notice(action["kind"], current["balance"]) if self.english else action["text"]
            pn.async_create(self.hass, message, title=self.title,
                            notification_id=self.prefix + "_balance")
            # The existing speakers belong only to the original meter.
            if self.profile == "legacy":
                self.hass.bus.async_fire("nanning_gas_announcement",
                                         {"profile": self.profile, **action})

    async def manual(self):
        clock = self.hass.loop.time()
        if clock < max(self._manual, self._limited_until):
            return
        self._manual = clock + 20
        await self.async_request_refresh()

    async def _async_update_data(self):
        try:
            remaining = self._limited_until - self.hass.loop.time()
            if remaining > 0:
                raise Failure("limited", remaining)
            sample = await self.hass.async_add_executor_job(fetch, self._auth)
            async with self._lock:
                if self._shutdown_requested:
                    return self.latest
                now = now_local()
                validate(sample, self.latest)
                samples = self.samples.copy()
                if sample != self.latest:
                    if self.latest and sample["time"] == self.latest["time"]:
                        samples[-1] = sample
                    else:
                        samples.append(sample)
                    cutoff = (now - timedelta(days=400)).strftime(FMT)
                    samples = [s for s in samples if s["time"] >= cutoff][-5000:] or [sample]
                updated = {**self.record, "samples": samples, "last_success": now.strftime(FMT)}
                await save_verified(self.hass, self._store, updated)
                changed = sample != self.latest
                self.samples, self.record = samples, updated
                if changed or self._day != now.date():
                    self._compute(now)
                self._failure = None
                await self._notify(now)
                self.failures = 0
                return sample
        except Failure as err:
            code, delay = err.code, err.delay
        except OSError:
            code, delay = "storage", None
        self._failure = code
        self.failures += 1
        if code == "limited":
            self._limited_until = self.hass.loop.time() + delay
        elif code in ("auth", "anomaly", "rollback"):
            delay = max(3600, self.update_interval.total_seconds())
        else:
            delay = min(self.update_interval.total_seconds(), RETRIES[min(self.failures - 1, 4)])
        await self._notify(now_local())
        if self.failures > 1:
            self.async_update_listeners()
        retry = f"Retry in {int(delay)} s" if self.english else f"{int(delay)} 秒后重试"
        raise UpdateFailed(f"{self.messages[code]} · {retry}", retry_after=delay)
