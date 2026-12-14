# 原生宿主工具执行前的阶段检查

## 问题与现有覆盖

2026-12-14 维护者要求按已核实的宿主缺口执行优化。基线是 2330a7a3 加工作区已有的上游吸纳批次。Codex 的旧生成器只写自定义文件，补丁没有独立 file_path 时漏掉全部目标。Claude 原有敏感信息和编辑债务检查没有核验工作项阶段。DSH 已有绑定、确认和阶段判断。当前仓库的旧 demo 等待基线确认，与本批仓库维护分开，未推进该流程。

## 来源与适用条件

- [Codex Hooks](https://learn.chatgpt.com/docs/hooks) 和 [0.177.4 补丁拦截测试](https://github.com/openai/codex/blob/rust-v0.177.4/codex-rs/core/tests/suite/hooks.rs#L5779)。桌面本地执行和独立 CLI 共用项目级配置，用户审核信任后生效。
- [Claude Code 工具事件](https://code.claude.com/docs/en/hooks)、[桌面 Code 本地配置](https://code.claude.com/docs/en/desktop#shared-configuration)、[插件支持矩阵](https://claude.com/docs/plugins/platform-support)。仅在控件实际执行且能读取同一项目 Core 状态时作判断。Cowork 是可选实验包，需要任务环境已经装好包含新模块的 Fundev。
- 无工作流的普通项目不接管阶段授权。损坏的状态、跨项目修改、其他宿主的 DSH 任务不能获得当前写入许可。用户意图、正式确认仍由已有流程处理。

## 取舍与核心影响

将原有 DSH 阶段判断提取为共享函数，保留 DSH 原生身份、规格和返工校验。Codex、Claude Code 使用同步 PreToolUse 读取 Core，按当前工作项、文档版本和预览适用性限制支持的文件修改与命令。整份补丁含越界操作则全部拒绝。对任意脚本和外部工具无法证明写入范围时，受管流程需由操作者另行核对。允许的测试、构建脚本仍须可信。普通工具通知不写确认，不清除验证债务。

不新增主状态机、额外确认门或质量分，不替用户确认 Hook 信任，不自动运行插件或修改发布等级。诊断区分文件已配置和运行未验证。安装记录只存处理器指纹和共享宿主归属，移除时保留无关配置。Hook 无法保证宿主未转发的工具、独立终端或任意进程行为，也不替代系统权限。Codex 和 Claude 的项目检查没有新增 DSH 式登录身份体系。

### 2026-12-14 追加 WorkBuddy 与 ZCode

维护者随后要求继续适配两个宿主。本轮沿用前一批 Core 门禁，增加两个工具事件转换入口，保留既有五个未跟踪宿主文件及独立 demo 状态。ZCode 作为按需选择的桌面助手加入，公开目录共 32 个，默认安装候选仍为 27 个。

- [WorkBuddy 插件](https://www.codebuddy.cn/docs/workbuddy/Plugins) 与 [CodeBuddy 工具事件](https://www.codebuddy.cn/docs/cli/hooks) 提供能力依据。WorkBuddy 5.12.3 随附运行器 2.181.0 在桌面产品目录配置下加载 .workbuddy/settings.local.json。任务主代理会报告 cli，子代理 ID 仍然受限。独立 CodeBuddy 的项目目录不同，未混用。
- [ZCode 工作区钩子](https://zcode.z.ai/cn/docs/hooks) 与 [技能目录](https://zcode.z.ai/cn/docs/skill) 对照本机 4.2.0 随附运行器 0.18.4。使用 hooks.events 下的进程参数数组，支持 ApplyPatch 的 patch_text 及两种字段命名。未完成工作区审核时不能保证拦截。用户主动停用或原有未启用的处理器不自动启用。
- 仅合并本项目受管内容，安装、修复和卸载保留未认领及用户修改的配置。项目技能与个人技能分开。公开入口、CLI、诊断、官网目录及测试按新合同核对，原先仅手动导入的断言改为验证项目技能与钩子。未增加验收阶段或扩大默认用户级权限。

## 改动范围

- .claude/CLAUDE.md
- .fundev/changes/native-host-guards-2026-12-14/adoption.md
- CLAUDE.md
- README.md
- README_EN.md
- docs/HOST_MATRIX.md
- docs/HOST_USAGE_GUIDE.md
- docs/INTEGRATION_GUIDE.md
- fundev-website/components/pages/DocsPageContent.tsx
- fundev-website/components/sections/HostCompatSection.tsx
- fundev-website/lib/constants.ts
- fundev/_enforcement_bridge.py
- fundev/catalogs.py
- fundev/cli_governance_mixin.py
- fundev/cli_host_commands_mixin.py
- fundev/cli_host_discovery_mixin.py
- fundev/cli_parser_mixin.py
- fundev/enforcement/__init__.py
- fundev/enforcement/cowork.py
- fundev/enforcement/hook_runner.py
- fundev/enforcement/host_hooks.py
- fundev/enforcement/native_gate.py
- fundev/host_adapters.py
- fundev/host_diagnostics.py
- fundev/host_experience_profile.py
- fundev/host_registry.py
- fundev/host_write_scope.py
- fundev/integrations/catalog_mixin.py
- fundev/integrations/dsh_plugin_bridge.py
- fundev/integrations/managed_content.py
- fundev/integrations/manager.py
- fundev/integrations/manager_content_mixin.py
- fundev/skills/manager.py
- fundev/skills/skill_template.py
- scripts/build_cowork_plugin.py
- tests/integration/test_web_api.py
- tests/unit/test_host_adaptation_contract.py
- tests/unit/test_host_adapters.py
- tests/unit/test_host_registry.py
- tests/unit/test_integration_manager.py
- tests/unit/test_native_host_guard.py
- tests/unit/test_public_release_docs.py
- tests/unit/test_workbuddy_zcode.py

## 验证与未验证

Windows、Python 3.13.12、Node 25.8.1。新增首批回归在实现前 12 失败、1 通过。修正测试环境使 Bash 使用 Git for Windows 后，原有 55 项基线通过。最终定向 pytest 450 通过、2 跳过。覆盖 test_native_host_guard.py、test_enforcement.py、test_work_item_identity.py、宿主诊断、接入范围、贡献规则和 DSH 相关测试。实际 DSH 0.3.0-rc.1 命令注册组件配合测试适配器运行 node --test tests/integration/dsh_native_scope.mjs，15 项通过。

隔离构建 wheel 后按项目测试安装和 enforce status --host ... --json。两个 Codex 入口共用一个 PreToolUse 处理器。根目录与解释器路径使用 PowerShell 字面量调用，修复了初测中 Windows 引号导致正常修改也被拒绝的问题。Ruff、Black、mypy、Skill 同步和 git diff --check 通过。

同一合成调研任务在 Codex 桌面内置核心 0.177.4、独立 CLI 0.175.0 的 app-server、本机 Claude Code 2.1.337 和 Claude Code 的 Cowork 插件加载试验中重放。本机回环服务只返回固定工具请求，使用独立测试目录和配置。Codex 测试仅对生成的测试处理器核对指纹。四次均拒绝 backend/denied.py 且该文件不存在，允许 output/demo-research.md 并回读到 fixture。未使用真实模型，未宣称桌面 UI、真实 Cowork 虚拟机、DSH 整体桌面流程或云端验收通过。

隔离运行 fundev quality，候选 55.8/100，未达到 90。与上一轮基线对照，27 项检查的状态和分数及关键失败项相同。版本一致性、三份项目文档、当前版本完成前验证证据仍缺。未创建虚假验收材料或批准发版。

### WorkBuddy 和 ZCode 增量验证

初始定向基线 361 通过、2 跳过，新增用例初测有 6 项失败。综合 pytest 首轮 522 通过、1 跳过、1 个安装脚本在并行构建期间超时。保留 30 秒限制单跑该项和 15 个新增用例均通过。覆盖项目安装、正常与冲突事件、混合补丁、非授权代理、停用配置、重复安装、已有个人技能和按归属卸载。Windows 验证入口改用已有 Git Bash 解析器。

最终 wheel 的隔离安装、状态查询与文件核对通过。两款应用随附的运行器使用本机回环的固定模型响应。在已有 demo 调研工作项中，两边都返回了 Fundev 拦截原因，backend/denied.py 未创建，output/demo-research.md 允许创建并回读到 fixture。WorkBuddy 直接使用项目设置，另核实 Skill 工具读到流水线合同。ZCode 的 skills list 发现了标准与 JAM 项目技能，工作区日志为 config.project_hooks.pending_trust，执行路径使用独立测试用户目录中的同一组处理器。未改真实用户信任或配置，未做真实模型、桌面点击或工作区授权后的整链验收。

官网 TypeScript、lint、Next 静态构建通过，检查中英文首页和文档页。enforce validate 在官网目录通过，既有锚点和长文件提示保留。Ruff、Black、Skill 同步与本批产品源码及新测试的 mypy 通过。扩大到旧测试时有 14 条类型错误，与上轮未修改这两份测试前的诊断一致。完整质量门禁 55.8/100，与上轮 27 项检查状态、分值和阻断项相同。没有执行全部 pytest 或发布。

## 决定与回退

本地采用项目 Hook，Cowork 仅供隔离试验。需要回退时先从宿主取消对应信任或停用实验插件，按宿主卸载本次登记的处理器，再仅回退本批代码差异。用户修改过的配置须保留并人工核对。

本机另经核对，移除了当前仓库指向已不存在的 E:\33_dev_env\super-dev\.git\hooks 的本地 core.hooksPath，恢复 Git 默认目录。恢复前检查该目录只有样例，未安装 Git pre-commit。此本机配置不随源码分发。如确需恢复，可在原路径有效后运行 git config --local core.hooksPath 并传入上述旧路径。
