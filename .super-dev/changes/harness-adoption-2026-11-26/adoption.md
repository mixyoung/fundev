# 吸收记录：LocalHarness 与 DeepSeek Harness 工程机制借鉴 + 文档口径收口（2026-11-26）

## 问题与现有覆盖

1. **文档边界口径存在残留歧义**：
   - `2026-11-25` 提交 `57d0cd6` 与 `4289b66` 已落地 U6 `.super-dev/parking-lot.json`（未决事项第二账本），但 [贡献准则](../../../docs/CONTRIBUTION_POLICY.md)、[ADR-REF-X01](../../../docs/references/decisions/ADR-REF-X01-upstream-soft-content-boundaries.md)、[REF-X01](../../../docs/references/reader_wiki/REF-X01-upstream.md)、[参考来源总表](../../../docs/REFERENCE_SOURCES.md) 与 [参考更新台账](../../../docs/REFERENCE_UPDATES.md) 仍笼统写作“第二状态机”，容易让用户误判为未完成闭环或与已落地的第二账本矛盾。
2. **既有工程治理能力缺口（基于 LocalHarness 1.0.1-beta.4 / DeepSeek Harness 0.2.2-rc.5 对照）**：
   - `ValidationRuleEngine` 缺少跨语言坏导入、具体 `NotImplementedError` 存根与内联高危凭据的 AST/tokenize 确定性清扫，且缺少基于反向依赖图的 `changed` 范围筛选；
   - `HostHooksConfigurator` 仅支持 `claude-code`，缺少连续未验证编辑债务跟踪、10 步防漂移提醒及验证命令通过清零；
   - `SessionBrief` 与 `context_compact.py` 缺少不可变主目标锚点与 `<=800` tokens 压缩后紧凑重定位卡片；
   - `reminders.py` 与 `KnowledgePusher` 尚未自动扫描 `go.mod`/`Cargo.toml`/`pyproject.toml`/`package.json` 注入紧凑规范并显式携带 `[verification: not-run]`；
   - `MemoryStore` 尚无 `propose -> approve` 审核门、`FAIL -> PASS` 修复胶囊抽取与不可信历史记忆参考包裹；
   - `KnowledgeAugmenter` 仍采用每次全盘遍历读文件匹配，缺少增量 SQLite FTS5 + BM25；`RepoMapBuilder` 缺少源码 SHA256 锚点过期检查；
   - `UIIntelligenceAdvisor` / `UIReviewReviewer` 与 Web 控制台缺少正交 `surface_intent`（`operate|persuade|read|experience`）评价及画布截图标注落盘。

## 来源与适用条件

- **主要来源**：
  - `REF-X15`：LocalHarness 本地安装核实版本 `1.0.1-beta.4`（内嵌 `deepseek-harness` `0.2.2-rc.5` 内核 commit `5bb558e3`，观察日期 `2026-11-26`）；
  - `REF-011`：DeepSeek Harness 本地对照版本 `0.2.2-rc.5`（commit `3f85d888`，观察日期 `2026-11-26`）；
  - `REF-X01`：UpstreamKnowledge U6 `parking-lot` 本地闭环回溯（提交 `57d0cd6` / `4289b66`）。
- **适用范围**：Python / TypeScript / JavaScript / Go / Rust / JVM 等项目开发与增量维护场景，通过现有质量门禁、宿主 Hook、Session 重定位、记忆审核门及 Web 控制台生效。
- **不适用范围**：不引入 Node/React/Electron 外部客户端运行时、不接管宿主 LLM 调用权，也不允许借编辑债务 Hook 或记忆召回跳过 `docs_confirm` / `preview_confirm` 两道主确认门禁；对未生成过 RepoMap 的新建仓库，RepoMap 锚点检查保持空通过不误报。

## 取舍与核心影响

- **核心口径收口**：明确区分**坚决拒绝的外部第二套主开发生命周期状态机**（如 `.upstream/coach`、`upstream continue`）与**绑定在既有主门禁和单写入者下的轻量附庸账本/只读索引**（如 `.super-dev/parking-lot.json`、`.super-dev/edit-debt.json`、`.super-dev/primary-task.json`、`.super-dev/knowledge-index.db`、`.super-dev/memory/proposals/`）。
- **零重型依赖与不侵入已锁定受控文件**：
  - 不新增外部运行时或重型向量/图数据库依赖，知识检索增量索引复用 Python 3 标准库 `sqlite3` `fts5`；
  - 静态清扫通过 `ValidationRuleEngine.register_custom_checker` 挂载至既有 `validation_rules.py` 与 `default_rules.yaml`，UI 意图检查置于 `UIReviewReviewer` 自身，避免改动既有 `upstream-method-absorption-2026-11-24` 已声明的核心门禁混合文件，保证范围清晰可独立回退。
- **批准状态**：2026-11-27 经项目维护者明示确认以下四项决定并合入：
  1. 批准 `docs/CONTRIBUTION_POLICY.md` v1.1 口径收口（拒绝平行第二套主开发生命周期状态机，允许绑定主门禁的附庸账本/只读索引）；
  2. 确认编辑债务默认策略保留 `edit_check_policy = "advise"`；
  3. 批准静态清扫分档方案：`MECH-001`（损坏导入与硬编码密钥）设为 `severity: critical` 阻断，新增 `MECH-002`（未声明依赖与非抽象 `NotImplementedError` 存根）设为 `severity: high` 告警，保留 `REPO-MAP-001` 为 `severity: medium`；
  4. 确认第三项（真实多宿主长会话压缩实机体验）不验收，以前两项实测证据收口合入。

## 改动范围

- docs/CONTRIBUTION_POLICY.md
- docs/REFERENCE_SOURCES.md
- docs/REFERENCE_UPDATES.md
- docs/references/README.md
- docs/references/decisions/ADR-REF-X01-upstream-soft-content-boundaries.md
- docs/references/decisions/ADR-REF-X15-local-harness-harness-adoption.md
- docs/references/reader_wiki/REF-X01-upstream.md
- docs/references/reader_wiki/REF-X15-local-harness.md
- super_dev/analyzer/repo_map.py
- super_dev/cli.py
- super_dev/cli_governance_mixin.py
- super_dev/cli_parser_mixin.py
- super_dev/cli_release_quality_mixin.py
- super_dev/design/ui_intelligence.py
- super_dev/enforcement/__init__.py
- super_dev/enforcement/edit_debt.py
- super_dev/enforcement/hook_runner.py
- super_dev/enforcement/host_hooks.py
- super_dev/extensions/repair_capsule.py
- super_dev/host_workflow_context.py
- super_dev/memory/__init__.py
- super_dev/memory/store.py
- super_dev/orchestrator/context_compact.py
- super_dev/orchestrator/knowledge.py
- super_dev/orchestrator/knowledge_pusher.py
- super_dev/orchestrator/standards_context.py
- super_dev/policy/manager.py
- super_dev/reminders.py
- super_dev/reviewers/__init__.py
- super_dev/reviewers/mechanical_sweep.py
- super_dev/reviewers/rules/default_rules.yaml
- super_dev/reviewers/validation_rules.py
- super_dev/session/__init__.py
- super_dev/session/brief.py
- super_dev/web/api.py
- super_dev/web/frontend/dist/index.html
- tests/unit/test_harness_engineering_adoption.py

## 验证与未验证

2026-11-28 UI 集成归属调整：`super_dev/reviewers/ui_review.py` 最终文件转由 `ui-review-evidence-boundary/adoption.md` 唯一认领；本批原有 `surface_intent` 贡献及上述历史说明保留。本轮只处理重叠 U16：无源码不能给用途一致的通过/优点，其他 LocalHarness 问题不在本阶段修复。

2026-11-27 分支集成复验：按用户“各个分支判断价值后修、合并，必须运行再合”的明确要求，将原工作树 39 个文件的逐字节快照移入 `ocx/branch-integration-2026-11-27`，原分支及未提交文件保持原样。原参考分支加本增量的目标回归 53 项通过，与独立工作流修复合流后的本增量/校验规则/执行约束/策略/未决事项回归 148 项通过；全生产目录 Ruff、244 文件 Black、相对 `main` 的贡献范围检查通过。重新实际启动原参考分支的 `super-dev web`，在隔离合成项目通过真实浏览器框选并保存画布批注，POST 返回 200 且 PNG/形状数据落盘，也完成了未决事项新增交互。构建包含本增量的 wheel/sdist 通过。原始日志与快照位于 `output/branch-integration-2026-11-27/`。这些结果不代表最终全量组合验收；独立审查仍在进行，记忆提案 GET 鉴权线索尚待核实和修复，主线合并及发布未放行。以下保留原批次历史结果，不能代替本轮复验。

- **原基线**：分支 `mixyoung/reference-updates` HEAD `4289b66`，`pytest tests/unit/test_enforcement.py tests/unit/test_validation_rules.py tests/unit/test_policy_manager.py -q` 通过 `120` 项。
- **实际执行验证**：
  - `black super_dev/ --check`：244 个源文件通过；
  - `ruff check super_dev/ tests/unit/test_harness_engineering_adoption.py`：`All checks passed!`；
  - `scripts/check_type_gates.py`：`[PASS] type-gates (22 targets)`，22 个核心文件无错误；
  - `mypy super_dev`：`Success: no issues found in 244 source files`；
  - `bandit -ll -q -r super_dev`：无中高危安全告警；
  - `pytest tests/unit/ -q --timeout=60`：`2995 passed, 5 skipped`（5 个为现有环境/平台条件跳过；针对 Web UI 交互卡片微调后已复跑定向套）；
  - `pytest tests/integration/ tests/e2e/ -q --timeout=120`：`389 passed`（全量集成与端到端套件全部通过）；
  - Web UI 实机浏览器交互验收：在隔离项目启动 `super-dev web`（`127.0.0.1:17890`），通过内置浏览器真实点击切换“工作流执行”页签，在 `<canvas>` 上完成矩形框（`rect`）、箭头（`arrow`）与文字（`text`："Tighten Header"）绘制并填报 `X-Super-Dev-Key` 提交，验证 `POST /api/ui-feedback/annotations` 返回 `HTTP 200`，`.super-dev/ui-feedback/` 成功写入 PNG 与矢量坐标记录；
  - `scripts/check_contribution_policy.py --base HEAD` 与 `--base 26b0cb6`：均 `PASS`（零受控文件重复归属）；
  - `scripts/sync_super_dev_skills.py`：`SUPER_DEV_SKILLS_IN_SYNC=yes`；
  - `TestIntegrityChecker.scan_project('.')`：`passed=True`（blocking `0`）；`MechanicalSweep(Path('.')).scan()`：`passed=True`（316 个源码文件零坏导入/秘密误报，仅检出既有 `generator.py` 两处 `# TODO`）。
- **行为正例与反例**：
  - 正例：非抽象具体类中的 `NotImplementedError` 占位存根、相对坏导入与硬编码凭据被 `MechanicalSweep` 检出，`@abstractmethod` 与正则示例字符串不误报；`post-edit` 累计触发 `enforce` 拦截与 10 步防漂移提醒，`pytest` 成功即清零而普通 `echo` 不清零；清单未跑验证显示 `[verification: not-run]`；提案默认停留在 `proposals/` 审核后方入索引；FTS5 增量索引与 RepoMap SHA256 过期检测生效；Web UI 画布批注安全落盘 `.super-dev/ui-feedback/`。
  - 反例 / 不适用：空项目或尚未生成 `*-repo-map.json` 时 `REPO-MAP-001` 与 `standards_context` 静默跳过不制造误报阻断；任何记忆或 Hook 均不绕过文档确认门禁或预览确认门禁。
- **未验证/按决策免验事项**：
  - 编辑债务默认策略已按用户决定锁定为 `"advise"`；
  - 静态清扫分档规则已按维护者同意拆分为 `MECH-001 (critical)` + `MECH-002 (high)` + `REPO-MAP-001 (medium)`；
  - 跨真实宿主（Claude Code / Codex CLI / Gemini CLI）实机长会话压缩钩子体验按维护者决定保留为不验收。

## 决定与回退

- **决定**：采用（2026-11-27 经项目维护者明示确认 `CONTRIBUTION_POLICY.md` v1.1 口径收口、`edit_check_policy="advise"`、以及 `MECH-001 (critical)` / `MECH-002 (high)` / `REPO-MAP-001 (medium)` 分档策略，结合全量单元测试、集成/端到端套与实机浏览器画布验收证据合入）。
- **局部回退方案**：新增模块（`mechanical_sweep.py`、`edit_debt.py`、`hook_runner.py`、`standards_context.py`、`repair_capsule.py`）均高内聚独立，删除对应文件并撤回相关接入修改及本 `adoption.md`、测试文件即可完整退回基线 `4289b66`，不影响原有 9 阶段流水线与 `parking-lot` 功能。
