# Tasks

- [x] **1.1: 按任务选取沟通知识并保留事实**
  - KnowledgePusher 在隐藏父目录中读取公开知识，按请求和文件变化更新选择。沟通案例不得赋予确认权。
  - 验收条件: 选择与当前请求一致，未写入任何审批。
  - 验证方法: 运行 tests/unit/test_communication_knowledge.py 中的相关用例并将 JUnit 明细与实现文件绑定。
  - 证据位置: .fundev/evidence/tasks/quality-governance/1.1.json
  - 影响范围: implementation
  - Refs: `REQ-001`

- [x] **1.2: 隔离项目与工作项的评分证据**
  - quality_target 与 QualityGateChecker 只汇总当前目标的适用检查。缺失、过期、其他项目的通过结果均不能替代必检项。
  - 验收条件: 只显示当前项目或工作项的结果，明确缺口和扣分原因。
  - 验证方法: 运行 tests/unit/test_quality_scope.py 中的相关用例并将 JUnit 明细与实现文件绑定。
  - 证据位置: .fundev/evidence/tasks/quality-governance/1.2.json
  - 影响范围: implementation
  - Refs: `REQ-002`

- [x] **1.3: 在交付与审查页查看和刷新质量报告**
  - QualityReport 使用已授权的本地 API 展示目标、阈值、评分、历史与逐项建议。查看报告不触发验证或发布。
  - 验收条件: 空状态说明操作方法，得分、未通过原因和历史标识与数据一致。
  - 验证方法: 运行 tests/integration/test_project_quality_web.py 中的相关用例并将 JUnit 明细与实现文件绑定。
  - 证据位置: .fundev/evidence/tasks/quality-governance/1.3.json
  - 影响范围: frontend
  - Refs: `REQ-003`

- [x] **1.4: 隔离验证目录并拒绝过期发布证据**
  - ExtensionService 将普通临时目录和 pytest 目录隔离于外层仓库。ReleaseReadinessEvaluator 在同一次只读评估内共享快照，结束时再次核对版本。
  - 验收条件: 未初始化时不继承外层仓库，新仓库可识别。评估中源码变化触发关键失败。
  - 验证方法: 运行 tests/extensions/test_fresh_verification_service.py、tests/unit/test_release_readiness_enhanced.py 中的相关用例并将 JUnit 明细与实现文件绑定。
  - 证据位置: .fundev/evidence/tasks/quality-governance/1.4.json
  - 影响范围: implementation
  - Refs: `REQ-004`

- [x] **1.5: 将组件验证绑定到已确认的目标**
  - verification_target 核对当前工作项与文档确认，证据包和发布检查在配置或任务记录变化后拒绝旧报告。
  - 验收条件: 拒绝越界写入，旧报告失效。四类组件分别提供原始记录。
  - 验证方法: 运行 tests/unit/test_quality_scope.py、tests/unit/test_proof_pack_enhanced.py 中的相关用例并将 JUnit 明细与实现文件绑定。
  - 证据位置: .fundev/evidence/tasks/quality-governance/1.5.json
  - 影响范围: implementation
  - Refs: `REQ-005`
