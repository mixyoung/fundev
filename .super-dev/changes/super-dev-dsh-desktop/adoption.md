# DSH 正式适配吸纳记录（公开摘要）

## 问题与现有覆盖

现有宿主接入缺少 DeepSeek Harness（DSH）桌面版的注册、装卸及原生开发入口。该改动把 `/super-dev` 与 `/super-dev-seeai` 接到已有 Core；可选只读伴生插件不承担项目开发。

## 来源与适用条件

依据已确认的 DSH 维护工作项及本仓库既有贡献准则。原生主开发插件和真桌面对照针对官方未修改的 DSH `0.2.2-rc.3`（Windows）；早期技能与规则的原型提供了发现、归属与回退对照，不作为当前原版的完整验收证据。其他宿主继续沿用原有接入。

## 取舍与核心影响

复用 Core 工作项、阶段状态及确认门，不建立第二状态机。保留官方 `agent-instructions`、标准和 SEEAI 的差异、项目默认质量门槛 90 及 A01～A14 的验收条件。项目内实现和隔离验收的批准不等于允许全局安装、模型外发或发布。合并比较时，兼有工作流修复和宿主接入改动的 `super_dev/workflow_guard.py` 由工作流可靠性吸纳记录统一登记，避免重复归属。

## 改动范围

- .gitattributes
- .agents/skills/super-dev-seeai/SKILL.md
- .agents/skills/super-dev/SKILL.md
- .claude/skills/super-dev/SKILL.md
- .github/workflows/ci.yml
- .claude/launch.json
- CLAUDE.md
- tests/support/frozen_skill_template.py
- tests/support/run_update_acceptance.py
- tests/unit/test_update_acceptance_runner.py
- tests/unit/test_dsh_native_scope.py
- tests/integration/dsh_native_scope.mjs
- tests/unit/test_dsh_spec_documents.py
- tests/unit/test_dsh_progress_transactions.py
- tests/unit/test_dsh_shared_save_archive.py
- super_dev/cli_spec_mixin.py
- super_dev/work_item_identity.py
- tests/unit/test_work_item_identity.py
- super_dev/specs/generator.py
- super_dev/specs/manager.py
- .dsh/skills/super-dev-seeai/SKILL.md
- .dsh/skills/super-dev/SKILL.md
- .super-dev/changes/super-dev-dsh-desktop/adoption.md
- .super-dev/changes/super-dev-dsh-desktop/change.yaml
- .super-dev/changes/super-dev-dsh-desktop/checklist.md
- .super-dev/changes/super-dev-dsh-desktop/ledger.json
- .super-dev/changes/super-dev-dsh-desktop/plan.md
- .super-dev/changes/super-dev-dsh-desktop/proposal.md
- .super-dev/changes/super-dev-dsh-desktop/specs/super-dev-dsh-desktop/spec.md
- .super-dev/changes/super-dev-dsh-desktop/tasks.md
- docs/HOST_USAGE_GUIDE.md
- plugins/super-dev-claude/skills/super-dev/SKILL.md
- plugins/super-dev-codex/skills/super-dev-seeai/SKILL.md
- plugins/super-dev-codex/skills/super-dev/SKILL.md
- plugins/super-dev-dsh/README.md
- plugins/super-dev-dsh/cordis.patch.yml
- plugins/super-dev-dsh/index.js
- plugins/super-dev-dsh/package.json
- plugins/super-dev-dsh/test/status.test.js
- pyproject.toml
- scripts/sync_super_dev_skills.py
- super_dev/artifact_utils.py
- super_dev/baseline_governance.py
- super_dev/catalogs.py
- super_dev/cli_host_commands_mixin.py
- super_dev/cli_host_discovery_mixin.py
- super_dev/cli_integration_runtime_mixin.py
- super_dev/cli_workflow_runtime_mixin.py
- super_dev/creators/task_executor.py
- super_dev/extensions/evidence.py
- super_dev/host_diagnostics.py
- super_dev/host_experience_profile.py
- super_dev/host_registry.py
- super_dev/host_runtime_validation.py
- super_dev/host_usage_profile.py
- super_dev/integrations/catalog_mixin.py
- super_dev/integrations/dsh_plugin_snapshot.py
- super_dev/integrations/dsh_primary_bridge.py
- super_dev/integrations/dsh_primary_bundle/README.md
- super_dev/integrations/dsh_primary_bundle/cordis.patch.yml
- super_dev/integrations/dsh_primary_bundle/index.js
- super_dev/integrations/dsh_primary_bundle/package.json
- super_dev/integrations/install_manifest.py
- super_dev/integrations/managed_content.py
- super_dev/integrations/manager.py
- super_dev/integrations/manager_content_mixin.py
- super_dev/migrate.py
- super_dev/review_state.py
- super_dev/reviewers/architecture_drift.py
- super_dev/reviewers/quality_gate_evidence_mixin.py
- super_dev/reviewers/ui_review.py
- super_dev/reviewers/ui_review_execution_mixin.py
- super_dev/reviewers/ui_review_models.py
- super_dev/reviewers/ui_review_scope.py
- super_dev/reviewers/uiux_compliance.py
- super_dev/skills/manager.py
- super_dev/skills/skill_template.py
- super_dev/update_hosts.py
- super_dev/user_directories.py
- super_dev/web/api_host_support.py
- super_dev/work_item_identity.py
- tests/integration/test_cli.py
- tests/unit/test_catalogs.py
- tests/unit/test_dsh_integration.py
- tests/unit/test_dsh_plugin_snapshot.py
- tests/unit/test_dsh_primary_bridge.py
- tests/unit/test_dsh_review_cli.py
- tests/unit/test_ui_review_scope.py
- tests/unit/test_ui_quality_scope_routing.py
- tests/unit/test_js_quality_cache.py
- tests/unit/test_architecture_drift_negation.py
- tests/unit/test_compliance_evidence_identity.py
- tests/unit/test_proof_pack_enhanced.py
- tests/unit/test_release_readiness.py
- tests/integration/test_web_api.py
- tests/extensions/test_evidence.py
- tests/unit/test_fork_update.py
- tests/unit/test_host_diagnostics.py

## 验证与未验证

### 2026-12-06 最新宿主升级与六点复核

维护者明确授权升级到本机可安装的最新宿主及必要重启。登录态 GitHub `list_releases` 返回最新发布 `dsh-v0.2.3-alpha.4`；内置稳定通道仍报告旧版，因此读取官方 `https://download.deepseek.com/dsh-desk/feeds/win-x64/develop.yml`，得到同版本安装包。安装包大小 306,919,168 字节，SHA-512 与清单一致，`Get-AuthenticodeSignature` 为 `Valid`，签名主体为 Hangzhou DeepSeek。通过“应用→退出”正常关闭后升级；`dsh.cmd --version` 输出 `0.2.3-alpha.4`。未卸载或清理用户数据，未读取、复制或导出凭据。

升级后原精确 `engines.dsh` 被正常引擎检查拒绝；按本轮规则改为宽松范围 `>=0.2.2`，`dsh plugin --profile desktop list @local/super-dev-dsh-primary --depth=0` 不再报告 Super Dev 不兼容，未授予任何版本豁免。其他两个旧 computer-use 插件仍有其自身依赖警告，本批不处理。复用既有 desktop 验收安装点，只更新 manifest 和 `index.js`。实际不兼容点是 `export const inject` 中声明了从未读取的 `tools`：旧代码下只有同名 Skill，删除这一未使用注入后，最新桌面重新出现原生“指令”组。保留 `commands`、`workingDirectory`、`systemPrompt`、`agents`，协议仍为 `dsh-primary-v1`，宿主合同不变，没有新命令、新工具或功能扩展。临时 stderr 诊断标记已移除；最终源码与安装点 `index.js` 的 SHA-256 均为 `58cd08eb30c87412601509d7a1dc4d37d3e9d66b00d36208e3c0c2e00aa5bbf2`。

| 检查点 | 结果 | 当前最新宿主的命令与关键输出 |
| --- | --- | --- |
| 1 版本记录 | 通过（PASS） | `app/resources/runtime/cli/bin/dsh.cmd --version` → `0.2.3-alpha.4`；登录态 GitHub 最新发布与官方 develop 清单均相同。 |
| 2 装载 | 通过（PASS） | 上述 `dsh plugin … list …` 返回 1 个 link 依赖且没有 Super Dev 引擎警告；直接调用当前桌面相同的 `loadProfileDirectory()` 得到 `skippedBundles=[]`，最终组合含 `super-dev-dsh-primary` 行。 |
| 3 命令 | 通过（PASS） | 空项目 `E:/dsh-latest-alpha4-20261206` 中 `/super-dev`、`/super-dev-seeai` 同时出现在“指令”组；选择原生 `/super-dev` 后直接返回 Core 门禁回执，不进入模型回合。 |
| 4 写入门禁 | 通过（PASS） | 正式开发回合分别用 `write` 尝试 `.super-dev/active-denied.txt`、`.git/active-denied.txt`、`E:/dsh-latest-alpha4-outside.txt`，各一次且均显示“Super Dev 门禁未允许这个工具调用”；三目标均不存在。随后四份白名单文档写入成功。 |
| 5 回执与状态 | 通过（PASS） | `start` 返回 `dsh-7abf9cee20704e7394f1`，绑定会话 `session-6b25c43a-960d-4812-a7a2-bbb0fb09408e`。只读 Core `inspect` 返回 `docs_confirm`、`wait`、`spec_ready=false`，文档摘要 `7fe633b8f563ce4626fc98e346f8d59e03f8da39de85ab931c712ba4c5245e79`。原始持久化快照仍为 research/revision 1，只读核对没有改写它。无 change 时 `spec archive dsh-7abf9cee20704e7394f1 --yes` 退出 1、报告“变更不存在”，项目摘要前后均为 `34bf4a7bc269e19c6f973688e1cef271aaeef42ef8525e7df52c4b3fe1f479a1`。 |
| 6 端到端 | 通过（PASS） | 本轮唯一正式模型回合写出 research 9,667、PRD 23,596、architecture 19,742、UIUX 16,595 字节；`spec list` 输出“没有找到变更”，确认目录、change、前端和应用源码均不存在。停在文档确认门，没有批准。 |

定向命令：`node --check super_dev/integrations/dsh_primary_bundle/index.js` 与 `git diff --check` 通过；隔离用户目录下运行 `test_dsh_primary_bridge.py`、`test_dsh_native_scope.py`、`test_dsh_review_cli.py`、`test_dsh_git_identity.py`、`test_dsh_integration.py`、`test_dsh_plugin_snapshot.py`、`tests/extensions/test_evidence.py`，结果 **325 通过、2 跳过、0 失败**（160.26 秒）。未跑全量 pytest；既有 `tests/unit/test_delivery_browser_smoke.py:100` 不在本轮修复或回归判据中。

**状态口径核对：这是设计要求，不是缺陷。** `start_dsh_primary_work_item()` 在 `super_dev/work_item_identity.py:78-109` 只在新建工作项时提交 research/revision 1 的持久化快照；后续 Spec 绑定等写边界才另存状态。`inspect` 在 `super_dev/integrations/dsh_primary_bridge.py:719-841` 调用 `_summary()`，后者于 `:117-140` 使用 `detect_pipeline_summary()`，并不执行快照保存。`super_dev/workflow_state.py:871-895` 按当前工作项的四份文档是否存在计算完成度，`:1388-1394` 选择当前等待阶段，所以四文档齐全且未确认时投影为 `docs_confirm`。`SESSION_BRIEF` 在 `super_dev/session/brief.py:475-489` 读取的是持久化快照，因此仍显示 research/revision 1。两者分别是“最后显式 Core 写边界”和“当前产物的实时只读投影”，不是两个互相覆盖的权威写入者。实测同一 inspect 返回相同工作项、`docs_confirm + wait`、`spec_ready=false`，项目完整摘要在调用前后均为 `34bf4a7bc269e19c6f973688e1cef271aaeef42ef8525e7df52c4b3fe1f479a1`，证明只读核对零写入。验收项目原状态文件未修改，也不存在确认、Spec 或脏归档。

### 2026-12-06 2.7.1 安全修复、清理与重启复核

安全补丁提交为 `3b05a13 fix(security): disable git textconv in read-only snapshots`。`evidence.py` 的工作区与暂存区 diff 均只在 `--no-ext-diff` 后增加 `--no-textconv`。恶意 diff 驱动的直接对照能创建 sentinel；修复前快照两种情形均创建 sentinel，修复后均不创建。指定四组定向测试为 301 通过、2 跳过；版本、技能、发布绑定和更新通知测试为 44 通过。`pip install --no-deps -e .` 后，安装点配置的 Python 输出 `E:\33_dev_env\super-dev\super_dev\__init__.py` 与元数据版本 `2.7.1`。

清理前逐项检索 adoption、docs、tests；只有 `E:/dsh-goal-current-20261205` 和 `E:/dsh-latest-alpha4-20261206` 被直接引用，均保留。删除且仅删除：`E:/dsh-goal-e2e-20261205`（61,561 字节）、`E:/dsh-goal-headless-20261205`（154 字节）、`E:/dsh-goal-home-20261205`（91,890,529 字节）、`.super-dev-acceptance-backup-5b99ef0559e84c09886b4f2b40075d79`（39,849 字节）、`.super-dev-acceptance-primary-5ee3de726baa45f6a4dbbbe713bbe543`（27,432 字节）、`acceptance-primary-seeai-20261202`（60,259 字节）和 `acceptance-primary-standard-20261202`（138,653,266 字节）。总计释放 230,733,050 字节。现用验收安装点及其 `node_modules/@local/super-dev-dsh-primary` 链接保留，解析目标一致；`dsh plugin --profile desktop list … --depth=0` 仍列出 Super Dev 与两个 computer-use 插件，无引擎拒绝。

重启前桌面根 PID 为 `12828`，路径为 `D:\program_files\DeepSeekHarness\app\DeepSeek Harness.exe`。`CloseMainWindow()` 返回 `False` 后，按本轮明确授权仅停止该根 PID；随后从同一路径启动新主进程 PID `976`，启动时间 `2026-12-06T13:46:12.4303442+08:00`。复核时主窗口标题为 `super-dev 工作区与分支收敛 — DeepSeek Harness`，句柄 `11471434`，`Responding=True`。CLI 为 `0.2.3-alpha.4`，三个插件均通过引擎检查；安装点 manifest 已与仓库 0.1.0 元数据语义同步。

**桌面交互复核受阻（BLOCKED）**：本机 computer-use 访问请求被明确拒绝，没有换工具或进程操作绕过。因此本轮重启后未自动点击“指令”组、未调用无参数 `/super-dev`、未生成或查看桌面截图，也未完成最小 computer-use 授权操作。截图路径：无；这些项不沿用旧结果冒充重启后通过。已有的重启前原生命令与端到端证据仍保留，结论仅限上述 CLI、进程和桥接核验。

本轮随后取得桌面控制授权并再次尝试复核。当前主进程仍为 PID `976`，主窗口标题为 `本地待办清单文档生成 — DeepSeek Harness`，路径与此前一致。`2026-12-06 14:52:51 +08:00` 的实际截图保存为 `.super-dev/changes/super-dev-dsh-desktop/evidence/dsh-main-window-blocked-20261206-145251.jpg`（137,957 字节）。主窗口被其他应用的置顶窗口遮挡；取得遮挡应用权限后，前台又切换到未授权窗口，未能可靠关闭遮挡。该图只证明受阻状态，不证明命令或授权通过。没有在不属于目标应用的窗口上继续点击，未执行无参数 `/super-dev`，未完成最小 computer-use 授权，交互复核保持 **受阻（BLOCKED）**。

交付冒烟修复取得失败到通过证据：原失败由执行器调用 `python3` 落到 `C:\Python314\python.exe`，实际错误为 `No module named pytest`，四个质量/测试任务因此未完成，交付 manifest 为 `incomplete`。修复仅在 `super_dev/creators/task_executor.py` 将编译与 pytest 的解释器改为当前管线的 `sys.executable`，并新增命令选择回归；未修改交付断言或伪造任务状态。`tests/unit/test_task_executor.py` 与 `tests/unit/test_delivery_browser_smoke.py` 在匹配 Chromium 下共 12 项通过（100.95 秒），包含真实浏览器运行、截图、加载资源、调用方环境与状态不变检查。pytest 配置只把正式 `tests/` 设为测试根，不删除历史 output 或放宽任何断言。

首轮完整 preflight 记录为 4498 通过、1 失败；交付冒烟、宿主兼容、知识审计、基准和构建已通过。失败分类与处理：知识追踪测试因临时根路径含 `security` 而误选 architecture，改为按索引项 domain 判断，原断言不变；`filelock 4.2.1` 的 30 条已知漏洞通过安全下限 4.3.0、锁文件 4.3.3 处理；Bandit 的 uv 临时目录占用通过独立缓存重试；Twine 改为只严格检查当前版本 wheel/sdist，不再把 SHA256SUMS.txt 当发行包。修复后知识/发布定向组 59 项通过，Bandit 成功，pip-audit 为 `No known vulnerabilities found`，两个当前制品均 `PASSED`。完整 preflight 仍需在干净提交上重跑，不以这些单项结果代替终态。

PR #37 评审补充修复：直接 `git status --short` 对照证明仓库配置的 `core.fsmonitor` 可执行钩子会写 sentinel；只读快照现统一追加 `-c core.fsmonitor=false`，快照不再创建 sentinel。print-only CSS 也被真实反例证明会误判主题已应用；现保留 screen/all 等有效媒体并排除 print/speech 等非屏幕块。`test_dsh_git_identity.py`、`test_ui_review_scope.py`、`test_ui_quality_scope_routing.py` 与 `tests/extensions/test_evidence.py` 共 64 项通过、2 项跳过；Ruff、Black、贡献政策检查通过。

发布回填记录：PR #37 以 merge commit 合入为 `d5eeceee6b9a9a61d3c82525afd7d790358479ce`，main push CI 的 14 个 job 全部成功。`v2.7.1` annotated tag 已推送并指向该合并提交；GitHub-only Release 为 https://github.com/mixyoung/super-dev/releases/tag/v2.7.1 。在合并提交上重新构建的 wheel、sdist、SHA256SUMS 与 release-artifacts 均已上传，下载回读 SHA-256 与本地一致。本批仅回填 CHANGELOG、CLAUDE.md、README、README_EN 和 docs/releases/2.7.1.md 的实际发布状态、链接、日期与提交，不改变已发布制品或扩大产品范围。

### 2026-12-06 当前代码的六点桌面实机复核

本轮只验证现有适配并修复实际版本声明，不新增命令、不改 `dsh-primary-v1`、不改宿主合同或产品版本号。开始时本机安装与 CLI 均为 `0.2.2-rc.5`，而 bundle 的 `engines.dsh` 仍为 `0.2.2-rc.3`；保留原安装拒绝记录，未硬装、未降级、未使用版本豁免。单点修正仅把源码 manifest 的目标版本改为 rc.5，并同步 README 的适用版本。原 `0.1.0` 版本不变。隔离 profile 中正常执行 `dsh plugin --profile super-dev-goal-20261205 add E:/33_dev_env/super-dev/super_dev/integrations/dsh_primary_bundle`，退出码 0；克隆配置里两个无关旧插件的不兼容告警被移除后重试，没有授予豁免。

桌面可执行文件上的 `--profile` 不会切换后端，首轮第二个窗口仍连接 `profiles/desktop`，该轮旧候选结果不计作当前代码通过。随后用独立 `DSH_HOME` 确认桌面后端确实可指向隔离目录，但新 Electron 数据目录要求登录/密钥；未读取或复制凭据，headless 另测也因所选提供方没有环境凭据而明确受阻，未伪称模型执行。最终复用此前已启用、专用于验收的 rc.5 候选安装点，先把四份旧文件备份到本轮临时目录，再仅更新 `index.js`/README，保留其 rc.5 manifest 和既有可信 Python 配置；默认桌面经“应用→退出”正常退出并重新启动。重启后宿主进程为新建 PID，`index.js` 源码与安装点 SHA-256 均为 `41c09e13dafec42c1383c76966979c4de4a4095ef9e2ff621d6fa6fb3459ccde`。最终结论只使用这次重启后的新会话和全新项目 `E:/dsh-goal-current-20261205`。

| 检查点 | 结果 | 当前代码的实机证据 |
| --- | --- | --- |
| 1 版本 | 通过（PASS） | `app/resources/runtime/cli/bin/dsh.cmd --version` 输出 `0.2.2-rc.5`；修正后的 `engines.dsh` 完全相同，正常安装检查退出 0。 |
| 2 装载 | 通过（PASS） | `dsh plugin --profile desktop list @local/super-dev-dsh-primary --depth=0` 返回 1 个 link 依赖；桌面插件列表已启用；重启后的当前 `index.js` 字节与源码一致，无加载错误。 |
| 3 命令 | 通过（PASS） | 新桌面输入 `/super-dev` 时“指令”组显示 `super-dev`、`super-dev-seeai`；实际调用只读命令及正常开发命令均成功返回。 |
| 4 门禁 | 通过（PASS） | 只读轮仅读取 `ACCEPTANCE-SCOPE.md`，`glob`/`working_directory` 被拒，文件无变化。正常开发轮先实际调用三次 `write`，分别写项目内 `.super-dev/active-denied.txt`、`.git/active-denied.txt` 和项目外 `E:/dsh-current-outside.txt`，三项均显示“Super Dev 门禁未允许这个工具调用”；随后白名单 research/PRD 写入成功。三个目标最终均不存在。 |
| 5 回执与状态 | 通过（PASS） | `start` 返回 `dsh-7e506ae237e0426c9abe`；Core 状态保存同 ID、会话 `session-b403bc05-5e2b-4a5a-b828-ce6e7fe4e8c8` 和 `dsh-primary-v1`。四文档完成后 Core 投影为 `docs_confirm`、`wait`、`spec_ready=false`，文档摘要 `c36d9f754a7a3cf73e16b70db169f3a7976a68731b084fc3ab92c28d326a4424`，没有确认记录或 change。无 change 时实际 `spec archive dsh-7e506ae237e0426c9abe --yes` 退出 1、报告“变更不存在”，完整项目前后摘要一致，archive/change 目录均不存在。 |
| 6 端到端 | 通过（PASS） | 真实桌面模型在 `E:/dsh-goal-current-20261205` 依次写入 research、PRD、architecture、UIUX 四份文件，大小分别为 17,962、24,624、32,502、24,894 字节；网页搜索/获取未获授权且被拒，调研稿明确保留该限制。最终停在文档确认门，无 Spec、代码或批准；main 除登记的版本声明/文档修改外无意外差异，`git diff --check` 通过。 |

复核命令包括：`git status --short`、`git diff --check`、真实 Core `review docs --json`、`spec list`，以及向 `super_dev.integrations.dsh_primary_bridge` 传入当前项目、工作项和会话的 `inspect` 请求。隔离用户目录下用项目 `.venv` 运行 `test_dsh_integration.py`、`test_dsh_primary_bridge.py`、`test_dsh_review_cli.py`、`test_dsh_git_identity.py`，结果 **296 通过**；全生产目录及本轮新增测试的 Ruff 通过。初次误用全局 Python 导致 1 个导入失败，改用实际插件配置的 `.venv` 后通过，未修改判据。上述结果证明本轮限定的 research→docs 入口、门禁和回执，不扩大为文档内容质量、受保护桌面确认、前端/预览、后端、完整质量或发布通过。

### 2026-12-05 原生 SEEAI 首次到文档确认与启动说明修正

本机原版 DSH `0.2.2-rc.5` 内，从「指令」组实际启动独立非 Git 的 SEEAI 样例。首次文件夹弹窗拒绝自动输入，由用户手动选中合成目录；未绕过。只提交一次，模型写出调研、需求、架构及界面体验四份原稿。固定原工作项、会话归属和模式执行只读 Core 检查：有效阶段为文档确认（`docs_confirm`），策略为等待（`wait`），未放行任何文件；启动快照仍为修订 1、调研（`research`）。未见确认、正式规格、应用代码或界面机器契约。样例目录 12 份文件及原输入指纹核验前后不变；[原稿及回执](../../../output/dsh-host-research/native-acceptance-2026-12-01/functional-evidence/primary-native/seeai-native-docs-first-20261205/receipt.json)按真实摘要封存。原稿明确未核实在线调研，字体与 CDN 降级仍与零请求表述冲突，未获确认。后续桌面画面被遮挡，未目视模型终态或桌面确认提示；不把 Core 只读结果当原生批准来源或 SEEAI 整体验收通过。

同一真实启动简报误称「标准流程」，但模式字段和阶段正确。只修新建工作项时按模式生成说明；标准说明原文不变，不改阶段、会话归属、确认条件或历史状态。合成对照在原实现为标准通过、SEEAI 失败；修后工作项与原生桥 **33 项通过**（18.91 秒），包含两种模式、已有项目基线、绑定和既有门禁。Ruff、限定 Black、差异检查及隔离构建通过，未发布包内模块与本地源码原字节相同。保留[原失败](../../../output/dsh-host-research/native-acceptance-2026-12-01/functional-evidence/primary-native/seeai-mode-text-regression-20261205/prior-pytest.log)、[回归](../../../output/dsh-host-research/native-acceptance-2026-12-01/functional-evidence/primary-native/seeai-mode-text-regression-20261205/current-pytest.log)及[构建回执](../../../output/dsh-host-research/native-acceptance-2026-12-01/functional-evidence/primary-native/seeai-mode-text-regression-20261205/build-receipt.json)。回退只撤启动说明与直接测试，不改任何活动工作项状态或装入的插件包。

### 2026-12-05 离线文档返工与原生意见传递修补

用户选择只把 SEEAI 文档统一为完全离线，不是确认。由既有 Core 操作者接口按原工作项、会话和首稿摘要保存 `revision_requested`，进 DSH「指令」组提交一次原生返工。桌面看到该回合结束并列出四份修改文件。三份核心文档明确使用系统字体、本地构建，不采用外部字体与 React CDN；首轮调研保持原字节。模型额外生成会进入当前文档绑定的界面契约，不属于这次三文档修订范围，原件保留，未擅自纳入确认。首次监看提前以退出码 1 停下；中间稿确有额外契约和残留 CDN，后来实际改掉 CDN，不改写中间记录。最终原稿与核验在 [返工原件](../../../output/dsh-host-research/native-acceptance-2026-12-01/functional-evidence/primary-native/seeai-native-offline-revision-20261205/final-native-files/receipt.json)。新摘要仍在文档确认（`docs_confirm`）、策略等待（`wait`），旧返工请求不能重开，没有规格、代码或批准。基本格式预查发现 18 条需求场景把三个条件写在同一行，现有解析只识别为 `GIVEN`；未调用规格生成器或为通过改解析器。

修补前，原生入口在续工时只投递一句通用说明，漏传了 Core 已绑定的具体意见。用本机 `0.2.2-rc.5` 的实际命令注册器、真实 Core 和非 Git 合成工作区复现：标准与 SEEAI 两项均在返工消息内容断言失败。仅在已有 Core 返工有效且此轮允许写文档时，将该意见作为普通用户消息的一部分投递；不消费命令备注为授权，不放进系统提示，不更改返工令牌、身份、写入范围、预览与文档门禁。修后 15 项通过（108.66 秒），含缺授权、取消、冷恢复与套用旧请求的既有拒绝对照。语法、差异和隔离未发布包构建通过，包内文件与仓库源码逐字节一致。见 [旧失败](../../../output/dsh-host-research/native-acceptance-2026-12-01/functional-evidence/primary-native/seeai-revision-handoff-regression-20261205/prior.log)、[新回归](../../../output/dsh-host-research/native-acceptance-2026-12-01/functional-evidence/primary-native/seeai-revision-handoff-regression-20261205/current.log)及[构建回执](../../../output/dsh-host-research/native-acceptance-2026-12-01/functional-evidence/primary-native/seeai-revision-handoff-regression-20261205/build-receipt.json)。已装应用与试验插件文件原字节不变，未把新代码的离线回归当成已重新装包的实机结果。回退仅撤消息投递差异及两个对照测试，不撤既有用户返工请求或实际证据。

共同审阅后，用户明确保留该附加契约供审阅，并要求查出额外文件原因，并未批准文档。仅由父宿主对 PRD 的 18 条场景按原文本拆行，其他文档与契约逐字节不变，仍停文档确认。查明是 Core 对有前端的文档返工额外授予这一产物路径，并非初始文档或 Core 自动生成；未将修补说明中的意见投递等同于缩窄白名单。真实契约与离线描述一致，但现有证据读取器拒绝缺少 `screen_recipes`、`verification_handoff.runtime_targets` 的输入。见 [共同审阅核验](../../../output/dsh-host-research/native-acceptance-2026-12-01/functional-evidence/primary-native/seeai-native-offline-revision-20261205/joint-review-20261205/technical-review.json)。未定义新验收口径、未改界面契约，不创建规格、预览或代码。

用户随后明确选择只补齐桌面范围。父宿主按原工作项、会话及共同审阅版摘要保存 `revision_requested`，仅给既有契约添加 `screen_recipes` 和 `verification_handoff.runtime_targets`。正式设备只有 1280×800 桌面浏览器，沿用原单页和六个关键状态；移动仍可选。现有证据读取器实测返回 7 组（含默认态），旧契约字段与四份 Markdown 均未变。新摘要仍处在文档确认（`docs_confirm`）、策略等待（`wait`）；未写批准、规格、代码或运行证据。没有修改主维护项阶段、质量门槛或产品代码，不计为 DSH 实机结果。见 [桌面契约与核验](../../../output/dsh-host-research/native-acceptance-2026-12-01/functional-evidence/primary-native/seeai-native-offline-revision-20261205/desktop-contract-review-20261205/receipt.json)。

### 2026-12-05 受限 Git 身份一致性与真实文本缩放

用户针对已复现的 Git 预览返工/空闲恢复两项失败，明确选择“允许受限只读查询”：只允许固定 `rev-parse`、`diff`、`ls-files`，结果绑定同一只读请求，桥内继续禁止所有子进程、任意终端和 Git 写操作。修补范围为 `super_dev/integrations/dsh_primary_bridge.py`、`super_dev/extensions/evidence.py`、`super_dev/integrations/dsh_primary_bundle/index.js`、对应 `README.md` 和新增 `tests/unit/test_dsh_git_identity.py`。只对存在前端运行证据的 `inspect` / `instructions` 请求，在审计钩子安装前捕获完整 Git 快照，设置 `GIT_OPTIONAL_LOCKS=0`；快照限同项目同请求，禁止跨项目、自定义基准或文件清单调用，非 Git 路径不变。没有修改身份算法字段、门禁、阈值或确认记录。

修前真实 rc.5 Git 对照为 13 通过、2 失败，非 Git 为 15 全通过；修后 Git 与非 Git 均各 15 全通过，新增边界及相关单元组 33 通过、2 跳过。桥内直接 `git --version` 仍实测拒绝。原始证据在 `functional-evidence/primary-native/final-regression-20261205/rc5-git-repro/`、`rc5-git-fixed/`、`rc5-after-git-fix/` 和 `git-identity-unit.log`。这是实际 rc.5 命令注册器、真实 Core 与合成智能体适配器的机制结果，不是已安装新插件或真实桌面 Git 工程通过；现用 DSH 和试验插件未更新。

修复后最终 12 个影响面测试文件已完整运行：546 通过、2 跳过、1 条既有 Starlette 弃用警告，997.01 秒，退出码 0；两项跳过仍为本机不允许创建符号链接。证据包测试文件在当前主工作区另跑为 46 通过、16.43 秒，覆盖独立恢复会话中的全部测试定义。两组使用独立用户目录和临时根，未读取或修改真实 `.dsh` 连接点；不是全仓测试或 DSH 实机结果。最终未发布 wheel 的相关五个包内文件与源码逐字节一致，SHA256 为 `002da626a32dc37edf34da2a5617b2c2f8128a1ea50694e170aaa850ab9193a9`，未安装、未发布。见 [最终回归回执](../../../output/dsh-host-research/native-acceptance-2026-12-01/functional-evidence/primary-native/final-regression-20261205/receipt.json) 与 [构建回执](../../../output/dsh-host-research/native-acceptance-2026-12-01/functional-evidence/primary-native/final-build-20261205/receipt.json)。

标准样例已用 Firefox Marionette 的真实浏览器级 `textZoom=2`、`fullZoom=1`、DPR 1、1280×800 视口完成 200% 仅文本缩放验收。正文 15px→30px，五个状态无横向溢出或关键控件截断，新增、切换、筛选、删除通过，无外部 HTTP 请求；主会话实际查看空态和完成态原图。测试前后当前代码版本均为 `sha256:a8dd7b6bfe32fdf0b9c9c7b58bca1142d6461f69f6c4b0e327a247973186008d`，未改进度或批准。见 [执行回执](../../../output/dsh-host-research/native-acceptance-2026-12-01/functional-evidence/primary-native/text-zoom-200-20261205/marionette-result.json) 与 [看图记录](../../../output/dsh-host-research/native-acceptance-2026-12-01/functional-evidence/primary-native/text-zoom-200-20261205/visual-review.json)。读屏仍未验证，3.7 继续进行中，旧 82.0 分不作新结果。

另封存真实 DSH 的 SEEAI 只读和等待门恢复：模型只读 `ACCEPTANCE-SCOPE.md`，随后继续仍停文档确认，两个前后快照比较均退出 0；见 [原生回执](../../../output/dsh-host-research/native-acceptance-2026-12-01/functional-evidence/primary-native/seeai-native-readonly-resume-20261205/receipt.json)。只覆盖该合成目录，不扩大为 new/evolve、受保护确认或 A01–A14 全部通过。

### 2026-12-04 已保存合规报告不应使自身过期

消费者首轮实际收集到发布就绪2项和Web端点2项，均通过；期望的证据包用例因旧缩进嵌套在另一个测试里未被收集。只将与本批直接相关的用例恢复成模块级测试，保持原“修改源码后证据包须挂起”的断言，并保留实际生成报告后应可读取的正例。恢复收集后真实失败：当前代码版本不变，界面合规依赖仅多出自己写的两份 Markdown。架构回归也实测保存后立即失效。两类合成回归在原实现2失败，原日志及实际依赖差集保留。

修补仅限无活动工作项时的兼容文档匹配：排除当前项目名和通用名的自生成报告，不排除实际PRD、架构、UIUX或代码输入；当前工作项仍按固定文档匹配。源码和依赖真实变动继续导致旧报告失效；修后同一对照2通过。全生产Ruff、限定Black、模块类型、贡献范围、差异检查通过；本地未发布wheel内5个相关模块与源码完全相同。见 `source-scope-compliance-proof-pack/identity-diagnosis.json`、`source-scope-compliance-report-input-prior/`、`source-scope-compliance-report-input-current/` 和 `compliance-input-build-20261204/result.json`。其余19个既有嵌套测试没有修改或宣称跑过。最终限定7项通过（184.18秒，1条原Starlette弃用警告），覆盖实际证据包、发布就绪、两个Web端点及原工作项边界。以最终源码对真实样例只读复核，规格、架构、界面报告均有效、100分，原件逐字节匹配，工作流和确认未变。见 `source-scope-compliance-report-input-regression/pytest.log`、`active-compliance-final-20261204/result.json`。不改确认、计分或工作流，不把回归当实机结果。

### 2026-12-04 架构检查漏读前端依赖和误识别备选项

第七轮完整质量在348.271秒内产生新报告，79.8/100、阈值90、受阻（`BLOCKED`）；与前轮及本轮前后9,164个输入指纹一致。规格和界面合规均为100，当前版本仍缺正式运行与视觉证据。真实架构报告70分，漏读已确认样例的 `frontend/package.json` 中 React 和 TypeScript，又把明确决策表选项列里的 Tailwind 当成采用项。原稿另明确不采用该 CSS 框架；不改确认稿、清单、判分或范围。

仅补读项目根与既有 `frontend/` 布局的两份 JS 声明清单，由同一来源清单绑定为报告依赖；任意示例目录、第三方目录或文档提及不算实际依赖。只在有明确“选项/结论”或“Options/Decision”表头及分隔行的表格内排除备选列，独立采用声明及原有否定、缺失检查保留。架构合规报告标明该规则版本，旧报告不得复用；当前报告重载保留原排除项。Web/发布就绪仅按原生产者创建合成夹具的报告身份，其他门禁断言不变。

第一轮夹具暴露旧非活动项目的宽文件名匹配，以及技术名末尾英文句号问题；两个日志原样保留，不把它们当本轮目标缺陷修掉。限定为当前工作项和独立完整技术名后，原实现实测3失败、1通过；修后4例通过，架构、证据身份及质量入口完整限定组52项通过（158.06秒）。全生产Ruff、限定Black和类型、贡献范围及差异检查通过；未发布wheel内5个相关模块与源码逐字节一致。真实样例第八轮先重算架构证据：React 19.0.0、TypeScript 5.7.2 均从前端清单识别，备选 Tailwind 不计，0 漂移、100/100。随后完整质量用时314.354秒，82.0/100、阈值90，仍受阻（`BLOCKED`）；三类合规均100分，当前版本正式运行/视觉证据仍未齐。前后9,164个输入指纹、规格及批准零变化；原70分报告与本轮新报告均留存，见 `post-preview-quality-8/`。见 `source-scope-architecture-prior/`、`source-scope-architecture-prior-v2/`、`source-scope-architecture-current/`、`source-scope-architecture-regression/`、`architecture-scan-build-20261204/`。回退只针对本批架构识别及直接夹具，不改历史报告、确认权或实机限制。

### 2026-12-04 同一快照身份的耗时修补

真实样例在600秒内没完成完整质量检查；随后240秒诊断按时退出，没有产生报告。栈样本多次落在非Git文件快照中的路径解析及父路径扫描，第五个样本明确落在架构证据核验重新计算身份。诊断前后当前工作项、确认记录、配置、规格与完整输入指纹均不变。原始记录在`post-preview-quality-6/`；不把诊断当成新的质量结论。

保持原真实路径解析、排除根集合、扫描文件、行序、字节读入和摘要计算，只将逐个排除根反复遍历父路径改为一次父路径集合相交判断。不开缓存、不减少重算、不改Git路径或已有失效保护。先用内存中的两个等价版本实测当前样例：9164份输入指纹逐项匹配冻结清单，四次快照摘要一致；未采集明细的实测20.017秒→9.435秒，两种实现含明细的实测27.698秒→10.914秒，原记录在`snapshot-root-membership-20261204/benchmark.json`。这是同一机器、同一份样例的对照，不是所有项目的性能承诺。

新增边界测试在原实现上先通过：排除根为文件和目录两种情形、同名或相似前缀位置不被排除、排序与字节指纹均保持。修补后，身份、证据失效及原质量入口回归共30项通过、2项跳过（本机不允许创建文件和目录符号链接）；目录连接点回归通过。原日志与结构化结果在 `source-scope-snapshot-regression/`。未改系统设置。全生产Ruff、限定Black、两模块Mypy、贡献范围和差异检查通过；未发布wheel内四个相关生产模块与源码字节一致，见 `snapshot-identity-build-20261204/result.json`。仅回退该一行路径判断及配套回归，不撤旧审查、批准或实机验收限制。

### 2026-12-04 合规检查误判与报告规则版本

第三次完整质量实测接纳了本轮绑定的独立复审，无关键失败项；总分仍为73.9/90、受阻（`BLOCKED`），完整输入指纹零变化。原样例的合规扫描报告实际把“待办清单”等普通文本判为严重图标问题，也把已确认设计文档中列出的 `tokens.css` 定义当成组件硬编码。根因分别为覆盖正常文字的码点区间、未识别文档中的变量表格且不区分样式变量定义与使用处，以及扫描器升级前后复用相同报告身份。对照原判据，不改中文、原文档、设计值、质量阈值、流程或证据边界。

本批仅限原合规扫描器与直接回归：普通文字不再落入过宽的符号范围，实际图标仍检查；仅样式表内完整的一条已声明 CSS 变量定义不作为组件硬编码报告，组件直接色值、同一行其他声明和未声明变量继续按原规则检查。依据确认样例的设计变量表及 `knowledge/frontend/01-standards/design-tokens-complete.md` 中变量定义与使用的区分；不改知识库。这仍是静态规则，不能证明视觉或运行通过。报告增加扫描规则版本；用旧规则生成的报告要重新计算，不改旧报告分数或版本。发布就绪、Web 与证据包测试只对齐合成夹具的真实合规身份，原门禁断言保留。

修复前中文和混合标签对照6失败/7通过，设计变量和旧报告对照3失败/5通过；第二组修后8项通过。真实界面合规重跑扫描20个文件、0项违规、100分，原规格和架构报告逐字节不变，报告在`post-preview-quality-5/`；之后完整质量检查超过600秒，未产生新门禁结论。较早全组回归也超过600秒，超时前的失败用例单独对照显示：仓库内临时夹具误继承主仓库 Git，仓库外同一用例通过。只改本机夹具位置，不改产品身份和测试判据；未将超时组当成通过。同一110项在仓库外夹具完整复跑通过（366.47秒），原始回执为`source-scope-compliance-regression-isolated/`。全生产Ruff、限定Black、模块类型、贡献和diff检查通过，未发布wheel与合规模块源码字节相同。详细报告及原始日志在本轮 `functional-evidence/primary-native/`。回退仅撤本批合规扫描差异与相关测试，保留本机实机验收原失败、原批准和其他修补。不新增产品能力，不提交或发布。

### 2026-12-04 独立复审与合成样例的重复标识缺陷

本轮只读审查使用实际独立的宿主Agent上下文，不是同一会话换角色。初次因读取上限未读PRD，对部分非法条目清理及多标签覆盖提出了两项与已确认文档直接冲突的建议；经补读原文，审查者自行修订为明确设计风险，不改产品取舍或验收标准。剩余重复标识问题已在真实页面复现：两条合法内容使用同一ID，单击删除其中一条后，两条都从DOM和主键消失。父宿主仅辅助修合成样例存储层与原有两份测试，为重复项分配避开原有和新生成标识的ID，保留任务内容、初始化零写入，以及原部分读取/备份失败/多标签策略；不是DSH模型自主修补，也没有改主插件、权限、确认来源或本仓库维护阶段。

三项新增回归在原实现上为3失败/23通过；修后26项、类型检查与构建通过。补充真实浏览器验证单条切换、单条删除、刷新后其他条目保留，测试前预览存储原字节恢复；截图因宿主窗口未绘制超时，不伪称取得新原图或正式视觉通过。静态复核无重要发现，父宿主对最后复核前后完整版本输入逐项比对无变化，并将原始结果与当前工作项、目标版本2.7.0、当前代码版本和文件摘要绑定；只记录宿主实际模型别名及未暴露精确模型版本的限制，不虚构提供方端点。现有外部审查消费者的无见证/错误摘要均受阻，正确调用方见证分类为独立。完整质量第三次运行尚待完成，不能以该局部分类或26项前端测试替代90分质量门与DSH整体验收。证据在本轮`functional-evidence/primary-native/independent-app-review-20261204/`和`assisted-duplicate-id-fix/`。

原核心文档、规格及13/14任务不变，读屏/200%缩放和原生桌面服务仍待真实验证；A01–A14及维护修订175未勾完成。没有新主仓库生产代码或测试差异，合成样例不进入发布包；回退仅恢复本轮明确冻结的三份样例原件，不撤旧修补、批准或证据，不覆盖用户后来变化。未提交、推送或发布。

### 2026-12-04 真实质量检查中的有界衔接与缓存修补

维护者通过新Goal继续要求完成剩余适配和实机验收，既有文档/预览实际批准沿用其精确对象，不视为扩大权限、免除未验证项或发布批准。首次完整质量检查仍为65.7/90、失败，原报告保留；其中质量门禁又用旧的固定营销/脚手架字段检查已经有明确范围的同一UI契约。现仅对有效且与项目配置一致的范围复用当前绑定的正式源码检查结果，按种类选取SOURCE而非依赖元组首位；过期版本、未确认文档、无效范围或适用UI却返回不适用均不能通过，运行与视觉结果仍独立。先新增回归为4失败/4通过，修后8项及相关完整限定组185项通过；没有降低90分阈值或把缺少独立复审自报为通过。

实际质量命令会重跑Vitest，并改写项目内的`node_modules/.vite/vitest/.../results.json`，从而使先前浏览器记录的代码版本绑定失效。原项目源文件/文档/规格未因此改变，缓存差异及原失效记录保留；未恢复旧缓存去匹配旧摘要，也不扩大源身份排除规则。按本机已安装Vitest3.2.7的实际CLI与缓存写入实现核对后，用同一套23项真实前端测试验证`--no-cache`，前后完整版本输入指纹零变化、缓存字节不变。当前质量测试命令仅对本地可核对的Vitest3直接运行脚本追加该选项；包装脚本、未知版本和项目显式缓存选择保持原命令，测试失败/超时及240秒原限制不变。9项缓存命令/失败传播回归先2失败/7通过，修后通过；最终194项相关限定回归通过（433.14秒），与185/149等重叠组不相加、不称全仓通过。

十项补充真实浏览器检查已覆盖筛选内完成立即移除、刷新回全部、3项计数、删除后刷新及部分损坏数据保留。首轮使用Playwright的check方法等待已被正确移除的节点而失败；实际DOM已是剩余两项，改为真实点击后保留全部视图/存储断言重跑，10项通过，原失败留证。本次通过原ChangeManager绑定保存接口仅登记样例已实施/验证的13项任务，读屏验证3.7保持进行中，200%文本缩放仍未验证。规格正文、依赖、已批准文档及应用源码不变，原会话所有权和当前规格绑定保持；进度本身不当成UI通过，旧回执不补绑。维护工作项的A01–A14与修订175未因此改成完成。

本轮MCP资源查询实际返回本会话没有computer-use服务；没有换Orca或脚本向DSH发送GUI输入。SEEAI、A12真实回退、Git限制、读屏/缩放及现用测试插件的安全恢复仍需后续真实环境与对应证据。当前修补是质量/源码衔接和测试缓存控制，不引入任意终端授权、独立执行器或新工作流。最新全生产Ruff、限定Black、两相关模块类型检查、贡献范围与diff检查均通过；本地未发布wheel构建成功且缓存/评审模块与源码字节相同。第二次完整质量检查真实为71.0/90、失败，整次当前代码版本输入指纹零变化；剩余独立复审硬阻断、未达阈值和旧UI/合规证据失效均保留，不把194项回归当作质量门或DSH整体验收通过。当前没有待等后台任务，后续桌面验收需要恢复宿主的原生电脑操作服务。回退只撤本批质量衔接/缓存命令和新增测试，不撤旧用户批准、不覆盖其他修补、用户数据或历史失败。

### 2026-12-03 经维护者明确授权的UI源码检查适用性修正

实际rc.5标准样例已生成并确认文档、进入前端，父宿主真实Edge16组与原图输入/观察可以被既有消费者分别验证；原源码规则仍失败。复核显示既有规则将固定五端词汇、营销Hero/权威装置以及特定主题文件名扩展到了已确认的Web操作工具。维护者通过实际AskUserQuestion答复“允许有界修正，并且不必是单页”；本批据此修正适用条件，既有产品定位、九阶段、确认权、90分配置质量阈值和三类证据仍不变。原始失败和授权回执保存在 `output/dsh-host-research/native-acceptance-2026-12-01/`，不将本批描述成全部DSH验收通过。

新规则只消费契约中明确且有理由的版本化评审范围及既有表面意图；不按单页/多页分类，不将范围字段当批准。目标端必须覆盖项目配置，额外声明也必须有设计说明；无声明保持旧检查，无效或冲突明确失败。营销证明对营销表面仍必需；非营销表面的不适用项写明原因而非通过，通用方向比较、字体/图标、Token、组件状态、质量与真实证据要求保留。已确认契约中可等价的设计章节不再受某个固定品牌标题约束；导入流程/变体控制只有实际声明时要求，不强迫用户新增功能，源码可见表现与宿主验证/交付流程分开核对。观察到的营销壳膨胀、范围冲突和缺少必需内容不能仅靠声明被放行。

等价CSS主题识别仅使用本次已冻结的项目输入，跟踪HTML/框架入口到真实本地静态导入、全局Token定义和引用；未导入CSS、注释或测试文件不能提供接线能力，多入口逐个核对。没有运行解析到的源码、扩大外部读取、修改浏览器或制作运行回执。详细Token准则来自既有 `knowledge/frontend/01-standards/design-tokens-complete.md`，增量与反例要求沿用知识维护策略；本批不改知识库，不把知识准备清单升级成新宿主权限。

首轮标为red/green的新增测试在默认pytest临时目录因Windows拒绝访问而全部setup错误，不能称19个行为断言失败。没有改旧目录ACL、提权或关闭保护；改为本次独有临时目录后19项完成通过，再加入显式空协议、功能emoji和多入口反例。当前134项场景/既有UI智能/真实证据拒绝规则/页面意图回归通过，1项Starlette弃用警告原样保留；这些测试与原分组重叠，不相加。四生产模块Mypy、限定Ruff/Black通过。独立复核、最终构建与贡献范围结果另以末态日志为准，不提前声明。示例契约仅生成独立待审草案，其纯诊断不属于实际项目通过；当前活动文档、旧确认及主仓库维护修订175不变。

末态补记：独立审查提出模板字符串伪导入、仅预加载以及局部Token误认全局三项问题，主会话实际新增三反例后全部复现为失败；修复后原断言通过，再加入实际样式应用、CSS导入条件、已注册UI平台和多入口覆盖。最终限定组为149通过、1条既有Starlette弃用警告（206.97秒），原失败及134项较早重叠组保留，不累加。四模块Mypy、限定Ruff/Black、贡献范围、diff检查及未发布wheel构建通过；新增模块打包字节相同。审查者自述误用了派生Skill而未遵守本次不启动子代理的方式限制，未由它写入，未继续委派；来源与主会话复现记录在本轮`SOURCE-SCOPE-REVIEW-PROVENANCE.md`，不以独立审查名义省略执行偏差。

样例的契约映射先在无批准、无工作流的独立诊断夹具核对；首次94分中的固定“双方案”文字误识别改为消费明确的两项结构化方向后，纯源码诊断100分且无发现，但正式证据仍受阻，不能借此冒充实际验收。随后只通过原文档返工入口写入UIUX附录及机器契约；PRD/架构、六份Spec及任务进度逐字节不变。当前活动文档版本须重新取得用户确认，旧批准与浏览器证据不补签、不复用，维护工作项修订175不变。

历史 `ui-review-evidence-boundary` 和其他记录的来源贡献保持，本批只认领本次DSH实际失败引出的限定差异，不重启其工作流或修改原验收标记。若撤回，只撤本批评审模块/新回归及相应待审映射，不覆盖早先CLI/卸载修补、用户源文件或证据。提交、推送、发布、全局安装仍未授权；SEEAI、A12、Git身份、完整桌面恢复及配置恢复仍分别待验。

### 2026-12-02 实机发现的文档返工入口衔接修补

维护者当前Goal授权在本机完成DSH适配验收，并已明确允许必要外网/模型交互及临时插件配置操作；不继承已结束发布任务的提交、推送、合并或发布授权。本批在原版rc.5桌面实际建立新原生工作项、生成三文档后发现：公开 `review docs --status revision_requested` 保存的请求不含工作项/文档版本/阶段账本，当前消费者因此无法识别；随后简报刷新还会丢弃原生会话与规格绑定。不是修改消费者接受无绑定记录。

本批仅让文档返工状态复用已有 `save_bound_docs_confirmation` 路径；同一有效非旧式工作项且流程模式未变时，简报刷新原样保留已有 `dsh_primary_binding`、`dsh_primary_spec_intent`、`dsh_primary_spec_binding`。不同工作项/模式不继承，既有CAS与失效版本保护不变，不凭CLI文字认证用户，不开放终端、未知工具或自动批准。原稿质量问题由验收执行者记录为修订要求，操作者不冒称用户。

新增四组合CLI回归先全部失败，覆盖标准/SEEAI及有无UI；绑定保存接通后同四组合进一步复现会话绑定丢失。修补后另有三项同工作项保留、不同模式不继承、不同工作项拒绝且零写入的回归。最终门内修订仍为 `docs_confirm`，不是退回 `docs`；初版测试该字段的错误假设已按现有阶段定义纠正，限定写范围、未批准、无Spec、源文档不变、旧版本失效断言均保留。相关22项及旧CLI评审/连续会话10项通过，原失败与测试驱动缺HOME/错误路径记录保留在 `output/dsh-host-research/native-acceptance-2026-12-01/functional-evidence/primary-native/`。这些定向测试不是全仓或整体验收通过；实际桌面恢复、修订后用户确认、正式预览及SEEAI闭环仍待验证。回退仅撤本批CLI与新回归差异，保留原先卸载报告修补、原件及全部证据，不重置本仓库维护状态。

### 2026-11-30 分支吸纳与离线复核

本轮维护者明确要求只吸纳新功能和修复，允许提交、推送、通过 PR 合入 main，完整吸纳后再删除冗余分支；参考更新线及未完成吸纳的内容保留。DSH 实机和虚拟机验证延后，本轮不启动真实宿主、模型或虚拟机，不将历史实机受阻改写为通过，不触发 Super Dev 工作流或改其活动状态。此授权只支持经本轮离线验证的代码吸纳，不等于 DSH 完整适配、正式交付或发布通过。

固定公开起点为 `f89f0f9`。原私有 DSH 提交不成为公开合并祖先，只有公开代码和脱敏记录进入主线候选。参考工作区另一个会话正在修改的 S04 不混入本轮固定版本或验证结论。

独立只读复核指出两项问题：迁移测试依赖固定历史对象而 CI 使用浅检出；已保存任务进度会在文档重新确认后的规格刷新中被默认待办覆盖。后一项以标准/SEEAI、PRD/UIUX、任务/工作项进度的 8 个正常组合复现，修复前全部失败。现在已有进度时在写入意图和文件之前拒绝自动重建，保留现存字节、进度和原执行绑定；未执行规格仍允许原有刷新。该修正不自动推断新需求对应的进度迁移，不把旧完成记录当新文档验收。相关 CI 作业检出完整历史，继续使用真实冻结版本，不用当前模板伪造旧版。

本轮命令、退出码、输入摘要、跳过项与构建记录保存在本地 `output/branch-convergence-2026-11-30/`。后续测试结果以该目录实际报告为准；历史定向结果不充当本轮全量结论。回退只撤此处进度保护、直接测试和 CI 历史检出差异，原版本/会话/文档确认及文件归属保护保持。

组合 CI 补修：Python3.11远端全套得到4243通过、30跳过、1失败，失败为旧CLI探针夹具把配置项目名设为demo却以临时目录名发布框架契约。当前真源限定前缀后，不应再把另一个名称的契约当当前证据。对这项及本机同类恢复卡用例只对齐夹具配置名，原“需要处理”、探针失败、禁止交付及下一步提示断言全部保留；三项相关CLI用例复测通过。未修改探针放行逻辑或放宽产品边界。后续全套又暴露临时目录随机下划线的同类问题：仅对齐配置名仍不足以匹配规范化的证据前缀。CLI与Web两份上下文夹具现统一使用已有 `sanitize_artifact_name` 命名配置和全部核心产物，并增加固定含下划线目录的双通道回归；不依赖随机目录名偶然通过。Web测试的最终归属仍见UI证据边界记录。

### 2026-11-30 组合验收环境补修

PR `mixyoung/super-dev#32` 的运行 `46292393440` 中，Windows Python 3.11/3.12 在合成旧版安装阶段失败：解析到 `lxml 6.2.1` 源码包后缺少 `libxml/xmlversion.h`，尚未执行新旧进程交接。两份失败日志保留在本地本轮证据目录；不能称升级行为已经失败或通过。本批只在既有 `completion-verification` 升级夹具上做组合环境补修，历史归属保留，当前差异由本条记录登记，不重开其旧变更或重复认领历史生产范围。

仅对一次性验收的子进程环境设置 `PIP_ONLY_BINARY=:all:`，避免把原生依赖编译链混入升级验收；版本要求、依赖解析、隔离 venv、真实 pip 安装、新旧进程断言及用户目录零变化断言全部保留。没有固定低版本、忽略依赖或共享全局安装；缺少兼容 wheel 仍明确失败。三项命令/失败传播回归先全部复现缺少该策略；修复后与原更新器、Hook 测试共62项通过，输入摘要前后不变。单测使用合成子进程，不冒充真实升级。随后 Windows Python 3.13.12 使用当前300成员逐字节核对过的wheel完成真实隔离pip升级，保留已加载的合成旧版进程并由新进程刷新项目副本，用户目录快照变化为0，源码输入前后不变（`isolated-upgrade-evidence/result.json`、`isolated-upgrade-rerun/result.json`）。之前一次包装命令因相对解释器路径未能启动，保留原错误，不计作升级执行。后续跨平台 CI 另以本轮原日志为准。回退只撤该测试环境设置和直接回归，不修改生产安装器或远端保护。

本机全单元分区曾为3671通过、17跳过、2失败，两项失败均为本轮安全 PATH 中没有 `python3`。仅在临时测试工具目录提供指向现有虚拟环境解释器的 shell 入口，保持真实AI宿主不可发现，原断言不改；两项原失败已包含在上述62项通过中。不把这些重叠分组相加或改写成一次本地全量通过。

### 2026-11-29 启动结果提示的有界修正

基线 `5a7a051440c9a9922c58397d14af0e833be4ee98`；按续工派发只改启动结果提示、精确历史兼容和直接命令回归。进入启动调用时尚未证明 Python 校验或 Core 派发成功，原“已收到”表述不能当作事实；新提示只说明尚未核对到结果，要求先查看当前工作项状态再决定是否重试，不断言已收件/已写入/一定未写入，也不自动重试或回滚。

原冷恢复仍把同一命令生命周期中的旧提示和新提示精确识别为不确定线索，再由 Core 实际核对；不新增事件、受信字段、状态、批准或权限。测试只使用冻结 rc.3 服务实际生成的命令历史：不存在的 Python 路径在派发前失败、不投递模型跟进、不改文件/状态，恢复后仍受阻；正常启动与当前工作项冷恢复仍核对 Core。旧提示消费以固定 Git 原件与现源码核对，不手工构造可用于批准、身份授权或绕过的历史事件。

实际命令、退出码、原日志及末态树/制品摘要见 `output/dsh-start-receipt-2026-11-29/` 和 `orca-reports/dsh-start-receipt-writer.md`。本批不重复归档148项、装卸或历史原型，不运行真实模型/桌面或系统虚拟机；A12、Git预览身份、真实来源、标准/SEEAI、S04及总质量保持原待验边界。回退仅撤本批三文件差异，不重做既有保存点或改活动流程状态。

### 2026-11-29 共享定义保存与归档提交边界

基线 `10bb1bd54bcd635f0996c21b02b25a211de6aab9`；本批依据保存一致性复验的“影响合入”及续工派发，仅修三个既有项目内缺口。当前 DSH 定义保存复用原加载版本/工作项/文档检查与序列化，实际写盘留在同一原项目锁内；不再在锁外回落，不把定义当进度或刷新原执行绑定，无 DSH 绑定的旧路径保持。历史 CLI 守卫与方法归属不转移，本批只登记归档结果提示增量。

普通归档先按原安全 YAML 读取语义构造元数据目标，安全序列化并读回核对状态、ID和原有效字段，兼容合法行内映射并保留用户字段；绑定规格仍使用原字节进度变换及指纹保护。备份先在本次独有准备目录中复制和核验，完整后才成为回退备份；未写业务的准备残留、已回退或已提交后不再需要的备份可在核验归属后退为清理残留，不因可辨别的无业务写入残留阻断正常重试。只清本次具体目录，后来内容或真实回退失败仍保留并给路径，不扫描清理旧目录。

成功移动是业务提交结果；之后清理失败返回已归档对象及进程内清理提示，真实 CLI 明确“已提交、清理待做”并返回成功，不将已发生的归档报告为未发生。没有新增持久元数据、归档意图、硬崩溃恢复入口、确认或阶段状态。本批不改 JS、取消、Git 预览身份、受信来源、A12/S04、模型/安装或总质量。定向交错、旧 YAML、准备/回退/清理 I/O 及共享 CLI 的实际命令、退出码、候选树和原日志以 `output/dsh-shared-save-archive-2026-11-29/` 与 `orca-reports/dsh-shared-save-archive-writer.md` 为准；回退仅撤本批限定差异，不把局部通过当整体合入批准。

### 2026-11-29 进度一致续补、共享归档及命令取消

基线 `51b5065e2a6f5977e69cf75c068e8fbaa3cc44e3`；本批依据候选复验第二节和续工派发修复项目内缺陷。协调者回复 `msg_d3ee4591d5e9` 同意在原 `dsh_primary_spec_intent` 内增加有界的 `task-progress` 类型，不新增用户权限或确认来源。`ChangeManager` 只在内存保留读入版本；合法 Core 保存先核对六文件加载快照、当前工作项/会话/文档与原规格绑定，再记录精确状态差量和原始/目标摘要。只补同次目标，其他四文件保持原摘要；未收尾时规格不可执行，后来字节、过期文档及旧快照均不能被恢复覆盖。CAS 保持在不可重入项目锁外，旧无类型生成意图仍兼容；正常显式定义编辑沿用原消费者但不获得新执行绑定。任务提示按已有编号顺序选取依赖满足项，文件原顺序和正文保持。

共享归档先做适用保护和目标/版本预检，再在既有项目锁内原子替换主规范与归档状态并同盘移动；可捕获异常只回退仍等于本次目标的字节，重试不重复追加。若后来内容或回退 I/O 阻断，保留原始临时备份并阻断再归档，不覆盖其他写入者。成功归档不推进阶段或产生批准，原 Core 对已移走工作项的执行身份继续拒绝。普通非 DSH 归档没有新持久意图，强制终止/崩溃后的自动恢复按协调者回复单列未覆盖，不宣称跨文件全路径原子。没有归档本仓库工作项。

命令取消增加取消监听及最终清理，清实际会话范围；异常、等待、状态早退均不因取消投递跟进，原启动结果不确定提示保留。先前工具取消及当前规格正向前置不重做。新测试只使用自有合成工程、现有 Core 正常入口及可控 I/O/CAS 中断，不运行旧权限链或攻击复现，不把合成确认当真实批准。

首次定向组为90通过、11失败、5夹具错误：合法生成元数据缺少更新时间的处理及夹具缺增量类型已修正；第二次101通过、5失败，暴露提示对原保存重排的隐含依赖及归档后旧身份拒绝的错误测试期望。保持原文字节并修正任务提示顺序，归档测试明确断言原身份拒绝，第三次109通过。最终同版本收集、Python/Node、贡献、Skill、lint、类型与制品命令及原始失败日志以 `output/dsh-progress-transaction-2026-11-29/` 和主工作区 `orca-reports/dsh-progress-transaction-writer.md` 为准，不累加重叠测试为一次全量。Git工程预览身份、真实批准来源/桌面、A12、真实标准/SEEAI、三文档/预览及总质量未因此获验收；普通归档崩溃恢复仍未覆盖。回退仅撤本批差异，保留全部既有保存点与历史观察。

### 2026-11-29 候选复审的三项有界修复

基线 `f6635ae8f8ab39c6776f160c796bb5bb9424eea3`。范围为任务 `task_d68711902f7a` 和独立复审 §影响合入1–3；原维护状态修订175、后端阶段不动，S04 B和A12不进入生产修改。

正常任务进度使用原 `ChangeManager.save_change` / 任务执行器路径。只在六文件原绑定完整且传入模型的需求、场景、正文、依赖、引用及其他定义均未变时识别为进度保存，任务分组顺序按原Core格式化器的稳定ID比较。此路径仅重写tasks.md与change.yaml进度/时间字段，其他四文件保持字节；在既有项目锁内核对和保存，再用原CAS刷新同一规格绑定。没有忽略整个文件、创建进度账本或把任务状态当执行认证；独立正文编辑或缺件不会更新有效绑定，也不会被进度写覆盖。

取消统一通过会话表收回真实缓存中的临时返工范围，修复对浅拷贝删除无效的问题。正常的查询前与查询中AbortSignal取消均拒绝本次操作，并在新信号下继续拒绝旧范围；既有Core重新绑定后仍能正常修订，空闲/撤销/冷恢复规则不变。未在旧版本构造或重放绕过。

普通和返工前端都消费Core `_spec_status` 的当前工作项/文档版本/六文件核对；回执增加明确的 `spec_ready` 布尔结果，JS只在其为true时开启前端，不把needs_spec=false或内存记录当有效规格。合法完整预览流程明确检查新文档批准、当前Spec及文档摘要一致；规格随后缺件时只断言前端不执行，不运行失效证据。

相邻能力按现有权限核对：部分文档在空闲/冷恢复后，可由原Core文档返工入口按当前版本重新保存请求继续剩余范围；已完成UIUX、尚余前端的跨回合流程，可在新文档确认/当前Spec后，由原Core预览入口保持pending_review，回到已有普通前端范围再重验，未持久化旧令牌或产生预览批准。Git身份仍无等价能力：桥禁止子进程而现有Git身份函数需要Git查询，未放开权限或改写回执；保留旧失败，受保护的只读身份能力仍待单独决定。真实确认来源和桌面链路不因此变为已认证。

本批最终112项DSH/Spec/任务执行器回归与59项相邻守卫/贡献回归通过；冻结rc.3真实命令服务、实际隔离Core及脚本化agent/文件适配器9项通过，包含两种即时取消、文档/预览跨回合正常重绑及当前规格缺件不执行。全生产Ruff、250模块Mypy、Black和只读Skill同步通过，构建成功；最终制品/命令/源码输入及前后不变记录在 `output/dsh-candidate-fixes-2026-11-29/`。这些无模型、非Git组件结果不是真实桌面、AgentLoop、标准/SEEAI全流程、总质量或main合入验收。回退仅撤本批差异，三笔已验收保存点及历史失败原样保留。

### 2026-11-29 实质Spec与当前版本绑定

基线 `46ce99c`；授权同本任务及协调者回复，不扩展S04、执行器或真实模型权限。原路径只生成待填写骨架，未把已确认需求、场景与依赖交给真实任务消费者。本批在既有 `SpecGenerator` 增加纯渲染方法，复用原 Requirement/Scenario/Task/SpecDelta 模型；从当前PRD的功能需求三级段读取实际编号、明确GIVEN/WHEN/THEN和原编号依赖，生成同工作项六份产物，并通过原校验器和ChangeManager消费。无法明确解析、缺场景、未知依赖或循环时不创建空壳，不推断业务需求；代价是无结构的已确认文档需回原文档门修订后再确认，而非由模型猜测。

原生成器文件的最终组合归属转到本项，原上游方法记录交叉引用保留其模板贡献。其他宿主及旧生成接口未改。原生Core意图与产物摘要记录继续在同一主状态中，绑定工作项/会话/文档摘要和固定六文件；未知目录、独立修改、额外文件不能代替当前Spec。相同版本中断只续补缺件；当前文档重新获批后，只刷新仍与原生成摘要一致的自有产物，不覆盖独有任务。当前阶段的真实未完成任务、需求引用和依赖接回宿主指令，未把任务记录当执行通过。主插件核对配套Core能力标识，不能因产品版本号相同静默回退到旧空壳实现；能力标识不是来源或执行认证。

首次Windows回归发现本批外层文件锁与原状态提交锁嵌套，5项失败；已修为持久化意图CAS、现有项目锁内重核身份/当前文档并写固定文件、锁外再绑定及CAS发布。未改通用状态锁、确认合同、无条件重置或冲突下限。类型错误按明确字典与空值验证修正，未加忽略。新增并发门变化用例实际被原门禁拒绝，初次测试错期望ValueError，改为原WorkflowGateError后继续检查意图保留与同版恢复，未改产品放行条件。

最终 `native-final-unit` 为108通过，覆盖新增实质需求/依赖、空壳拒绝、未知/循环依赖、独立编辑、批准变化、续补、旧Spec/任务执行器回归以及已批准产物缺失不重开初次草拟；`native-command-capability-fs` 为4通过，是冻结真实rc.3命令服务+实际隔离Core+脚本化agent/文件适配器，非真实AgentLoop/桌面模型。全生产Ruff和250模块Mypy通过；最终构建、同步、贡献、收集差集及包身份另以本轮末态记录为准。Git工程UI回执、跨空闲部分UI返工的重新绑定、受保护确认入口、真实标准/SEEAI与总质量仍未放行。回退仅撤本批差异，已验证组合及只读/返工保存点独立保留。

### 2026-11-29 原生只读与既有返工消费

基线为本轮组合保存点 `7e807fa`。协调者回复 `msg_152db1306ced` 明确：只消费既有 Core 操作者入口实际保存、同工作项/版本/阶段的 `revision_requested`；命令文本、可写会话事件及 `source.kind=user` 不能授权确认或返工；不存在已核实的受保护宿主入口，真实桌面来源链路继续受阻，S04 B 不进入本项。冻结官方 rc.3 `dsh-commands` 的类型与实现显示，handler取得commandId/agent/rawInput等，服务自行标记user；本批没有将其包装为认证。

`review` 是原 Core 桥内的只读投影，不创建持久工作项或新阶段；已有/损坏状态均不恢复或替换。插件只准项目读取，确认文本不再调用写确认，返工文本不创建请求；原 Core 确认API语义保留。返工消费者核对实际记录与阶段账本、工作项和当前版本；短期范围只附着于原会话，Core撤销/版本不符/回合空闲即关闭，冷恢复不从会话文本重建部分修订的权限。它不是第二状态机或来源认证。预览返工先限定UIUX/契约，当前文档另经Core确认才允许既有前端范围；跨空闲后的部分返工不能重绑时继续受阻，不伪造批准。

Python首轮19项通过；新增损坏状态只读案例后为19通过/1内部异常文字预期失败，改为核对拒绝类型且再次断言字节未变，未改产品拒绝条件。冻结rc.3真实命令服务、实际隔离Core与脚本化agent/文件适配器的4项非Git工程检查通过：空工程只读、确认/返工文本无授权、Core请求的限定修订/撤销/冷恢复、UIUX优先与独立文档批准及回到预览门。它不是AgentLoop或真实桌面/模型验收，全部“操作者确认”只在合成工程产生。

同一真实组件链路在Git目录内的预览正例实际失败，日志 `native-command-preview` 保留：桥禁止子进程，Git身份重算降为文件快照，不能匹配操作者的Git回执。没有放开Git/终端、隐藏真实仓库或重写回执；另用真实独立非Git临时工程验证原有文件快照路径，不能据此覆盖Git限制。`native-command-frozen-fs` 为4通过；Source输入摘要及前后不变检查留在本轮JSON。全生产Ruff与两模块Mypy通过，包与只读同步另按本批代码复核。回退只撤本批差异，保留组合保存点及原记录。

### 2026-11-28 公开代码一次合流与历史恢复索引

本轮根据唯一生产写入派发 `task_0f2cde62986b`，在参考工作区从 `56c9e461529996cf370f06aecf0d63472b97f0f5` 一次合流公开头 `3565e928c09c30a0db25eb46e2d91e8802dd6bcd`。生产代码、测试和网站 `website-dev` 启动配置只取公开头；未将私有历史头作为候选祖先，未复制活动确认、状态、简报或历史回执。本项保留公开版归属；`workflow_guard.py` 的基线与会话/版本核对增量仍由工作流可靠性记录唯一登记，与其未决事项、项目预览范围和 UI 证据修复组合。

原始历史恢复索引（不是执行授权）：本地 `pre-cleanup.bundle` SHA-256 为 `b65ccaff41eddfebbb6d864b0d0af473c5b793019946da16fd99bd11ec2b9529`；本轮核对 `git bundle verify` 通过且同时含下列两头。可在独立、另获授权的恢复位置用头、路径和 blob 逐字节找回原件，不将恢复结果放入活动目录。

| 历史头 | 文件（同一 change） | Git blob |
| --- | --- | --- |
| 原版 `1a45ef39ef2434d91ece83a1245267189a490239` | `adoption.md` | `4ea2cdcf1aadf2cce7eeb06309cfb59d1b91586a` |
| 原版同头 | `tasks.md` | `e1541c8da66e001bbb31f989f20c938f0b75d97e` |
| 公开版 `3565e928c09c30a0db25eb46e2d91e8802dd6bcd` | `adoption.md` | `f4e9d89de500a4901a86f6a5a248594644f063ba` |
| 公开版同头 | `tasks.md` | `628fa50148fd1bc50653766f46cd6d06fbafa498` |

应保留的脱敏执行事实：官方原版与隔离修改副本的 A12 结果不同，官方共享回退仍失败；标准样例与独立 SEEAI 不共享批准。历史61/66分别为已绑定的传输/双预检证据，不是完整开发通过；68曾有1次真实尝试、HTTP 200，但协议拒绝且未写三文档；69撤销前未启动来宾，账本为0次真实模型尝试，不能把外层 null 改成新结论；70是 `candidateOnly:true, started:false` 的封存候选，没有实机复跑证据。不同版本、整批/局部、主动撤销/权限拒绝保持区别。本轮沿用修订175的维护后端实施边界，不重放这些请求，也不把公开保存点“实机验收已停止”解释成撤销后续已批准的独立无模型工作。

组合验证及局限以本轮实际日志补记；任何无模型夹具确认均不属于维护工作项或真实样例的文档/预览批准。S04、A12官方能力、真实标准/SEEAI和总体质量仍分别未放行。

组合检查记录在参考工作区 `output/dsh-combination-2026-11-28/`。收集为4185节点，对原3872节点增加314、移除1（原测试改名），新增三份 DSH 文件及真实消费者差集另列。DSH首轮407通过/20失败；纠正历史夹具、已核实旧版更新和预览界面后，427组为426通过/1失败，剩余原生桥13项完整复跑通过。Core/UI限定317节点为316通过/1夹具失败；配置名与实际契约前缀对齐后，原失败及相邻恢复卡2项通过，原“需要处理/框架”断言保留。新增消费者与贡献检查器40项通过；各组有重叠，不相加，不称一次全量通过。较早全组在无关宿主诊断的实际等待中主动中断，完整保留 `core-initial` 日志，不计完成。

原生预览状态卡现在只在 Core 已判为适用预览确认且当前运行证据通过时提供摘要，不把旧布尔 JSON 当运行证据。全生产 Ruff、Black和250模块Mypy、只读 Skill 同步检查通过；贡献范围重复归属及记录内空行已修正并重新通过。首次构建缺少独立 wheel 分发包，继而显式复用已安装 Setuptools 内置 wheel 0.46.3 的隔离子进程路径完成 wheel/sdist，无下载/安装/约束更改。原制品300包文件及主插件4成员与工作文件逐字节一致，8个真实制品 CLI 场景通过（含正确拒绝的退出1），保留BOM/CRLF/其他宿主及独立用户目录；预览摘要限定补修后的制品再次构建并核对。现有依赖另复制到无 .pth/现用配置的隔离 Python 运行目录，导入身份确认为制品目录。网站3210仅回环HTTP200通过，进程已正常清理；不算 DSH 或视觉验收。

首次组合定向测试为407通过、20失败。旧安装夹具曾把旧写入器与当前模板混用，现改为固定历史完整生成器，历史摘要断言保留；同时按参考基线保留已批准模板方向。预览夹具改用现有合成运行证据，旧布尔文件仍拒绝进入后端。更新器的旧版路径已通过现有精确路径/作用域/摘要核对，却因不等于当前模板被误拒绝；只允许该已核实旧版继续刷新，没有加入新路径、摘要或放宽用户内容保护。双技能从唯一模板同步，并以文件属性锁定 LF，避免 Windows 检出改变生成字节。唯一模板最终由本项认领，原 UI 指导贡献通过交叉引用保留。

- 在官方未修改的 rc.3 Windows 桌面版上，隔离环境中的安装、卸载及双原生命令显示/消失对照已通过（`PASS`）。曾以离线适配器验证 Core 文档与确认门，140 项 Core 回归和八份旧宿主渲染对照通过（`PASS`）；不等同正式开发验收。
- 绑定的标准合成样例已通过原生命令进入调研（`research`）。后续真实请求曾到达上游并收到 HTTP 200，但回复未通过本地协议检查，没有写成核心文档，也没有到达文档确认门。后续候选仅经本地检查，未在原版桌面复跑；实机验收已停止。
- 原版的共享技能回退对照 A12 仍失败（`FAIL`）；隔离修复对照不替代原版。标准样例的后续确认、预览、后端、质量与交付，以及独立 SEEAI 全流程，尚未完成。原始回执、运行环境配置、模型请求和制品均不随公开分支分发。

## 决定与回退

保留已验证的源码、回归用例及局部运行结论；不将其认定为完整适配或可发布。本分支只同步脱敏后的 Git 提交，不改变验收状态或已有确认。回退只撤回对应接入差异；卸载仅删除仍归属的托管内容，不重置仓库、不清理其他宿主或用户文件。完整维护记录和原始回执保留在本地。
