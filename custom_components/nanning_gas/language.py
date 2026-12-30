"""English display text for installations that do not use Chinese."""
LABELS = {
    "effeGas": "Balance",
    "gas": "Total gas consumption",
    "dataTime": "Meter reading time",
    "volume_m3": "Total gas (metric)",
    "status": "Data status",
    "last_success": "Last successful query",
    "last_balance": "Last valid balance",
    "last_meter": "Last valid reading",
    "stale": "Reading freshness",
    "failures": "Consecutive failures",
    "days_left": "Estimated days left",
    "topup_amount": "Estimated net balance increase",
    "topup_time": "Reading at last balance increase",
    "refresh": "Refresh now",
}
for period, name in (("today", "Today"), ("yesterday", "Yesterday"),
                     ("month", "This month"), ("last_month", "Last month"),
                     ("avg7", "7-day daily mean"), ("avg30", "30-day daily mean")):
    LABELS[period + "_gas"] = f"{name} · gas usage"
    LABELS[period + "_cost"] = f"{name} · estimated cost"

EN_STATUS = {
    "ok": "Current",
    "stale": "No new reading for over 36 hours",
    "network": "Cannot reach the gas service",
    "auth": "Authorization expired. Reconfigure the meter.",
    "service": "Gas service error",
    "limited": "Rate limited. Waiting to retry.",
    "invalid": "Invalid meter response",
    "rollback": "Reading timestamp moved backwards",
    "anomaly": "Unusual meter total. Check the meter.",
    "storage": "Could not save the meter history",
}


def english_notice(kind, balance):
    amount = f"CNY {balance:.2f}"
    if kind == "topup":
        return f"Your balance increased. The new balance is {amount}."
    if kind == "urgent":
        return f"Very low gas balance ({amount}). Please top up soon."
    return f"Low gas balance ({amount}). Please check your account."
