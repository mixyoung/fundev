# Tasks

- [x] **1.1: 项目接入判定**
  - 只有技能、规则或全局接入，执行普通编辑。
  - 验收条件: 由宿主处理，禁止自动接管。
  - 验证方法: 运行对应 DSH-01 的隔离 Python 或 Node 测试，并检查实际调用结果。
  - 证据位置: .fundev/evidence/tasks/dsh-project-governance/1.1.json
  - 影响范围: implementation
  - Refs: `REQ-001`

- [x] **1.2: 目标项目解析**
  - A 强制管理，B 未接入，切目录、进入子目录或跨目录编辑。
  - 验收条件: 按目标判定，独立仓库隔离，防止越界转移审批。
  - 验证方法: 运行对应 DSH-02 的隔离 Python 或 Node 测试，并检查实际调用结果。
  - 证据位置: .fundev/evidence/tasks/dsh-project-governance/1.2.json
  - 影响范围: implementation
  - Refs: `REQ-002`

- [x] **1.3: 统一状态与拦截**
  - 项目存在安装或工作流记录，查询状态及调用工具。
  - 验收条件: 模式、来源与实际决定一致，未知状态可解释。
  - 验证方法: 运行对应 DSH-03 的隔离 Python 或 Node 测试，并检查实际调用结果。
  - 证据位置: .fundev/evidence/tasks/dsh-project-governance/1.3.json
  - 影响范围: implementation
  - Refs: `REQ-003`

- [x] **1.4: 管理策略和升级**
  - 同一项目首次接入或升级，核对回执并切换模式。
  - 验收条件: 新默认按需，旧回执保留强制，更新保留其他范围。
  - 验证方法: 运行对应 DSH-04 的隔离 Python 或 Node 测试，并检查实际调用结果。
  - 证据位置: .fundev/evidence/tasks/dsh-project-governance/1.4.json
  - 影响范围: implementation
  - Refs: `REQ-004`

- [x] **1.5: 工作项生命周期**
  - 按需项目已有任务，进入等待、结束或重启。
  - 验收条件: 活跃时保护，终态释放，旧确认不能复用。
  - 验证方法: 运行对应 DSH-05 的隔离 Python 或 Node 测试，并检查实际调用结果。
  - 证据位置: .fundev/evidence/tasks/dsh-project-governance/1.5.json
  - 影响范围: implementation
  - Refs: `REQ-005`

- [x] **1.6: 工作项交接**
  - 两个会话请求同一任务，操作人按修订确认交接或取消。
  - 验收条件: 只有一方生效，原权限失效且不代为批准。
  - 验证方法: 运行对应 DSH-06 的隔离 Python 或 Node 测试，并检查实际调用结果。
  - 证据位置: .fundev/evidence/tasks/dsh-project-governance/1.6.json
  - 影响范围: implementation
  - Refs: `REQ-006`

- [x] **1.7: 可信查询**
  - 受管会话请求命令执行，提交只读查询或组合命令。
  - 验收条件: 只放行可验证的查询。
  - 验证方法: 运行对应 DSH-07 的隔离 Python 或 Node 测试，并检查实际调用结果。
  - 证据位置: .fundev/evidence/tasks/dsh-project-governance/1.7.json
  - 影响范围: implementation
  - Refs: `REQ-007`

- [x] **1.8: 统一命令行**
  - 选择 DSH 目标，运行 enforce 管理命令。
  - 验收条件: 别名一致，状态只读，模式修改限当前项目。
  - 验证方法: 运行对应 DSH-08 的隔离 Python 或 Node 测试，并检查实际调用结果。
  - 证据位置: .fundev/evidence/tasks/dsh-project-governance/1.8.json
  - 影响范围: implementation
  - Refs: `REQ-008`

- [x] **1.9: 宿主适配与交付核对**
  - 既有 Hook 和插件共存，核对其他宿主、版本及回退。
  - 验收条件: 旧接口兼容，不虚报能力；记录 CHANGELOG 与版本依据。
  - 验证方法: 运行对应 DSH-09 的隔离 Python 或 Node 测试，并检查实际调用结果。
  - 证据位置: .fundev/evidence/tasks/dsh-project-governance/1.9.json
  - 影响范围: implementation
  - Refs: `REQ-009`

- [x] **1.10: DSH 0.4.1 组件和工具适配**
  - 核对运行时、精确版本、真实路径和审批前后状态。
  - 验收条件: 支持本机预发布版，未验证版本仍被拒绝，跨项目目标受保护。
  - 验证方法: Python 版本检查及真实 DSH 组件和 Node 定向场景。
  - 证据位置: .fundev/evidence/tasks/dsh-project-governance/1.10.json
  - 影响范围: implementation
  - Refs: `REQ-010`

- [x] **1.11: 专项质量验证的文档绑定**
  - 对照项目级和专项级正式文档、版本及摘要。
  - 验收条件: 专项副本可独立验证，拒绝越界目标或变更后的文档。
  - 验证方法: 核验目标和文档一致性测试，再运行本次组件验证。
  - 证据位置: .fundev/evidence/tasks/dsh-project-governance/1.11.json
  - 影响范围: implementation
  - Refs: `REQ-011`
