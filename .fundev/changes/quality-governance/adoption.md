# 评分可信度和 Fundev 自身验收

## 问题与现有覆盖

用户要求落实两条整改线。基线 b6871bb7 加已在原分支的沟通治理改动。开发工作区加权 57.6/100，新建项目误判使文档权重翻倍，任务完成度和一致性分别使用两个不同的历史变更。CLI 无须服务部署、项目未配置数据库也曾取得满分，检索到知识即可计入评分。

## 来源与适用条件

依据本轮用户确认的整改方案、项目贡献准则、原有证据身份、工作项、归一性及当前版本合同。适用于评分、报告与只读控制台。项目本身的产品材料和验证输入不强加给用户项目。外部公开资料以及取舍记录在调研文档。原有沟通治理成果另见相邻采用记录，交叉文件保留唯一认领。

## 取舍与核心影响

用户授权本次调整项目识别、作用范围、计分、文档检查、复合项目验收和控制台。门槛保留 90。无证据、未通过和不适用要分开，未通过的必需检查不因平均分足够而放行。仅对能核实的证据和真实测量评分。改变旧测试中按时间猜测工作项和不适用得满分的预期，保留历史样本并增加反例。没有替代用户确认或赋予任何发布权限。

## 改动范围

- .agents/skills/fundev-jam/SKILL.md
- .agents/skills/fundev/SKILL.md
- .claude-plugin/marketplace.json
- .claude/skills/fundev/SKILL.md
- .dsh/skills/fundev-jam/SKILL.md
- .dsh/skills/fundev/SKILL.md
- .fundev/changes/quality-governance/adoption.md
- .fundev/changes/quality-governance/change.yaml
- .fundev/changes/quality-governance/checklist.md
- .fundev/changes/quality-governance/plan.md
- .fundev/changes/quality-governance/proposal.md
- .fundev/changes/quality-governance/specs/quality-governance/spec.md
- .fundev/changes/quality-governance/tasks.md
- .fundev/evidence/tasks/quality-governance/1.1.json
- .fundev/evidence/tasks/quality-governance/1.2.json
- .fundev/evidence/tasks/quality-governance/1.3.json
- .fundev/evidence/tasks/quality-governance/1.4.json
- .fundev/evidence/tasks/quality-governance/1.5.json
- .gitignore
- CHANGELOG.md
- docs/HOST_USAGE_GUIDE.md
- docs/INSTALL_OPTIONS.md
- docs/PUBLISHING.md
- docs/QUALITY_GOVERNANCE.md
- docs/QUICKSTART.md
- docs/README.md
- docs/product/fundev-architecture.md
- docs/product/fundev-prd.md
- docs/product/fundev-research.md
- docs/product/fundev-uiux.md
- docs/releases/5.4.0.md
- fundev-website/lib/constants.ts
- fundev.yaml
- fundev/__init__.py
- fundev/artifact_utils.py
- fundev/cli_pipeline_runtime_mixin.py
- fundev/deployers/rehearsal_runner.py
- fundev/extensions/evidence.py
- fundev/extensions/service.py
- fundev/integrations/dsh_plugin/package.json
- fundev/orchestrator/knowledge.py
- fundev/reviewers/architecture_drift.py
- fundev/reviewers/fresh_verification_evidence.py
- fundev/reviewers/quality_gate_evidence_mixin.py
- fundev/reviewers/quality_gate_models.py
- fundev/reviewers/quality_records.py
- fundev/reviewers/quality_scope.py
- fundev/reviewers/redteam.py
- fundev/reviewers/spec_compliance.py
- fundev/reviewers/ui_review_evidence.py
- fundev/utils/git_context.py
- fundev/web/api.py
- fundev/web/frontend/dist/assets/AlertDialog-BSWDI51z.js
- fundev/web/frontend/dist/assets/AlertDialog-DT28KeAj.js
- fundev/web/frontend/dist/assets/Annotations-BwZ-3utH.js
- fundev/web/frontend/dist/assets/Annotations-CPT0f9jX.js
- fundev/web/frontend/dist/assets/BottomSheet-CRffZ3-p.js
- fundev/web/frontend/dist/assets/BottomSheet-Cm1-chlF.js
- fundev/web/frontend/dist/assets/CheckboxInput-D1Gtm35D.js
- fundev/web/frontend/dist/assets/CheckboxInput-NL05rdaE.js
- fundev/web/frontend/dist/assets/Design-7GU8OWub.js
- fundev/web/frontend/dist/assets/Design-C0UlxNLT.js
- fundev/web/frontend/dist/assets/Documents-C1ymsxUk.js
- fundev/web/frontend/dist/assets/Documents-CXZ33J7r.js
- fundev/web/frontend/dist/assets/EmptyState-BBYm0I3u.js
- fundev/web/frontend/dist/assets/EmptyState-eAOQeJG8.js
- fundev/web/frontend/dist/assets/Evidence-BodnEnPw.js
- fundev/web/frontend/dist/assets/Evidence-CI6N001z.js
- fundev/web/frontend/dist/assets/Experts-DZB6oxrn.js
- fundev/web/frontend/dist/assets/Experts-lUUCDvq5.js
- fundev/web/frontend/dist/assets/History-DvPVx6l8.js
- fundev/web/frontend/dist/assets/History-gbS2Mj3S.js
- fundev/web/frontend/dist/assets/ListItem-B_08s2n2.js
- fundev/web/frontend/dist/assets/ListItem-DlkiSkqN.js
- fundev/web/frontend/dist/assets/MenuBottomSheet-7-jXoeP4.js
- fundev/web/frontend/dist/assets/MenuBottomSheet-DlfOq6Kg.js
- fundev/web/frontend/dist/assets/MenuBottomSheetActionList-Bs_6u1pR.js
- fundev/web/frontend/dist/assets/MenuBottomSheetActionList-KqDIxLVv.js
- fundev/web/frontend/dist/assets/MobileNav-Be8rFtRa.js
- fundev/web/frontend/dist/assets/MobileNav-CI3rKlng.js
- fundev/web/frontend/dist/assets/Parking-K3bCQLib.js
- fundev/web/frontend/dist/assets/Parking-VpJMSI2y.js
- fundev/web/frontend/dist/assets/Preferences-BiuOQG4H.js
- fundev/web/frontend/dist/assets/Preferences-D987gYqF.js
- fundev/web/frontend/dist/assets/ProgressBarMarkTooltip-0n7CKyJ5.js
- fundev/web/frontend/dist/assets/ProgressBarMarkTooltip-nk3KHNbw.js
- fundev/web/frontend/dist/assets/Reader-B7YD0mp4.js
- fundev/web/frontend/dist/assets/Reader-DLO2mqsG.js
- fundev/web/frontend/dist/assets/Review-Cmtw_Stb.js
- fundev/web/frontend/dist/assets/Review-DN9zS0OL.js
- fundev/web/frontend/dist/assets/RunControl-CWzvBPVE.js
- fundev/web/frontend/dist/assets/RunControl-DjvXVJ1b.js
- fundev/web/frontend/dist/assets/SegmentedControlItem-BPAx8_dx.js
- fundev/web/frontend/dist/assets/SegmentedControlItem-DTFISKR6.js
- fundev/web/frontend/dist/assets/Selector-B2N5ILhB.js
- fundev/web/frontend/dist/assets/Selector-C6vLRvwB.js
- fundev/web/frontend/dist/assets/SelectorBottomSheetFrame-BdxhgIGt.js
- fundev/web/frontend/dist/assets/SelectorBottomSheetFrame-Bq60_iVK.js
- fundev/web/frontend/dist/assets/Settings-Bj7lVp9h.js
- fundev/web/frontend/dist/assets/Settings-Bu5Z7YS8.js
- fundev/web/frontend/dist/assets/SwipeActionsLayer-B65PWhAA.js
- fundev/web/frontend/dist/assets/SwipeActionsLayer-DhJOW8Lu.js
- fundev/web/frontend/dist/assets/Table-D3wXFclV.js
- fundev/web/frontend/dist/assets/Table-gMdxtOZ1.js
- fundev/web/frontend/dist/assets/TextArea-BVnjr-Xd.js
- fundev/web/frontend/dist/assets/TextArea-CfhUKTQx.js
- fundev/web/frontend/dist/assets/ToastViewport-nbKEfpNj.js
- fundev/web/frontend/dist/assets/ToastViewport-tPjCxHeq.js
- fundev/web/frontend/dist/assets/Tools-Bxmbz9L1.js
- fundev/web/frontend/dist/assets/Tools-CpvUHyXw.js
- fundev/web/frontend/dist/assets/boxHold-DDpSP4Pm.js
- fundev/web/frontend/dist/assets/boxHold-DuNWHjWs.js
- fundev/web/frontend/dist/assets/cutText-BRGHCv1g.js
- fundev/web/frontend/dist/assets/cutText-GgFyEt6p.js
- fundev/web/frontend/dist/assets/index-BtUtPSbO.js
- fundev/web/frontend/dist/assets/index-C6NFaMhA.css
- fundev/web/frontend/dist/assets/index-DFRjUpf9.js
- fundev/web/frontend/dist/assets/index-ysiy1t1o.css
- fundev/web/frontend/dist/assets/useAdaptivePresentation-BJgRSvt7.js
- fundev/web/frontend/dist/assets/useAdaptivePresentation-DHbEa55j.js
- fundev/web/frontend/dist/assets/useIndicator-BKpo0tYP.js
- fundev/web/frontend/dist/assets/useIndicator-V46knKUI.js
- fundev/web/frontend/dist/assets/useScrollableArea-DHWAIJq9.js
- fundev/web/frontend/dist/assets/useScrollableArea-DtNBAKVm.js
- fundev/web/frontend/dist/index.html
- fundev/web/frontend/src/Evidence.tsx
- fundev/web/frontend/src/components/QualityReport.tsx
- fundev/web/frontend/src/style.css
- fundev/workflow_state.py
- install.sh
- plugins/fundev-claude/.claude-plugin/plugin.json
- plugins/fundev-claude/skills/fundev/SKILL.md
- plugins/fundev-codex/.codex-plugin/plugin.json
- plugins/fundev-codex/skills/fundev-jam/SKILL.md
- plugins/fundev-codex/skills/fundev/SKILL.md
- pyproject.toml
- scripts/verify_fundev_project.py
- tests/extensions/test_fresh_verification_service.py
- tests/integration/test_cli.py
- tests/integration/test_project_quality_web.py
- tests/integration/test_quality_scan_entrypoints.py
- tests/integration/test_web_api.py
- tests/unit/test_proof_pack_enhanced.py
- tests/unit/test_quality_evidence_consistency.py
- tests/unit/test_quality_gate.py
- tests/unit/test_quality_scope.py
- tests/unit/test_rehearsal_runner.py
- tests/unit/test_release_readiness.py
- tests/unit/test_release_readiness_enhanced.py
- tests/unit/test_ui_review_evidence.py
- tests/unit/test_workflow_state.py
- uv.lock

## 验证与未验证

- 定向回归先在旧版占位文档处失败，已保留绑定断言并使用有操作、状态、恢复和键盘说明的真实样本。评分及工作项回归一批 156 项通过，符号链接权限不足跳过 1 项。
- 实际 Chromium 验证桌面与窄屏，包含接口鉴权、空报告、历史、焦点、证据失效。初版样本未绑定输入被识别为过期，补上真实输入后 12 项组件用例通过。控制台类型检查、22 项前端测试、构建通过。覆盖率只报告抽样范围。
- 首次复核发现同一份 PRD 被匹配两次，且架构图被计为源码。按一份输入一份合同去重，保留输入集合变化时拒绝发布结果的负例。静态追溯需定位受检源码定义，不能判定业务成功。架构检查补上嵌套前端清单、Python 声明和实际 SQLite 引用。两个旧测试在调整时分别暴露重复计数和并发选择问题，结果单列复查。
- 基线及最终复测证据保存在 output/quality-governance。原 Git 工作树引用的主仓库目录在实施中丢失元数据。保留原指针，在同一远端分支、相同基线的隔离副本评估，不向原目录冒签当前版本。独立审查、全部平台兼容性、真人宿主和发布确认不由此记录代替。
- 与前序未提交改动重叠的质量检查器、命令行入口沿用 communication-governance 对文件的范围认领。本批新增的计分与追溯决定在此说明，不重复登记同一文件。

- Windows 复核暴露嵌套路径过长及子进程启动开销。在只有一个明确 Git 发现边界、路径实际位于该边界内、且祖先均无仓库标志时，省去无效的 Git 调用，仍使用原始文件内容构造代码身份。显式 Git 环境、真实仓库、链接和不确定状态保持交给 Git 处理。加入先无仓库、再原地初始化并从子目录检查的反例，未改动验证项目、时限或断言。

## 正式工作项与验收范围

用户明确确认三文档及本工作项范围。按已确认文件建立工作项，使用真实测试报告核对五个开发任务。组件验证增加显式工作项参数，当前绑定及文档核对通过后才能写入专属目录。任务验收只对应列明的功能行为，人工预览与宿主验收仍单列。

## 完成前验证超时复核

主仓库和原工作树恢复关联后，核对了原提交和未提交文件树。性能跟踪发现 Python 临时目录与 pytest 临时目录分离，前者可向上读到外层仓库。两类临时项目现在共用本次运行的 Git 查找边界，仍可识别内部新建的仓库。一次发布就绪评估只在只读阶段共用代码快照，命令执行前退出，结束时复核代码版本。版本变化按关键失败处理。界面证据分块读取，保留原文件上限和空文件限制。发布评估器沿用沟通治理记录中的文件归属。

发布就绪与证据包的非界面样本纳入实际配置和已有任务记录，补测配置或任务变化后旧证据失效。嵌套 Git 用例使用短临时路径及命令级长路径支持，不修改用户配置。保留九批验证、总时限、来源锁、跳过和失败记录。运行结果与适用环境以本次独立报告为准。验证代码不代表批准三文档、界面预览或实际发布。

## 独立复审后的整改

用户要求修复 3 项高风险、2 项中风险发现及质量面板的状态解释。限定工作项的文件名，旧 Markdown 不作为质量通过证据。工作台、交付和发布共同核对状态、得分、必检明细和证据封套。红队报告的版本绑定由命令行与流水线共用；流水线指标变动会让评分失效。组件重跑保留同一版本同一记录的自检，变化时归档先前记录，要求重新核实。

已验证桌面和窄屏高分未通过提示、名称相似的工作项、矛盾报告、红队版本变化、指标增删改和自检归档。90 项专项及 33 项任务验收通过，两者有重叠。此处仅记录开发验证，独立复审、合并与正式发布结果分别留在对应回执。

复审继续沿调用链核对了流程恢复和演练入口。两者也需检查版本、有效输入和报告结论。流水线写入演练前指标与最终指标后，重新执行质量评估，复核失败不再展示全部通过。沟通知识纳入已有阶段路由，验收样本从真实红队报告写入入口生成版本绑定。以上均保留已有失败及跳过判定。

后续恢复到中后段时，仍在未显式跳过质量检查的情况下重建质量复核逻辑。记录最终指标并重新评估后，按最终报告重建交付包并执行适用的演练检查，防止旧版压缩包或演练结果继续被当作当前证据。该过程不执行部署。

## 5.4.0 发布准备

维护者在验收 9e910bc9 后要求发布新版并部署官网，确认同步 PyPI 和在登录有效时发布 npm 插件。按 docs/VERSIONING.md 将 5.3.0 之后的归一性、任务验收、沟通与质量工作台作为兼容新增功能发布。仅同步版本、宿主生成副本和说明，不更改代码行为、既有审批、验收阈值或独立引导器。

待发布。以最终版本提交的主分支 CI、发布预检、制品回执及公开渠道核验为准。既有开发工作项通过记录不替代包验收，Claude Code 真人操作仍未核实。若发现问题，保留历史标签和已发布制品，另以修复版本处理。

## 决定与回退

本次按用户明确要求实施，单独记录原分与改后口径。未授权发布或代替独立审核。撤回本批修改并重新运行原检查，保留真实原始证据和用户工作。不同口径不直接比较。
