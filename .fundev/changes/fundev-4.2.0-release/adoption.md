# Fundev 4.2.0 发布准备

## 问题与现有覆盖

用户确认将本轮上游吸纳和宿主适配提交、推送并发布，同时明确授权 PyPI 和 npm 插件。4.1.1 之后增加了项目级接入能力，按次版本升级。旧 demo 的状态与本次包发布无关。

## 来源与适用条件

遵循 [发布指南](../../../docs/PUBLISHING.md) 和 [发布作战手册](../../../docs/RELEASE_RUNBOOK.md)。功能来源、决策与已登记文件见[上游吸纳](../upstream-adoption-2026-12-14/adoption.md)和[宿主写入检查](../native-host-guards-2026-12-14/adoption.md)。其中宿主使用指南、DSH 插件指南和官网版本常量沿用原登记。

## 取舍与核心影响

保持项目级安装、宿主信任和用户确认边界。同步核心、插件元数据、受管技能和本版说明。保留 npm 引导器 0.0.2 与历史版本记录，未扩大 DSH 兼容范围。

## 改动范围

- .agents/skills/fundev-jam/SKILL.md
- .agents/skills/fundev/SKILL.md
- .claude-plugin/marketplace.json
- .claude/skills/fundev/SKILL.md
- .dsh/skills/fundev-jam/SKILL.md
- .dsh/skills/fundev/SKILL.md
- CHANGELOG.md
- docs/INSTALL_OPTIONS.md
- docs/PUBLISHING.md
- docs/QUICKSTART.md
- docs/README.md
- docs/releases/4.2.0.md
- fundev-website/components/pages/ChangelogPageContent.tsx
- fundev.yaml
- fundev/__init__.py
- fundev/integrations/dsh_plugin/package.json
- install.sh
- plugins/fundev-claude/.claude-plugin/plugin.json
- plugins/fundev-claude/skills/fundev/SKILL.md
- plugins/fundev-codex/.codex-plugin/plugin.json
- plugins/fundev-codex/skills/fundev-jam/SKILL.md
- plugins/fundev-codex/skills/fundev/SKILL.md
- pyproject.toml
- uv.lock

## 验证与未验证

本记录创建时为待发布。宿主运行器、隔离测试及未验证范围见上述两个记录。发布以合并提交的持续集成、干净构建、校验文件和各渠道公开摘要为准。没有将旧应用质量报告作为本次包发布验证，也没有授权生产部署。

## 决定与回退

从通过检查的远端主线提交构建。目标为 GitHub v4.2.0、PyPI fundev 4.2.0 和 npm fundev-dsh 4.2.0。发布前可撤回候选，发布后保留原制品，必要时使用已核对的 4.1.1 安装包或另发修复版。
