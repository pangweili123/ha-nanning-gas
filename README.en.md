<img src="custom_components/nanning_gas/brand/icon.png" width="72" alt="Nanning Gas">

# Nanning Gas · 南宁燃气

**English** · [简体中文](README.md) · [Installation](docs/install.en.md) · [Access and privacy](docs/access.en.md) · [Usage and troubleshooting](docs/usage.en.md)

View your Zhongran Online meter balance, total gas consumption and reading time in Home Assistant. Each meter has its own settings, history, reminders and recovery state. This is an independent, read-only community integration. It has no affiliation with the utility, WeChat or Home Assistant.

> **Check before installing.** You need a compatible meter visible in Zhongran Online, your own valid user ID, IC card number and access token. The integration cannot log into WeChat or obtain a token for you. Read the [access guide](docs/access.en.md) before installing if any field is missing.

## First installation

| Situation | Recommended route |
| --- | --- |
| Home Assistant 2026.11 or later | [Add from link in Settings → Marketplace](docs/install.en.md#marketplace) |
| Home Assistant 2026.2.3 through 2026.10 with HACS installed | [Add a custom repository in HACS](docs/install.en.md#hacs) |
| Prefer to copy the files yourself | [Install the ZIP manually](docs/install.en.md#zip) |
| Existing installation | [Back up and check the upgrade path](docs/install.en.md#upgrade) |

For Marketplace or HACS, add `https://github.com/pangweili123/ha-nanning-gas` as a custom repository. For manual installation, download `nanning_gas-2.0.1.zip` from the [v2.0.1 release](https://github.com/pangweili123/ha-nanning-gas/releases/tag/v2.0.1).

After installing the files, [set up the meter](docs/install.en.md#configure) with the three authorization values and check its balance and reading time. You can also add the [optional dashboard](docs/install.en.md#dashboard).

The minimum supported version is Home Assistant Core 2026.2.3. Compatibility depends on the local utility, meter model and provider API.

## What you get

Each meter exposes **25 sensors and one refresh button**.

- **Current readings** include balance, total gas consumption, a separate metric reading and the meter timestamp.
- **Statistics** cover today, yesterday, this month, last month and daily means over 7 and 30 days. Missing intervals remain unknown.
- **Reminders** provide four balance thresholds, estimated balance increases, quiet hours and deduplication across restarts. New meters use persistent Home Assistant notifications.
- **Diagnostics** distinguish network failures, expired access, rate limits, stale data and suspicious totals. The last valid balance remains visible during outages.
- **Multiple accounts** have separate credentials, history and reminders. Renew a token without removing the device.

**Costs, net balance increases and days left are estimates.** Some meters report daily. Refreshing cannot force a new reading. Use the utility's payment and billing records for reconciliation.

<details>
<summary>Mobile dashboard preview with simulated readings</summary>

<img src="docs/demo-en.png" width="340" alt="Demo balance, reading history, costs and balance graph">

</details>

## Maintenance and support

- [Full entity reference, examples and troubleshooting](docs/usage.en.md)
- [Bilingual changelog](CHANGELOG.md) · [Testing and packaging](CONTRIBUTING.md) · [MIT license](LICENSE)
- Remove credentials, account and card identifiers, addresses, device names, private network details, bills and exact readings from issue reports. Never attach traffic captures, config directories, databases or unredacted logs.
