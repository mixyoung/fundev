# Fundev 评分与交付证据

## Purpose

用户能确认报告检查了哪个目标、为什么失分、哪些结果仍不能据以交付。依据为 docs/product 中确认的产品需求、技术架构和使用体验。

## ADDED Requirements

### Requirement: REQ-001 按任务选取沟通知识并保留事实

SHALL 知识推送器（KnowledgePusher）的普通与分层入口（push、push_layered）在隐藏父目录中读取公开知识，按请求和文件变化更新选择。沟通案例不得赋予确认权。

#### Scenario: 按任务选取沟通知识并保留事实

- GIVEN 在隐藏父目录中先后询问界面文案与数据库
- WHEN 同阶段切换请求或更新本地资料
- THEN 选择与当前请求一致，未写入任何审批。

追溯到 F02。实现位于 fundev/orchestrator/knowledge_pusher.py、fundev/communication.py。验证见 tests/unit/test_communication_knowledge.py。

### Requirement: REQ-002 隔离项目与工作项的评分证据

SHALL 评分目标选择（quality_target）、组件检查（component_checks）和质量检查器（QualityGateChecker）只汇总当前目标的适用检查。缺失、过期、其他项目的通过结果均不能替代必检项。

#### Scenario: 隔离项目与工作项的评分证据

- GIVEN 两个项目有同名报告，或当前工作项未绑定
- WHEN 重新检查并修改一份依赖
- THEN 只显示当前项目或工作项的结果，明确缺口和扣分原因。

追溯到 F01、F03。实现位于 fundev/reviewers/quality_scope.py、fundev/reviewers/quality_gate.py。验证见 tests/unit/test_quality_scope.py。

### Requirement: REQ-003 在交付与审查页查看和刷新质量报告

SHALL 质量面板（QualityReport）通过已授权的本地接口读取报告（read_quality_record），展示保存时（save_quality_record）记录的目标、阈值、评分、历史与逐项建议。查看报告不触发验证或发布。

#### Scenario: 在交付与审查页查看和刷新质量报告

- GIVEN 打开工作台并进入交付与审查
- WHEN 查看空报告，再加载历史和当前报告，使用键盘展开明细
- THEN 空状态说明操作方法，得分、未通过原因和历史标识与数据一致。

追溯到 F03。实现位于 fundev/web/frontend/src/components/QualityReport.tsx、fundev/reviewers/quality_records.py。验证见 tests/integration/test_project_quality_web.py。

### Requirement: REQ-004 隔离验证目录并拒绝过期发布证据

SHALL 验证服务（ExtensionService.run_fresh_verification）将普通临时目录和 pytest 目录隔离于外层仓库。ReleaseReadinessEvaluator 在同一次只读评估内共享快照，结束时再次核对版本。

#### Scenario: 隔离验证目录并拒绝过期发布证据

- GIVEN 验证计划在 Git 工作树内创建两类临时项目
- WHEN 先检查未初始化的项目，随后初始化内部仓库，并在独立评估中更改源码
- THEN 未初始化时不继承外层仓库，新仓库可识别。评估中源码变化触发关键失败。

追溯到 F04。实现位于 fundev/extensions/service.py、fundev/release_readiness.py、fundev/reviewers/ui_review_evidence.py。验证见 tests/extensions/test_fresh_verification_service.py、tests/unit/test_release_readiness_enhanced.py。

### Requirement: REQ-005 将组件验证绑定到已确认的目标

SHALL 验证脚本（verify_fundev_project.verification_target）核对当前工作项与文档确认，证据包（ProofPackBuilder）和发布检查（ReleaseReadinessEvaluator）在配置或任务记录变化后拒绝旧报告。

#### Scenario: 将组件验证绑定到已确认的目标

- GIVEN 同一版本存在项目级及工作项级报告
- WHEN 尝试写入不同标识、修订文档或更改任务输入
- THEN 拒绝越界写入，旧报告失效。四类组件分别提供原始记录。

追溯到 F01、F04。实现位于 scripts/verify_fundev_project.py、fundev/reviewers/fresh_verification_evidence.py。验证见 tests/unit/test_quality_scope.py、tests/unit/test_proof_pack_enhanced.py。
