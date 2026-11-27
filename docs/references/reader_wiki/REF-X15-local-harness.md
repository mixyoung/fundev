# REF-X15: LocalHarness

> **核心定位**：基于 DeepSeek Harness (`0.2.2-rc.5`) 内核重构的交互式桌面 AI 编程工作室（TUI + React/Electron GUI + 可视化批注），为开发者提供可中断、可审计、上下文可重定位的 AI 编码驾驭台。

| 属性 | 说明 |
| --- | --- |
| **来源标识** | `REF-X15` |
| **本地观测版本** | LocalHarness `1.0.1-beta.4`（内嵌 `deepseek-harness` `0.2.2-rc.5` 内核，commit `5bb558e3`） |
| **参考日期** | `2026-11-26` |
| **参考状态** | 🟢 **已参考·部分吸收**（仅吸收 Harness 确定性治理、账本追踪、记忆审核、增量检索与 UI 意图检查机制，不引入其外部 TUI/Electron 运行时与独立调度状态机） |
| **关联决议** | [ADR-REF-X15: LocalHarness 工程机制吸收边界](../decisions/ADR-REF-X15-local-harness-harness-adoption.md) |

---

## 1. 组件对照与设计哲学（vs DeepSeek Harness 0.2.2-rc.5）

1. **双形态驱动（Drive Model）**：在 DSH 无头/CLI Agent 内核之上增加本地 React/Vite 工作台，面向希望直接查看 diff、会话事件与页面截图标注的开发者。
2. **上下文护栏（Context Engineering）**：
   - 主任务防漂移：压缩后强制注入不可变主目标锚点与紧凑重定位卡片；
   - 技术栈标准就近注入：基于项目清单文件生成紧凑编码标准卡片，并显式标记 `[verification: not-run]` 防止“假设已通过”；
   - 持久记忆审慎召回：区分待审核提案与已批准记忆（`propose -> approve`），并自动抽取检查 `FAIL -> PASS` 修复胶囊，召回内容以非可信引用包裹以防过期记忆污染。
3. **编辑债务与机械扫描（Edit Debt & Mechanical Sweep）**：
   - 将文件修改视为待验证“编辑债务”，支持多宿主钩子追踪、定期反漂移提醒与测试通过清零；
   - 提供确定性的跨语言占位符、坏导入与内联密钥静态清扫，以及变更影响范围测试路由。

---

## 2. Super Dev 吸收边界结论

- ✅ **已吸收（纯 Python 治理与静态检查）**：
  1. 机械清扫（`mechanical_sweep.py`）与变更影响范围筛选，接入 `ValidationRuleEngine` / `QualityGateChecker`；
  2. 编辑债务追踪（`edit_debt.py`）、通用钩子运行器（`hook_runner.py`）与多宿主钩子生成；
  3. 会话压缩重定位与不可变主目标锚点（`.super-dev/primary-task.json`、`reorient`）；
  4. 项目清单驱动的紧凑技术标准注入（`standards_context.py`）与 `[verification: not-run]` 诚实门禁；
  5. `propose -> approve` 记忆提案审核门、`FAIL -> PASS` 修复胶囊与 `<historical-experience>` 不可信包裹；
  6. 零外部依赖的 SQLite `fts5` + BM25 增量知识索引，以及 RepoMap `file_sha256` 过期锚点检测；
  7. 正交 `surface_intent`（`operate | persuade | read | experience`）UI 评审维度与控制台图片画布批注工具。
- 🛑 **坚决拒绝**：
  1. 不引入 LocalHarness / DeepSeek Harness 独立 Node/React/Electron 运行时或外部 Agent 进程；
  2. 不引入外部第二套主开发生命周期状态机，所有新状态均为绑定主门禁的轻量台账或只读索引，保持单写入者与 9 阶段主流程；
  3. 不允许以任何外部记忆或自动建议跳过文档确认门禁、预览确认门禁与质量门禁。
