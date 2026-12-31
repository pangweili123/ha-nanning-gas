# Usage, metrics and troubleshooting

[English home](../README.en.md) · [简体中文](usage.zh-Hans.md) · [Installation](install.en.md) · [Renew access](access.en.md)

## Reading the device page

New UI entries normally use `sensor.nanning_gas_<local prefix>_<suffix>`. The prefix varies per meter. Check the actual entity IDs on the device page, especially after renaming entities or migrating an older meter.

| Suffix | Meaning |
| --- | --- |
| `effegas` | Current balance, including negative values. |
| `gas`, `volume_m3` | Cumulative reading and a fixed metric copy. HA may convert the first to system units. The second stays in m³. |
| `datatime` | Meter report time in China local time. |
| `last_success`, `last_meter`, `last_balance` | Last successful query, last valid report timestamp and last valid balance. Available during an outage. |
| `status`, `stale`, `failures` | Data status, freshness and consecutive failures since the last load. |
| `today_gas`, `today_cost` | Today's usage and estimated cost. |
| `yesterday_gas`, `yesterday_cost` | Yesterday's usage and estimated cost. |
| `month_gas`, `month_cost` | Month to date, through the last reading. |
| `last_month_gas`, `last_month_cost` | Previous full calendar month. |
| `avg7_gas`, `avg7_cost` | Daily means over 7 days. |
| `avg30_gas`, `avg30_cost` | Daily means over 30 days. |
| `days_left` | Estimated days of gas credit remaining at recent observed spending rates. |
| `topup_amount`, `topup_time` | Latest observed net increase and the associated meter timestamp. |
| `button.…_refresh` | Fetch the latest reported data. Repeated presses within 20 seconds are combined. |

**Reading time versus query time.** A 06:00 report can still be the most recent reading in the afternoon. Last successful query tells you whether the service responded. After 36 hours without a new report, current readings are unavailable. Check the last valid readings instead. A dash on the dashboard means the calculation lacks reliable inputs.

## Worked example

Suppose consecutive daily readings move from 100.0 to 101.5 m³ and the balance falls from CNY 50 to CNY 45. Usage is 1.5 m³ and estimated spending is CNY 5, both attributed to the second reading date.

- The final sample of each day determines daily totals. If yesterday's reading is missing, a multi-day difference is never assigned to today.
- Month-to-date requires the previous month-end reading. The prior month needs both boundaries. The 7-day and 30-day means use today and the corresponding day exactly 7 or 30 days earlier. Interior gaps are allowed. The denominator is elapsed calendar days.
- A balance change from CNY 45 to CNY 90 shows a net increase of CNY 45. Consumption or adjustments may also have occurred. Spending intervals containing a visible increase remain unknown. Top-ups between reports can distort all estimates.
- Days left uses recent usable intervals within 7 and 30 days, excluding observed increases. When both rates are positive, the higher spending rate is used. No usable rate gives an unknown result. A non-positive balance gives zero.
- Per-meter sample storage covers roughly 400 days with a cap of 5,000 samples. HA Recorder follows its own retention settings.

## Polling and reminders

Use **Configure** on the entry to set the interval (300–86400 seconds, default 3600), enable balance and top-up reminders, or change the four strictly descending thresholds. Times use China local time.

| Default balance in CNY | Reminder schedule |
| --- | --- |
| 30 or more | No low-balance reminder |
| 20 to below 30 | 09:00 |
| 10 to below 20 | 09:00 and 19:00 |
| 5 to below 10 | 09:00, 12:00 and 19:00 |
| Below 5 | The same three slots, plus at most one urgent escalation per day on entry into this range |

Regular reminders are spaced at least 30 minutes apart. Urgent escalation has a 5-minute cooldown. Quiet hours are 21:00–08:00. After a recovery, only the most recent due slot is considered. Initial setup does not replay historical top-ups. Turning off balance reminders leaves fault notifications active. New installations use persistent HA notifications and have no preconfigured speaker targets.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| Marketplace or HACS cannot find the project | [Add it from a Marketplace link](install.en.md#marketplace) or [add a custom repository in HACS](install.en.md#hacs), depending on your Home Assistant version. You can also [install the ZIP](install.en.md#zip). |
| Missing from Add integration | Check the directory structure, HA version, browser cache and full HA restart. |
| Authorization expired | Check the linked meter and [renew access](access.en.md) on the existing entry. Other errors do not necessarily require a new token. |
| Network failure | Check DNS, time and Internet access on the HA host. Typical transient retries are 30, 60, 120, 240 and 300 seconds, returning to normal after success. |
| Rate limited | Respect the server delay. An absent or invalid wait time defaults to around an hour. Avoid repeated refreshes. |
| Stale or missing data | Compare the latest report in the Mini Program and verify the card and service. |
| Older timestamp, falling total or sudden jump | Suspicious readings are quarantined. For meter replacements, verify the new baseline and card, and preserve the previous meter history. |
| Storage error | Check free space and private storage permissions. Avoid making the configuration directory world-readable or writable. |
| Duplicate account | Reconfigure an existing card. Give each extra meter its own label. |
| Healthy integration with an empty chart | Verify that Recorder includes the entity. Charts need time to populate and estimates also require boundary readings. |
