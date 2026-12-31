# 从下载到第一条燃气读数

[返回首页](../README.md) · [English](install.en.md)

准备好 Home Assistant 管理员权限、[三项授权参数](access.zh-Hans.md)和可恢复的备份。最低支持 Home Assistant Core 2026.2.3。任选一种安装方式，再[配置第一张燃气表](#configure)。

- [市场（Marketplace）](#marketplace)适用于 Home Assistant 2026.11 及更新版本。
- [HACS](#hacs)适用于 Home Assistant 2026.2.3 至 2026.10。
- [手动安装 ZIP](#zip)适用于所有受支持版本。

<a id="zip"></a>
## A · 手动安装 ZIP

### 1. 下载安装包

打开 [v2.0.1 发布页](https://github.com/pangweili123/ha-nanning-gas/releases/tag/v2.0.1)，展开 **Assets**，下载 `nanning_gas-2.0.1.zip`。用同页的 `SHA256SUMS.txt` 可以核对下载文件。

- 专用安装包的顶层是 `custom_components`。先在电脑上解压。
- 如果下载的是 GitHub 自动生成的 `Source code (zip)`，先打开最外层 `ha-nanning-gas-2.0.1` 目录，再找到 `custom_components/nanning_gas`。
- 只复制里面的 `nanning_gas` 文件夹。不要把仓库根目录、测试、文档或示例直接放进配置目录。

### 2. 找到 Home Assistant 的配置目录

打开 **设置 → 系统 → 修复 → 右上角 ⋮ → 系统信息**，查看配置目录。最可靠的标志是里面已有正在使用的 `configuration.yaml`。

| 安装方式 | 怎么找到 |
| --- | --- |
| Home Assistant OS | 用已有的 Samba 共享打开配置目录，或使用可管理 HA 文件的编辑器。有些编辑器显示 `/homeassistant`。 |
| Docker / Container | 在容器设置的卷映射里找容器路径 `/config` 对应的宿主机目录或命名卷。把文件放在持久化配置里，容器重建后才会保留。 |
| 其他运行方式 | 使用系统信息显示的配置目录，并确认运行 HA 的用户有权读取插件、写入私有存储。 |

### 3. 复制并检查层级

在配置目录中新建 `custom_components`，如果已经有这个目录就直接打开，保留其他集成。把解压出的 `nanning_gas` 整个文件夹复制进去。

```text
配置目录/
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
        └── …其他随包文件
```

能直接打开 `custom_components/nanning_gas/manifest.json`，并看到 `domain` 为 `nanning_gas`、`version` 为 `2.0.1`，就说明层级和版本正确。现在跳到 C。

<a id="marketplace"></a>
## B · 从市场链接安装（Home Assistant 2026.11 及更新版本）

1. 打开 **设置 → 市场（Marketplace）**，在右上角选择 **从链接添加（Add from link）**。
2. 按提示连接 GitHub，填写仓库地址 `https://github.com/pangweili123/ha-nanning-gas`，点击 **添加**。如果要求选择类型，选 **Integration（集成）**。燃气授权信息只在集成的燃气表表单中填写。
3. 打开刚添加的 **Nanning Gas / 南宁燃气**，选 **安装（Install）**，核对版本并确认。若直接打开燃气表表单，从 C 的第 3 步开始。否则按提示重启（如有），再从 C 的第 2 步开始。

已有 HACS 安装升级到 Home Assistant 2026.11 时，原有下载记录和自定义仓库会自动迁移到市场。后续在 **设置 → 更新** 安装新版本，再按提示重启。参见 [Home Assistant 市场说明](https://www.home-assistant.io/integrations/marketplace/#custom-repositories)。

<a id="hacs"></a>
## B · 用 HACS 下载（Home Assistant 2026.2.3 至 2026.10）

已配置 HACS 的用户可直接从第 2 步开始。燃气授权信息只在集成的燃气表表单中填写。

1. 还没有 HACS 时，按 [HACS 官方安装说明](https://www.hacs.xyz/docs/use/download/download/) 完成安装和授权，确认侧栏能打开 HACS。
2. 打开 HACS，点右上角 **⋮ → 自定义存储库 / Custom repositories**。
3. 仓库地址填写 `https://github.com/pangweili123/ha-nanning-gas`。不要填写压缩包地址、分支地址或 `/releases` 页面。
4. 类型选择 **Integration（集成）**，点 **添加**。不要选 Dashboard 或 Theme。
5. 回到 HACS 搜索 `Nanning Gas` 或 `南宁燃气`，进入详情，点击 **下载**。选择稳定版本并确认，等待下载结束后继续 C。

<a id="configure"></a>
## C · 配置第一张燃气表

1. 手动或 HACS 下载完成后，在 **设置 → 系统** 打开右上角电源菜单，选择 **重启 Home Assistant**。重启会短暂中断自动化，选择合适时间操作。
2. 页面恢复后刷新浏览器。进入 **设置 → 设备与服务 → 集成 → 添加集成**，搜索 `Nanning Gas` 或 `南宁燃气`。在配置了 My Home Assistant 的环境中也可使用[添加集成快捷入口](https://my.home-assistant.io/redirect/config_flow_start/?domain=nanning_gas)。
3. 选择集成，确认添加。为燃气表取名，按[授权说明](access.zh-Hans.md)填写用户 ID、IC 卡号和访问令牌。保留卡号前导零。请使用自己有权管理的表。
4. 点击 **提交** 一次，系统会请求最新读数。成功后可以选择房间，然后点 **完成**。失败时按页面提示修正，敏感字段需重新输入。
5. 打开该集成的设备页。每张表应有 25 个传感器和 1 个按钮。核对燃气余额、最近成功查询、数据状态和最近有效抄表。刚添加时统计为空是正常情况。

![隔离环境里的添加燃气表表单，敏感字段为空](form-zh.png)

**第二张表**　重新选择添加集成或添加条目，使用不同的名称与卡号。已有卡更新令牌时选原条目的「重新配置」。删除条目会清理它的本地授权和统计样本。

<a id="dashboard"></a>
## D · 添加可选的独立仪表盘

1. 打开这张表的「数据状态」实体，在设置里复制实体 ID。例如 `sensor.nanning_gas_demo_status`。中间字符由本机生成。
2. 从该 ID 去掉开头的 `sensor.` 和末尾的 `status`，得到前缀 `nanning_gas_demo_`。**保留最后的下划线。**
3. 打开[中文模板](../examples/dashboard.zh-Hans.yaml)，复制完整内容，在副本内将所有 `nanning_gas_example_` 一次性替换成你的前缀。示例编号本身不能用。
4. 在 **设置 → 仪表盘** 新建空白仪表盘，打开后进入编辑模式，选择 **⋮ → 原始配置编辑器**。只在新建的空白仪表盘中粘贴并保存，避免覆盖原有页面。
5. 核对余额、单位和最近抄表记录。若某张卡提示实体不存在，请从设备页复制实际实体 ID，更正被改名的实体。每张表可各建一个仪表盘。

此模板面向从界面新添加的表。旧版迁移用户应优先保留已有仪表盘，逐项核实原实体 ID。

<a id="upgrade"></a>
## 更新、回退与排错

- **更新前**　保留 HA 完整备份，确认能恢复。不要删除集成条目。只更新 `custom_components/nanning_gas`，不要替换整个 `custom_components` 或 `.storage`。
- **市场或 HACS 安装**　从原安装入口更新。在市场安装的集成从 **设置 → 更新** 更新。按界面提示重启并核对读数。
- **手动更新**　保存旧插件目录的副本到配置目录之外。使用同一安装路径放入新版完整文件夹，重启并核对读数。
- **旧版 YAML 用户**　安装包没有通用迁移程序。仅有旧版明文配置时不会自动导入。先备份、确保能取得授权，再在界面添加并核实自动化。已迁移的旧表保留兼容入口。
- **回退**　停止变更，恢复旧插件版本并重启。如果条目或存储格式也有变化，按照备份范围恢复匹配的数据。完整备份恢复会影响其他同时修改的内容。
- **找不到集成**　检查 `manifest.json` 层级、HA 版本、完整重启和浏览器缓存。在「设置 → 系统 → 日志」搜索 `nanning_gas`。参见[故障排查](usage.zh-Hans.md)。

可核对 [HA 配置目录说明](https://www.home-assistant.io/docs/configuration/) 和 [HACS 自定义仓库说明](https://www.hacs.xyz/docs/faq/custom_repositories/)。
