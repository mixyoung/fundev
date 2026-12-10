# 升级机制证据驱动修复吸纳记录

## 问题与现有覆盖

本机从 Super Dev 2.6.0 升级到 2.7.2 时，发现以下真实缺口：用户级代理被错误地用通用协议模板比对；OpenCode 和 Copilot 的用户目录声明不能命中专用代理渲染器；一个 DSH 目录联接会中止整批宿主刷新；简单 `uv tool` 附加依赖会导致更新器拒绝升级；当前官方托管块缺少历史清单时无法被安全采纳；整块官方文件刷新后没有后续升级所需的所有权记录；Claude 代理的描述前置块不是合法 YAML。

现有发布通道已经具备固定 fork、wheel SHA256、元数据与 Python 约束检查、新进程包文件校验、原子写入、备份和部分托管块所有权记录。本 change 复用这些能力，不新建第二套升级账本，不修改九阶段流程、文档确认门、预览确认门或质量阈值。

## 来源与适用条件

来源为 2026-12-09 本机实际升级、逐文件历史模板比对和用户在本次任务中明确批准的修复范围，无外部知识或方法来源。历史比对覆盖本机 Git 标签 2.4.0、2.5.0、2.5.1、2.6.0、2.7.0、2.7.1、2.7.2；23 个未自动迁移文件中，21 个精确匹配官方历史模板，2 个 Trae 技能文件与旧官方规则文本逐字节相同。

适用于已存在且能证明归属的 Markdown/MDC/TOML 宿主文本，以及 `uv-receipt.toml` 中可以无损序列化为 PEP 508 的附加依赖。未知或用户修改内容继续跳过；目录联接和符号链接默认不跟随；缺失的 DSH 或其他宿主接入不自动创建；直接 Git、路径或其他无法可靠保留的附加依赖来源仍需手工升级。以上适用条件不授权发布、部署或真实宿主认证。

## 取舍与核心影响

采用“证据充分才迁移”的保守实现：

- 用户级代理传入完整宿主后缀，复用安装器既有 `_build_file_content` 分支；OpenCode 与 Copilot 的真实用户路径也命中专用代理模板，不复制第二份代理内容映射。
- `_surfaces()` 不在枚举阶段让单个链接中止全部宿主；快照和刷新仍在每个文件写入前执行链接检查，目标内容保持不变。
- 当前官方托管块在没有既有记录时可于刷新阶段登记；已有但摘要不匹配或被篡改的记录继续拒绝，不能借“匹配当前模板”覆盖旧清单。
- 整块文件和托管块在刷新后写入现有 `content_ownership`，保留原恢复元数据，并记录宿主、接入面和模板版本；后续官方模板可依据摘要升级，用户后改内容仍被拒绝。
- `uv tool` 只保留可无损表达的名称、版本约束、extras 和 marker；其他来源继续失败关闭。
- Claude 代理描述只增加 YAML 双引号，不改变语义。

两项旧验收语义经用户明确批准发生调整：精确官方整文件从“刷新后不登记”改为“登记并支持后续升级”；目录联接从“整批抛错”改为“逐文件跳过并保留目标”。原用户修改、清单篡改、原生联接目标和卸载保护反例均保留，没有通过删除反例降低安全标准。

本 change 是升级/安装可靠性修复，不改变产品方向、流程所有权、确认权或验收阈值。未提交、未合并、未发布。

## 改动范围

- super_dev/update_hosts.py
- super_dev/update_runtime.py
- super_dev/integrations/manager_content_mixin.py
- .claude/agents/super-dev.md
- tests/unit/test_fork_update.py
- tests/unit/test_dsh_integration.py
- .super-dev/changes/update-mechanism-hardening-2026-12-09/adoption.md

## 验证与未验证

基线与反例：

- 直接运行 `python -m pytest tests/unit/test_fork_update.py -q` 时，41 个用例均在 setup 阶段被真实 `.dsh` 目录联接保护夹具拦截；这是环境限制，不计为代码通过或回归。
- 使用仓库既有 `scripts/run_isolated_pytest.py` 后，修复前基线为 `41 passed`。
- 新增回归测试曾复现链接整批中止、附加依赖拒绝、整块文件无记录、当前托管块无法登记和 YAML 解析失败；用户级代理测试进一步暴露 OpenCode `.config/opencode` 与 Copilot `.copilot` 的真实路径分支问题。
- 全模板扫描实际检查 45 个 YAML 前置块和 2 个 TOML 文件，修复前唯一语法错误为 `.claude/agents/super-dev.md` 的描述冒号未引用。
- 相关测试首次出现 4 项失败后，保留并修复了 1 项真实安全回归：清单篡改不得被当前模板采纳绕过；另外 3 项按上述已批准语义更新验收，并保留目标不变和未知内容拒绝反例。

最终实现验证：

- `tests/unit/test_fork_update.py` 与篡改、原生目录联接定向用例：`60 passed`，包含快照后清单被篡改的二次验证反例。
- `tests/unit/test_dsh_integration.py`、`test_integration_manager.py`、`test_integration_manager_enhanced.py`、`test_integration_acceptance_edges.py`、`test_fork_update.py`：`570 passed, 2 skipped`。
- Ruff：本 change 的 5 个 Python 文件全部通过。
- Mypy：`update_hosts.py`、`update_runtime.py`、`manager_content_mixin.py` 为 `Success: no issues found in 3 source files`。
- Black：上述 5 个 Python 文件均为 `would be left unchanged`。
- `python scripts/sync_super_dev_skills.py`：`SUPER_DEV_SKILLS_IN_SYNC=yes`。
- `python scripts/check_contribution_policy.py --base HEAD`：通过（PASS），仅代表资料与范围检查；`tests/unit/test_contribution_policy.py` 为 `31 passed`。
- `python scripts/check_normalization.py`：术语、版本、生成物均为 `hits=0`，严格模式总数为 0。
- `tests/unit/test_update_acceptance_runner.py`、`tests/unit/test_migrate.py`、`tests/integration/test_cli.py`：`239 passed, 1 warning`，耗时 1127.68 秒；警告为 FastAPI TestClient 的 Starlette/httpx 弃用提示，不是本次测试失败。
- 独立只读审查未等待完成；用户于 2026-12-09 要求停止后续测试并快速收尾，因此未把该审查计为验证证据。

未执行完整全量 pytest、真实模型宿主会话、发布或部署；本 change 不验证各宿主实际加载后的行为。仓库内代码修改尚未同步为本机新 wheel 或替换当前 2.7.2 安装环境。

## 决定与回退

决定为在 `ocx/update-mechanism-hardening` 分支形成本地候选，依据为本节记录的用户明确授权和真实失败证据；没有伪造维护者合并、发布或真实宿主批准。

回退仅针对本 change 列出的仓库文件，不覆盖或重置其他用户工作。此前本机 23 个宿主文件已单独备份到 `C:\Users\admin\.super-dev\update-backups\host-migration-73y1uozr`，本 change 不回滚那批已经完成的用户配置迁移，也不修改 DSH 目录联接。
