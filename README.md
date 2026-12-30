<img src="custom_components/nanning_gas/brand/icon.png" width="72" alt="南宁燃气">

# 南宁燃气 · Nanning Gas

**简体中文** · [English guide](README.en.md) · [安装图解](docs/install.zh-Hans.md) · [授权与隐私](docs/access.zh-Hans.md) · [使用与排错](docs/usage.zh-Hans.md)

在 Home Assistant 里查看中燃在线燃气表的余额、累计用量和抄表时间。每张卡独立管理，支持统计、手动查询、低余额提醒和故障恢复。此项目是社区维护的只读集成，与燃气公司、微信和 Home Assistant 官方均无隶属关系。

> **安装之前先确认两件事。** 你需要能在中燃在线查询的兼容燃气表，以及本人有效的用户 ID、IC 卡号和访问令牌。集成不提供微信登录或自动获取令牌的功能。请先读[授权说明](docs/access.zh-Hans.md)，没有这些参数时暂缓安装。

## 第一次安装

| 使用场景 | 推荐路径 |
| --- | --- |
| 仓库私有，已获得访问权限或拿到安装包 | [下载 ZIP 并手动安装](docs/install.zh-Hans.md#zip) |
| 仓库已公开，已经安装 HACS | [在 HACS 添加自定义仓库](docs/install.zh-Hans.md#hacs) |
| 尚未安装 HACS | 可直接手动安装，或先看 [HACS 安装指南](https://www.hacs.xyz/docs/use/download/download/) |
| 已经有旧版 | [先备份，确认授权与升级路径](docs/install.zh-Hans.md#upgrade) |

1. 下载 [v2.0.0 的安装包](https://github.com/pangweili123/ha-nanning-gas/releases/tag/v2.0.0) 或用 HACS 下载。**私有仓库不支持 HACS 直接下载。**
2. 手动安装时，确认 `configuration.yaml` 所在目录下面有 `custom_components/nanning_gas/manifest.json`。
3. 重启 Home Assistant。在 **设置 → 设备与服务 → 添加集成** 搜索 `Nanning Gas` 或 `南宁燃气`。
4. 填入名称和三项授权信息。添加成功后，打开设备页核对余额和抄表时间。无需在 YAML 中填写密码。
5. 想显示下方示例页面，再按[仪表盘步骤](docs/install.zh-Hans.md#dashboard)导入模板，并替换为你的实体前缀。

推荐 Home Assistant Core 2026.2.3 或更高版本。隔离测试使用 2026.2.3 和模拟接口。兼容性取决于所在城市、燃气表类型和服务方接口，项目没有覆盖所有城市和型号。

## 能看到什么

每张表提供 **25 个传感器和 1 个查询按钮**。

- **当前读数**　余额、累计用气量、独立公制读数和燃气表上报时间。
- **统计**　今日、昨日、本月、上月、7 天与 30 天日均用气和估算支出。区间缺失时留空，避免误读为零。
- **提醒**　低余额四档阈值、估算的余额增加、夜间静默和重启去重。默认使用 Home Assistant 持久通知。
- **自检**　区分连接失败、授权问题、限流、过期读数及异常累计量。断网时仍能查看上次有效余额。
- **多户管理**　每张表使用独立的授权、历史和提醒记录。更新令牌不必删除设备。

**费用、充值净增与剩余天数均为估算。** 表计可能每天才上报一次，点击查询无法强制抄表。付款和账单以燃气服务方的记录为准。

<details>
<summary>查看手机版示例（模拟数据）</summary>

<img src="docs/demo-zh.png" width="340" alt="模拟数据展示余额、抄表记录、费用表和余额趋势">

</details>

## 维护与反馈

- [完整实体清单、计算示例与排错](docs/usage.zh-Hans.md)
- [中英文更新记录](CHANGELOG.md) · [本地验证与打包](CONTRIBUTING.md) · [MIT 许可](LICENSE)
- 提交问题前，请移除授权、卡号、用户 ID、家庭地址、设备名称、内网地址、账单和精确读数。不要上传抓包、配置目录、数据库或完整日志。
