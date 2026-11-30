# 上游前沿工程方法论吸收立项记录 (2026-11-24)

- **Change 标识**：`upstream-method-absorption-2026-11-24`
- **关联来源**：
  - [`REF-005 (Matt Pocock Skills)`](../../../docs/references/reader_wiki/REF-005-matt-pocock-skills.md)：`abeeaf9`（基线 `3cca18b`）
  - [`REF-003 (BMAD Method)`](../../../docs/references/reader_wiki/REF-003-bmad.md)：`e435a22`（基线 `94b6727`）
- **立项日期**：2026-11-24（2026-11-25 契约深化与缺陷修复）
- **当前分支**：`mixyoung/reference-updates`
- **执行责任人**：`mixyoung` / AI Assistant

---

## 问题与现有覆盖

本批对应用户在完成参考源周期性巡检后下达的方法论吸收与后续质量/工作流修复请求，工作项为 `upstream-method-absorption-2026-11-24`。

1. **现有覆盖**：
   - 本项目已吸收 BMAD 的 Forge Idea 需求反证思想（`REF-003/A1`）；
   - 已吸收 Matt Pocock 的按需引用与自动化复盘脚本化（`REF-005/A1`）；
   - 已吸收 oil-tone 的读者信息顺序与自然准确表达（`REF-014/A1`，其对 `knowledge/product/product-discovery-and-prd-deep-dive.md` 的改动归属保留在 `oil-tone-adoption-2026-11-22/adoption.md`）。
2. **实际工程缺口**：
   - **架构设计缺乏方案比对**：模型在架构设计时倾向于直接给出第一直觉方案，缺乏方案 A 与方案 B 的四维权衡对比与放弃理由（对应 `DESIGN-IT-TWICE`）；
   - **业务术语缺乏统一规范**：PM、架构师与前后端在长会话中容易出现名词漂移或歧义（对应 `GLOSSARY` 领域词汇表）；
   - **代码审查与提示契约脱节**：`KnowledgePusher` 摘要截断（300/120 字符）导致仅靠文档末尾段落难以稳定进入真实任务，必须写入生成器、评审器与专家画像契约；
   - **测试反作弊探针误报与巡检工作流断链**：初版 `TestIntegrityChecker` 误报字符串夹具、条件 `skipif`、嵌套辅助函数与校验 helper；`.github/workflows/reference-watch.yml` 使用 `env.has_actionable` 而非 `steps.checker.outputs.has_actionable` 导致报警条件不生效。

---

## 来源与适用条件

1. **Matt Pocock Skills (REF-005)**：
   - 关注 `skills/engineering/codebase-design/DESIGN-IT-TWICE.md` 与 `skills/engineering/domain-modeling/GLOSSARY-FORMAT.md`。
2. **BMAD Method (REF-003)**：
   - 关注 `PR #2861` 的多视角审查与严格度分级思想。
3. **适用范围**：
   - 适用于架构文档/ADR 生成、PRD 词汇表建模、Code Review 指南与 AI 提示词收尾自审、测试完整性检查以及参考源巡检脚本/工作流。
4. **不适用反例**：
   - 修改单行注释、纯拼写修正或常规配置微调时，严禁强行触发双方案比对或深度渗透审查；合法平台/环境条件跳过不判作测试作弊。

---

## 取舍与核心影响

### ✅ 择优吸收与修复项
1. **契约层落地**：将双方案比对、领域词汇表（唯一术语/禁止别名/概念边界）、多视角审查与三档严格度直接写入 `super_dev/creators/`、`super_dev/reviewers/code_review.py`、`super_dev/orchestrator/experts.py` 与 `super_dev/experts/`。
2. **反作弊探针精确化**：`TestIntegrityChecker` 改用 `tokenize` 识别真实注释、区分无条件逃避跳过与条件环境跳过、仅检查顶层及测试类方法、识别 Mock/校验 helper，并将仅有业务调用的冒烟用例降级为提示（`warning`）而非硬阻断。
3. **巡检工作流与范围账本对齐**：修复 `.github/workflows/reference-watch.yml` 的 `steps.checker.outputs.has_actionable` 条件判断与 `scripts/check_reference_updates.py` 的版本正则/纯文件名报告路径问题。
   - 注：`knowledge/product/product-discovery-and-prd-deep-dive.md` 在本分支已由 `oil-tone-adoption-2026-11-22/adoption.md` 声明主要归属，本批在其上的词汇表追加与 2026-11-25 方案 2 未决事项归口措辞对齐不另行重复认领；同时在 [ADR-REF-X01](../../../docs/references/decisions/ADR-REF-X01-upstream-soft-content-boundaries.md) 与 [扩展平台方案](../../../docs/SUPER_DEV_EXTENSION_PLATFORM_PLAN.md) 同步增补了独立账本边界注记。
4. **旧版残留清理与测试环境对齐**：清退 `.claude/skills/super-dev/` 下的 63 个历史 v1 存档文件（保留规范入口 `.claude/skills/super-dev/SKILL.md`）及 3 处已于 `2.4.0` 废止的 `super-dev-core` 仓库残留存根（`.cline/skills/super-dev-core/SKILL.md`、`.github/skills/super-dev-core/SKILL.md`、`.kilocode/skills/super-dev-core/SKILL.md`）；修复 `scripts/check_delivery_ready.py` 根路径与 `tests/conftest.py`、`tests/e2e/test_full_flow.py`、`tests/unit/test_release_script_routing.py`、`tests/unit/test_upstream_method_absorption.py` 的环境隔离及 CWD ADR 写入问题。

### 🛑 拒绝与架构边界调整
1. **坚决不引入外部多智能体调度状态机或外部技能整包安装**，保持 Super Dev 原生流水线。
2. **明确采用独立未决事项账本方案并实现全链路闭环硬门禁（2026-11-25 用户拍板）**：经对比 `v2.5.0`“不建第二册”原边界后，正式采用独立 `.super-dev/parking-lot.json`（`ParkingLotRegister` + `super-dev parking` CLI + `/api/parking-lot` Web API + `StateStore`/`SessionBrief` 双向同步），以保持核心 PRD/架构文档纯净、防止反复打补丁稀释模型注意力；同时完成三层闭环封堵：`resolve` 强制校验 `resolution_notes`、文档扩展名、真实存在的 `#anchor` 标题与登记后核心文档内容实改摘要（`source_doc_digests` / `resolved_target_digest`），反向扫描 `output/*-prd.md` / `*-architecture.md` 是否残留未入账的 `TBD`/`[待定]`/暂缓补丁（`scan_core_docs_for_untracked_deferrals`），并将 `summarize_parking_lot` 接入 `workflow_guard`、`host_workflow_context`、`workflow_state`、`QualityGateChecker`、`quality_evidence_dependency_paths`、`ReleaseReadinessEvaluator._check_delivery_closure()` 与 `DeliveryPackager.package()` 全链路拦截。

---

## 改动范围

- .claude/CLAUDE.md
- .claude/agents/super-dev.md
- .claude/commands/super-dev.md
- .claude/skills/super-dev/creators/__init__.py
- .claude/skills/super-dev/creators/creator.py
- .claude/skills/super-dev/creators/document_generator.py
- .claude/skills/super-dev/creators/prompt_generator.py
- .claude/skills/super-dev/creators/spec_builder.py
- .claude/skills/super-dev/discovery/INTAKE.md
- .claude/skills/super-dev/experts/ARCHITECT.md
- .claude/skills/super-dev/experts/CODE.md
- .claude/skills/super-dev/experts/DBA.md
- .claude/skills/super-dev/experts/DEVOPS.md
- .claude/skills/super-dev/experts/PM.md
- .claude/skills/super-dev/experts/QA.md
- .claude/skills/super-dev/experts/RCA.md
- .claude/skills/super-dev/experts/SECURITY.md
- .claude/skills/super-dev/experts/TEMPLATE.md
- .claude/skills/super-dev/experts/UI.md
- .claude/skills/super-dev/experts/UX.md
- .claude/skills/super-dev/knowledge/compliance/mlps.md
- .claude/skills/super-dev/knowledge/compliance/pipl.md
- .claude/skills/super-dev/knowledge/components/arch/base.md
- .claude/skills/super-dev/knowledge/components/prd/base.md
- .claude/skills/super-dev/knowledge/components/prd/mobile.md
- .claude/skills/super-dev/knowledge/components/prd/web.md
- .claude/skills/super-dev/knowledge/components/prd/wechat.md
- .claude/skills/super-dev/knowledge/components/prototype/base.html
- .claude/skills/super-dev/knowledge/domains/ecommerce.md
- .claude/skills/super-dev/knowledge/domains/education.md
- .claude/skills/super-dev/knowledge/domains/fintech.md
- .claude/skills/super-dev/knowledge/domains/iot.md
- .claude/skills/super-dev/knowledge/domains/medical.md
- .claude/skills/super-dev/knowledge/domains/social.md
- .claude/skills/super-dev/knowledge/handover/deployment.md
- .claude/skills/super-dev/knowledge/handover/user_manual.md
- .claude/skills/super-dev/knowledge/platforms/desktop.md
- .claude/skills/super-dev/knowledge/platforms/mobile.md
- .claude/skills/super-dev/knowledge/platforms/web.md
- .claude/skills/super-dev/knowledge/platforms/wechat.md
- .claude/skills/super-dev/quality/CHECKLIST.md
- .claude/skills/super-dev/quality/MULTI_ROUND.md
- .claude/skills/super-dev/research/PROTOCOL.md
- .claude/skills/super-dev/scripts/auto_quality_check.py
- .claude/skills/super-dev/scripts/clone_dna.py
- .claude/skills/super-dev/scripts/competitor_analysis.py
- .claude/skills/super-dev/scripts/domain_research.py
- .claude/skills/super-dev/scripts/generate_ci_cd.py
- .claude/skills/super-dev/scripts/generate_doc.py
- .claude/skills/super-dev/scripts/generate_dockerfile.py
- .claude/skills/super-dev/scripts/generate_preview.py
- .claude/skills/super-dev/scripts/hire_expert.py
- .claude/skills/super-dev/scripts/init_project.py
- .claude/skills/super-dev/scripts/market_research.py
- .claude/skills/super-dev/scripts/quality_check.py
- .claude/skills/super-dev/scripts/requirements.txt
- .claude/skills/super-dev/scripts/research_orchestrator.py
- .claude/skills/super-dev/scripts/template_engine.py
- .claude/skills/super-dev/scripts/test_workflow.py
- .claude/skills/super-dev/scripts/utils.py
- .claude/skills/super-dev/specs/__init__.py
- .claude/skills/super-dev/specs/generator.py
- .claude/skills/super-dev/specs/manager.py
- .claude/skills/super-dev/specs/models.py
- .claude/skills/super-dev/wisdom/PATTERNS.md
- .claude/skills/super-dev/wisdom/PITFALLS.md
- .cline/skills/super-dev-core/SKILL.md
- .clinerules/super-dev.md
- .codex/AGENTS.md
- .cursor/rules/super-dev.mdc
- .github/skills/super-dev-core/SKILL.md
- .github/workflows/reference-watch.yml
- .junie/AGENTS.md
- .kilocode/rules/super-dev.md
- .kilocode/skills/super-dev-core/SKILL.md
- .openclaw/commands/super-dev.md
- .openclaw/rules/super-dev.md
- .roo/commands/super-dev.md
- .roo/rules/super-dev.md
- .super-dev/COMMAND_ROUTING.md
- AGENTS.md
- CLAUDE.md
- docs/UPSTREAM_SOFT_CONTENT_ADOPTION.md
- scripts/check_delivery_ready.py
- scripts/check_reference_updates.py
- knowledge/architecture/adr-template-and-examples.md
- knowledge/backend/01-standards/nestjs-complete.md
- knowledge/development/04-antipatterns/code-smell-antipatterns.md
- knowledge/development/code-review-quality-complete.md
- super_dev/creators/adr_generator.py
- super_dev/creators/document_architecture_content_mixin.py
- super_dev/creators/document_delivery_content_mixin.py
- super_dev/creators/document_product_content_mixin.py
- super_dev/creators/document_ui_content_mixin.py
- super_dev/creators/frontend_builder.py
- super_dev/experts/builtin/ARCHITECT.md
- super_dev/experts/builtin/CODE.md
- super_dev/experts/builtin/PM.md
- super_dev/experts/builtin/QA.md
- super_dev/experts/toolkit.py
- super_dev/orchestrator/experts.py
- super_dev/reviewers/code_review.py
- super_dev/reviewers/test_integrity.py
- super_dev/deployers/delivery.py
- super_dev/enforcement/pre_code_gate.py
- super_dev/host_workflow_context.py
- super_dev/integrations/manager_content_mixin.py
- super_dev/parking_lot.py
- super_dev/release_readiness.py
- super_dev/state_store.py
- super_dev/cli.py
- super_dev/cli_parser_mixin.py
- super_dev/cli_spec_mixin.py
- README.md
- README_EN.md
- docs/assets/super-dev-logo.png
- docs/REFERENCE_SOURCES.md
- docs/REFERENCE_UPDATES.md
- docs/SUPER_DEV_EXTENSION_PLATFORM_PLAN.md
- docs/references/decisions/ADR-REF-X01-upstream-soft-content-boundaries.md
- tests/conftest.py
- tests/e2e/test_full_flow.py
- tests/unit/test_check_reference_updates.py
- tests/unit/test_upstream_method_absorption.py
- tests/unit/test_parking_lot.py
- tests/unit/test_reference_integration_regressions.py
- tests/unit/test_release_script_routing.py
- tests/unit/test_test_integrity.py
- tests/unit/test_find_available_port.py
- tests/unit/test_frontend_builder_enhanced.py
- tests/unit/test_requirement_parser.py
- .super-dev/changes/upstream-method-absorption-2026-11-24/adoption.md

## 验证与未验证

2026-11-29 DSH限定续工：`super_dev/specs/generator.py` 最终组合文件移交同工作项 `super-dev-dsh-desktop/adoption.md` 唯一登记。这里的既有模板/方法贡献、来源和历史验证保留；DSH只增量接入已确认文档的实际需求与场景渲染，没有删改本批原接口或采用新的全局流程。

### 2026-11-28 宿主全仓扫描补修

原整仓扫描未通过的缺口继续处理，而非删掉测试。`root.rglob('*')` 先遍历整棵目录再排除，导致既有虚拟环境与嵌套工作树仍被完整枚举；改为 `os.walk` 在进入子目录前剪枝，保留原测试命名识别。首个探针只补丁 os.scandir，受 pathlib 导入时绑定影响没有观测到真实遍历，其通过不作红测依据；补充 Path.rglob 产出跟踪并断言确有观测后，`final-scan-pruning-red-02` 正确失败。

完成剪枝后，原仓库测试在19秒内跑完并真实报告812个文件中的22个违规，暴露生成的历史负例副本被当成当前源码。新增正反例 `final-artifact-scope-red-01` 复现该范围错误；将 `output` 与既有 `source_inventory.py`、机械清扫等生产检查器的生成产物排除保持一致，不删除负例、不中止对 `tests/` 中真实空测试的阻断。`final-test-integrity-02` 为66项通过，包含原完整仓库扫描节点及真实源码仍阻断、历史产物不替代源码的对照。新测试 `test_integration_acceptance_edges.py` 跨缓存与扫描边界，由 LocalHarness 记录唯一认领；本项继续认领扫描器最终文件。

### 2026-11-28 参考治理限定修复（保持未提交）

执行依据为本轮明确派发的 `fix-reference-spec.md` 和用户“各个分支判断价值后修、合并，必须运行再合”；基线 `33a5332`，唯一生产写入树为根集成分支。未重启 DSH 流程，不改原参考树、main、阈值或确认门。本批只认领下列 C 项；共享 `web/api.py`、`web/frontend/dist/index.html`、`session/brief.py` 最终归 LocalHarness 记录，`quality_gate.py` 和 `cli_release_quality_mixin.py` 最终归 UI 记录；此处的历史贡献和原提交依据全部保留。共享词法掩码 `reviewers/js_lexical.py` 由 LocalHarness 记录认领，同时服务 C05/C06，避免重复列入范围。

| 问题 | 本轮实现及同一反例的回归 |
| --- | --- |
| C01 | `parking_lot.py` 只允许当前明确身份的三份核心文档和绑定 change 的 decisions 文档；登记时保存允许目标基线，既有文件须实改，缺基线不放行；README/旧 Spec/其他工作项不得关闭。允许新建绑定决策文档。关闭说明须引用目标正文，不接受仅改无关文字。 |
| C02 | 不再用历史摘要替代当前字节；恢复基线、保留标题但移除定论均失败。不涉及定论的后续章节编辑仍通过；无效旧关闭不计入 resolved_count，Web 显示需复核且允许补写后重验。 |
| C03 | 明确字段/括号/冒号占位仍阻断，正文“TODO 列表”是产品术语，不再被单词匹配误拦。保留 `TBD（稍后补齐）` 反例。 |
| C04 | 现有控件使用 pending 状态、`leak.file` 位置；没有重设计页面。真实浏览器新增→回写→解除仍由宿主验收，本轮 TestClient/模板断言不能替代浏览器。 |
| C05/C06 | Python 按测试体作用域检查，忽略装饰器执行和未调用嵌套定义，单独 approx 不是断言；识别模块标记。字符串 skipif 按表达式而非字符串真值。JS/TS 词法区分字符串和注释、条件 skip 与空回调；发现范围包含 JSX/TSX。这是有界探针，不证明全部测试语义。 |
| C07 | scaffold 使用明确绑定 change 的 artifact_prefix，旧草稿不阻断当前任务，当前泄漏仍阻断；未绑定不按文件时间猜工作项。 |
| C08 | 不重复实现。复用 `test_legacy_screen_recipe_freeze_marker_remains_supported`，当前集成代码兼容旧冻结词。 |
| C09 | 手动输入进入环境变量，Bash 数组逐参数传递；source_id 白名单以当前跟踪的 REF-X01～014 为准。不触发远端 Actions。仍检出/推送 `mixyoung/reference-updates` 功能分支，分支删除后的生命周期问题未获改为直接推 main 的授权。 |

新增 C 回归在 `tests/unit/test_reference_integration_regressions.py`，已保存 `output/branch-integration-2026-11-27/ref-fix-g2-red`（9 失败/4 通过）、`ref-fix-g4-red`、`ref-fix-g5-s03-red` 的真实反例；首次两组合并绿测 `ref-fix-g12-green` 为 28 通过。全部新增组 `ref-fix-all-new-green` 为 86 通过，含隔离 Bash 参数桩实跑，不是 GitHub Actions 线上验收。

限定相邻回归 `ref-fix-affected-green-02` 为 309 通过/1 未选中。前次 `ref-fix-affected-baseline` 的全仓测试完整性遍历在 60 秒超时，日志保留；随后按限定任务范围不选择这个全仓扫描节点，没有新增 skip 或放宽断言。旧正例补上明确工作项、实际文档回写和当前正文引用；没有让旧的“口头确认+无关文档”重新通过。后续静态/构建结果与 LocalHarness 同轮记录交叉引用。原始命令、退出码和日志摘要均由每个目录的 `result.json`/`output.log` 留存。

2026-11-28 UI 集成归属调整：以下最终文件统一由 `ui-review-evidence-boundary/adoption.md` 认领，本批在这些文件上的历史方法/未决事项贡献不删除、不撤回；提交 `4289b66` 及之前差异仍是历史依据。转交文件：`.agents/skills/super-dev/SKILL.md`、`.claude/skills/super-dev/SKILL.md`、`plugins/super-dev-claude/skills/super-dev/SKILL.md`、`plugins/super-dev-codex/skills/super-dev/SKILL.md`、`super_dev/creators/prompt_generator.py`、`super_dev/reviewers/fresh_verification_evidence.py`、`super_dev/reviewers/quality_gate.py`、`super_dev/reviewers/quality_gate_evidence_mixin.py`、`super_dev/reviewers/ui_review_execution_mixin.py`、`super_dev/skills/skill_template.py`。本轮对 `super_dev/orchestrator/experts.py` 的追加贡献是保留 QA 的完整源码报告供共享写入器发布；该通用派发文件继续由本工作项认领，UI 回归证据见 UI 工作项记录。

2026-11-28 正式 UI 文档生成链补充：`super_dev/creators/document_ui_content_mixin.py` 继续由本项唯一认领，新增内容来自 `ui-review-evidence-boundary` 的限定缺口修复：将同源 `verification_handoff.runtime_targets` 渲染为待确认运行目标表，避免正式契约生成与 UIUX 说明脱节，不改已有已确认项目。实际生成→合成确认回执→绑定/矩阵的回归及视口默认值依据见该 UI 工作项的“正式文档生成链衔接补充”；历史未决事项内容与原验收标准保留。

2026-11-27 分支集成补充：用户要求逐支评估、修复并实际运行后合并。与 `workflow-reliability-regressions-2026-11-13` 合流时，共享的 `super_dev/workflow_guard.py` 和 `super_dev/workflow_state.py` 最终文件由该可靠性工作项统一认领，本表不重复登记；本批原有未决事项能力仍保留，历史差异可在 `4289b66` 及之前提交核对。冲突处理同时保留主状态/身份拒绝、文档完整性默认拒绝、同一项目锁内检查未决事项，以及原有基线和确认等待顺序，未以任一分支整文件覆盖另一分支。合流后的未决事项、确认、恢复及状态回归 165 项实际通过，Ruff 和两份冲突文件的 Black 通过；日志见 `output/branch-integration-2026-11-27/reference-workflow-combined/`。下列为分支原批次验证，不能替代最终组合版本的运行检查。

1. **验证环境**：Windows 11，本项目独立虚拟环境 `.venv`（`uv sync --python 3.13 --dev`，CPython 3.13.12，`super-dev==2.6.0` editable + 完整 dev 依赖含 `mypy==1.20.1`、`black==26.3.1`、`ruff==0.15.11`、`bandit==1.9.4`、`pytest==9.0.3`）。
2. **本轮已运行验证**：
   - `.venv\Scripts\python.exe scripts/check_contribution_policy.py --base 26b0cb6`（PR 分支基线）：通过；注：未提交工作区下对 `--base HEAD` 运行会提示 `knowledge/product/product-discovery-and-prd-deep-dive.md` 未列入本批范围记录（因该文件主归属保留在同分支 `oil-tone-adoption-2026-11-22/adoption.md`，两批不能在 `--base 26b0cb6` 下重复认领同一文件）；
   - `.venv\Scripts\python.exe scripts/sync_super_dev_skills.py`：确认 `SUPER_DEV_SKILLS_IN_SYNC=yes`；
   - `.venv\Scripts\python.exe -m ruff check .` 与 `black super_dev/ --check`：清理旧 v1 残留后全仓 `ruff` 与 `black` 格式校验全部通过；
   - `.venv\Scripts\python.exe scripts/check_type_gates.py --project-dir .` 与 `.venv\Scripts\python.exe -m mypy super_dev`：22 项核心发布门禁与全量 `mypy super_dev` 全部通过；
   - `.venv\Scripts\python.exe -m bandit -ll -r super_dev` 与 `TestIntegrityChecker.scan_project('.')`：安全扫描 0 问题，测试完整性 0 blocking；
   - `.venv\Scripts\python.exe scripts/check_delivery_ready.py --smoke`：离线 11 阶段交付链路 smoke 通过；
   - `.venv\Scripts\python.exe -m pytest tests/unit tests/integration tests/e2e tests/extensions`：完整开发模式下全仓四区测试运行通过。
3. **未验证事项**：
   - GitHub Actions 线上实际运行（`reference-watch.yml` 的 `schedule` 需合入默认分支后由 GitHub 定时触发）；
   - Web 前端 `super_dev/web/frontend/dist/index.html` 已通过 `node --check` 语法与 `TestClient` API/HTML 返回校验，未在本机真实浏览器窗口做手工点击实测。

---

## 决定与回退

2026-11-30 展示恢复的最新授权：维护者明确要求将此前回退的展示改动立即合入，并强调“不得修改我的图片……先把图片放上去”。据此原样恢复参考分支 `f89f0f9` 的 `docs/assets/super-dev-logo.png`，两份 README 恢复该分支的 `width="100%"`。不重绘、重编码、替换图片，也不修改图片文字或增加覆盖标注。该授权覆盖下一段此前不携带横幅的范围选择；此前记录保留为历史。验证以 Git blob 相等和两份引用差异为准，不把图片展示当作 DSH 实机适配通过。需要回退时仅撤本次三份展示文件差异；不撤已合入的 Web/UI 功能，不触发部署或发布。

2026-11-30 收敛补充：维护者本轮允许验证后提交、推送、经 PR 合入 main 及清理完整吸纳的冗余分支，仅吸纳新功能/修复。主线候选不携带纯 README 横幅图片/宽度美化，原参考更新线保留。参考源检查脚本和手动入口保留；自动定时/推送巡检须明确设置 `ENABLE_REFERENCE_WATCH=true` 才启动，避免源码吸纳本身开启周期外部 Issue 写入。本轮未设置该变量、未触发远端巡检、未发布或部署。隔离本地浏览器实际完成未决事项新增及画布批注保存，两次 POST 为200，产物仅写合成工程；本轮完整组合验证以 `output/branch-convergence-2026-11-30/` 实际记录为准。

- **决定**：按用户明确确认采用“独立未决事项账本闭环方案（方案 2）”并完成全部修复与契约落地；正式 PR 合并批准仍待维护者最终审查（本记录不代签合并批准）。
- **回退方式**：按受影响文件列表定向回退对应修改与新增测试，不影响现有流水线阶段定义与确认门机制。
