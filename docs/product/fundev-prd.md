# Fundev 产品需求

产品版本：5.4.0

## 产品愿景与用户

Fundev 为使用编程助手的开发者、产品负责人和审查人员提供可恢复、可验证的研发流程。用户保留产品决策、文档确认、适用的前端预览确认和发布权。宿主负责模型、代码和工具执行。产品在本地组织工作项、检查证据并解释结论。

用户在多个仓库切换时，需要知道一个分数检查了谁、还缺什么、能否继续。开发人员需要从未完成的任务恢复，不反复确认已经完成且仍有效的工作。审查人员要核对可重放的原始结果。

## 功能需求

### F01 项目、阶段与确认

- 进入项目时，工作流概览应显示当前工作项和已完成的阶段。控制台运行历史只列出相应的 Web 或 API 运行，历史为空时仍能查看开发工具中的进度。 实现依据 `fundev/workflow_state.py#detect_pipeline_summary`、`fundev/web/api.py#list_workflow_runs`。
- 用户修订文档后，旧确认不能继续授权后续阶段。文档通过后再创建规格和任务，界面项目在适用的预览确认前不得进入后端实施。 实现依据 `fundev/workflow_guard.py#require_docs_confirmation`、`fundev/workflow_guard.py#require_preview_confirmation`。
- 标准模式提供需求调研、核心文档、文档确认、规格、前端、预览确认、后端、质量和交付九个阶段。冲刺模式按单独的紧凑合同执行。命令行项目无界面时仍要描述使用体验。 实现依据 `fundev/workflow_contract.py#WorkflowContractSpec`。

### F02 项目知识与工作交接

- 对同一阶段的不同请求分别选择知识。用户切换项目、修订文件或者更换技术栈后，不能沿用已失效的结果。示例只提供表达方法。 实现依据 `fundev/orchestrator/knowledge_pusher.py#KnowledgePusher`。
- 保存交接时记录已定事项、原始证据、失败原因与下一步。恢复时检查任务身份和修订号，不能由交接记录推断用户同意。 实现依据 `fundev/session/handoff.py#save_handoff`。

### F03 质量检查与解释

- 运行质量检查后，命令行、报告与本地控制台显示同一评估对象、阈值、得分和失败项。当前工作项缺失时，不能按最近修改时间猜测其他变更。 实现依据 `fundev/reviewers/quality_scope.py#quality_target`、`fundev/reviewers/quality_gate.py#QualityGateChecker`。
- 质量报告分别列出已验证、未通过、受阻、未验证和不适用的检查。知识检索和不适用的检查不参与加权分。未验证的情况不得计作通过。 实现依据 `fundev/reviewers/quality_gate_models.py#QualityCheck`。
- 对命令行工具附带的 API、Web 控制台和宿主插件，按真实入口识别组成部分并要求分别提供当前代码的验证结果。不能只看主命令是否启动。 实现依据 `fundev/reviewers/quality_scope.py#components`、`fundev/reviewers/quality_scope.py#component_checks`。
- 当用户需要判断整改优先级时，显示各项实际扣分、证据位置及下一步。展示同一目标过去的检查记录，过期结果标记为历史，禁止沿用历史通过状态。 实现依据 `fundev/reviewers/quality_records.py#read_quality_record`、`fundev/web/frontend/src/components/QualityReport.tsx#QualityReport`。

### F04 交付与宿主

- 用户可在命令行检查发布就绪状态，在控制台下载对应项目的归档。检查、下载与实际发布分别操作，任一动作都不能自动推导另一项已成功。 实现依据 `fundev/release_readiness.py#ReleaseReadinessEvaluator`、`fundev/web/api.py#download_workflow_artifacts_archive`。
- 安装或升级宿主技能时识别文件归属；如有用户修改，保留现场。连接失败时区分服务响应、授权失败和结果未知。 实现依据 `fundev/update_hosts.py#refresh_hosts`。

## 验收标准

| 编号 | 前置条件 | 用户操作 | 可观察结果 |
| --- | --- | --- | --- |
| F01 | 两个项目具有同名变更 | 切换项目后读取记录 | 当前目录、工作项及确认一致，不显示前一个项目的结论 |
| F02 | 在隐藏父目录下打开项目 | 连续询问文案与数据库问题 | 两次查询分别与冷启动结果一致，隐藏的内部资料不外泄 |
| F03 | 已有 Python 项目，附带控制台和插件 | 检查两次并改变一份测试输入 | 首次显示完整明细，变更后旧证据不可冒充当前验证 |
| F03 | 总分超过阈值但必需验证受阻 | 打开交付与审查 | 报告解释受阻原因，没有已通过的误导提示 |
| F04 | 用户只允许本地检查 | 执行就绪评估 | 生成检查结果，远端版本和软件包保持不变 |

## 用户到专业交付统一协议

先按用户目标和已有证据确认范围。只有报告的原始证据、测试范围和审批都满足当前合同，才可给出对应结论。对未知情况直接说明缺口、恢复方式和影响，不替用户作决定。

## 联网研究证据与方案对比

[调研记录](fundev-research.md)比较按条件放行与综合评分、历史和重试、宿主参考资料的分发。采纳按条件放行和可追溯历史，并保留加权分用于排序。用户不能仅凭分数决定发版。

## 关键决策账本

产品版本遵循 SemVer，由仓库包清单维护。用户批准此次纠正评分口径，不改变 90 分项目门槛或发布权限。保留 Web 工作台与命令行，已有项目无需重建。对于无法自动判断的语义、用户理解或独立审查，显示待核实范围。
