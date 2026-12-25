# Guowa 安装回归与宿主文件保护

## 问题与现有覆盖

Guowa 的项目接入检查最初通过 17/19 个宿主。原有托管块校验能保护包含用户原文的根规则，但部分整文件、技能目录和跨宿主共用文件仍会被强制刷新或直接删除。连续安装还会丢失未重写的路径。安装和探测在展示继续提示时会保存流程，详细诊断在缺少证据时仍计算三个全量评审。

## 来源与适用条件

依据用户确认开始修复的八类安装问题、Fundev 5.1.0 的实际命令输出及仓库基线 54e0c44d。对照项目为 Windows 上的 Guowa。破坏性场景均在临时项目和隔离用户目录执行。现有证据不能证明 Guowa 在首次测试前缺失的规则文件由哪一步删除。

## 取舍与核心影响

沿用现有安装清单和内容摘要。只有归属可核实的文件允许替换或清理。共用整文件和同名规则块按其余宿主的登记保留，独立规则块单独移除。旧版受支持的规则仍校验路径、范围、版本和内容。缺少可靠归属时保留文件，可能需要用户核对。项目卸载保留自写笔记及其他项目的用户级配置。DSH 桌面插件按项目的创建记录清理，已改动的配置会触发冲突。没有创建记录的旧副本保留。

跳过技能和命令的选项传递至写入、修复和检查。安装与探测只读取开发进度。Windows 仅对整段一致的 LF 与 CRLF 转换作等价处理，实质修改仍然拒绝。详细诊断在缺少报告时返回缺失状态和空分数，已有报告照常校验身份。完整合规检查、确认权、质量阈值与主流程不变。不将自动刷新授权扩大到未登记的同名文件。按补丁版 5.1.1 同步包元数据、宿主与技能版本、安装说明、官网版本和发布说明，独立的 npm 引导器保持原版本。

## 改动范围

- .agents/skills/fundev-jam/SKILL.md
- .agents/skills/fundev/SKILL.md
- .claude-plugin/marketplace.json
- .claude/skills/fundev/SKILL.md
- .dsh/skills/fundev-jam/SKILL.md
- .dsh/skills/fundev/SKILL.md
- .fundev/changes/guowa-install-lifecycle/adoption.md
- CHANGELOG.md
- docs/DSH_PLUGIN.md
- docs/HOST_USAGE_GUIDE.md
- docs/INSTALL_OPTIONS.md
- docs/PUBLISHING.md
- docs/QUICKSTART.md
- docs/README.md
- docs/releases/5.1.1.md
- fundev-website/lib/constants.ts
- fundev.yaml
- fundev/__init__.py
- fundev/cli_host_commands_mixin.py
- fundev/cli_host_discovery_mixin.py
- fundev/cli_host_guidance_mixin.py
- fundev/cli_parser_mixin.py
- fundev/compliance_governance.py
- fundev/host_diagnostics.py
- fundev/integrations/dsh_plugin/package.json
- fundev/integrations/dsh_plugin_copy.py
- fundev/integrations/managed_content.py
- fundev/integrations/manager.py
- fundev/integrations/manager_content_mixin.py
- fundev/migrate.py
- fundev/skills/manager.py
- fundev/update_hosts.py
- fundev/web/api_host_support.py
- install.sh
- plugins/fundev-claude/.claude-plugin/plugin.json
- plugins/fundev-claude/skills/fundev/SKILL.md
- plugins/fundev-codex/.codex-plugin/plugin.json
- plugins/fundev-codex/skills/fundev-jam/SKILL.md
- plugins/fundev-codex/skills/fundev/SKILL.md
- pyproject.toml
- tests/integration/test_cli.py
- tests/integration/test_install_lifecycle.py
- tests/integration/test_install_scope.py
- tests/integration/test_web_api.py
- uv.lock

## 验证与未验证

在 Windows、Python 3.13.12 下，首批 17 个回归用例在原代码上失败。完成修复和补充用例后，安装、宿主、迁移、升级、钩子与卸载专项 861 项通过，CLI 与 Web 入口专项 168 项通过。回归入口为 python -m pytest tests/integration/test_install_lifecycle.py -q。旧模板测试通过托管写入生成可核实的旧摘要，用户手改另设反例。恢复提示测试先准备真实历史，再验证展示不会制造新记录。

在隔离环境构建并安装本地 wheel。连续两次运行 fundev install --auto --yes 后，18 个自动检测宿主两轮均通过，路径列表未缩减。只安装项目后卸载，预置的四个用户文件均保留。Git 换行转换后可重装，修改规则正文后重装仍受阻。真实 Guowa 只读运行 fundev doctor --json，原先 220 秒超时，最终安装包实测 15 秒、19/19 就绪、状态修订保持 5。只在副本运行 doctor --repair，补回了三个宿主共 14 条路径记录。

静态检查覆盖 Ruff、Black、mypy 和 Skill 同步。未运行 Linux 全量测试，未替用户在各宿主内授权或验证运行效果。性能结果仅适用于本次项目和缺失报告的场景。

## 决定与回退

用户在修复测试后要求提交、推送、发布新版本并收敛分支。当前为 5.1.1 待发布记录。合并以分支保护检查通过为前提，正式制品在合并后的主线重新验证，分渠道核对公开版本和文件摘要。此前的本地测试不代替最终发布验收。保留主线及参考资料分支，不覆盖其他工作树或用户的 CLI。回退仅撤销本批差异，已发布的版本与标签保持不变，必要时另发修订版。
