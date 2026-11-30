# S04 采用记录：由实际执行结算待验证项

## 问题与现有覆盖

普通事件能观察编辑/工具通知，不能独立证明 Core 实际执行测试。原 `EditDebtTracker`、前置阈值、正式完成前验证及规范卡各有责任。当前改造复用这些已存在的能力，不把普通输入当执行授权，不把历史 `last_verification` 或清空账本当整项目通过。固定维护起点 `f89f0f9`，原正式候选证据不混用。

## 来源与适用条件

- [同版调研](../../../output/workspace-consolidation-2026-11-28-research.md) §2 与 §4：项目依赖、实际代码、原允许执行面，及本地维护/评审、PRD、架构取舍、测试、安全与制品门知识。使用有界执行、差集、失败与共享状态复核；不采用不适用的 Web 设计、云发布或额外鉴权服务。未更新知识库。
- `knowledge/00-governance/maintenance-policy.md` 与 `review-checklist.md` 适用于核心边界维护；`knowledge/testing/testing-strategy-deep-dive.md`、`knowledge/development/03-checklists/security-review-checklist.md` 适用于失败、并发、原锁、确定性命令/路径和安全审计；`knowledge/cicd/release-readiness-gate.md` 适用于制品及最终质量、回退；原产品术语、取舍见同版 PRD/架构。适用规则不因样例或外部经验而降级。
- 公开来源核对日期 2026-11-29：pytest 9.x 权威退出值、Ruff 集成、GitHub Checks/制品证明只作为语义与分层原则，不引入依赖、云集成或外部授权。现有参考环境 Python 3.13.12、pytest 9.0.3；Python ≥3.10 兼容目标不变。

## 取舍与核心影响

用户原监督宿主选择“按此方案开始”，来源 `msg_dfcb2dedc343`，原协调者以参考区 Core 入口代录。四文件摘要 `48bdbcad3ae5be69b5621ab2a38a67ca0a26a10409b4f24e66e3b6438da9bd75`。采用架构 B：普通事件只记账，开发期显式受限测试成功且覆盖/版本匹配才清相应债务。代价为有限启动校验、覆盖核对和原锁提交。只读/历史不授强标签；正式执行仅限原 `delivery`、其消费者和原 ≥90 分门/失败规则不变。未选择仅交付清理或独立执行服务。不增加确认权、信任服务、跨 OS 用户隔离、状态机、DSH、依赖、计划字段或真实环境权限。

本轮已进入 S04 实现与测试阶段，由当前会话维护下列已确认范围；未使用的允许路径不代表已修改。不同直接调用方仍须符合原方案，不能借记录扩大权限，不在另一采用记录重复认领。

本机 `output/workspace-consolidation-2026-11-28-execution-plan.md` 与原始验证报告按本地治理保留；`ledger.json` 为生成的只读影子状态，不是确认。保留 `.super-dev/parking-lot.json`，不加到索引、不改忽略规则。正式确认、个人配置、运行账本、既有锚点和证据保全材料不进本批提交。Web、扩展清单及 DSH 仅只读回归。

## 改动范围

- .super-dev/changes/workspace-consolidation-2026-11-28/adoption.md
- .super-dev/changes/workspace-consolidation-2026-11-28/change.yaml
- .super-dev/changes/workspace-consolidation-2026-11-28/checklist.md
- .super-dev/changes/workspace-consolidation-2026-11-28/plan.md
- .super-dev/changes/workspace-consolidation-2026-11-28/proposal.md
- .super-dev/changes/workspace-consolidation-2026-11-28/specs/workspace-consolidation-2026-11-28/spec.md
- .super-dev/changes/workspace-consolidation-2026-11-28/tasks.md
- super_dev/cli_governance_mixin.py
- super_dev/cli_parser_mixin.py
- super_dev/enforcement/debt_verification.py
- super_dev/enforcement/edit_debt.py
- super_dev/enforcement/hook_runner.py
- super_dev/enforcement/host_hooks.py
- super_dev/extensions/service.py
- super_dev/extensions/executor.py
- super_dev/extensions/pytest_receipt.py
- super_dev/orchestrator/standards_context.py
- super_dev/reviewers/validation_rules.py
- tests/extensions/test_fresh_verification_service.py
- tests/unit/test_edit_debt_verification.py
- tests/unit/test_s04_final_boundaries.py
- tests/unit/test_harness_engineering_adoption.py
- tests/unit/test_harness_integration_regressions.py

## 验证与未验证

### 2026-11-30 主线剩余内容补修（当前批次）

维护者最新明确要求完成剩余 S04 必要补修并合入；展示图片必须原样优先合入，由维护者最后在本机做使用测试与 DSH 实机验证，不运行虚拟机。本批从 `main=750a623` 继续，仅复制参考区冻结补丁中尚未合入的实现和静态维护资料，保留已合入的安全修正；不把旧任务勾选当本次验证，不复制运行账本、主状态、确认、个人配置或未跟踪停泊簿。

四项缺口已用7个真实执行/普通故障回归复现失败：隐藏 pytest 配置及 conftest 筛选在多重 quiet 下误清全文件、输出捕获目录链接、中断退出缺少回收回执、汇总报告写入失败丢失实际执行状态（含测试通过/失败两种）。修正采用：安装版 Core 的只读 pytest 收集观察器记录筛选前后节点及取消选择数，不再依赖终端汇总猜覆盖；捕获目录在 S04 预检与共享执行器内均检查；CLI SIGINT 转为取消事件且恢复旧处理器，共享执行器处理 KeyboardInterrupt 并回收进程树；汇总失败随已执行批次返回，由原结果消费者保存受阻/失败证据而不清账。原正式完成前验证默认不加载新增收集观察器，局部结果仍不写正式历史。

首轮7项回归已全部通过，输入摘要前后不变。后续加入完整 quiet 收集正例及收集记录缺失/损坏/错批次反例；完整定向组、原正式执行器、制品与 CI 的最终结果以 `output/s04-final-2026-11-30/` 实际日志为准。收集观察器只证明本次 pytest 的正常收集/筛选结果，不是针对同一 OS 用户任意篡改测试进程或文件系统的安全隔离。仍只结算有直接、完整测试文件覆盖的交集，生产文件缺明确映射时保留，不扩展为自动修复或整项目验收。

限定独立只读复核完成后发现一项额外显示问题：验证期间又发生编辑时，清账会正确受阻，但返回的待验证清单可能仍是运行前快照。两种正常通过/失败组合均先复现显示遗漏；现仅在返回前安全读取当前账本快照，不改清账权限、原子提交或未知写入状态。首次相邻组为155通过、2失败、1平台跳过，两项失败是原“不能手工宣称已验证”提示在接线时遗漏；已恢复该提示，不改原测试断言。首个302成员制品与源码逐字节一致，5个真实隔离制品CLI场景通过；此后有提示与快照修订，最终制品和组合结果重新核对，不沿用旧摘要宣称最终通过。

最终本机固定代码验证：`s04-final-regressions` 为159通过、1平台跳过，运行前后输入摘要不变；全生产Ruff、254文件Black检查、252模块Mypy、贡献范围、只读Skill同步及diff检查通过。Bandit中高危为0，低级别提示不冒称清零。`wheel-final` 的302个包成员与源码逐字节一致，4个帮助入口和5个隔离制品实际CLI场景均通过：直接覆盖正常清项、实际失败不清、无对应生产覆盖不清、等待门不启动、quiet筛选不误清。最终wheel SHA256为 `8bf71d00a8f49d0ea1c2e640aa7db42c039eb8247c10f67ebeca006f3613a1fc`，源码包为 `528c685dab95452df7403a139eece58b496906f143e17c0a1472eaef16a0902b`；不沿用首个制品摘要。跨平台完整CI和实际合入以对应PR记录为准，不把本机局部组相加成一次全仓通过。

### 以下为参考工作区原批次历史

起点 Git 树 `a134837c4d5b38b9ff09bb2fa8628977245689f3` 与同版文档状态已核对。实际命令、结果、完整日志及摘要存于 `output/s04-direct-2026-11-29/`，不以日志代替确认或正式质量。

截至 2026-11-30：普通 Hook 的 3 项真实命令回归、共享执行生命周期 9 项回归分别通过；新入口与完整正式服务的一轮为 58 通过、1 失败，失败为旧 `check-debt --command` 参数覆盖顶层命令名，已修正并等待同版重验。此前缺可选计划文件、临时项目误认父级 Git 身份的失败记录保留；项目身份不明确时拒绝，并增加待验证 Python 文件自身指纹，不放宽覆盖条件。仅从本次直接测试文件、隔离批次的实际用例报告取归属，节点/关键词筛选、混合跳过、目录目标、额外 `addopts` 或无对应生产映射均不扩大清除。

扩大的 `s04-targeted-regressions-v3` 因选集中含不在当前授权内的历史探针已停止，不作为通过或完整执行证明；后续 `s04-approved-regressions-v4` 明确列出正常/常规故障节点。全生产 Ruff 与 251 模块 Mypy 已通过；首次构建因独立 wheel 分发包未安装失败，复用已安装 Setuptools 内置 wheel 0.46.3 后，未下载依赖且未跳过声明检查，wheel/sdist 构建通过。制品实际 CLI、当前定向回归和独立复核尚待各自实证，不提前勾任务。

最终本轮结果（2026-11-30）：`s04-approved-regressions-v5` 实际 78 通过、0 失败、1 条既有弃用警告；执行前后 Python 源码/测试组合指纹均为 `cb1a421497e09e7d98af2e9ad6bc160588330223db5d5f2924b8b1d8bcfab5be`。它是限定选集，不是全仓或 DSH 验收。`s04-packaged-cli-v2` 对同版隔离安装后的真实命令执行 8 个场景：4 次预期成功退出 0、4 次预期失败/受阻退出 1。新旧命令的窄终端 JSON 折行缺陷已由制品实跑发现、修复，并通过 40/120 列回归和新制品重验。wheel/sdist/源码/安装目录的 301 个包文件逐字节一致；wheel 摘要 `ce1d5942fa01e229f60292b745cee79d6d68f51e9a6b0c74598e981647a353b3`，sdist 摘要 `9c063beb13ff972686629dde6f1010947dfb41e72f52b6aed8565323cec2328b`。

最终 Ruff、Mypy 251 模块、格式、贡献范围及只读 Skill 同步检查通过。Bandit 原始退出 1 保留：当前 6 条低级别提示与固定起点逐项相同、无新增；不是安全门清零。独立复核错误扩大范围后已停止，返回明确没有完成生产代码静态审查，因此仍不记独立复核或总质量通过。详细结果与待复核边界见 `output/s04-direct-2026-11-29/verification-handoff.md`。

禁止旧漏洞重放和新攻击复现；旧全量历史不充本轮。官方 A12、受保护审批、Git 预览等价身份、真实标准/SEEAI 与组合最终质量仍有原独立阻断；本项无 UI 不免除组合已有界面回归。未授权或未执行的合入、分支清理、部署、发布与真实 DSH 测试不记通过。

## 决定与回退

2026-11-30 最新执行授权覆盖下面历史批次禁止合入的范围：维护者明确要求补齐剩余 S04 后合入合理改动；代码合并不等待其后自行进行的 DSH 实机验收。保留原阶段/确认/质量语义及默认策略，不提高权限、不启动 DSH 或虚拟机。图片恢复已独立通过 PR33，字节与参考提交完全相同，不在 S04 中改图。S04 如需回退，仅撤显式验证入口、收集观察器和直接接线，保留已合入的普通通知不清账及必要执行器安全修复；不得还原旧误清路径或覆盖参考区原件。

2026-11-29 用户要求不再经串行 Orca 中转，由当前 Claude Code 会话直接操作。原协调者交接回执 `msg_303079b7bc04`，其会话已结束当前工作；原 Run 无活动派发，无未结束测试/构建。已保留同版方案确认、规格和未提交治理文件，未修改产品范围、文档批准或主线。当前会话是唯一生产写入者，独立复核仍须如实完成，不用作者自查冒充独立审查。

采用 B 并按所述第一方权限/阶段和原证据边界实施；用户的具体选择和版本如上，不据此允许正式门放行、外部操作或分支动作。同范围问题继续纠正并独立复验。若新显式动作必须回退，只撤接线和相应开发结果接口，保留普通事件不清除、诚实标签、原账本和原正式验证。不得恢复旧不可信的清除、重置整个工作区或把回退写成已实际发生。
