# Zhongran Online access and privacy

[English home](../README.en.md) · [简体中文](access.zh-Hans.md) · [Installation](install.en.md)

## Check compatibility first

This project reads the latest report for your own meter through an existing Zhongran Online query service. It never asks for your WeChat password, SMS code, payment PIN or bank details. It cannot initiate payments, top up a meter or operate a valve.

During the original setup the user saw **WeChat for PC → Mini Programs → 中燃在线 (Zhongran Online) → Home → 燃气纳费 (gas payment) → 使用互联网远程充值 (remote top-up)**. Labels can vary by region, meter and app version. Use the account you own to check the linked meter and service availability. **No payment is necessary.**

### Where the token comes from

The original token came from the owner's signed-in Zhongran Online Mini Program session. The owner identified the field in their own client network records. This integration does not capture traffic, intercept sign-ins or export tokens. The payment menu is a navigation reference and may never display a token.

We have not verified a public third-party token issuance, sign-in or renewal flow. Proceed if you already have all three valid values through an authorized channel. Otherwise, ask your utility whether it offers personal data access. Do not substitute a WeChat password, receipt, Home Assistant long-lived token or GitHub token.

## Where to enter the values

After installation and restart, go to **Settings → Devices & services → Add integration → Nanning Gas**. Enter the values only on your own trusted Home Assistant instance.

| Field | Related name | Meaning and checks |
| --- | --- | --- |
| Meter name | `name` | A unique label of 1 to 40 characters, such as “Demo A”. Avoid addresses and phone numbers. |
| User ID | `user_id` / `userId` | The utility account identifier. This differs from both a WeChat nickname and an IC card number. |
| IC card number | `ic_card_code` / `icCardCode` | The card identifier associated with the authorized meter. Preserve leading zeros. A customer number may be a different identifier. |
| Access token | `access_token` / `accessToken` | Your valid authorization value alone, without field names, quotes, request text or extra prefixes. |

![Configuration form with all sensitive fields empty](form-en.png)

On submission the integration checks that it can read a valid balance, cumulative volume and meter timestamp. Re-enter masked fields after validation failures. Never try identifiers belonging to someone else. After setup compare the same meter and timestamp in the Mini Program.

## Renewing access

1. If Data status reports expired authorization, confirm your account and linked meter. For a network error, a rate limit or missing data, use the [troubleshooting guide](usage.en.md) first.
2. Obtain a replacement value through a channel permitted by the provider. The provider controls expiration. There is no guaranteed lifetime.
3. Open **Settings → Devices & services → Nanning Gas → the affected entry → ⋮ → Reconfigure**. Leave User ID blank if unchanged, enter the new token and submit.
4. Check Last successful query and Data status. Add a new entry for another card. Keep the existing entry when changing a token. A failed validation leaves the previous credentials in place.

## Data flow

- The integration sends your user ID, card identifier and token to `zrds.95007.com` over HTTPS. It declines redirects. No project-operated proxy is involved, and the integration does not send credentials to GitHub.
- Credentials and history use separate per-meter Home Assistant private storage. File permission checks do not encrypt the contents. Protect your host, remote access and backups, as administrators and backup holders may be able to read them.
- Names, readings, notifications and past states may be visible in HA, Recorder, dashboards, automations or to other authorized users. Limit dashboard visibility as appropriate.
- Support requests need only software versions, installation method, a sanitized error category and reproduction steps. **Never publish network captures, headers, complete logs, filled forms, bills, `.storage` or your configuration directory.**
- If you suspect disclosure, ask the provider to revoke or rotate access, then reconfigure the entry. Deleting a public message cannot invalidate a copied token.
