# Proposal

## S04：基于实际受限测试清除待验证项

## Description
收口普通宿主事件的清除和强标签；由已获准操作者在原许可开发阶段显式运行现有受限计划，仅删除本次确有覆盖、写入时仍匹配的待验证项。

## Motivation
工具事件通知不能证明 Core 观察到实际测试，局部开发结果也不能代替正式验收。保留原提醒、严格编辑前置、完成前验证与正式门禁。

## Impact
仅现有 Core 治理、宿主 Hook、待验证账本、执行内核复用、规范卡和相邻测试。无新增 UI、API、DSH 能力、计划字段或全局配置；完整组合验证与主线收敛另按原门禁。

## Source and authorization

- 标准演进（`evolve`），正式工作项和变更同为 `workspace-consolidation-2026-11-28`。参考分支起点 `f89f0f9a9bdd19076721336b408dbaaa4991a48b`，树 `a134837c4d5b38b9ff09bb2fa8628977245689f3`。
- [同版 Core 确认](../../review-state/document-confirmation.json)绑定组合摘要 `48bdbcad3ae5be69b5621ab2a38a67ca0a26a10409b4f24e66e3b6438da9bd75`。用户在原监督宿主选择“按此方案开始”，由 `msg_dfcb2dedc343` 转达、原协调者在参考区用 Core 代录；仅推进 S04 规格、实施、限定实跑和独立复验，不是 DSH 原生授权或合入批准。该本地确认文件不进入候选提交。
- [已确认文档](../../../output/workspace-consolidation-2026-11-28-prd.md)、[规格](specs/workspace-consolidation-2026-11-28/spec.md)、[执行路线图](../../../output/workspace-consolidation-2026-11-28-execution-plan.md)、[采用记录](adoption.md)、[任务](tasks.md)。不重启其他工作项；已有 `PARK-001` 至 `PARK-004` 的最终依赖保持。
