# 公开安装指引和官网发布同步

## 问题与现有覆盖

维护者要求清理当前安装入口的旧版示例，突出用户级安装命令，同步 GitHub About 和官网，并确认正式版自动部署及核验、保留手动补发。4.2.0 已发布时，官网源码为 4.2.0，线上中英文首页、文档与更新日志仍显示 4.0.2。原有检查只验证源码中的部分版本和命令。

## 来源与适用条件

以 pyproject.toml、CLI 安装参数和项目安装测试为准。中英文口号沿用[产品用语](../../../docs/PRODUCT_TERMS.md)。依照 GitHub 的[正式发布事件](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#release)和[工作流调度机制](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/trigger-a-workflow)，从标签事件调度主线构建。仓库的 github-pages 环境只允许 main。

## 取舍与核心影响

安装范围和产品行为保持不变。区分安装一次 CLI、项目接入和额外写入用户级共享配置。保留原始发布说明、历史更新日志和实机截图的实际版本。自动部署限于正式版官网，调度任务独立使用 Actions 写权限，部署凭据只交给 Pages 部署任务。发布事件、手动补发都核对最新正式标签和主线版本。不调整应用部署、包上传及确认权限。

## 改动范围

- .github/workflows/website-pages.yml
- README.md
- README_EN.md
- docs/DSH_PLUGIN.md
- docs/HOST_USAGE_GUIDE.md
- docs/INSTALL_OPTIONS.md
- docs/NORMALIZATION_PRINCIPLE.md
- docs/PUBLISHING.md
- docs/QUICKSTART.md
- docs/RELEASE_RUNBOOK.md
- docs/VERSIONING.md
- fundev-website/components/pages/DocsPageContent.tsx
- fundev-website/components/sections/CodeDemoSection.tsx
- fundev-website/lib/constants.ts
- tests/unit/test_public_release_docs.py

## 验证与未验证

对照六个线上页面，确认旧版本。更新并回读仓库简介。隔离用户目录后，安装范围、公开文档、版本及贡献检查 89 项通过。TypeScript、lint、静态构建和 actionlint 通过。Chromium 检查两种语言首页及文档页，390 和 1440 像素均无横向溢出，用户级共享按钮复制结果与命令一致。正式版自动触发需在下一次发布观察。本次既有版本用主线补发入口，线上结果以工作流回读为准。

## 决定与回退

按维护者选择保留自动和手动入口。异常时可单独回退事件调度逻辑，修复当前官网源码后从主线手动补发。保留已上传的所有包、原有标签及发布记录。
