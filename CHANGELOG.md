# 更新记录 · Changelog

## v2.0.0

### 简体中文

- 在 Home Assistant 界面添加和管理多张表。授权与历史分户保存，可在原条目更新令牌。
- 启动时网络未就绪也会保留已有实体。增加共享查询、自动退避、限流处理、过期与异常检测。
- 每张表有 25 个传感器和 1 个手动刷新按钮。提供用气量、估算支出、剩余天数和余额净增记录。
- 增加分档提醒、夜间静默、补提醒与重载去重，提供中英文安装说明及可选仪表盘模板。
- 安装包不含家庭配置、账号、充值凭证、抓包或登记设备。已有用户请先阅读[升级说明](docs/install.zh-Hans.md#upgrade)。

### English

- Add and manage multiple meters in the Home Assistant UI. Each meter has separate credentials and history, with in-place token renewal.
- Keep previously configured entities through startup network failures. Share a single query, retry with backoff and report rate limits, stale readings or anomalies.
- Each meter exposes 25 sensors and a manual refresh button for usage, estimated costs, days left and net balance increases.
- Add tiered reminders, quiet hours, catch-up and reload deduplication. Include Chinese and English guides and optional dashboard templates.
- The installation archive contains no household configuration, account values, payment records, captures or registered devices. Existing users should review the [upgrade notes](docs/install.en.md#upgrade).
