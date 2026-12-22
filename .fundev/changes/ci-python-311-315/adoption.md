# Python 3.11～3.15 测试覆盖

## 问题与现有覆盖

基线 c676e12c 的全量测试和 Windows 兼容性专项只覆盖 3.10～3.12。3.13 只有单独的核心检查，3.14 和 3.15 缺少持续验证。主分支还要求两组 3.10 检查。

## 来源与适用条件

根据维护者指定的五个版本，2026-12-22 核对 [GitHub 托管 Python 构建清单](https://github.com/actions/python-versions/blob/main/versions-manifest.json) 和 [Python 维护状态](https://devguide.python.org/versions/)。适用于本仓库的 GitHub Actions 与发布预检。

## 取舍与核心影响

Ubuntu 全量、Windows 专项和 Windows 核心升级检查共享版本列表。保留独立的 Ubuntu 3.13 升级验证和 3.12 浏览器交付验证。安装下限保持 3.10，不能据此推断 3.10 在当前提交已实测。Windows 上继续禁止全量单元测试。

## 改动范围

- .github/workflows/ci.yml
- CONTRIBUTING.md
- docs/RELEASE_RUNBOOK.md
- scripts/check_cloud_tests.py
- tests/unit/test_ci_test_routing.py

## 验证与未验证

定向用例逐一去掉两个平台五个版本的通过记录，验证缺项不会放行。真实兼容性以本次 PR 和合并后的主线运行记录为准。未在本机运行 Windows 全量测试。

## 决定与回退

维护者已同意在两组检查通过后同步主分支保护并合并，不发布新版本。保留原有贡献检查、严格模式和检查来源。回退时须把测试矩阵与对应的必需检查一起恢复，避免出现无法产生的必需状态。
