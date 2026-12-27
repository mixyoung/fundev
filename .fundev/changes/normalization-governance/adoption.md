# Fundev 自身与用户项目的归一性治理

## 问题与现有覆盖

用户明确要求把归一性原则用于 Fundev 的设计、贡献审查、CI、发布预检，并让其他项目在需求、架构、设计系统、代码和测试中遵循。基线 e78cd8d6 有三类手动检查，未在 CI 和正式预检直接执行。设计工作区中深色调色值、行距等在浏览器与 Python 重复维护，普通项目缺少可执行的跨文件关联检查。

第二轮对照发现，原有文档与预览门、独立复审、任务状态、会话摘要和阶段计时都可复用。任务进度缺少场景与输入绑定，文件生成可能被误认为通过，阶段跳过曾记为成功，成本没有标明未采集或采集范围。

## 来源与适用条件

依据本仓库原有《归一性原则》1.0、贡献准则、5.3.0 控制台、质量报告与发布预检脚本，2026-12-27 本机核对。无第三方知识导入。仓库本身执行专用文案、版本、模板和项目登记检查。产品侧只交付可复用的阶段指导、项目声明及当前设计的一致性检查，不向用户传播本仓库的贡献政策。非界面项目不自动加载设计检查。普通项目无登记时明确显示未覆盖，保留原工作方式。

第二轮来源为用户在本会话提供的十条外部提示词摘录及对三层方案的明确采纳，来源作者和外部版本未知。2026-12-28 对照同一工作区 5.3.0 的已有任务、宿主接入、压缩、阶段治理与成本追踪实现。只吸纳适用于当前执行的内容，按阶段选择，保留既有文档、预览、冲刺与无界面适用规则。没有自动扩大用户授权或修改外部模型配置。

## 取舍与核心影响

本轮请求是增加两层治理的实施依据，不等于通过独立评审、合并或发布。现有贡献检查作业和正式预检使用默认严格模式，沿用既有工作流和检查名称。项目中已声明的确定性冲突或检查受阻会阻止质量通过、就绪评估和交付就绪，不调分、不调整阈值、不改变阶段顺序或文档与预览确认权。声明内容完整性及行为锚点可查，人仍需核实语义、同义实现、例外理由与测试充分性。

设计规则统一使用同一份 JSON。两种运行时分别执行即时预览和后端校验，保持离线能力。模板同步只从源渲染。测试保留独立预期和错误副本，历史记录不改。公开的项目示例从同一份模板读取，项目命令不执行外部生成器或扫描全仓相似代码。

第二轮以同一份原则、按阶段取用以及程序核对三层实施。沿用任务文件、工作项身份、已有 JUnit 解析器、状态摘要与成本记录。对声明验收条件的任务核对实际测试明细、当前文档及输入，未验证的依赖不放行。旧任务进度不会获得新的验收结论。缺少兼容报告的任务需要补充真实测试证据。任务证据不能证明场景覆盖和独立审查。处理器按单次调用中显式授予的动作执行，费用已发生和知识内容都不产生权限。未改变流程及质量阈值。原可跳过阶段的测试原本要求失败返回成功，本轮按用户的真实性要求保留继续执行与错误记录断言，改为同时要求失败状态。该行为变化需维护者审查。

## 改动范围

- .agents/skills/fundev-jam/SKILL.md
- .agents/skills/fundev/SKILL.md
- .claude/skills/fundev/SKILL.md
- .dsh/skills/fundev-jam/SKILL.md
- .dsh/skills/fundev/SKILL.md
- .fundev/changes/normalization-governance/adoption.md
- .fundev/normalization.json
- .github/pull_request_template.md
- .github/workflows/ci.yml
- CONTRIBUTING.md
- README.md
- README_EN.md
- docs/CONTRIBUTION_POLICY.md
- docs/HARNESS_EXECUTION.md
- docs/NORMALIZATION_PRINCIPLE.md
- docs/PROJECT_NORMALIZATION.md
- docs/README.md
- docs/RELEASE_RUNBOOK.md
- fundev/cli.py
- fundev/cli_governance_mixin.py
- fundev/cli_parser_mixin.py
- fundev/cli_pipeline_runtime_mixin.py
- fundev/cli_release_quality_mixin.py
- fundev/cli_spec_mixin.py
- fundev/creators/document_generator.py
- fundev/creators/document_generator_content_mixin.py
- fundev/creators/prompt_generator.py
- fundev/creators/spec_builder.py
- fundev/creators/task_executor.py
- fundev/data/design/semantics.json
- fundev/deployers/delivery.py
- fundev/design/semantics.py
- fundev/enforcement/pre_code_gate.py
- fundev/extensions/builtins/fresh_verification.py
- fundev/extensions/builtins/fresh_verification.yaml
- fundev/extensions/sources.lock.yaml
- fundev/harness_principles.py
- fundev/integrations/dsh_plugin_bridge.py
- fundev/metrics/pipeline_metrics.py
- fundev/normalization.py
- fundev/orchestrator/context_compact.py
- fundev/orchestrator/engine.py
- fundev/orchestrator/governance.py
- fundev/pipeline_cost.py
- fundev/proof_pack.py
- fundev/release_readiness.py
- fundev/reviewers/fresh_verification_evidence.py
- fundev/reviewers/quality_gate.py
- fundev/reviewers/quality_gate_evidence_mixin.py
- fundev/session/brief.py
- fundev/session/handoff.py
- fundev/session_checkpoint.py
- fundev/skills/skill_template.py
- fundev/specs/generator.py
- fundev/specs/manager.py
- fundev/specs/models.py
- fundev/specs/task_evidence.py
- fundev/state_store.py
- fundev/templates/normalization.json
- fundev/web/api.py
- fundev/web/design_catalog.py
- fundev/web/design_changes.py
- fundev/web/design_exchange.py
- fundev/web/frontend/dist/assets/AlertDialog-BSWDI51z.js
- fundev/web/frontend/dist/assets/AlertDialog-BZJCoWo2.js
- fundev/web/frontend/dist/assets/Annotations-BwZ-3utH.js
- fundev/web/frontend/dist/assets/Annotations-Cdr-fzUU.js
- fundev/web/frontend/dist/assets/BottomSheet-CKvXlcfZ.js
- fundev/web/frontend/dist/assets/BottomSheet-CRffZ3-p.js
- fundev/web/frontend/dist/assets/CheckboxInput-NL05rdaE.js
- fundev/web/frontend/dist/assets/CheckboxInput-m0mgEA-P.js
- fundev/web/frontend/dist/assets/Design-C0UlxNLT.js
- fundev/web/frontend/dist/assets/Design-DJO6Rofc.js
- fundev/web/frontend/dist/assets/Documents-C1ymsxUk.js
- fundev/web/frontend/dist/assets/Documents-CHz86UFu.js
- fundev/web/frontend/dist/assets/EmptyState-BBYm0I3u.js
- fundev/web/frontend/dist/assets/EmptyState-cN4jzB6y.js
- fundev/web/frontend/dist/assets/Evidence-BbqbzPYn.js
- fundev/web/frontend/dist/assets/Evidence-BodnEnPw.js
- fundev/web/frontend/dist/assets/Experts-BDDm2Zq-.js
- fundev/web/frontend/dist/assets/Experts-lUUCDvq5.js
- fundev/web/frontend/dist/assets/History-D8rHQvZg.js
- fundev/web/frontend/dist/assets/History-DvPVx6l8.js
- fundev/web/frontend/dist/assets/ListItem-CXJizeqB.js
- fundev/web/frontend/dist/assets/ListItem-DlkiSkqN.js
- fundev/web/frontend/dist/assets/MenuBottomSheet-7-jXoeP4.js
- fundev/web/frontend/dist/assets/MenuBottomSheet-BwZd3F5N.js
- fundev/web/frontend/dist/assets/MenuBottomSheetActionList-Bs_6u1pR.js
- fundev/web/frontend/dist/assets/MenuBottomSheetActionList-swz-ZdDr.js
- fundev/web/frontend/dist/assets/MobileNav-2KGICxl1.js
- fundev/web/frontend/dist/assets/MobileNav-CI3rKlng.js
- fundev/web/frontend/dist/assets/Parking-VpJMSI2y.js
- fundev/web/frontend/dist/assets/Parking-yYYnFgZS.js
- fundev/web/frontend/dist/assets/Preferences-BiuOQG4H.js
- fundev/web/frontend/dist/assets/Preferences-BuKu0whp.js
- fundev/web/frontend/dist/assets/ProgressBarMarkTooltip-Bg07-DOR.js
- fundev/web/frontend/dist/assets/ProgressBarMarkTooltip-nk3KHNbw.js
- fundev/web/frontend/dist/assets/Reader-B7YD0mp4.js
- fundev/web/frontend/dist/assets/Reader-BHsI3wCm.js
- fundev/web/frontend/dist/assets/Review-DN9zS0OL.js
- fundev/web/frontend/dist/assets/Review-zMHMcvkL.js
- fundev/web/frontend/dist/assets/RunControl-Bheu653i.js
- fundev/web/frontend/dist/assets/RunControl-CWzvBPVE.js
- fundev/web/frontend/dist/assets/SegmentedControlItem-BPAx8_dx.js
- fundev/web/frontend/dist/assets/SegmentedControlItem-CN7DjkyH.js
- fundev/web/frontend/dist/assets/Selector-B2N5ILhB.js
- fundev/web/frontend/dist/assets/Selector-DDQo-udi.js
- fundev/web/frontend/dist/assets/SelectorBottomSheetFrame-BdxhgIGt.js
- fundev/web/frontend/dist/assets/SelectorBottomSheetFrame-DnLz0eOd.js
- fundev/web/frontend/dist/assets/Settings-BBdcy3Ai.js
- fundev/web/frontend/dist/assets/Settings-Bj7lVp9h.js
- fundev/web/frontend/dist/assets/SwipeActionsLayer-CvjJ0M60.js
- fundev/web/frontend/dist/assets/SwipeActionsLayer-DhJOW8Lu.js
- fundev/web/frontend/dist/assets/Table-DY6g63y0.js
- fundev/web/frontend/dist/assets/Table-gMdxtOZ1.js
- fundev/web/frontend/dist/assets/TextArea-CfhUKTQx.js
- fundev/web/frontend/dist/assets/TextArea-D3pIJg3T.js
- fundev/web/frontend/dist/assets/ToastViewport-DUOACZC1.js
- fundev/web/frontend/dist/assets/ToastViewport-tPjCxHeq.js
- fundev/web/frontend/dist/assets/Tools-BZNJBoEt.js
- fundev/web/frontend/dist/assets/Tools-Bxmbz9L1.js
- fundev/web/frontend/dist/assets/boxHold-DuNWHjWs.js
- fundev/web/frontend/dist/assets/boxHold-rRyO13mf.js
- fundev/web/frontend/dist/assets/cutText-BggJ443-.js
- fundev/web/frontend/dist/assets/cutText-GgFyEt6p.js
- fundev/web/frontend/dist/assets/index-BsQ-46Lk.css
- fundev/web/frontend/dist/assets/index-C6NFaMhA.css
- fundev/web/frontend/dist/assets/index-DFRjUpf9.js
- fundev/web/frontend/dist/assets/index-Dwg-V0gz.js
- fundev/web/frontend/dist/assets/useAdaptivePresentation-CeAXzIfk.js
- fundev/web/frontend/dist/assets/useAdaptivePresentation-DHbEa55j.js
- fundev/web/frontend/dist/assets/useIndicator-BKpo0tYP.js
- fundev/web/frontend/dist/assets/useIndicator-Df6laXgi.js
- fundev/web/frontend/dist/assets/useScrollableArea-CqviB7TI.js
- fundev/web/frontend/dist/assets/useScrollableArea-DtNBAKVm.js
- fundev/web/frontend/dist/index.html
- fundev/web/frontend/src/Evidence.tsx
- fundev/web/frontend/src/components/Normalization.tsx
- fundev/web/frontend/src/design/Design.tsx
- fundev/web/frontend/src/design/Exchange.tsx
- fundev/web/frontend/src/design/Preview.tsx
- fundev/web/frontend/src/design/Review.tsx
- fundev/web/frontend/src/design/model.ts
- fundev/web/frontend/src/layouts/Workspace.tsx
- fundev/web/frontend/src/style.css
- fundev/web/frontend/test/design.test.ts
- fundev/web/frontend/tsconfig.json
- fundev/workflow_contract.py
- plugins/fundev-claude/skills/fundev/SKILL.md
- plugins/fundev-codex/skills/fundev-jam/SKILL.md
- plugins/fundev-codex/skills/fundev/SKILL.md
- pyproject.toml
- scripts/check_contribution_policy.py
- scripts/check_delivery_ready.py
- scripts/check_normalization.py
- scripts/delivery_smoke_browser.py
- scripts/preflight.sh
- tests/fixtures/delivery_smoke/acceptance.py
- tests/unit/test_delivery_enhanced.py
- tests/unit/test_harness_principles.py
- tests/unit/test_project_normalization.py
- tests/unit/test_update_recovery.py
- tests/unit/test_workflow.py

## 验证与未验证

- 基线手动脚本原三项为零命中。本次新增项目关系检查，四项严格检查均为零命中。用独立临时目录验证术语漂移、标量类型、模板字节差异、循环或重复所有者、锚点缺失、路径越界、冲突例外与已应用设计令牌漂移。Windows 无符号链接权限时用共享路径保护函数的拒绝分支验证错误处理。
- 质量反例保持其他评分为 100，登记冲突仍阻止通过。无登记时不奖励分数。验证存量质量证据失效、发布合规检查与交付清单拒绝冲突。
- 本地两批相关 Python 回归先后为 245 项和 89 项通过，覆盖范围有重叠。前端 22 项测试、类型检查、构建通过。新版 npm 依赖未发布。浏览器实测未登记、冲突、修复及移除锚点后受阻，覆盖桌面与 390 像素视口。仅会话授权发出 POST 请求。
- 隔离构建 wheel 和源码包，核对规则数据及模板一致；从 wheel 安装到临时目录，实际调用命令验证只读输出与退出状态。开发目录的整体质量仍为 56.6/100，项目版本对齐、文档和完成证据未通过。目录验证脚本未识别源码并跳过。没有运行远端 CI、正式发布或外部宿主真人验收。
- 本地证据位于 output/normalization-review/、output/playwright/normalization/ 和 output/fundev-quality-gate.md。结果只适用于本次基线与工作区差异。

第二轮验证于 2026-12-28 在 Windows、Python 3.14.3、隔离用户目录中进行。工作区已有第一轮未提交差异，保留原范围和证据。详细命令与原始记录在 output/harness-review/。

- 初轮发现宿主进度更新和未完成草稿归档被错误阻断，96 项通过、5 项失败。修正为进度与验收分开，草稿存储操作不授予验收，复测 75 项通过。另一次新增测试有 12 项通过、1 项失败，原因为测试夹具试图跳过工作项关闭。保留旧约束并加入关闭前后验证。
- 最终 18 个定向测试文件共 316 项通过、4 项因 Windows 缺少符号链接权限跳过。覆盖普通与冲刺模式、非界面项目、过期或缺失输入、错误报告、工作项和权限隔离、阶段恢复及成本缺失。另有一批 243 项通过的运行时、打包和发布就绪回归，覆盖有重合，不累加。
- 独立临时项目用真实 pytest 生成 JUnit，经本工作区命令行验证前置任务、勾选与验收、输入变化后失效、交接不授予批准及恢复不重复调度。初次脚本回收时日志文件被占用，关闭测试进程的日志句柄后全程重跑成功。额外费用使用本地模拟处理器，无真实交易。
- 核心 22 个目标与本轮改动的 34 个源码文件分别通过类型检查。格式、静态检查、技能同步、归一性严格检查和贡献资料范围检查通过。工作区通用质量检查仍为 56.6/100，版本一致性、三份项目文档和完成前验证证据未通过。未运行 Linux 全量 CI、外部宿主真人测试、付费服务、正式发布，也未验证总成本降低。

PR #84 首轮 Ubuntu 核心验证报告显示，新增 JUnit 用例核对后，完成前验证扩展的清单及来源锁仍引用原始内容，造成 31 项失败。复核解析器差异后，通过既有 stable_content_digest 同步代码与清单摘要，保留来源校验、能力、权限和测试断言。

PR #84 首轮全量回归还暴露了三处旧测试数据不再代表预期场景。升级测试用官方 4.0.2 提交 5086a7f7 的原始模板构造历史输入，更新后逐字节比对当前生成结果和旧版备份，继续拒绝非登记文件与用户改写。打包成功样本提供合法 JSON。临时交付冒烟在确认前声明浏览器矩阵与服务脚手架的验收范围，沿用原有页面、状态、视口和真实浏览器记录，执行 pytest 并通过正式任务证据接口关联前端与后端文件。未对用户项目增加豁免，未给业务鉴权或视觉质量出具通过结论。保留正式打包就绪断言和临时项目标记检查。本地来源及解析检查 43 项通过，升级、交付、扩展服务及编辑验证边界回归 111 项通过。本地隔离交付冒烟复测覆盖 75 组页面、状态与视口，保留 6 条任务记录，最终清单为 ready。首次在预览前写入任务进度导致输入版本变化，已修正为先核对真实浏览器版本，再在原门禁通过后绑定报告。回退本次修正须连同对应解析器版本一并回退，避免来源不匹配。

## 决定与回退

按用户本轮要求在 ocx/normalization-governance 工作区完成。仓库检查保留原三条规则，项目关系采取增量登记。若需撤回，应回退本批检查接线、模板源与生成副本、质量与发布报告接线及浏览器构建产物，保留其他项目的原始文件和用户登记，不以放宽阈值替代回退。

第二轮按用户明确指示实施，不代表维护者已审查合并或发布。回退时仅撤回第二轮任务证据与阶段指导、检查接线、交接及计量增量，再由原模板重新同步。保留第一轮归一性治理、项目输入和原始报告。旧工具忽略新字段，回退后不要用旧工具覆盖已增加验收记录的任务。
