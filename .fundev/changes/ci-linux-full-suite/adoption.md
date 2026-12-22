# Fundev 仓库的全量测试与 Windows 兼容性检查

## 问题与现有覆盖

4.4.0 合并后的 [主线 CI](https://github.com/mixyoung/fundev/actions/runs/50827876081) 中，Windows Python 3.10 完整单元阶段三次达到 1200 秒上限，结果不完整。Ubuntu 原有的质量任务已在 Python 3.10、3.11、3.12 上执行整个 tests 目录。Windows 还重复执行了隔离和用户目录检查。

## 来源与适用条件

2026-12-22 核对[官方计费说明](https://docs.github.com/en/billing/concepts/product-billing/github-actions)。本公开仓库使用 GitHub 标准托管机。方案限本仓库的测试与发布预检，不变更生成项目、产品技能或计费设置。

## 取舍与核心影响

完整测试交给 Ubuntu。Windows 保留隔离自检、用户目录检查、原生路径与目录连接点、钩子、升级、发布脚本和浏览器专项，保留原有核心及升级验证任务与主线必需检查名称。通用单测只在 Linux 全量运行，新引入的 Windows 特有行为应加入专项选集。

Windows 发布预检读取当前干净提交的 GitHub CI 记录，拒绝以不同提交、失败、跳过或缺失的结果代替通过。没有自动提交、调度或发布操作。

## 改动范围

- .github/workflows/ci.yml
- CONTRIBUTING.md
- docs/RELEASE_RUNBOOK.md
- scripts/preflight.sh
- scripts/check_cloud_tests.py
- tests/conftest.py
- tests/support/run_safe_baseline.py
- tests/unit/test_ci_test_routing.py

## 验证与未验证

Windows 上定向验证工作流、基线入口、版本与贡献检查。用模拟数据检查三个 Ubuntu 任务和错误提交、缺项、已取消、已跳过及错误运行平台。通过模拟收集列表验证 Windows 全量拦截及定向放行。PR 和合并后的主线分别查看 GitHub Actions 记录，未在 Windows 执行完整单元测试。

## 决定与回退

维护者要求全量测试迁往免费的云端 Ubuntu，Windows 只做兼容性专项，检查通过后合并，不发布版本。若云端取证接口变化，先保留未验证状态，修正查询或还原对应差异。不要通过放宽主线保护或重启 Windows 全量测试来处理。
