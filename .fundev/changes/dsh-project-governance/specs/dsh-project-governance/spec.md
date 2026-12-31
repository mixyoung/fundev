# DSH 项目管理范围

## Purpose

依据已确认三份文档，区分能力、接入和工作项授权。

## ADDED Requirements

### Requirement: REQ-001 项目接入判定

SHALL 落实 DSH-01，由宿主处理，禁止自动接管。

实现入口为 `fundev/project_policy.py#describe_policy`、 `fundev/integrations/dsh_plugin/policy.js#projectAt`。

#### Scenario: 项目接入判定

- GIVEN 只有技能、规则或全局接入
- WHEN 执行普通编辑
- THEN 由宿主处理，禁止自动接管。

### Requirement: REQ-002 目标项目解析

SHALL 落实 DSH-02，按目标判定，独立仓库隔离，防止越界转移审批。

实现入口为 `fundev/integrations/dsh_plugin/policy.js#locations`、 `fundev/integrations/dsh_plugin/policy.js#observation`、 `fundev/project_policy.py#project_root`。

#### Scenario: 目标项目解析

- GIVEN A 强制管理，B 未接入
- WHEN 切目录、进入子目录或跨目录编辑
- THEN 按目标判定，独立仓库隔离，防止越界转移审批。

### Requirement: REQ-003 统一状态与拦截

SHALL 落实 DSH-03，模式、来源与实际决定一致，未知状态可解释。

实现入口为 `fundev/integrations/dsh_plugin_snapshot.py#collect_snapshot`、 `fundev/integrations/dsh_plugin/index.js#projectPolicy`、 `fundev/project_policy.py#describe_policy`。

#### Scenario: 统一状态与拦截

- GIVEN 项目存在安装或工作流记录
- WHEN 查询状态及调用工具
- THEN 模式、来源与实际决定一致，未知状态可解释。

### Requirement: REQ-004 管理策略和升级

SHALL 落实 DSH-04，新默认按需，旧回执保留强制，更新保留其他范围。

实现入口为 `fundev/integrations/install_manifest.py#record_install_manifest`、 `fundev/project_policy.py#change_mode`。

#### Scenario: 管理策略和升级

- GIVEN 同一项目首次接入或升级
- WHEN 核对回执并切换模式
- THEN 新默认按需，旧回执保留强制，更新保留其他范围。

### Requirement: REQ-005 工作项生命周期

SHALL 落实 DSH-05，活跃时保护，终态释放，旧确认不能复用。

实现入口为 `fundev/project_policy.py#lifecycle`、 `fundev/work_item_identity.py#start_dsh_work_item`、 `fundev/integrations/dsh_plugin_bridge.py#apply_request`。

#### Scenario: 工作项生命周期

- GIVEN 按需项目已有任务
- WHEN 进入等待、结束或重启
- THEN 活跃时保护，终态释放，旧确认不能复用。

### Requirement: REQ-006 工作项交接

SHALL 落实 DSH-06，只有一方生效，原权限失效且不代为批准。

实现入口为 `fundev/dsh_operator.py#request_handoff`、 `fundev/dsh_operator.py#operate`。

#### Scenario: 工作项交接

- GIVEN 两个会话请求同一任务
- WHEN 操作人按修订确认交接或取消
- THEN 只有一方生效，原权限失效且不代为批准。

### Requirement: REQ-007 可信查询

SHALL 落实 DSH-07，只放行可验证的查询。

实现入口为 `fundev/integrations/dsh_plugin/policy.js#readQuery`、 `fundev/integrations/dsh_plugin/index.js#unbound`。

#### Scenario: 可信查询

- GIVEN 受管会话请求命令执行
- WHEN 提交只读查询或组合命令
- THEN 只放行可验证的查询。

### Requirement: REQ-008 统一命令行

SHALL 落实 DSH-08，别名一致，状态只读，模式修改限当前项目。

实现入口为 `fundev/cli_governance_mixin.py#_project_enforcement`、 `fundev/project_policy.py#policy_text`。

#### Scenario: 统一命令行

- GIVEN 选择 DSH 目标
- WHEN 运行 enforce 管理命令
- THEN 别名一致，状态只读，模式修改限当前项目。

### Requirement: REQ-009 宿主适配与交付核对

SHALL 落实 DSH-09，旧接口兼容，不虚报能力；记录 CHANGELOG 与版本依据。

实现入口为 `fundev/enforcement/native_gate.py#check_tool`、 `fundev/enforcement/hook_runner.py#run_hook_event`。

#### Scenario: 宿主适配与交付核对

- GIVEN 既有 Hook 和插件共存
- WHEN 核对其他宿主、版本及回退
- THEN 旧接口兼容，不虚报能力；记录 CHANGELOG 与版本依据。

### Requirement: REQ-010 适配本机 DSH 0.4.1 预发布版本

SHALL 精确支持 0.4.1-alpha.1，并按真实宿主文件和终端工具语义核验执行范围。实现入口为 `fundev/integrations/dsh_plugin_copy.py#_compatible`、`fundev/integrations/dsh_plugin/policy.js#locations`、`fundev/integrations/dsh_plugin/policy.js#observation`。

#### Scenario: 宿主行为与版本边界

- GIVEN 用户机器已安装 0.4.1-alpha.1
- WHEN 调度原生工具、处理跨目录补丁或在审批期间切换上下文
- THEN 支持该构建并拒绝授权漂移，不放行未验证版本。

### Requirement: REQ-011 专项验收保留已确认文档

SHALL 专项验收仅使用已绑定且确认摘要完整的专项文档，项目级验收核对正式文档。实现入口为 `scripts/verify_fundev_project.py#sync_documents`、`scripts/verify_fundev_project.py#verification_target`。

#### Scenario: 专项材料和项目材料隔离

- GIVEN 当前工作项已有三文档与调研的确认
- WHEN 运行组件验证，或切换目标、修改文档后重试
- THEN 使用真实组件和有效绑定，不重写文档，错误目标及过期确认不得通过。
