"""Calculate gas metrics from timestamped meter readings in China local time."""

from dataclasses import dataclass
from datetime import date, datetime
from math import isfinite
from typing import Literal


@dataclass(frozen=True, slots=True)
class _Reading:
    time: datetime
    gas: float | None
    balance: float | None


def _number(value: object) -> float | None:
    if isinstance(value, bool):
        return None
    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError):
        return None
    return number if isfinite(number) else None


def _parse(samples: list[dict], today: date) -> list[_Reading]:
    by_time: dict[datetime, _Reading] = {}
    for sample in samples:
        if not isinstance(sample, dict):
            continue
        try:
            stamp = datetime.strptime(sample.get("time"), "%Y-%m-%d %H:%M:%S")
        except (TypeError, ValueError):
            continue
        if stamp.date() > today:
            continue

        gas = _number(sample.get("gas"))
        if gas is not None and gas < 0:
            gas = None
        balance = _number(sample.get("balance"))
        prior = by_time.get(stamp)
        if prior is not None:
            gas = prior.gas if gas is None else gas
            balance = prior.balance if balance is None else balance
        if gas is not None or balance is not None:
            by_time[stamp] = _Reading(stamp, gas, balance)
    return [by_time[stamp] for stamp in sorted(by_time)]


def _change(
    readings: list[_Reading],
    start: int | None,
    end: int | None,
    metric: Literal["gas", "balance"],
) -> float | None:
    if start is None or end is None:
        return None
    first = getattr(readings[start], metric)
    last = getattr(readings[end], metric)
    if first is None or last is None:
        return None

    # A decrease in the meter or increase in the balance makes the delta unreliable.
    direction = 1 if metric == "gas" else -1
    previous = first
    for index in range(start + 1, end + 1):
        current = getattr(readings[index], metric)
        if current is None:
            continue
        if direction * (current - previous) < 0:
            return None
        previous = current

    change = direction * (last - first)
    return abs(change) if isfinite(change) else None


def _topup(readings: list[_Reading]) -> tuple[float | None, str | None]:
    previous_balance = None
    amount = time = None
    for reading in readings:
        balance = reading.balance
        if balance is None:
            continue
        if previous_balance is not None and balance > previous_balance:
            increase = balance - previous_balance
            if isfinite(increase):
                amount = round(increase, 2)
                time = reading.time.isoformat(sep=" ", timespec="seconds")
        previous_balance = balance
    return amount, time


def _days_left(readings: list[_Reading], daily: dict[int, int]) -> float | None:
    if not readings or readings[-1].balance is None:
        return None
    balance = readings[-1].balance
    if balance <= 0:
        return 0.0

    latest_day = next(reversed(daily))
    observed_days = [
        day for day, index in daily.items()
        if latest_day - day <= 30 and readings[index].balance is not None
    ]
    cost7 = cost30 = 0.0
    elapsed7 = elapsed30 = 0
    for start, end in zip(observed_days, observed_days[1:]):
        cost = _change(readings, daily[start], daily[end], "balance")
        if cost is None:
            continue
        elapsed = end - start
        cost30 += cost
        elapsed30 += elapsed
        if latest_day - start <= 7:
            cost7 += cost
            elapsed7 += elapsed

    # Prefer the higher rate when both observation windows support an estimate.
    rates = [
        cost / elapsed for cost, elapsed in ((cost7, elapsed7), (cost30, elapsed30))
        if elapsed and cost > 0 and isfinite(cost)
    ]
    rate = max(rates, default=0.0)
    if rate == 0:
        return None
    remaining = balance / rate
    return round(remaining, 1) if isfinite(remaining) else None


def compute(samples: list[dict], today: date) -> dict:
    """Return metrics from the last reading per calendar day.

    Period totals need both boundary readings. Averages also need exact
    calendar endpoints and divide by elapsed days, including gaps. Month to
    date ends on the latest observed day in the current month. Spending is
    estimated from balance decreases in periods with no observed recharge.
    The recharge amount is the latest observed net balance increase, and its
    timestamp is when that increase was observed. Days left is based on the
    latest balance and spending rates from recent intervals without an
    observed recharge. Missing or unreliable metrics are returned as None.
    """
    readings = _parse(samples, today)
    daily = {reading.time.date().toordinal(): index for index, reading in enumerate(readings)}
    today_day = today.toordinal()
    month_start = today.replace(day=1).toordinal()
    last_month_end = month_start - 1
    previous_month_end = (
        date.fromordinal(last_month_end).replace(day=1).toordinal() - 1
        if last_month_end else 0
    )
    latest_day = next(reversed(daily), 0)
    month_latest = latest_day if latest_day >= month_start else 0
    periods = {
        "today": (today_day - 1, today_day, 1),
        "yesterday": (today_day - 2, today_day - 1, 1),
        "month": (last_month_end, month_latest, 1),
        "last_month": (previous_month_end, last_month_end, 1),
        "avg7": (today_day - 7, today_day, 7),
        "avg30": (today_day - 30, today_day, 30),
    }

    metrics = {}
    for name, (start_day, end_day, divisor) in periods.items():
        start, end = daily.get(start_day), daily.get(end_day)
        gas = _change(readings, start, end, "gas")
        cost = _change(readings, start, end, "balance")
        gas_precision, cost_precision = (4, 4) if divisor > 1 else (3, 2)
        metrics[f"{name}_gas"] = None if gas is None else round(gas / divisor, gas_precision)
        metrics[f"{name}_cost"] = None if cost is None else round(cost / divisor, cost_precision)
    metrics["days_left"] = _days_left(readings, daily)
    metrics["topup_amount"], metrics["topup_time"] = _topup(readings)
    return metrics
