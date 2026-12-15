# Fundev 4.3.0 宿主选择和安装范围

## 问题与现有覆盖

基线 e60e84a3 有 27 个候选。Windows 交互检测把同一个命令当成两个客户端，遗漏自定义路径的 WorkBuddy 和 Qoder。文本输入留空会选中全部。既有项目安装与额外共享无法直接表达只安装用户技能的需求。

## 来源与适用条件

2026-12-15 核对 [Antigravity](https://antigravity.google/docs/skills/)、[VS Code](https://code.visualstudio.com/docs/agents/reference/agent-skills-reference)、[Kimi Code](https://www.kimi.com/code/docs/en/kimi-code-cli/customization/skills)、[Qoder CN](https://docs.qoder.cn/user-guide/skills)、[ZCode](https://zcode.z.ai/cn/docs/hooks) 与本机安装记录。仅适用于相应产品的本地接入。旧产品标识继续可用。新增原生技能依据见 [宿主矩阵](../../../docs/HOST_MATRIX.md) 的逐项官方链接，包含 JetBrains AI、Junie、Pi、MiniMax Code、Qoder CN、Kimi 桌面版、Warp 和 Copilot App。

## 取舍与核心影响

用户明确取消固定数量，指定首层 12 项顺序和三个安装范围。优先展示、其他常用和实验性分开，历史与手动入口不参与全选。第三项只增加用户技能，旧版完整用户共享命令仍保留。仅用户技能模式把归属记录放在用户目录，不写项目和钩子。共用技能目录的宿主避免重复覆盖。文本模式需显式编号，非交互全选必须指明范围。默认项目范围、九阶段、审批、质量阈值、宿主信任边界保持原样。新增宿主采用原生技能接入，实际会话仍按实验性呈现。官网回读核对两个技能范围的命令。

## 改动范围

- .agents/skills/fundev-jam/SKILL.md
- .agents/skills/fundev/SKILL.md
- .claude-plugin/marketplace.json
- .claude/skills/fundev/SKILL.md
- .dsh/skills/fundev-jam/SKILL.md
- .dsh/skills/fundev/SKILL.md
- .github/workflows/website-pages.yml
- CHANGELOG.md
- README.md
- README_EN.md
- docs/HOST_MATRIX.md
- docs/HOST_USAGE_GUIDE.md
- docs/INSTALL_OPTIONS.md
- docs/PUBLISHING.md
- docs/QUICKSTART.md
- docs/README.md
- docs/releases/4.3.0.md
- fundev-website/components/pages/ChangelogPageContent.tsx
- fundev-website/components/pages/DocsPageContent.tsx
- fundev-website/components/sections/CodeDemoSection.tsx
- fundev-website/components/sections/HostCompatSection.tsx
- fundev-website/components/sections/HostMarquee.tsx
- fundev-website/lib/constants.ts
- fundev.yaml
- fundev/__init__.py
- fundev/catalogs.py
- fundev/cli_host_commands_mixin.py
- fundev/cli_host_discovery_mixin.py
- fundev/cli_parser_mixin.py
- fundev/host_adapters.py
- fundev/host_entry_decisions.py
- fundev/host_experience_profile.py
- fundev/host_registry.py
- fundev/integrations/catalog_mixin.py
- fundev/integrations/dsh_plugin/package.json
- fundev/integrations/manager.py
- fundev/native_skill_hosts.py
- fundev/skills/manager.py
- fundev/skills/skill_template.py
- fundev/web/api_host_support.py
- install.sh
- plugins/fundev-claude/.claude-plugin/plugin.json
- plugins/fundev-claude/skills/fundev/SKILL.md
- plugins/fundev-codex/.codex-plugin/plugin.json
- plugins/fundev-codex/skills/fundev-jam/SKILL.md
- plugins/fundev-codex/skills/fundev/SKILL.md
- pyproject.toml
- tests/integration/test_cli.py
- tests/unit/test_catalogs.py
- tests/unit/test_host_experience_profile.py
- tests/unit/test_host_registry.py
- tests/unit/test_install_scope_430.py
- tests/unit/test_install_ui.py
- tests/unit/test_integration_manager.py
- tests/unit/test_public_release_docs.py
- tests/unit/test_skill_manager.py
- tests/unit/test_workbuddy_zcode.py
- uv.lock

## 验证与未验证

Windows、Python 3.13，隔离 HOME、USERPROFILE、DSH_HOME、临时目录下，pytest 覆盖 test_install_scope_430、test_public_release_docs、test_install_ui、test_version_naming、test_release_version、test_skill_manager、test_catalogs，共 191 项通过。用户目录技能缺失时创建，已有手改内容则阻止覆盖。新旧版本路径与宿主检测分开验证。官网和控制台 lint、构建通过。用户调整范围后，隔离项目全选 37 项，接入检查为 37/37。ZCode 自带运行器已列出用户与项目技能。Pi 未信任的临时项目不自动加载，显式传入测试技能目录后 RPC 列出两个入口。未发送模型请求。范围扩展后 535 项定向检查、报告调整后 85 项范围与版本相关复测通过。其余发布结果以对应提交 CI 和制品回执为准，未逐一实测所有桌面会话与模型调用。

## 决定与回退

用户明确授权同步发布 GitHub、PyPI fundev、npm fundev-dsh，引导器不变。当前为待发布候选。合并前可撤回分支。发布后保留历史标签和制品，可安装上一版 4.2.0 或另发修复版。回退时保留用户已有配置。
