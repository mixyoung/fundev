# Fundev 4.0.0 版本同步

## 问题与现有覆盖

主线 084c310b 合入 DSH 单包及交付版本校验时沿用 3.0.1 开发基线。该版本已公开发布，新协议需要独立的主版本。

## 来源与适用条件

2026-12-12 所有者确认下一正式版本为 4.0.0。编号依据[版本命名规范](../../../docs/VERSIONING.md)。本次范围为 Fundev 及同版宿主组件，独立 npm 引导器和用户创建的产品分别编号。

## 取舍与核心影响

版本源为 pyproject.toml。运行时、依赖锁、同版插件和技能引用相同版本。官网和文档区分源码定版与公开安装状态。宿主插件 JSON 清单仅写入结构化内容，避免附加 Markdown 导致安装器无法解析版本。保持 DSH 绑定、写入门禁和项目交付校验逻辑不变。

## 改动范围

- .agents/skills/fundev/SKILL.md
- .agents/skills/fundev-jam/SKILL.md
- .claude/skills/fundev/SKILL.md
- .dsh/skills/fundev/SKILL.md
- .dsh/skills/fundev-jam/SKILL.md
- plugins/fundev-codex/skills/fundev/SKILL.md
- plugins/fundev-codex/skills/fundev-jam/SKILL.md
- plugins/fundev-claude/skills/fundev/SKILL.md
- .claude-plugin/marketplace.json
- plugins/fundev-claude/.claude-plugin/plugin.json
- plugins/fundev-codex/.codex-plugin/plugin.json
- fundev/integrations/dsh_plugin/package.json
- fundev/integrations/manager.py
- fundev/integrations/manager_content_mixin.py
- tests/unit/test_version_naming.py
- fundev.yaml
- fundev/__init__.py
- pyproject.toml
- uv.lock
- install.sh
- CHANGELOG.md
- README.md
- README_EN.md
- docs/README.md
- docs/QUICKSTART.md
- docs/INSTALL_OPTIONS.md
- docs/DSH_PLUGIN.md
- docs/HOST_USAGE_GUIDE.md
- docs/releases/4.0.0.md
- fundev-website/lib/constants.ts
- fundev-website/components/pages/ChangelogPageContent.tsx
- fundev-website/components/pages/DocsPageContent.tsx
- fundev-website/components/sections/HeroSection.tsx

## 验证与未验证

`uv lock --check --offline` 通过，隔离环境中运行时及分发元数据同为 4.0.0。执行技能同步后核对 8 份副本。版本、宿主接入和贡献回归通过 355 项，跳过 2 项。Node 通过 19 项，跳过 1 项。构建后的 wheel 与源码包通过 Twine 严格检查，两种 Python 制品和 npm 插件内的 8 个运行文件均与源码一致。隔离安装的 CLI、DSH 副本诊断和状态工具返回正常。Claude 市场清单通过官方校验，保留现有插件名的提示。官网中英文静态页面已核对。

公开发布、4.0.0 的 DSH 桌面重启和市场安装不在本地定版验证范围内。

## 决定与回退

本地准备 4.0.0，正式发布需独立授权。若要撤销定版，使用单独的回退提交还原本批元数据及文档并再次核对技能副本。保留已发布的制品、标签及原始安装记录。
