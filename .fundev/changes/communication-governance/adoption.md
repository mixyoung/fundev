# 沟通与表达治理

## 问题与现有覆盖

用户批准按前置研究分阶段实施。当前分支 b6871bb7 与主线 f66c6d25 内容相同。基线在普通路径能检索 309 份知识，在点开头的祖先目录下为零。同一阶段先查文案再查架构可能复用旧结果。安装包包含宿主基础语言提示，缺少专项案例。用户询问评分对象、运行历史与授权失败时，单靠润色无法还原真实状态。

## 来源与适用条件

复用 [ADR-REF-014](../../../docs/references/decisions/ADR-REF-014-oil-tone-adoption.md)、已有产品表达章节与 UX 引用、宿主技能、项目状态及报告。Humanizer-zh f4518a8eab97b8bfebc66a89d34320a89bef6930 提供按场景区分改写和保留的思路。2026-12-28 研究还对照了 Google 技术写作指南、Ant Design 中文文案、GOV.UK 错误提示与 Agent Skills 规范。外部资料只供参考，未安装第三方技能，未复制外部文案或个人语气。研究依据包括 [Humanizer-zh 的编辑边界](https://github.com/op7418/Humanizer-zh/blob/f4518a8eab97b8bfebc66a89d34320a89bef6930/SKILL.md)、[技术写作](https://developers.google.com/style)、[中文界面文案](https://ant.design/docs/spec/copywriting-cn/)、[错误恢复](https://design-system.service.gov.uk/components/error-message/)和[按需参考资料](https://agentskills.io/specification)。基线试验见本地 output/communication-governance-study/report.md。

## 取舍与核心影响

共享已有索引、状态及编译生成入口。对用户解释进度、故障、确认或交付结论时才给出相关案例。纯代码修改、只调整布局或精确引用不要求润色。案例不能产生授权、验收结果或质量分数。保留九阶段、冲刺差异、原有审批权和质量阈值。不增加外部服务或文风评分。通用写作方法仍由既有产品章节维护，四类随安装分发的案例在 fundev/data/communication 下维护，知识目录提供入口，宿主摘要来自同一案例。项目可按相同主题提供额外参考，不能通过文件写入给自身授权。普通和分层缓存按当前请求复用，目录只扫描项目可见普通文件。额外成本为文件元数据扫描及每次至多一个案例。保留完整权限说明后才计算分层提示预算。

## 改动范围

- .agents/skills/fundev-jam/SKILL.md
- .agents/skills/fundev/SKILL.md
- .claude/skills/fundev/SKILL.md
- .dsh/skills/fundev-jam/SKILL.md
- .dsh/skills/fundev/SKILL.md
- .fundev/changes/communication-governance/adoption.md
- docs/HARNESS_EXECUTION.md
- fundev/cli_governance_mixin.py
- fundev/cli_parser_mixin.py
- fundev/cli_release_quality_mixin.py
- fundev/communication.py
- fundev/creators/prompt_generator.py
- fundev/data/communication/confirmation.md
- fundev/data/communication/delivery.md
- fundev/data/communication/error.md
- fundev/data/communication/progress.md
- fundev/host_workflow_context.py
- fundev/orchestrator/engine.py
- fundev/orchestrator/knowledge_pusher.py
- fundev/proof_pack.py
- fundev/release_readiness.py
- fundev/reviewers/quality_gate.py
- fundev/skills/skill_template.py
- knowledge/00-governance/knowledge-map.md
- knowledge/communication/README.md
- plugins/fundev-claude/skills/fundev/SKILL.md
- plugins/fundev-codex/skills/fundev-jam/SKILL.md
- plugins/fundev-codex/skills/fundev/SKILL.md
- pyproject.toml
- tests/fixtures/communication_cases.json
- tests/support/communication_trial.py
- tests/unit/test_communication_knowledge.py

## 验证与未验证

- [x] 第一阶段。回归先复现 3 个失败，修复后 89 项通过，1 项因 Windows 无符号链接权限跳过。普通路径、当前 .codex 路径均找到 310/310 份知识（基线 309 份，本次新增目录说明），同阶段更换请求与冷启动结果一致。无项目知识的隔离 wheel 验证四个案例、六份宿主技能、安装刷新、卸载和保留手工编辑。
- [x] 第二阶段。提示、工作流、更新恢复、质量和交付报告回归 233 项通过。另一次跨模块测试 330 项通过，1 项跳过，覆盖有重叠。CLI 结构化输出曾被换行破坏，现用 JSON 解析复核。完整仓库复测发现确认阶段的第二次调用会带入无关规范，已补复现并修复。既有通用质量检查初轮与代码修改并发，扫描版本变化，该次结果作废。
- [x] 第三阶段。12 个对照场景加 4 个排除场景在本地工作树、普通目录、空知识项目上分别验证两种推送。基础规则与按需示例各编写 12 条同会话样稿，固定事实与两句上限。指定文字与反例检查均无差异，按现有估算方法平均增加约 288 个 Token。分层输出在该组试验中未超 4000 的估算预算。未做独立模型生成、真实用户盲读、真实追问次数统计或付费服务验证，不能断言表达质量提升。
- 本地试验可用 python -m tests.support.communication_trial --output output/communication-evaluation 生成两组输入，提供 --responses 后生成隐藏分组的阅读材料和独立答案表。定向测试、隔离安装和对照结果保存在 output/communication-evaluation 下。更改仅限当前工作树，未发布，未对其他项目做升级。

## 决定与回退

按用户同意实施的三阶段范围推进。正式采用结论、合并和发版分别以实际记录为准。撤回只针对本批文件及相应生成副本，保留项目知识、历史证据和原有确认。
