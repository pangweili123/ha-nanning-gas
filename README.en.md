<img src="custom_components/nanning_gas/brand/icon.png" width="72" alt="Nanning Gas">

# Nanning Gas · 南宁燃气

**English** · [简体中文](README.md) · [Installation](docs/install.en.md) · [Access and privacy](docs/access.en.md) · [Usage and troubleshooting](docs/usage.en.md)

View your Zhongran Online meter balance, total gas consumption and reading time in Home Assistant. Each meter has its own settings, history, reminders and recovery state. This is an independent, read-only community integration. It has no affiliation with the utility, WeChat or Home Assistant.

> **Check before installing.** You need a compatible meter visible in Zhongran Online, your own valid user ID, IC card number and access token. The integration cannot log into WeChat or obtain a token for you. Read the [access guide](docs/access.en.md) before installing if any field is missing.

## First installation

| Situation | Recommended route |
| --- | --- |
| Private repository with access, or a downloaded installation archive | [Install the ZIP manually](docs/install.en.md#zip) |
| Public repository and HACS already installed | [Add a custom repository in HACS](docs/install.en.md#hacs) |
| No HACS yet | Use the manual route or [install HACS](https://www.hacs.xyz/docs/use/download/download/) |
| Existing installation | [Back up and check the upgrade path](docs/install.en.md#upgrade) |

1. Get the [v2.0.0 installation archive](https://github.com/pangweili123/ha-nanning-gas/releases/tag/v2.0.0) or download via HACS. **HACS cannot download from a private repository.**
2. For a manual installation, check that `custom_components/nanning_gas/manifest.json` exists relative to the folder containing `configuration.yaml`.
3. Restart Home Assistant. Open **Settings → Devices & services → Add integration** and search for `Nanning Gas` or `南宁燃气`.
4. Enter a label and the three authorization fields. Open the device and check its balance and reading time. No credentials need to be added to YAML.
5. To reproduce the optional dashboard, follow the [dashboard instructions](docs/install.en.md#dashboard) and replace the example entity prefix with your meter's prefix.

Use Home Assistant Core 2026.2.3 or later. The isolated test environment used 2026.2.3 with simulated responses. Compatibility depends on the local utility, meter model and provider API. Other cities and meter models may behave differently.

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
