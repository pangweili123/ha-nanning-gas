"""Decide which gas-balance announcement is due using local Shanghai time."""

from datetime import datetime, timedelta
from math import isfinite


_TIMESTAMP = "%Y-%m-%d %H:%M:%S"
_NOTICE_INTERVAL = timedelta(minutes=30)
_URGENT_INTERVAL = timedelta(minutes=5)
_TOPUP_MAX_AGE = timedelta(days=1)


def _timestamp(value: object) -> datetime | None:
    if isinstance(value, str):
        try:
            return datetime.strptime(value, _TIMESTAMP)
        except ValueError:
            pass
    return None


def _latest_slot(hour: int, balance: float, limits: tuple[float, float, float, float]) -> int:
    low, medium, high, _ = limits
    if hour >= 19 and balance < medium:
        return 19
    if hour >= 12 and balance < high:
        return 12
    if hour >= 9 and balance < low:
        return 9
    return 0


def _yuan(amount: float) -> str:
    return f"{amount:.2f}".rstrip("0").rstrip(".")


def decide(
    now: datetime,
    balance: float,
    meter_time: str,
    topup_amount: float | None,
    topup_time: str | None,
    memory: dict,
    thresholds: tuple[float, float, float, float] = (30, 20, 10, 5),
) -> tuple[dict, dict | None]:
    """Return persistent state and at most one announcement for this poll.

    Persist changed state even when the announcement is None. A top-up's
    timestamp denotes the meter reading that showed the positive change.
    """
    state = memory.copy()
    now = now.replace(tzinfo=None)
    reading = _timestamp(meter_time)
    previous_reading = _timestamp(state.get("meter_time"))
    if reading is None or reading > now or not isfinite(balance):
        return state, None
    if previous_reading is not None and reading < previous_reading:
        return state, None

    day = now.date().isoformat()
    critical = balance < thresholds[3]
    if critical and not state.get("critical"):
        if state.get("urgent_day") != day or now.hour >= 21:
            state["pending_urgent"] = True
    if not critical:
        state.pop("pending_urgent", None)
    state["critical"] = critical
    state["meter_time"] = meter_time
    previous_balance = state.get("balance")
    state["balance"] = balance

    topup = _timestamp(topup_time)
    if previous_reading == reading and previous_balance is not None and balance > previous_balance:
        increase = round(balance - previous_balance, 2)
        if increase > 0:
            state["pending_topup"] = {"time": now.strftime(_TIMESTAMP), "amount": increase}
    if (
        previous_reading is not None
        and topup is not None
        and previous_reading < topup <= reading
        and now - topup < _TOPUP_MAX_AGE
        and topup_amount is not None
        and isfinite(topup_amount)
        and topup_amount > 0
    ):
        state["pending_topup"] = {"time": topup_time, "amount": topup_amount}
    pending_topup = state.get("pending_topup")
    if pending_topup is not None:
        event_time = _timestamp(pending_topup.get("time"))
        if event_time is None or now - event_time >= _TOPUP_MAX_AGE:
            state.pop("pending_topup")
            pending_topup = None

    if not 8 <= now.hour < 21:
        return state, None

    slot = _latest_slot(now.hour, balance, thresholds)
    previous_slot = state.get("last_slot", 0) if state.get("slot_day") == day else 0
    slot_due = slot > previous_slot
    last_notice = _timestamp(state.get("last_notice"))
    elapsed = now - last_notice if last_notice is not None else timedelta.max
    amount = _yuan(balance)

    if (
        state.get("pending_urgent")
        and state.get("urgent_day") != day
        and elapsed >= _URGENT_INTERVAL
    ):
        kind = "urgent"
        message = f"燃气余额仅剩{amount}元，请尽快充值，避免影响用气。"
        state["urgent_day"] = day
        state.pop("pending_urgent")
    elif elapsed >= _NOTICE_INTERVAL and pending_topup is not None:
        kind = "topup"
        increase = _yuan(pending_topup["amount"])
        message = f"燃气余额估计增加了{increase}元，当前余额{amount}元。"
        state.pop("pending_topup")
    elif elapsed >= _NOTICE_INTERVAL and slot_due:
        kind = "low"
        message = f"燃气余额还剩{amount}元，请及时充值。"
    else:
        return state, None

    if kind != "topup" and slot_due:
        # Cover the latest due slot and discard any earlier slots for today.
        state["slot_day"] = day
        state["last_slot"] = slot
    state["last_notice"] = now.strftime(_TIMESTAMP)
    return state, {"kind": kind, "text": message}
