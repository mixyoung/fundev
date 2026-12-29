# 宿主接入与项目分类

## ADDED Requirements

### Requirement: REQ-001 全部宿主
SHALL 仍列出全部受支持工具和接入步骤。

实现位置见`fundev/web/frontend/src/Tools.tsx#HostsPanel`、`fundev/web/api.py#project_hosts`。

#### Scenario 1: 全部宿主
- GIVEN 项目没有接入记录
- WHEN 进入宿主生态
- THEN 仍列出全部受支持工具和接入步骤

### Requirement: REQ-002 接入筛选
SHALL 只显示匹配项，校验失败时不得将状态推断为未接入。

实现位置见`fundev/web/frontend/src/catalogView.ts#combineHosts`、`fundev/web/frontend/src/catalogView.ts#findHosts`。

#### Scenario 1: 接入筛选
- GIVEN 当前项目清单可用或读取失败
- WHEN 组合类型、状态、名称条件
- THEN 只显示匹配项，校验失败时不得将状态推断为未接入

### Requirement: REQ-003 命令与诊断
SHALL 显示准确入口，选择过程不会写入或误用上个结果。

实现位置见`fundev/web/frontend/src/components/HostRow.tsx#HostRow`、`fundev/web/frontend/src/components/HostDetails.tsx#HostDetails`。

#### Scenario 1: 命令与诊断
- GIVEN 存在可选宿主
- WHEN 打开行再切换工具
- THEN 显示准确入口，选择过程不会写入或误用上个结果

### Requirement: REQ-004 交付目标
SHALL 说明用途且保留已选技术。

实现位置见`fundev/catalogs.py#project_platform_catalog`、`fundev/web/api.py#run_workflow`。

#### Scenario 1: 交付目标
- GIVEN 初始化项目
- WHEN 更改目标平台
- THEN 说明用途且保留已选技术

### Requirement: REQ-005 前端选项
SHALL 可找到完整清单，工作流运行目录保持原样。

实现位置见`fundev/catalogs.py#init_frontend_catalog`、`fundev/web/frontend/src/catalogView.ts#frontendChoices`。

#### Scenario 1: 前端选项
- GIVEN 服务给出完整初始化目录
- WHEN 切换推荐和全部
- THEN 可找到完整清单，工作流运行目录保持原样

### Requirement: REQ-006 行业和场景
SHALL 两个字段独立可核对。

实现位置见`fundev/web/frontend/src/components/ProjectContext.tsx#ProjectContext`、`fundev/web/api.py#init_project`。

#### Scenario 1: 行业和场景
- GIVEN 支持新版分类
- WHEN 选择行业、场景或输入自定义值
- THEN 两个字段独立可核对

### Requirement: REQ-007 兼容性
SHALL 保留自定义值和旧选项，旧服务不发行业新字段。

实现位置见`fundev/web/frontend/src/workflow.ts#describeChanges`、`fundev/web/api.py#update_config`。

#### Scenario 1: 兼容性
- GIVEN 读取已有配置或旧版服务
- WHEN 查看或保存单一改动
- THEN 保留自定义值和旧选项，旧服务不发行业新字段
