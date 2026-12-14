# Fundev 4.1.0 发布记录

## 问题与现有覆盖

4.0.2 的安装向导在部分宿主上会额外安装用户级技能。本次发布包含项目级接入修复，以及主线新增的 DSH 首次接入确认和桌面插件启用功能。

## 来源与适用条件

2026-12-14 维护者要求合入主线并发布新版。以 9e14452b 的安装修复和 b07f6b4d 已有的 DSH 功能为输入，按 docs/VERSIONING.md 选择兼容性功能版本 4.1.0。版本源为 pyproject.toml，npm 引导器独立定版。

## 取舍与核心影响

用户安装一次 CLI，分别在项目中接入所选工具。共享技能和启用桌面插件需要各自的显式选择。保留已有个人配置。此发布提交中的技能副本仅同步版本号，未改变九阶段、人工确认、质量门槛或工作项审批状态。

## 改动范围

- .agents/skills/fundev-jam/SKILL.md
- .agents/skills/fundev/SKILL.md
- .claude-plugin/marketplace.json
- .claude/skills/fundev/SKILL.md
- .dsh/skills/fundev-jam/SKILL.md
- .dsh/skills/fundev/SKILL.md
- CHANGELOG.md
- README.md
- README_EN.md
- docs/DSH_PLUGIN.md
- docs/HOST_USAGE_GUIDE.md
- docs/INSTALL_OPTIONS.md
- docs/PUBLISHING.md
- docs/QUICKSTART.md
- docs/README.md
- docs/releases/4.1.0.md
- fundev-website/components/pages/ChangelogPageContent.tsx
- fundev-website/components/pages/DocsPageContent.tsx
- fundev-website/components/sections/CodeDemoSection.tsx
- fundev-website/lib/constants.ts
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

Windows 本地执行 scripts/sync_fundev_skills.py --write 及只读复查，核对版本、公开文档、DSH 清单和插件副本，60 项 pytest 通过。node --test tests/integration/dsh_setup.test.mjs 的 5 项检查通过，覆盖复用现有 CLI、拒绝或缺少确认时不安装，以及保留不同版本。合并后须以实际主线提交重新核对制品与公开渠道。未以自动化测试替代 DSH 桌面实机验收。

## 决定与回退

本次维护范围为版本同步和发布说明。记录生成时状态为待发布，正式签发以远端主线、CI、制品和各渠道回执为准。需要回退时在项目外安装已验证的 4.0.2 核心和同版插件，旧向导的安装范围见 docs/INSTALL_OPTIONS.md。保留现有标签和发布文件。
