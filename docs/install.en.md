# From download to your first reading

[Home](../README.en.md) · [简体中文](install.zh-Hans.md)

You need Home Assistant administrator access, [your three authorization values](access.en.md) and a restorable backup. Pick **A or B** and then complete C. HACS is optional. This package is a custom integration, so the add-on store is the wrong installation screen.

<a id="zip"></a>
## A · Manual installation, including private repositories

### 1. Download and extract

Open the [v2.0.0 release](https://github.com/pangweili123/ha-nanning-gas/releases/tag/v2.0.0), expand **Assets** and download `nanning_gas-2.0.0.zip`. For a private repository, sign in to a GitHub account with access. If you have the file already, extract it on your computer.

- The installation archive opens directly into `custom_components`.
- If you downloaded GitHub's automatic `Source code (zip)`, first open the outer `ha-nanning-gas-2.0.0` folder and find `custom_components/nanning_gas`.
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

Open `custom_components/nanning_gas/manifest.json` and confirm that `domain` is `nanning_gas`. Watch for a duplicated `custom_components`, a second `nanning_gas` folder or an extra version directory. Continue to C.

<a id="hacs"></a>
## B · Install and update through HACS

**Prerequisite**　The GitHub repository must be public and HACS must be configured. [HACS cannot read private repositories](https://www.hacs.xyz/docs/faq/private_repositories/). If the repository is private and HACS reports 404 or cannot find it, use A. Never enter a gas service token into HACS.

1. If needed, follow the [official HACS installation guide](https://www.hacs.xyz/docs/use/download/download/) and confirm that HACS opens in the sidebar.
2. In HACS, open the upper-right **⋮ → Custom repositories** menu.
3. Enter `https://github.com/pangweili123/ha-nanning-gas`. Use the repository URL without a ZIP name, branch or `/releases` suffix.
4. Choose **Integration** as the type and select **Add**. Dashboard and Theme are different types.
5. Return to HACS and search for `Nanning Gas` or `南宁燃气`. Open the result and select **Download**. Choose a stable version, confirm and wait for completion.
6. When a restart is pending, continue to C. Adding a custom repository makes it discoverable. Downloading and configuring the integration are separate steps.

<a id="configure"></a>
## C · Restart and add the first meter

1. In **Settings → System**, open the power menu at the top right and select **Restart Home Assistant**. Schedule this for a time when a brief interruption to automations is acceptable. The host and router can stay on.
2. When HA returns, refresh the browser. Go to **Settings → Devices & services → Integrations → Add integration**. Search for `Nanning Gas` or `南宁燃气`. With My Home Assistant configured you can also [open the setup dialog](https://my.home-assistant.io/redirect/config_flow_start/?domain=nanning_gas).
3. Select the integration and confirm setup. Enter a meter name and the user ID, IC card number and access token from the [access guide](access.en.md). Keep any leading zeros in the card number. Use only meters you are authorized to manage.
4. Select **Submit** once. HA requests a current reading. On success, optionally choose an area and finish. If validation fails, correct the indicated issue and re-enter masked fields.
5. Open the device. Each meter should provide 25 sensors and one button. Verify the balance, last successful query, data status and last valid reading. Statistics may be empty at first.

![Add a gas meter dialog in the isolated environment with blank credentials](form-en.png)

**Second meter**　Add another integration entry with a different name and card. For a token change, choose **Reconfigure** on the existing entry. Removing the entry clears its credentials and local sample history.

<a id="dashboard"></a>
## D · Optional dashboard

1. Open the meter's Data status entity and copy its entity ID from settings. An example is `sensor.nanning_gas_0123456789_status`. The middle portion is generated locally.
2. Remove the initial `sensor.` and final `status`. The example prefix is `nanning_gas_0123456789_`. **Keep the trailing underscore.**
3. Copy the [English template](../examples/dashboard.en.yaml). Replace every `nanning_gas_example_` in your copy with the meter's actual prefix. The example ID will not work as-is.
4. In **Settings → Dashboards**, create a blank dashboard, open it, enter edit mode and select **⋮ → Raw configuration editor**. Paste only into the new empty dashboard and save. Replacing an existing dashboard's configuration would overwrite its views.
5. Check the balance, units and reading table. If a card reports a missing entity, use the actual ID from the device page for any renamed entities. You can make a separate dashboard per meter.

The templates target new UI entries. Existing migrated meters should keep their dashboard and verify entity IDs individually.

<a id="upgrade"></a>
## Updating, rolling back and troubleshooting

- **Before updates** make a restorable HA backup. Keep the existing integration entry. Only replace `custom_components/nanning_gas`. Preserve the rest of `custom_components` and `.storage`.
- **Manual updates** require a backup of the old component outside the configuration directory. Replace its folder with the new version, restart HA and check the readings. For HACS-managed installations, update through HACS.
- **Older YAML installations** have no general migration tool in this release. A plain YAML credential block is not imported automatically. Back up first, make sure you can renew access, add the meter in the UI and verify automations. Already migrated entries retain a compatibility path.
- **Rollback** by restoring the previous component and restarting HA. If storage or entry formats changed, restore the matching data from backup. A full backup restore will also affect unrelated changes.
- **Missing integration**? Check the path, HA version and full restart. Refresh the browser. Search for `nanning_gas` in Settings → System → Logs. See [troubleshooting](usage.en.md).

See [Home Assistant configuration directory](https://www.home-assistant.io/docs/configuration/) and [HACS custom repositories](https://www.hacs.xyz/docs/faq/custom_repositories/).
