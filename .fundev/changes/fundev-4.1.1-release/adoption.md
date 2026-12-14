# Fundev 4.1.1 发布记录

## 问题与现有覆盖

默认诊断把未选择的工具计为故障，重复输出项目背景。Windows 自更新时启动器可能被占用，升级中断后旧模板会被误判为用户修改。重复刷新还可能按另一个共用路径的宿主改写文件。

## 来源与适用条件

维护者于 2026-12-14 要求合并处理这些问题并提交、推送、发布。本次以 9ac8e633 为基线，按 docs/VERSIONING.md 发布 4.1.1。历史指纹来自 v4.0.2（5086a7f7）和 v4.1.0。核对主线 CI 49207471188 后，在隔离用户目录复现了项目接入时的额外版本缓存写入。

## 取舍与核心影响

默认仅检查项目登记的宿主，需完整清单的脚本可用 --all。无检查对象时不打分、不写入。诊断保持只读，长指引放在详情。项目接入不再写入自动查新缓存。Windows 更新时暂时移开已核对的运行入口，保留同步执行和失败退出码。安装器失败时尝试恢复入口，不能保证回退所有依赖。历史项目文件需要模板指纹、主机、作用域和路径匹配。用户文件与未知内容保持原保护。九阶段、人工确认和质量阈值不变。Skill 副本按唯一模板同步版本。

## 改动范围

- .agents/skills/fundev-jam/SKILL.md
- .agents/skills/fundev/SKILL.md
- .claude-plugin/marketplace.json
- .claude/skills/fundev/SKILL.md
- .dsh/skills/fundev-jam/SKILL.md
- .dsh/skills/fundev/SKILL.md
- CHANGELOG.md
- docs/DSH_PLUGIN.md
- docs/FORK_UPDATES.md
- docs/HOST_USAGE_GUIDE.md
- docs/INSTALL_OPTIONS.md
- docs/PUBLISHING.md
- docs/QUICKSTART.md
- docs/README.md
- docs/releases/4.1.1.md
- fundev-website/components/pages/ChangelogPageContent.tsx
- fundev-website/lib/constants.ts
- fundev.yaml
- fundev/__init__.py
- fundev/cli.py
- fundev/cli_doctor.py
- fundev/cli_entry.py
- fundev/cli_host_commands_mixin.py
- fundev/cli_host_discovery_mixin.py
- fundev/cli_host_guidance_mixin.py
- fundev/cli_parser_mixin.py
- fundev/cli_workflow_runtime_mixin.py
- fundev/compliance_governance.py
- fundev/harness_registry.py
- fundev/host_diagnostics.py
- fundev/host_doctor.py
- fundev/host_runtime_probe.py
- fundev/integrations/dsh_plugin/package.json
- fundev/update_hosts.py
- fundev/update_runtime.py
- fundev/update_templates.py
- fundev/update_windows.py
- fundev/web/api_host_support.py
- fundev/workflow_harness.py
- install.sh
- plugins/fundev-claude/.claude-plugin/plugin.json
- plugins/fundev-claude/skills/fundev/SKILL.md
- plugins/fundev-codex/.codex-plugin/plugin.json
- plugins/fundev-codex/skills/fundev-jam/SKILL.md
- plugins/fundev-codex/skills/fundev/SKILL.md
- pyproject.toml
- tests/integration/test_cli.py
- tests/integration/test_doctor_scope.py
- tests/integration/test_install_scope.py
- tests/integration/test_web_api.py
- tests/unit/test_update_recovery.py
- uv.lock

## 验证与未验证

Windows 上隔离验证了带新更新器的 4.0.2 测试包通过 uv 切换到 4.1.0 候选包，使用本地模拟发布源和真实命令入口。已验证安装失败时恢复入口、安装成功后验证新进程、保留改动过的旧模板。项目副本和本机候选验证覆盖更新 20 个技能与 2 份插件说明，复查零改动，10 个已选宿主全部通过。已检查技能同步、Ruff 和网站版本来源。回归用例见 tests/unit/test_update_recovery.py、tests/integration/test_doctor_scope.py 和 tests/integration/test_install_scope.py。当前发布提交的完整测试、制品和公开索引另行核对。未做各宿主桌面会话和真实模型全量验收。

## 决定与回退

按本次授权提交并发布补丁。GitHub Release、Python 包及 DSH 插件使用同一版本，npm 引导器不变。保留现有工作流阶段。需回退时撤销本批变更或安装原版本，对比更新备份再恢复已确认的托管内容。保留用户后续编辑，不覆盖已发布的标签和包。
