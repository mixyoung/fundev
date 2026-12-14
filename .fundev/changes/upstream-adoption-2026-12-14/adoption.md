# 上游方法复核与增量吸纳

## 问题与现有覆盖

基线为 Fundev 4.1.1 的 2330a7a3。2026-12-14 用户要求复查重复和过度设计后，按上轮建议实施。沿用现有任务引用、源码清单、Hook 结果与发布证据。旧 demo 没有绑定工作项，本批独立记录，不推进它的确认状态。

原追溯器按行序重编号，英文注释就能命中，单个 TypeScript 测试文件还可能同时充当实现。结构化命令有局部脱敏，回调值、异常与被拦截命令的日志仍可能保留参数。巡检对未知路径、比较失败及文件列表截断的判断不足。

## 来源与适用条件

- [BMAD 7.2.0](https://github.com/bmad-code-org/BMAD-METHOD/releases/tag/v7.2.0) 提供原编号追溯思路。只在有明确编号时关联任务，保留无编号文档的兼容编号。中文义务句支持必须、不得和应当。
- [Agentic Workflow #936](https://github.com/gtrabanco/agentic-workflow/pull/936) 提供记录前脱敏思路。[工作树范围 #957](https://github.com/gtrabanco/agentic-workflow/pull/957) 与 [Superpowers 7.1.0](https://github.com/obra/superpowers/releases/tag/v7.1.0) 用于已有 Git 指南。无关工作树不参与清理。
- [Matt 测试替身](https://github.com/mattpocock/skills/blob/dc4eb4d7e5e8c7a6720fb10d7823984ad11b49bf/skills/engineering/tdd/SKILL.md) 只用于模拟外部依赖的测试。纯内部逻辑无需增加服务。
- [DSH 0.3.0-rc.1](https://github.com/deepseek-ai/deepseek-harness/releases/tag/dsh-v0.3.0-rc.1) 的工具注册和执行主机边界适用于受管会话。登记及观察限制见[更新台账](../../../docs/REFERENCE_UPDATES.md#review-20261214)。

## 取舍与核心影响

用同一追溯矩阵供 CLI 和规格检查读取，用同一代码过滤方法排除 Python 和 JS/TS 的注释与普通字面量。合规报告增加规则修订标记，旧缓存需重算。静态关联不证明断言有效、测试执行成功或业务验收通过。既有 50% 追溯检查、质量阈值、确认权与九阶段不变。测试夹具使用当前报告身份生成函数，保留旧规则报告拒绝用例。

受管 DSH 工作项拒绝跨执行主机复用本地授权，继续拒绝 run_code 并说明可用的原生模式。不扩大宿主版本声明。复用现有提问、发布阻断和按需检索能力，未增加签署流程、全局词表、代码地图默认加载或后台任务。只做本地变更，未获发布或外部写入授权。

## 改动范围

- .fundev/changes/upstream-adoption-2026-12-14/adoption.md
- docs/DSH_PLUGIN.md
- docs/REFERENCE_SOURCES.md
- docs/REFERENCE_UPDATES.md
- docs/references/.upstream_tracking.json
- docs/references/README.md
- docs/references/reader_wiki/REF-010-agentic-workflow.md
- fundev/cli_spec_mixin.py
- fundev/extensions/executor.py
- fundev/extensions/repair_capsule.py
- fundev/hooks/manager.py
- fundev/hooks/models.py
- fundev/integrations/dsh_plugin/index.js
- fundev/reviewers/spec_compliance.py
- fundev/specs/traceability.py
- fundev/specs/validator.py
- fundev/utils/redaction.py
- knowledge/development/01-standards/git-complete.md
- knowledge/testing/testing-strategy-deep-dive.md
- scripts/check_reference_updates.py
- tests/integration/dsh_native_scope.mjs
- tests/integration/dsh_write_gate.test.mjs
- tests/integration/test_cli.py
- tests/integration/test_web_api.py
- tests/unit/test_check_reference_updates.py
- tests/unit/test_compliance_evidence_identity.py
- tests/unit/test_hook_manager.py
- tests/unit/test_release_readiness.py
- tests/unit/test_traceability.py

## 验证与未验证

Windows、Python 3.13.12、Node 25.8.1。变更前 69 项既有检查通过，新增回归中追溯和脱敏 5 项失败、巡检 3 项失败。重放结果如下。

- 隔离用户目录后运行 pytest 的追溯、Spec、Hook、命令执行、巡检、合规缓存、扫描、DSH、贡献准则和发布就绪相关测试，另测 CLI 和 Web 发布就绪及证据包入口。初跑有临时 Git 初始化及隔离解释器导入失败，使用独立解释器与新测试目录复跑。两组发布入口均通过。
- node --test 覆盖 dsh_native_scope.mjs、dsh_setup.test.mjs、dsh_status_tool.test.mjs 和 dsh_write_gate.test.mjs。37 项通过，1 项 POSIX 用例跳过。使用本机 DSH 0.3.0-rc.1 命令组件和 Python Core，代理、文件操作及操作者输入为测试适配。未验证真实模型、桌面交互或 0.3.0 正式版。
- python -m build --no-isolation --wheel 构建后隔离安装，运行 spec trace orders --json。中文 PAY-042 保留任务 1.1，只有注释时关联率 0%，存在对应实现和测试符号时 100%，标明未验证执行和验收。脱敏用合成值验证，不声称能识别任意自由文本中的秘密。未重写历史日志。
- python scripts/check_reference_updates.py 复查 13 项，其中 10 个提交对齐，1 个观察，1 个独立文档，1 个身份未知。Ruff、Black、改动模块 mypy、仓库 Skill 同步检查通过。
- 分批定向 pytest 去重后 605 项通过，1 项 POSIX 专用用例跳过。DSH 与贡献准则组 440 项（含隔离复测），规格、巡检、Hook 和执行器组 111 项通过，证据与扫描组 50 项，CLI/Web 组 4 项。未运行全部 pytest。
- 在隔离源码副本运行 python -m fundev.cli_entry quality。首次候选 53.0 分，日志输出点触发 CQ-BE-001。改为直接记录已脱敏的 HookResult.output 并验证控制台输出后，基线与最终候选同为 55.8/100，均未达到 90 分。两份报告均有 27 个检查项。缺项为版本一致性、PRD、架构、使用体验文档、当前版本完成前验证证据。未补造文档或降低门槛。
- 本批 29 个文件单独运行 python scripts/check_contribution_policy.py --base 2330a7a3 通过。原工作区初检已有 5 个未跟踪宿主文件缺少归属记录，保留并单列。全部改动的产品模块与构建出的 wheel 逐文件一致。

## 决定与回退

按本轮授权局部采用。原有未跟踪的宿主文件不归本批认领。回退时仅反向应用本批差异，核对现存用户改动并重新生成相应版本的静态报告。若回退日志修复，需避免向旧版回调记录传递敏感内容。不得用旧报告替代新版本验收。
