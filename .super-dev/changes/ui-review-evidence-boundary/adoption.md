# UI 验收证据边界：贡献记录

## 问题与现有覆盖

旧 UI review 把全图颜色分布、明暗或留白当成审美结论，部分入口还把旧源码探测视作真实运行。Pillow 只在开发依赖中声明，质量入口却在模块级加载它，导致基础 wheel 未装 Pillow 时连 PRD 检查也崩溃。既有 UI 契约、证据信封、工作项/代码身份、候选失效和宿主预览继续使用；不添加独立工作流或新的模型路由。

## 来源与适用条件

用户确认的 PRD、架构、UI/UX 和授权记录见 `output/ui-review-evidence-boundary-docs-confirmation.md`；历史和 Pillow/Playwright 能力区别见 `output/ui-review-evidence-boundary-research.md`。比对基线为 `26b0cb6c98e723b8c12c4d721785a9cb91d6f761`。用户明确要求“按照方案移除”，实施位置随后改为独立工作树。按 `knowledge/00-governance/maintenance-policy.md` 和 `knowledge/00-governance/review-checklist.md` 核对接入和回退；不改知识库。图片/视觉证据只适用于已明确需要 UI 验收的项目；本仓库是 CLI，本次不新增生产界面。

## 取舍与核心影响

2026-11-28 限定集成维护依据用户原话“各个分支判断价值后修、合并，必须运行再合”；`output/branch-integration-2026-11-27/fix-ui-spec.md` 仅为任务分派说明，不是用户审批来源。不重启或推进 DSH 主状态。原三文档确认不变。最终文件唯一归属：本项负责 UI 检查/证据及提示模板；`workflow_guard.py`、`workflow_state.py`、`orchestrator/engine.py` 继续归可靠性工作项，`orchestrator/experts.py` 继续归上游方法工作项；本项在这些文件中的 UI-03/06/07 增量通过交叉引用记录。上游方法和 LocalHarness 的原历史说明、提交与实测记录均保留，不能将归属转交解释为删除过去贡献。

采用共享证据校验和三份独立结果，仍让宿主执行浏览器与模型工具。当前记录绑定正式工作项、未提交改动在内的代码版本、确认的 UI/UX、截图字节、实际图片输入和响应。只能核对链路，不能证明模型内部理解或宿主记录不可伪造。移除全图像素审美判定及 Pillow 调用和开发安装需求；没有确认依据的结构和风格只作观察。保留冻结的设计及工程约束、质量阈值 90、标准模式独立用户预览确认和明确的非 UI 路径；SEEAI 不新增标准模式的预览门。旧报告不能自动升级为当前证据。GET 不写产物。

## 改动范围

- .super-dev/changes/ui-review-evidence-boundary/adoption.md
- .super-dev/changes/ui-review-evidence-boundary/change.yaml
- .super-dev/changes/ui-review-evidence-boundary/checklist.md
- .super-dev/changes/ui-review-evidence-boundary/ledger.json
- .super-dev/changes/ui-review-evidence-boundary/plan.md
- .super-dev/changes/ui-review-evidence-boundary/proposal.md
- .super-dev/changes/ui-review-evidence-boundary/specs/ui-review-evidence-boundary/spec.md
- .super-dev/changes/ui-review-evidence-boundary/tasks.md
- .super-dev/changes/harness-adoption-2026-11-26/adoption.md
- .super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md
- .super-dev/changes/workflow-reliability-regressions-2026-11-13/adoption.md
- .agents/skills/super-dev/SKILL.md
- .claude/skills/super-dev/SKILL.md
- plugins/super-dev-claude/skills/super-dev/SKILL.md
- plugins/super-dev-codex/skills/super-dev/SKILL.md
- pyproject.toml
- uv.lock
- super_dev/cli.py
- super_dev/cli_deploy_runtime_mixin.py
- super_dev/cli_pipeline_runtime_mixin.py
- super_dev/cli_release_quality_mixin.py
- super_dev/cli_workflow_runtime_mixin.py
- super_dev/creators/document_generator_content_mixin.py
- super_dev/creators/prompt_generator.py
- super_dev/framework_harness.py
- super_dev/host_runtime_probe.py
- super_dev/integrations/manager_content_mixin.py
- super_dev/proof_pack.py
- super_dev/release_readiness.py
- super_dev/reviewers/fresh_verification_evidence.py
- super_dev/reviewers/quality_gate.py
- super_dev/reviewers/quality_gate_evidence_mixin.py
- super_dev/reviewers/quality_gate_models.py
- super_dev/reviewers/ui_review.py
- super_dev/reviewers/ui_review_evidence.py
- super_dev/reviewers/ui_review_execution_mixin.py
- super_dev/reviewers/ui_review_models.py
- super_dev/reviewers/ui_review_output.py
- super_dev/templates/ui-review-evidence.md
- super_dev/ui_contract_governance.py
- tests/integration/test_cli.py
- tests/integration/test_web_api.py
- tests/support/ui_evidence_inputs.py
- tests/unit/test_cli_resume.py
- tests/unit/test_document_generator_enhanced.py
- tests/unit/test_host_runtime_probe.py
- tests/unit/test_quality_gate.py
- tests/unit/test_release_readiness.py
- tests/unit/test_release_readiness_enhanced.py
- tests/unit/test_ui_intelligence.py
- tests/unit/test_ui_review_evidence.py
- tests/unit/test_workflow_state.py
- tests/unit/test_workflow_reliability_regressions.py

## 验证与未验证

2026-11-29 DSH 公开代码组合：唯一模板文件的最终归属移交 `super-dev-dsh-desktop/adoption.md`，保留本项已确认的 UI 证据指导及其历史验证，不重复认领最终文件。仅整合既有模板方向，不撤销本项来源、确认权或验收边界。

### 2026-11-28 宿主隔离运行补验

宿主已在独立 Python 3.12 基础依赖环境安装包含正式生成器补修的 `33a5332` wheel（SHA-256 `a2333668d01d8e26d288ae72a2d5118522a11866cf4b482dd929de1b56f2247c`），未借根源码或 Pillow/pytest。五个真实 CLI 子进程均符合预期：帮助与非 UI 不适用返回 0，缺文档/质量证据/发布就绪返回 1；这些预期拒绝不是质量通过。

用宿主浏览器真实操作独立 FIELD NOTE 合成页面，取得桌面/移动端初始和保存态，以及明显覆盖说明、低对比的移动负例。五张原始 JPEG 与真实宿主图片输入块逐字节匹配，保留实际工具事件及本次结构化看图响应。导入结果：正常运行与视觉通过，负例运行通过但视觉失败；缺图片输入受阻，错误截图比例拒绝，篡改归一化结论不能逆转原始失败。返回图片的有效像素比例与浏览器 DPR 分开实录，不重编码图片或编造事件。详见 `output/branch-integration-2026-11-27/UI-RUNTIME-EVIDENCE.md` 及其原始记录链接。

这是本次确定性证据链的实际宿主运行，不是本仓库产品界面的质量批准，不替代用户预览确认，也不代表后续参考治理组合版本或主线已通过验收。原 DSH 状态、原参考工作树 39 文件和暂存记录均未因此更改。

### 2026-11-28 最终夹具迁移与分批覆盖

完整单元测试在 `test_release_readiness_fails_when_cross_platform_source_checks_fail` 发现旧夹具修改契约后没有重新绑定确认，因而在取得输入时就被正确拒绝，未到达要测试的源码失败分支。仅在该合成夹具中调用原文档确认 API，不改生产拒绝条件，保留源码结果失败的原断言。后半批再暴露文档绑定集合少计 UI 契约的旧预期，其测试归原工作流可靠性记录认领。两处修正与完整 UI 证据边界共77项通过。

生产源码与配置保持 `6b6839a`，仅上述两份测试夹具改变；用日志摘要、对应 Git 差异摘要、原始 JUnit 与完整目标运行的精确通过数量核对输入和终态。当前 `tests/` 精确收集3872个唯一用例，分批合并并按实际复跑替代旧失败后为3865通过、7跳过、0失败、0遗漏、0额外节点。`final-test-coverage.json` 保留每个节点的来源与历史，不冒充单次 pytest 全绿。集成/端到端/扩展整组为584通过、2跳过；8个因 Git 可执行文件布局误跳过的隔离脚本测试，仅调整测试进程 PATH 后全部实际通过，没有调用真实发布工具。最终7项跳过为2项既有混合宿主约定、4项 Windows 符号链接权限限制、1项 POSIX 信号语义，不是新增 skip。

完整运行日志位于 `final-unit-02`、`remaining-unit-01`、`final-integration-e2e-02`、`final-fixture-greens-01`、`final-release-script-tests-01`；当前清单来自 `full-collection-02`。该测试结论不覆盖尚未解决的 Hook 来源信任问题，也不把63.1/90的维护快照质量失败改成通过；主线仍未合并，DSH 状态未推进。

### 2026-11-28 全目录类型补修

宿主运行完整 `mypy super_dev`（不是限定模块或忽略导入）发现 `cli_pipeline_runtime_mixin.py` 同一函数先将 `status` 用作 `EvidenceStatus`，后作为发布演练显示字符串。仅将前端运行证据的局部变量命名为 `runtime_status`，不改变状态值、流程分支、确认门或阈值。保留失败日志 `final-mypy-01`；`final-mypy-02` 对247个生产模块通过。首轮全量测试在补修前主动中断并保留记录，不能据其中进度宣称全仓通过。

### 2026-11-28 参考治理修复交叉归属

在根集成基线 `33a5332` 之后的明确派发参考修复中，本项继续唯一认领 `reviewers/quality_gate.py` 与 `cli_release_quality_mixin.py` 的最终文件：U08 使 validation_rules 的 critical 失败进入不可被分数抵消的失败集合；机械清扫 CLI 的 high 只告警；U09 CLI 消费 fallback_full。三份 UI 独立结果、runtime_targets 正式生成、确认范围和项目质量阈值全部保留，没有修改这些 UI 证据契约。

`web/api.py` 最终归 LocalHarness 记录：本项此前的 UI 三结果读取、历史摘要/截图边界仍保留，原历史变更和上文说明不是撤销；本轮新改动为 U01/U15 私有 GET 鉴权、有界批注，以及 C02/C04 当前未决状态显示。为避免最终文件多头认领，从本项范围表移除此文件，交叉引用 `harness-adoption-2026-11-26/adoption.md`。

验证复用 `ref-fix-affected-green-02`（309通过/1未选中）内完整 `test_ui_review_evidence.py`，其中旧 Screen Recipes 兼容 C08、无源码用途一致性 U16 均通过；新增 U08 三分档及 U09 全扫反例见 `test_harness_integration_regressions.py`。真实浏览器、全仓及发行验收由宿主继续，本记录不授权提交或合并。

### 2026-11-28 根集成工作树限定修复

基线为 `ocx/branch-integration-2026-11-27` 的 `0d59362`，待合流 UI 提交为 `3748ba2`；`main` 保持 `26b0cb6`。本轮先逐段解决 7 文件冲突并仅对这些冲突文件执行 `git add` 标记解决；保留确认门、身份/损坏状态拒绝、未决事项、项目阈值及 `4129bae` 的前端范围并集规则。没有提交、完成合并、推送、移动主线或修改 DSH 主流程状态。

所有新增运行/视觉记录都是明确标注的合成回归输入；下列通过只说明确定性检查和消费者行为，不是真实浏览器、真实视觉服务或实体设备验收。

| 审查项 | 本轮落点与修复 | 回归依据 |
| --- | --- | --- |
| UI-01 | `super_dev/reviewers/ui_review_evidence.py` 从原响应读取结构化观察；汇总不能逆转失败或补齐缺维度；无结构对应则受阻，不匹配 PASS/FAIL 自由文本关键词 | `test_raw_visual_response_cannot_be_overridden` 三反例及原正常正例 |
| UI-02 | `ui_review.py` 冻结规则实际读取字节；`source_result` 保留逐文件 `input_sha256`，保存/读取均核对，不在发布时替旧结论换新摘要 | `test_source_publication_rejects_changed_scanned_bytes`、`test_source_scanner_freezes_its_actual_reads` |
| UI-03 | `workflow_guard.py` 对需要 UI 的项目将契约纳入既有文档确认摘要；删页面/状态使原确认失效，非 UI 仍不依赖 UI 产物 | `test_confirmed_ui_matrix_cannot_shrink`；非 UI freshness 原回归 |
| UI-04 | `ui_review.py` 将根 `preview.html`、`index.html` 与目录源码一并实际扫描 | `test_root_preview_runs_the_same_source_rules` 三路径 |
| UI-05 | `ui_review_models.py` 与 `proof_pack.py` 共享必检集合，补冻结决策及 token 使用，已知必检失败先于未扫描范围；未把全部启发观察升级为门禁 | `test_source_mandatory_failures_precede_incomplete` 六参数及实际冻结标记扫描 |
| UI-06 | `workflow_state.py` 复用三结果/质量依赖与当前质量身份；单独更新源码、视觉或原始响应使旧质量完成结论失效 | `test_current_ui_failure_invalidates_completed_quality`，覆盖标准/SEEAI |
| UI-07 | `orchestrator/experts.py` 保留完整报告，`engine.py` 在 QA 产物边界调用 `write_ui_review_artifacts`，不从字典摘要重造源码结果 | `test_qa_publishes_independent_source_result`，落盘后通过 API/就绪/证据包读取三结果 |
| UI-08 | `ui_review_evidence.py` 按原确认绑定的 `verification_handoff.runtime_targets` 核对设备/视口；截图尺寸核对设备缩放、全页内容尺寸，不硬编码通用移动宽度线 | 错标签反例、DPR/全页正例 |
| UI-09 | `ui_review_evidence.py` 检查 PNG 必需块、CRC、受限解压与扫描行长度；JPEG 检查头/表/扫描段/结束及尺寸。不做审美打分、不引入 Pillow | 缺块/截断/CRC 反例，固定合法 PNG 及系统编码器生成的合成 JPEG |
| UI-10 | `ui_review_evidence.py` 在资源/截图覆盖检查之前保留实际失败步骤 | `test_connection_refused_is_failure_even_without_resources` |
| UI-11 | `ui_review_evidence.py` 接受 TSX/Vue 等源码及 `.next/static` 受控构建路径；保留越界、隐藏配置、依赖目录和敏感扩展拒绝 | `test_supported_framework_runtime_assets`、`test_runtime_assets_keep_private_and_project_boundaries` |
| UI-12 | `ui_review_evidence.py` 根据已确认运行目标区分浏览器、桌面、原生、小程序生产者与定位方案，不强制 HTTP 双端，也不把能力/范围缺口改成不适用 | `test_confirmed_platform_scope_is_not_forced_into_http_dual_device` 四平台合成对照，原非 UI 对照 |
| UI-13 | `ui_review_execution_mixin.py` 扫描全部收集到的源码并绑定全部输入；移除前 80 截断，不让部分输入代表全项目 | 80/81/125 文件及排序尾部违规回归 |
| UI-14 | `ui_review_evidence.py` 区分可为空的源码字节与必须非空的原始运行/响应证据 | 空 CSS、缺失文件、空 JSON 三类对照 |
| UI-15 | `ui_review_output.py` 绑定汇总到三结果/依赖和 Markdown 摘要；`ui_review_evidence.py`、`web/api.py`、`proof_pack.py` 只将匹配汇总暴露为当前链接，旧文件标为历史，GET 不补写 | `test_stale_ui_summary_link_is_history_and_get_remains_read_only` 含当前链接正例和完整文件快照 |
| C08 | `ui_review_execution_mixin.py` 兼容 `Screen Recipes（页面配方冻结）` 原冻结标记 | `test_legacy_screen_recipe_freeze_marker_remains_supported` |
| U16 | `ui_review.py` 无源码时用途一致性保留未检查值，不输出一致性优点；合流后统一一个 `review` 入口，保留 LocalHarness 检查与三结果 | `test_surface_intent_without_source_is_unverified` |

记录格式的兼容边界：旧源码结果没有扫描字节清单、旧视觉响应没有结构化观察对应、旧契约没有明确运行目标，均不会自动升级为当前通过。宿主补证时应在既有确认门确认范围后真实重扫/重跑/看图，不允许照搬合成测试记录。新增运行目标字段复用现有契约和确认门，没有新状态机、审批阶段、模型端点或服务。规则适用性按本地治理知识的正反例/证据保真要求核对，知识库未修改。

本轮日志目录统一为 `output/branch-integration-2026-11-27/`。解释器为根 `.venv/Scripts/python.exe`（3.13.12），命令通过既有 `run_check.py` 在隔离 HOME/USERPROFILE 环境执行；每个 label 唯一，保留 `output.log` 与 `result.json`。主要命令均为 `python run_check.py --project <根目录> --label <目录名> -- <绝对解释器> -m pytest <节点> -q --timeout=90`，完整参数保留在各 `result.json`。

- 真实红测：`ui-fix-red-boundaries-01` 为 27 失败/30 通过；`ui-fix-red-consumers-01` 为 2 失败；`ui-fix-red-scope-links-01` 为 5 失败。这些分别覆盖上述原缺陷，不将缺陷的错误通过算测试通过。
- 首轮修复定向组 `ui-fix-green-boundaries-01` 为 64 通过。相邻回归 `ui-fix-targeted-regressions-02` 暴露 6 失败/241 通过：5 项旧运行布尔夹具按正式证据迁移；1 项是本轮绑定误影响非 UI，已修正为仅绑定适用 UI 契约，并保留原断言。对应复测 `ui-fix-adjacent-failures-03` 为 9 通过。
- 原审查的 5 个失败节点：`ui-fix-five-regressions-01` 为 4 通过/1 失败；CLI 夹具新增实际源码后仍缺合规产物，补实际合规检查后 `ui-fix-five-regressions-02` 为 5 通过（约 149 秒）。保留发布通过、分数、证据包完整性及只读断言，没有降低阈值、删除断言或新增跳过。
- 补充输入组初次 `ui-fix-additional-inputs-01` 为 12 通过/1 失败，失败是本轮抄录合成 JPEG 常量多写字节；按本地系统编码器的原始字节修正，不放宽校验器，对应复测已通过。JPEG 校验是结构/完整性检查，不声称完成全部熵解码或视觉质量判断。
- 额外消费者组 `ui-fix-consumers-extra-01` 为 9 通过/5 失败，原因是两个源码夹具在改契约后未重绑确认、三个就绪夹具未声明视口。补齐最终输入和原门确认后，`ui-fix-consumers-extra-02` 为 14 通过/127 未选中；没有更改生产拒绝条件。
- 机械检查：`ui-fix-ruff-final-02` 全生产及所列测试通过；`ui-fix-black-final-02` 255 文件通过；`ui-fix-types-final-02` 11 个关键模块通过（使用 `--follow-imports=silent`，配置有未使用 override 提示）；仓库模板同步和只读复核分别为 `ui-fix-skill-sync-01`、`ui-fix-skill-check-final-02`，均通过，仅四个仓库副本，无全局安装。
- 贡献范围首次 `ui-fix-policy-main-01` 如实失败于 13 处重复认领；按最终文件归属交叉引用并保留历史后，`ui-fix-policy-main-02` 通过。未删除历史正文或改检查器掩盖问题。
- 离线构建：`ui-fix-build-final-02` 执行 `python -m build --no-isolation --outdir output/branch-integration-2026-11-27/ui-fix-dist` 通过，未联网安装依赖或上传。`ui-fix-wheel-consistency-01` 逐字节比对 292 个包内文件，零差异，元数据无 Pillow 依赖；wheel SHA-256 为 `d4e2428b1bd0e8d93156edc9de3a90f6b6c268cdd86d2f9e5ee9297f5b3587d7`。`ui-fix-no-pillow-import-01` 禁止 PIL 导入后六类入口均能加载。

- 最终扩展组 `ui-fix-targeted-final-03` 为 **288 通过**（约 246 秒），包含源码/输入/状态/确认门、宿主恢复、CLI resume 及两种 API 前缀的原预览范围保护；无跳过，仅保留 Starlette TestClient 的既有弃用提示。贡献检查器自身回归 `ui-fix-contribution-tests-01` 为 **31 通过**。这些与历史 UI 工作树恰同为 288 的结果是不同运行，不能混用。
- 收尾另补两个相邻取证回归：`ui-fix-screenshot-fixture-red-01` 复现 HTTP 下载测试还在比较旧 1×1 PNG，迁移为逐字节比较本次已绑定桌面截图，保留只读与代码变化后 404 断言；`ui-fix-native-image-read-red-01` 复现 3 个仅移动端平台没有可见截图（1 个桌面对照通过），API 读取现优先桌面、没有桌面时选已验证范围中的首张截图，不虚构桌面范围。二者属于 UI-08/12/15 的同一边界。
- 最后一次生产补充后的 Ruff（`ui-fix-last-edit-lint-03`）、11 模块类型检查（`ui-fix-types-final-03`）及最后三文件 Black（`ui-fix-last-edit-black-03`）均通过；贡献范围相对 `main` 和 `HEAD` 的最终检查（`ui-fix-policy-final-main-03`、`ui-fix-policy-final-head-01`）也均通过。
- 最终制品已由 `ui-fix-build-final-03` 重新离线构建；`ui-fix-wheel-consistency-final-02` 再次比对 292 个包内文件，零差异，无 Pillow 依赖。当前 wheel SHA-256 为 `0b04cd7b9f5a7ec0ea68960a76fdfc14bf483a4fe3f52ae21ea69a8e9fb16665`，取代上面的中间构建。最终入口复验 `ui-fix-final-entrypoints-03` 为 **12 通过**（约 139 秒），包括原 5 个失败节点、HTTP 摘要/截图下载、四个平台范围与截图读取、旧汇总历史链接及 QA 写入后的共享消费；保留所有原通过条件和只读/失效断言。
- 交回状态核对：7 处未合并冲突已清零，`HEAD=0d59362`、`main=26b0cb6`、`MERGE_HEAD=3748ba2` 未移动；已暂存合流内容与本轮未暂存修改并存，宿主须核对完整工作树差异后自行决定最终暂存/提交。原有未跟踪 `.claude/launch.json`、`.claude/worktrees/` 未清理。两类 `git diff --check` 均无输出。本轮不声明项目级质量门禁或正式发布就绪已通过。

本轮未执行 44 分钟整组或全仓全量，没有启动服务器、真实浏览器/视觉调用或实体原生应用；这些由宿主最终执行。未覆盖原生多端混合分发、所有图片编码变体、链接/连接点的跨平台实机矩阵，也未重新做基础 wheel 干净安装。合成回归与结构检查不替代这些验收；参考审查其余 25 项不在本阶段处理。

### 2026-11-28 正式文档生成链衔接补充

宿主限定核查发现：此前 `UIReviewEvidence` 已要求 `verification_handoff.runtime_targets`，但 `DocumentGenerator.generate_ui_contract()` 的正式链未生成该字段，手工补字段的合成夹具未覆盖这个断点。本次只补生成入口及其同源文档，不改验收器拒绝条件、不扩展主流程、不修改任何已有确认文档或项目状态；上文按用户原话记录的授权来源保持不变。

- `super_dev/creators/document_generator_content_mixin.py` 在既有 `_build_verification_handoff` 中产出运行目标，复用 `normalize_frontend` 的框架别名和当前证据协议的生产者/定位方案；浏览器、桌面、小程序和原生应用分别生成适用范围。显式 `frontend: none` 产生空列表，其他项目不会因字段缺失被改成不适用。
- 视口采用原协议的 375/768/1440 宽度、移动测试模板的 375×812、桌面模板的 1440×960。768 宽度的中间布局采样暂复用 960 高度，明确是待确认建议，不虚称已有平板设备规范或用户批准。桌面和移动限定项目不会被强制加入其他设备。
- `super_dev/creators/document_ui_content_mixin.py` 从同一个交接构建器渲染运行目标表，逐项显示设备、尺寸、生产者和定位方案，明确需通过原文档确认门后才成为验收范围。该文件最终归属仍保留在上游方法工作项，那里交叉记录本次增量，避免重复认领。没有迁移或回填既有已确认契约。
- `tests/unit/test_document_generator_enhanced.py` 使用真实 PRD/架构/UIUX/契约生成器、原文档确认 API 和工作项绑定，再调用 `capture_binding()` 与矩阵读取；没有手工注入目标字段。确认回执和研究输入明确属于合成测试，不是用户确认或真实浏览器证据。8 种平台/框架组合检查每个页面×设备×关键状态、默认尺寸与文档逐行一致性；另保留旧契约缺字段受阻且全文件快照不变、显式无前端不虚构设备的对照。
- 实测红测 `ui-fix-generator-scope-red-01` 为 **9 失败、1 通过、72 未选中**：8 组正式生成产物在矩阵读取时缺字段，显式无前端生成也未声明字段；旧范围缺失拒绝对照通过。补齐后 `ui-fix-generator-scope-green-01` 为 **82 通过**（整个生成器测试文件）；`ui-fix-generator-evidence-regressions-01` 为 **74 通过**，包括原 UI-15 当前/历史链接与 GET 不补写回归，未修改该实现。
- 必要静态检查 `ui-fix-generator-lint-01` 通过；`ui-fix-generator-types-01` 对生成器、两个内容模块及共享证据读取器共 4 模块通过（`--follow-imports=silent`，保留既有未使用配置段提示）。新增内容未涉及 Skill 模板或仓库技能副本，不执行全局安装。

- 最终格式检查 `ui-fix-generator-black-01` 为 3 文件通过；贡献范围相对 `main` 和 `HEAD` 的 `ui-fix-generator-policy-main-01`、`ui-fix-generator-policy-head-01` 均通过。两类 `git diff --check` 无输出，未合并冲突为 0；`HEAD=0d59362`、`main=26b0cb6`、`MERGE_HEAD=3748ba2` 保持原值，没有新增暂存、提交或完成合并。
- `ui-fix-generator-build-01` 在原 `ui-fix-dist` 目录离线重建 wheel 和源码包，通过；`ui-fix-generator-wheel-consistency-01` 核对所有 292 个包内文件与当前源码逐字节一致，无缺失文件、无差异、无 Pillow 依赖。最新 wheel SHA-256 为 `a2333668d01d8e26d288ae72a2d5118522a11866cf4b482dd929de1b56f2247c`，取代本记录上文追加修复前的构建摘要。完整命令、退出码和原始日志仍在同名验证目录的 `result.json` 与 `output.log`。

本补充不代表运行目标已获用户批准，也不代表真实原生/浏览器验收。没有再次运行全仓审查或原 44 分钟整组，没有调用 Skill、子代理或另一个工作流；没有重做干净环境安装，也没有写已确认项目或 DSH 主流程状态。原 UI-01～15 修复保持。

### 以下为原 UI 工作树历史，不作为本轮通过证据

修复前 `output/ui-clean-2026-11-27-g28y8es4/REPORT.md` 复现三类命令因 `No module named 'PIL'` 中断。最终 wheel 在 Windows x64、CPython 3.12.12 隔离环境基础安装：37 个包，依赖检查通过，无 Pillow/PIL/pytest，五次实际命令均正常出具适用状态。最终 wheel 与工作树 26 个变更打包文件逐字节一致；详见 `output/ui-clean-verified/results.json`。同一个已安装包校验了真实宿主原图与看图记录：正常样例 4 张图，浏览器和视觉均通过；移动端遮挡样例浏览器通过但视觉失败，定位 3 项；在导入当前视觉记录前两者均受阻。详见 `output/ui-clean-verified/native-receipt-results.json`。

最终四组目标回归共 288 项通过：证据与工作流 107 项、Web/CLI 9 项、证据包与发布校验 76 项、质量门禁与发布就绪 96 项。未运行全仓测试。这些回归不替代项目级质量门禁或正式完成前验证证据。用最终已安装 CLI 在任务结账后复验，Spec 任务完成度通过，但项目级门禁仍为 73.2/100（阈值 90，失败（`FAIL`））；缺当前代码版本的正式完成前验证证据，没有放行合并或发布。日志和逐条验收对应见 `output/ui-review-evidence-boundary-delivery.md`。外部视觉工具分支只用合成事件验证，不算真实服务接通；没有测试实体手机、其他宿主和其他平台的干净安装。

## 决定与回退

在独立工作树限定本批改动。确认文档字节保持原状，未改 DSH 目录、用户全局工具或配置。回退只撤销本批文件差异，保留原始截图、响应摘录、历史报告及无关变更；恢复旧报告不等于获得当前视觉验收。没有提交、推送、发布或部署。
