# 测试与打包 · Testing and packaging

## 中文

在本地临时环境使用 Python 3.13，安装 `requests`、`PyYAML` 和 `tzdata`。从仓库根目录运行文末命令。离线单测使用模拟数据和请求替身，不需要真实账号。打包脚本核对目录、版本、翻译键、文档链接及模板，只包含运行时文件。

提交前检查 Git 暂存区和历史，不要加入个人配置、访问令牌、私有存储、抓包或家庭截图。集成测试请使用独立环境，勿对真实卡号发起自动化测试。GitHub Actions 会执行单测和打包，HACS 官方验证仅在公开仓库中运行。要复查公开后的 HACS 下载，请从 Actions 手动启动 Integration checks，并在独立 HA 实例中按安装指南走一遍。

## English

Use Python 3.13 in a disposable environment with `requests`, `PyYAML` and `tzdata`. Run the commands below from the repository root. Offline tests use synthetic readings and mocked requests. The build checks the directory structure, version, translation keys, local links and templates. Only runtime files enter the installation archive.

Check staged files and history before pushing. Exclude personal configuration, credentials, private stores, captures and household screenshots. Use a separate HA instance for integration testing. Never run automated queries against a real account. GitHub Actions runs offline tests and packaging. Official HACS validation runs only for public repositories. After publication, run Integration checks manually and perform a fresh HACS installation in a disposable HA instance.

```shell
python -m pip install requests PyYAML tzdata
python -B -m unittest discover -s tests -v
python -B build.py
```

v2.0.1 生成 `dist/nanning_gas-2.0.1.zip` 和 `dist/SHA256SUMS.txt`。

Building v2.0.1 produces `dist/nanning_gas-2.0.1.zip` and `dist/SHA256SUMS.txt`.
