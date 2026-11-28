# ADR-REF-015: UMA Studio (`REF-015`) 与 DeepSeek Harness (`REF-011`) 工程机制吸收边界

- **状态**：已采纳（2026-11-26）
- **关联来源**：`REF-015` (UMA Studio `1.0.1-beta.4`)、`REF-011` (DeepSeek Harness `0.2.2-rc.5`)
- **上游变更记录**：[`.super-dev/changes/uma-harness-adoption-2026-11-26/adoption.md`](../../../.super-dev/changes/uma-harness-adoption-2026-11-26/adoption.md)

## 1. 背景

UMA Studio 基于 DeepSeek Harness (`0.2.2-rc.5`) 构建，围绕“长会话防漂移、编辑债务验证、机械静态清扫、可审核记忆、增量检索与界面可视化反馈”提供了成熟的 AI Harness 工程实践。Super Dev 作为宿主内的方法治理、知识工程、规范检查与质量门禁层，需要判断哪些机制应吸收、如何以零重型外部依赖的纯 Python 方式落地，以及必须守住的架构红线。

## 2. 决策结论

我们决定**吸收上述 7 项确定的 Harness 工程机制，并全部实现为 Super Dev 原生纯 Python 治理模块、宿主钩子配置、静态评审规则与本地控制台 UI 增强**；**坚决不引入外部 LLM Agent 运行程序、Node/Electron 运行时，也不引入平行于 9 阶段主流程的第二套主开发生命周期状态机**。

## 3. 架构红线与兼容约束

1. **单主流程、单写入者**：
   - `.super-dev/primary-task.json`（主目标锚点）、`.super-dev/edit-debt.json`（编辑债务台账）、`.super-dev/knowledge-index.db`（FTS5 派生索引）、`.super-dev/memory/proposals/`（待审核记忆提案）均属于主流程附庸账本/索引，不得修改或替代 `.super-dev/workflow-state.json` 的 9 阶段单主状态机。
   - 文档确认门禁（`docs_confirm`）与预览确认门禁（`preview_confirm`）继续保持硬约束，不得通过钩子或自动记忆绕过。
2. **纯 Python 标准库优先**：
   - 知识检索增量索引直接使用 Python 标准库 `sqlite3` 搭配内置 `fts5`，不增加 Rust/Node 或重型向量库依赖；
   - 机械清扫基于 Python `ast`/`tokenize` 及跨语言正则，与既有 `dependency_graph.py` 和 `ValidationRuleEngine` 复用融合。
3. **诚实可验证性**：
   - 未通过最新产物指纹验证的标准与检查强制标注 `[verification: not-run]`；
   - 历史经验召回强制包裹 `<historical-experience trust="untrusted-reference" verify-against-source="required">`，要求宿主执行前对照当前源码与规范文件核验。
