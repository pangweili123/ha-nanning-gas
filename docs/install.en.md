# From download to your first reading

[Home](../README.en.md) · [简体中文](install.zh-Hans.md)

You need Home Assistant administrator access, [your three authorization values](access.en.md) and a restorable backup. The minimum supported version is Home Assistant Core 2026.2.3. Choose one installation route, then [set up your first meter](#configure).

- [Marketplace](#marketplace) for Home Assistant 2026.11 or later.
- [HACS](#hacs) for Home Assistant 2026.2.3 through 2026.10.
- [Manual ZIP installation](#zip) for all supported versions.

<a id="zip"></a>
## A · Manual ZIP installation

### 1. Download and extract

Open the [v2.0.1 release](https://github.com/pangweili123/ha-nanning-gas/releases/tag/v2.0.1), expand **Assets** and download `nanning_gas-2.0.1.zip`. You can check the downloaded file against `SHA256SUMS.txt` on the same page.

- The installation archive opens directly into `custom_components`.
- If you downloaded GitHub's automatic `Source code (zip)`, first open the outer `ha-nanning-gas-2.0.1` folder and find `custom_components/nanning_gas`.
- Copy only the `nanning_gas` directory. Keep the repository root, tests, docs and examples outside the configuration directory.

### 2. Locate your Home Assistant configuration directory

Open **Settings → System → Repairs → ⋮ → System information** and find the configuration directory. Look for the folder that already contains the active `configuration.yaml`.

| Installation | Where to look |
| --- | --- |
| Home Assistant OS | Use an existing Samba share or a file editor with access to HA configuration. Some editors show the same directory as `/homeassistant`. |
| Docker / Container | In your volume mappings find the host path or named volume mounted at `/config`. Use persistent storage so the files survive container recreation. |
| Other | Use the configuration directory listed in System information. The HA process needs read access to the component and write access to private storage. |

### 3. Copy and verify the directory structure

Create `custom_components` inside the configuration folder if needed. Preserve any other integrations already there. Copy the entire extracted `nanning_gas` directory into it.

```text
configuration directory/
├── configuration.yaml
└── custom_components/
    └── nanning_gas/
        ├── __init__.py
        ├── manifest.json
        ├── config_flow.py
        ├── sensor.py
        ├── button.py
        ├── translations/
        ├── brand/
        └── …remaining package files
```

Open `custom_components/nanning_gas/manifest.json` and confirm that `domain` is `nanning_gas` and `version` is `2.0.1`. Continue to C.

<a id="marketplace"></a>
## B · Install from a Marketplace link (Home Assistant 2026.11 or later)

1. Go to **Settings → Marketplace** and select **Add from link** in the upper-right corner.
2. Connect GitHub if prompted, enter `https://github.com/pangweili123/ha-nanning-gas` and select **Add**. If asked for a type, choose **Integration**. Enter the gas service credentials only in the gas meter setup form.
3. Open the newly added **Nanning Gas / 南宁燃气** project. Select **Install**, verify the version and confirm. If you land in the gas meter setup form, start at step 3 in section C. Otherwise, restart if prompted and start at step 2.

Home Assistant 2026.11 automatically migrates existing HACS installations and custom repositories to the Marketplace. For subsequent releases, install the update under **Settings → Updates** and follow the restart prompt. See the [Home Assistant Marketplace guide](https://www.home-assistant.io/integrations/marketplace/#custom-repositories).

<a id="hacs"></a>
## B · Download through HACS (Home Assistant 2026.2.3 through 2026.10)

If you already have HACS, start at step 2. Enter the gas service credentials only in the gas meter setup form.

1. If needed, follow the [official HACS installation guide](https://www.hacs.xyz/docs/use/download/download/) and confirm that HACS opens in the sidebar.
2. In HACS, open the upper-right **⋮ → Custom repositories** menu.
3. Enter `https://github.com/pangweili123/ha-nanning-gas`. Use the repository URL without a ZIP name, branch or `/releases` suffix.
4. Choose **Integration** as the type and select **Add**.
5. Return to HACS and search for `Nanning Gas` or `南宁燃气`. Open the result and select **Download**. Choose a stable version, confirm and wait for completion, then continue to C.

<a id="configure"></a>
## C · Set up the first meter

1. After a manual or HACS download, open the power menu in **Settings → System** and select **Restart Home Assistant**. Schedule this for a time when a brief interruption to automations is acceptable.
2. When HA returns, refresh the browser. Go to **Settings → Devices & services → Integrations → Add integration**. Search for `Nanning Gas` or `南宁燃气`. With My Home Assistant configured you can also [open the setup dialog](https://my.home-assistant.io/redirect/config_flow_start/?domain=nanning_gas).
3. In the gas meter form, enter a meter name and the user ID, IC card number and access token from the [access guide](access.en.md). Keep any leading zeros in the card number. Use only meters you are authorized to manage.
4. Select **Submit** once. HA requests a current reading. On success, optionally choose an area and finish. If validation fails, correct the indicated issue and re-enter masked fields.
5. Open the device. Each meter should provide 25 sensors and one button. Verify the balance, last successful query, data status and last valid reading. Statistics may be empty at first.

![Add a gas meter dialog in the isolated environment with blank credentials](form-en.png)

**Second meter**　Add another integration entry with a different name and card. For a token change, choose **Reconfigure** on the existing entry. Removing the entry clears its credentials and local sample history.

<a id="dashboard"></a>
## D · Optional dashboard

1. Open the meter's Data status entity and copy its entity ID from settings. An example is `sensor.nanning_gas_demo_status`. The middle portion is generated locally.
2. Remove the initial `sensor.` and final `status`. The example prefix is `nanning_gas_demo_`. **Keep the trailing underscore.**
3. Copy the [English template](../examples/dashboard.en.yaml). Replace every `nanning_gas_example_` in your copy with the meter's actual prefix. The example ID will not work as-is.
4. In **Settings → Dashboards**, create a blank dashboard, open it, enter edit mode and select **⋮ → Raw configuration editor**. Paste only into the new empty dashboard and save. Replacing an existing dashboard's configuration would overwrite its views.
5. Check the balance, units and reading table. If a card reports a missing entity, use the actual ID from the device page for any renamed entities. You can make a separate dashboard per meter.

The templates target new UI entries. Existing migrated meters should keep their dashboard and verify entity IDs individually.

<a id="upgrade"></a>
## Updating, rolling back and troubleshooting

- **Before updates** make a restorable HA backup. Keep the existing integration entry. Only replace `custom_components/nanning_gas`. Preserve the rest of `custom_components` and `.storage`.
- **Marketplace or HACS updates** use the same installation channel. Marketplace updates appear under **Settings → Updates**. Restart when prompted and check the readings.
- **Manual updates** require a backup of the old component outside the configuration directory. Replace its folder with the new version, restart HA and check the readings.
- **Older YAML installations** have no general migration tool in this release. A plain YAML credential block is not imported automatically. Back up first, make sure you can renew access, add the meter in the UI and verify automations. Already migrated entries retain a compatibility path.
- **Rollback** by restoring the previous component and restarting HA. If storage or entry formats changed, restore the matching data from backup. A full backup restore will also affect unrelated changes.
- **Missing integration**? Check the path, HA version and full restart. Refresh the browser. Search for `nanning_gas` in Settings → System → Logs. See [troubleshooting](usage.en.md).

See [Home Assistant configuration directory](https://www.home-assistant.io/docs/configuration/) and [HACS custom repositories](https://www.hacs.xyz/docs/faq/custom_repositories/).
