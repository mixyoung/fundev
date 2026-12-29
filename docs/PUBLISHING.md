# 发布指南（入口页）

> 维护者专用。脚本发布入口使用 [`mixyoung/fundev` 的 GitHub Releases](https://github.com/mixyoung/fundev/releases)。独立的 [PyPI Fundev](https://pypi.org/project/fundev/) 制品按单独授权发布。
>
> 完整检查、操作边界和恢复办法见 [发布作战手册](RELEASE_RUNBOOK.md)。

## 正式发布标准

只有同时满足以下条件，才可以执行已单独获准的发布动作：

1. 新版本号、当前有效版本源和本次说明一致；不能复用已经发布的版本。
2. 所有修改已合入远端 `main`，工作树干净。
3. 当前提交的发布预检逐项通过，没有用调试或跳过参数冒充正式通过。
4. wheel、源码分发包、校验和及构建回执绑定同一份当前源码和提交。
5. 适用的宿主证据已取得；实验性或未验证部分在说明中如实列出。
6. 已获得正式发布授权。完成发布准备不等于获得上传、打标签或部署权限。

## 正常路径

1. 更新 `pyproject.toml`、运行时版本、配置及必要的仓库生成副本；保留旧版文档和迁移夹具。
2. 更新 [CHANGELOG](../CHANGELOG.md) 和 `docs/releases/<version>.md`，发布前明确标为“待发布”。
3. 安装项目开发依赖及本地 Chromium，执行 [发布预检清单](RELEASE_RUNBOOK.md#发布前检查)。
4. 通过 PR 合入 `main` 后，在最终提交上重新核对制品、验证证据和宿主适用范围。
5. 获得正式发布授权后，按作战手册创建全新标签和 GitHub Release；不得更新旧 Release 或覆盖旧附件。
6. 正式 GitHub Release 会自动触发官网部署。检查 `main` 上的 [Website Pages](https://github.com/mixyoung/fundev/actions/workflows/website-pages.yml) 是否成功，按[发布后验证](RELEASE_RUNBOOK.md#发布后验证)核对线上页面与 GitHub About。

## 入口行为

- `scripts/release.sh`：默认只准备并检查本地制品，不创建标签，也不创建 Release。
- `scripts/publish.sh`：保留为兼容入口，转交同一个 GitHub-only 流程；默认同样不发布。
- `--repository pypi`、`--repository testpypi`：在调用构建、凭据或远端操作前直接拒绝。
- `--allow-dirty`、`--skip-preflight`、`--skip-benchmark`、`--skip-publish`：仅供本地调试/检查，不能与 `--push-tag` 或 `--github-release` 组合。
- 已存在的标签、版本或 Release：发布入口直接拒绝，不提供自动覆盖路径。

当前版本为 [5.5.1](releases/5.5.1.md)。核对 [PyPI](https://pypi.org/project/fundev/5.5.1/) 与 [GitHub Release](https://github.com/mixyoung/fundev/releases/tag/v5.5.1) 的 wheel、源码包和 SHA-256。配套插件 `fundev-dsh@5.5.1` 的归档随 GitHub Release 提供，npm 单独发布。引导器 `fundev@0.0.2` 保持独立编号。

[3.0.0](releases/3.0.0.md) 已于 `2026-12-11T01:53:35Z` 通过 [GitHub Release v3.0.0](https://github.com/mixyoung/fundev/releases/tag/v3.0.0) 发布。

历史版本：[2.7.2（2026-12-09）](releases/2.7.2.md)，对应 [GitHub Release](https://github.com/mixyoung/fundev/releases/tag/v2.7.2)。`v2.7.2` 已存在，不得为同步文档而重复发布、移动标签或替换附件。历史版本的说明和附件保持不变。
