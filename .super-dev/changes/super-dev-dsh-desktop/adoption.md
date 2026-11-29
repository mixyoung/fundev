# DSH 正式适配吸纳记录（公开摘要）

## 问题与现有覆盖

现有宿主接入缺少 DeepSeek Harness（DSH）桌面版的注册、装卸及原生开发入口。该改动把 `/super-dev` 与 `/super-dev-seeai` 接到已有 Core；可选只读伴生插件不承担项目开发。

## 来源与适用条件

依据已确认的 DSH 维护工作项及本仓库既有贡献准则。原生主开发插件和真桌面对照针对官方未修改的 DSH `0.2.2-rc.3`（Windows）；早期技能与规则的原型提供了发现、归属与回退对照，不作为当前原版的完整验收证据。其他宿主继续沿用原有接入。

## 取舍与核心影响

复用 Core 工作项、阶段状态及确认门，不建立第二状态机。保留官方 `agent-instructions`、标准和 SEEAI 的差异、项目默认质量门槛 90 及 A01～A14 的验收条件。项目内实现和隔离验收的批准不等于允许全局安装、模型外发或发布。合并比较时，兼有工作流修复和宿主接入改动的 `super_dev/workflow_guard.py` 由工作流可靠性吸纳记录统一登记，避免重复归属。

## 改动范围

- .gitattributes
- .github/workflows/ci.yml
- .claude/launch.json
- tests/support/frozen_skill_template.py
- tests/support/run_update_acceptance.py
- tests/unit/test_update_acceptance_runner.py
- tests/unit/test_dsh_native_scope.py
- tests/integration/dsh_native_scope.mjs
- tests/unit/test_dsh_spec_documents.py
- tests/unit/test_dsh_progress_transactions.py
- tests/unit/test_dsh_shared_save_archive.py
- super_dev/cli_spec_mixin.py
- super_dev/specs/generator.py
- super_dev/specs/manager.py
- .dsh/skills/super-dev-seeai/SKILL.md
- .dsh/skills/super-dev/SKILL.md
- .super-dev/changes/super-dev-dsh-desktop/adoption.md
- .super-dev/changes/super-dev-dsh-desktop/change.yaml
- .super-dev/changes/super-dev-dsh-desktop/checklist.md
- .super-dev/changes/super-dev-dsh-desktop/ledger.json
- .super-dev/changes/super-dev-dsh-desktop/plan.md
- .super-dev/changes/super-dev-dsh-desktop/proposal.md
- .super-dev/changes/super-dev-dsh-desktop/specs/super-dev-dsh-desktop/spec.md
- .super-dev/changes/super-dev-dsh-desktop/tasks.md
- docs/HOST_USAGE_GUIDE.md
- plugins/super-dev-dsh/README.md
- plugins/super-dev-dsh/cordis.patch.yml
- plugins/super-dev-dsh/index.js
- plugins/super-dev-dsh/package.json
- plugins/super-dev-dsh/test/status.test.js
- pyproject.toml
- scripts/sync_super_dev_skills.py
- super_dev/artifact_utils.py
- super_dev/baseline_governance.py
- super_dev/catalogs.py
- super_dev/cli_host_commands_mixin.py
- super_dev/cli_host_discovery_mixin.py
- super_dev/cli_integration_runtime_mixin.py
- super_dev/host_diagnostics.py
- super_dev/host_experience_profile.py
- super_dev/host_registry.py
- super_dev/host_runtime_validation.py
- super_dev/host_usage_profile.py
- super_dev/integrations/catalog_mixin.py
- super_dev/integrations/dsh_plugin_snapshot.py
- super_dev/integrations/dsh_primary_bridge.py
- super_dev/integrations/dsh_primary_bundle/README.md
- super_dev/integrations/dsh_primary_bundle/cordis.patch.yml
- super_dev/integrations/dsh_primary_bundle/index.js
- super_dev/integrations/dsh_primary_bundle/package.json
- super_dev/integrations/install_manifest.py
- super_dev/integrations/managed_content.py
- super_dev/integrations/manager.py
- super_dev/integrations/manager_content_mixin.py
- super_dev/migrate.py
- super_dev/review_state.py
- super_dev/skills/manager.py
- super_dev/skills/skill_template.py
- super_dev/update_hosts.py
- super_dev/user_directories.py
- super_dev/web/api_host_support.py
- super_dev/work_item_identity.py
- tests/integration/test_cli.py
- tests/unit/test_catalogs.py
- tests/unit/test_dsh_integration.py
- tests/unit/test_dsh_plugin_snapshot.py
- tests/unit/test_dsh_primary_bridge.py
- tests/unit/test_fork_update.py
- tests/unit/test_host_diagnostics.py

## 验证与未验证

### 2026-11-30 分支吸纳与离线复核

本轮维护者明确要求只吸纳新功能和修复，允许提交、推送、通过 PR 合入 main，完整吸纳后再删除冗余分支；参考更新线及未完成吸纳的内容保留。DSH 实机和虚拟机验证延后，本轮不启动真实宿主、模型或虚拟机，不将历史实机受阻改写为通过，不触发 Super Dev 工作流或改其活动状态。此授权只支持经本轮离线验证的代码吸纳，不等于 DSH 完整适配、正式交付或发布通过。

固定公开起点为 `f89f0f9`。原私有 DSH 提交不成为公开合并祖先，只有公开代码和脱敏记录进入主线候选。参考工作区另一个会话正在修改的 S04 不混入本轮固定版本或验证结论。

独立只读复核指出两项问题：迁移测试依赖固定历史对象而 CI 使用浅检出；已保存任务进度会在文档重新确认后的规格刷新中被默认待办覆盖。后一项以标准/SEEAI、PRD/UIUX、任务/工作项进度的 8 个正常组合复现，修复前全部失败。现在已有进度时在写入意图和文件之前拒绝自动重建，保留现存字节、进度和原执行绑定；未执行规格仍允许原有刷新。该修正不自动推断新需求对应的进度迁移，不把旧完成记录当新文档验收。相关 CI 作业检出完整历史，继续使用真实冻结版本，不用当前模板伪造旧版。

本轮命令、退出码、输入摘要、跳过项与构建记录保存在本地 `output/branch-convergence-2026-11-30/`。后续测试结果以该目录实际报告为准；历史定向结果不充当本轮全量结论。回退只撤此处进度保护、直接测试和 CI 历史检出差异，原版本/会话/文档确认及文件归属保护保持。

组合 CI 补修：Python3.11远端全套得到4243通过、30跳过、1失败，失败为旧CLI探针夹具把配置项目名设为demo却以临时目录名发布框架契约。当前真源限定前缀后，不应再把另一个名称的契约当当前证据。对这项及本机同类恢复卡用例只对齐夹具配置名，原“需要处理”、探针失败、禁止交付及下一步提示断言全部保留；三项相关CLI用例复测通过。未修改探针放行逻辑或放宽产品边界。后续全套又暴露临时目录随机下划线的同类问题：仅对齐配置名仍不足以匹配规范化的证据前缀。CLI与Web两份上下文夹具现统一使用已有 `sanitize_artifact_name` 命名配置和全部核心产物，并增加固定含下划线目录的双通道回归；不依赖随机目录名偶然通过。Web测试的最终归属仍见UI证据边界记录。

### 2026-11-30 组合验收环境补修

PR `mixyoung/super-dev#32` 的运行 `46292393440` 中，Windows Python 3.11/3.12 在合成旧版安装阶段失败：解析到 `lxml 6.2.1` 源码包后缺少 `libxml/xmlversion.h`，尚未执行新旧进程交接。两份失败日志保留在本地本轮证据目录；不能称升级行为已经失败或通过。本批只在既有 `completion-verification` 升级夹具上做组合环境补修，历史归属保留，当前差异由本条记录登记，不重开其旧变更或重复认领历史生产范围。

仅对一次性验收的子进程环境设置 `PIP_ONLY_BINARY=:all:`，避免把原生依赖编译链混入升级验收；版本要求、依赖解析、隔离 venv、真实 pip 安装、新旧进程断言及用户目录零变化断言全部保留。没有固定低版本、忽略依赖或共享全局安装；缺少兼容 wheel 仍明确失败。三项命令/失败传播回归先全部复现缺少该策略；修复后与原更新器、Hook 测试共62项通过，输入摘要前后不变。单测使用合成子进程，不冒充真实升级。随后 Windows Python 3.13.12 使用当前300成员逐字节核对过的wheel完成真实隔离pip升级，保留已加载的合成旧版进程并由新进程刷新项目副本，用户目录快照变化为0，源码输入前后不变（`isolated-upgrade-evidence/result.json`、`isolated-upgrade-rerun/result.json`）。之前一次包装命令因相对解释器路径未能启动，保留原错误，不计作升级执行。后续跨平台 CI 另以本轮原日志为准。回退只撤该测试环境设置和直接回归，不修改生产安装器或远端保护。

本机全单元分区曾为3671通过、17跳过、2失败，两项失败均为本轮安全 PATH 中没有 `python3`。仅在临时测试工具目录提供指向现有虚拟环境解释器的 shell 入口，保持真实AI宿主不可发现，原断言不改；两项原失败已包含在上述62项通过中。不把这些重叠分组相加或改写成一次本地全量通过。

### 2026-11-29 启动结果提示的有界修正

基线 `5a7a051440c9a9922c58397d14af0e833be4ee98`；按续工派发只改启动结果提示、精确历史兼容和直接命令回归。进入启动调用时尚未证明 Python 校验或 Core 派发成功，原“已收到”表述不能当作事实；新提示只说明尚未核对到结果，要求先查看当前工作项状态再决定是否重试，不断言已收件/已写入/一定未写入，也不自动重试或回滚。

原冷恢复仍把同一命令生命周期中的旧提示和新提示精确识别为不确定线索，再由 Core 实际核对；不新增事件、受信字段、状态、批准或权限。测试只使用冻结 rc.3 服务实际生成的命令历史：不存在的 Python 路径在派发前失败、不投递模型跟进、不改文件/状态，恢复后仍受阻；正常启动与当前工作项冷恢复仍核对 Core。旧提示消费以固定 Git 原件与现源码核对，不手工构造可用于批准、身份授权或绕过的历史事件。

实际命令、退出码、原日志及末态树/制品摘要见 `output/dsh-start-receipt-2026-11-29/` 和 `orca-reports/dsh-start-receipt-writer.md`。本批不重复归档148项、装卸或历史原型，不运行真实模型/桌面或系统虚拟机；A12、Git预览身份、真实来源、标准/SEEAI、S04及总质量保持原待验边界。回退仅撤本批三文件差异，不重做既有保存点或改活动流程状态。

### 2026-11-29 共享定义保存与归档提交边界

基线 `10bb1bd54bcd635f0996c21b02b25a211de6aab9`；本批依据保存一致性复验的“影响合入”及续工派发，仅修三个既有项目内缺口。当前 DSH 定义保存复用原加载版本/工作项/文档检查与序列化，实际写盘留在同一原项目锁内；不再在锁外回落，不把定义当进度或刷新原执行绑定，无 DSH 绑定的旧路径保持。历史 CLI 守卫与方法归属不转移，本批只登记归档结果提示增量。

普通归档先按原安全 YAML 读取语义构造元数据目标，安全序列化并读回核对状态、ID和原有效字段，兼容合法行内映射并保留用户字段；绑定规格仍使用原字节进度变换及指纹保护。备份先在本次独有准备目录中复制和核验，完整后才成为回退备份；未写业务的准备残留、已回退或已提交后不再需要的备份可在核验归属后退为清理残留，不因可辨别的无业务写入残留阻断正常重试。只清本次具体目录，后来内容或真实回退失败仍保留并给路径，不扫描清理旧目录。

成功移动是业务提交结果；之后清理失败返回已归档对象及进程内清理提示，真实 CLI 明确“已提交、清理待做”并返回成功，不将已发生的归档报告为未发生。没有新增持久元数据、归档意图、硬崩溃恢复入口、确认或阶段状态。本批不改 JS、取消、Git 预览身份、受信来源、A12/S04、模型/安装或总质量。定向交错、旧 YAML、准备/回退/清理 I/O 及共享 CLI 的实际命令、退出码、候选树和原日志以 `output/dsh-shared-save-archive-2026-11-29/` 与 `orca-reports/dsh-shared-save-archive-writer.md` 为准；回退仅撤本批限定差异，不把局部通过当整体合入批准。

### 2026-11-29 进度一致续补、共享归档及命令取消

基线 `51b5065e2a6f5977e69cf75c068e8fbaa3cc44e3`；本批依据候选复验第二节和续工派发修复项目内缺陷。协调者回复 `msg_d3ee4591d5e9` 同意在原 `dsh_primary_spec_intent` 内增加有界的 `task-progress` 类型，不新增用户权限或确认来源。`ChangeManager` 只在内存保留读入版本；合法 Core 保存先核对六文件加载快照、当前工作项/会话/文档与原规格绑定，再记录精确状态差量和原始/目标摘要。只补同次目标，其他四文件保持原摘要；未收尾时规格不可执行，后来字节、过期文档及旧快照均不能被恢复覆盖。CAS 保持在不可重入项目锁外，旧无类型生成意图仍兼容；正常显式定义编辑沿用原消费者但不获得新执行绑定。任务提示按已有编号顺序选取依赖满足项，文件原顺序和正文保持。

共享归档先做适用保护和目标/版本预检，再在既有项目锁内原子替换主规范与归档状态并同盘移动；可捕获异常只回退仍等于本次目标的字节，重试不重复追加。若后来内容或回退 I/O 阻断，保留原始临时备份并阻断再归档，不覆盖其他写入者。成功归档不推进阶段或产生批准，原 Core 对已移走工作项的执行身份继续拒绝。普通非 DSH 归档没有新持久意图，强制终止/崩溃后的自动恢复按协调者回复单列未覆盖，不宣称跨文件全路径原子。没有归档本仓库工作项。

命令取消增加取消监听及最终清理，清实际会话范围；异常、等待、状态早退均不因取消投递跟进，原启动结果不确定提示保留。先前工具取消及当前规格正向前置不重做。新测试只使用自有合成工程、现有 Core 正常入口及可控 I/O/CAS 中断，不运行旧权限链或攻击复现，不把合成确认当真实批准。

首次定向组为90通过、11失败、5夹具错误：合法生成元数据缺少更新时间的处理及夹具缺增量类型已修正；第二次101通过、5失败，暴露提示对原保存重排的隐含依赖及归档后旧身份拒绝的错误测试期望。保持原文字节并修正任务提示顺序，归档测试明确断言原身份拒绝，第三次109通过。最终同版本收集、Python/Node、贡献、Skill、lint、类型与制品命令及原始失败日志以 `output/dsh-progress-transaction-2026-11-29/` 和主工作区 `orca-reports/dsh-progress-transaction-writer.md` 为准，不累加重叠测试为一次全量。Git工程预览身份、真实批准来源/桌面、A12、真实标准/SEEAI、三文档/预览及总质量未因此获验收；普通归档崩溃恢复仍未覆盖。回退仅撤本批差异，保留全部既有保存点与历史观察。

### 2026-11-29 候选复审的三项有界修复

基线 `f6635ae8f8ab39c6776f160c796bb5bb9424eea3`。范围为任务 `task_d68711902f7a` 和独立复审 §影响合入1–3；原维护状态修订175、后端阶段不动，S04 B和A12不进入生产修改。

正常任务进度使用原 `ChangeManager.save_change` / 任务执行器路径。只在六文件原绑定完整且传入模型的需求、场景、正文、依赖、引用及其他定义均未变时识别为进度保存，任务分组顺序按原Core格式化器的稳定ID比较。此路径仅重写tasks.md与change.yaml进度/时间字段，其他四文件保持字节；在既有项目锁内核对和保存，再用原CAS刷新同一规格绑定。没有忽略整个文件、创建进度账本或把任务状态当执行认证；独立正文编辑或缺件不会更新有效绑定，也不会被进度写覆盖。

取消统一通过会话表收回真实缓存中的临时返工范围，修复对浅拷贝删除无效的问题。正常的查询前与查询中AbortSignal取消均拒绝本次操作，并在新信号下继续拒绝旧范围；既有Core重新绑定后仍能正常修订，空闲/撤销/冷恢复规则不变。未在旧版本构造或重放绕过。

普通和返工前端都消费Core `_spec_status` 的当前工作项/文档版本/六文件核对；回执增加明确的 `spec_ready` 布尔结果，JS只在其为true时开启前端，不把needs_spec=false或内存记录当有效规格。合法完整预览流程明确检查新文档批准、当前Spec及文档摘要一致；规格随后缺件时只断言前端不执行，不运行失效证据。

相邻能力按现有权限核对：部分文档在空闲/冷恢复后，可由原Core文档返工入口按当前版本重新保存请求继续剩余范围；已完成UIUX、尚余前端的跨回合流程，可在新文档确认/当前Spec后，由原Core预览入口保持pending_review，回到已有普通前端范围再重验，未持久化旧令牌或产生预览批准。Git身份仍无等价能力：桥禁止子进程而现有Git身份函数需要Git查询，未放开权限或改写回执；保留旧失败，受保护的只读身份能力仍待单独决定。真实确认来源和桌面链路不因此变为已认证。

本批最终112项DSH/Spec/任务执行器回归与59项相邻守卫/贡献回归通过；冻结rc.3真实命令服务、实际隔离Core及脚本化agent/文件适配器9项通过，包含两种即时取消、文档/预览跨回合正常重绑及当前规格缺件不执行。全生产Ruff、250模块Mypy、Black和只读Skill同步通过，构建成功；最终制品/命令/源码输入及前后不变记录在 `output/dsh-candidate-fixes-2026-11-29/`。这些无模型、非Git组件结果不是真实桌面、AgentLoop、标准/SEEAI全流程、总质量或main合入验收。回退仅撤本批差异，三笔已验收保存点及历史失败原样保留。

### 2026-11-29 实质Spec与当前版本绑定

基线 `46ce99c`；授权同本任务及协调者回复，不扩展S04、执行器或真实模型权限。原路径只生成待填写骨架，未把已确认需求、场景与依赖交给真实任务消费者。本批在既有 `SpecGenerator` 增加纯渲染方法，复用原 Requirement/Scenario/Task/SpecDelta 模型；从当前PRD的功能需求三级段读取实际编号、明确GIVEN/WHEN/THEN和原编号依赖，生成同工作项六份产物，并通过原校验器和ChangeManager消费。无法明确解析、缺场景、未知依赖或循环时不创建空壳，不推断业务需求；代价是无结构的已确认文档需回原文档门修订后再确认，而非由模型猜测。

原生成器文件的最终组合归属转到本项，原上游方法记录交叉引用保留其模板贡献。其他宿主及旧生成接口未改。原生Core意图与产物摘要记录继续在同一主状态中，绑定工作项/会话/文档摘要和固定六文件；未知目录、独立修改、额外文件不能代替当前Spec。相同版本中断只续补缺件；当前文档重新获批后，只刷新仍与原生成摘要一致的自有产物，不覆盖独有任务。当前阶段的真实未完成任务、需求引用和依赖接回宿主指令，未把任务记录当执行通过。主插件核对配套Core能力标识，不能因产品版本号相同静默回退到旧空壳实现；能力标识不是来源或执行认证。

首次Windows回归发现本批外层文件锁与原状态提交锁嵌套，5项失败；已修为持久化意图CAS、现有项目锁内重核身份/当前文档并写固定文件、锁外再绑定及CAS发布。未改通用状态锁、确认合同、无条件重置或冲突下限。类型错误按明确字典与空值验证修正，未加忽略。新增并发门变化用例实际被原门禁拒绝，初次测试错期望ValueError，改为原WorkflowGateError后继续检查意图保留与同版恢复，未改产品放行条件。

最终 `native-final-unit` 为108通过，覆盖新增实质需求/依赖、空壳拒绝、未知/循环依赖、独立编辑、批准变化、续补、旧Spec/任务执行器回归以及已批准产物缺失不重开初次草拟；`native-command-capability-fs` 为4通过，是冻结真实rc.3命令服务+实际隔离Core+脚本化agent/文件适配器，非真实AgentLoop/桌面模型。全生产Ruff和250模块Mypy通过；最终构建、同步、贡献、收集差集及包身份另以本轮末态记录为准。Git工程UI回执、跨空闲部分UI返工的重新绑定、受保护确认入口、真实标准/SEEAI与总质量仍未放行。回退仅撤本批差异，已验证组合及只读/返工保存点独立保留。

### 2026-11-29 原生只读与既有返工消费

基线为本轮组合保存点 `7e807fa`。协调者回复 `msg_152db1306ced` 明确：只消费既有 Core 操作者入口实际保存、同工作项/版本/阶段的 `revision_requested`；命令文本、可写会话事件及 `source.kind=user` 不能授权确认或返工；不存在已核实的受保护宿主入口，真实桌面来源链路继续受阻，S04 B 不进入本项。冻结官方 rc.3 `dsh-commands` 的类型与实现显示，handler取得commandId/agent/rawInput等，服务自行标记user；本批没有将其包装为认证。

`review` 是原 Core 桥内的只读投影，不创建持久工作项或新阶段；已有/损坏状态均不恢复或替换。插件只准项目读取，确认文本不再调用写确认，返工文本不创建请求；原 Core 确认API语义保留。返工消费者核对实际记录与阶段账本、工作项和当前版本；短期范围只附着于原会话，Core撤销/版本不符/回合空闲即关闭，冷恢复不从会话文本重建部分修订的权限。它不是第二状态机或来源认证。预览返工先限定UIUX/契约，当前文档另经Core确认才允许既有前端范围；跨空闲后的部分返工不能重绑时继续受阻，不伪造批准。

Python首轮19项通过；新增损坏状态只读案例后为19通过/1内部异常文字预期失败，改为核对拒绝类型且再次断言字节未变，未改产品拒绝条件。冻结rc.3真实命令服务、实际隔离Core与脚本化agent/文件适配器的4项非Git工程检查通过：空工程只读、确认/返工文本无授权、Core请求的限定修订/撤销/冷恢复、UIUX优先与独立文档批准及回到预览门。它不是AgentLoop或真实桌面/模型验收，全部“操作者确认”只在合成工程产生。

同一真实组件链路在Git目录内的预览正例实际失败，日志 `native-command-preview` 保留：桥禁止子进程，Git身份重算降为文件快照，不能匹配操作者的Git回执。没有放开Git/终端、隐藏真实仓库或重写回执；另用真实独立非Git临时工程验证原有文件快照路径，不能据此覆盖Git限制。`native-command-frozen-fs` 为4通过；Source输入摘要及前后不变检查留在本轮JSON。全生产Ruff与两模块Mypy通过，包与只读同步另按本批代码复核。回退只撤本批差异，保留组合保存点及原记录。

### 2026-11-28 公开代码一次合流与历史恢复索引

本轮根据唯一生产写入派发 `task_0f2cde62986b`，在参考工作区从 `56c9e461529996cf370f06aecf0d63472b97f0f5` 一次合流公开头 `3565e928c09c30a0db25eb46e2d91e8802dd6bcd`。生产代码、测试和网站 `website-dev` 启动配置只取公开头；未将私有历史头作为候选祖先，未复制活动确认、状态、简报或历史回执。本项保留公开版归属；`workflow_guard.py` 的基线与会话/版本核对增量仍由工作流可靠性记录唯一登记，与其未决事项、项目预览范围和 UI 证据修复组合。

原始历史恢复索引（不是执行授权）：本地 `pre-cleanup.bundle` SHA-256 为 `b65ccaff41eddfebbb6d864b0d0af473c5b793019946da16fd99bd11ec2b9529`；本轮核对 `git bundle verify` 通过且同时含下列两头。可在独立、另获授权的恢复位置用头、路径和 blob 逐字节找回原件，不将恢复结果放入活动目录。

| 历史头 | 文件（同一 change） | Git blob |
| --- | --- | --- |
| 原版 `1a45ef39ef2434d91ece83a1245267189a490239` | `adoption.md` | `4ea2cdcf1aadf2cce7eeb06309cfb59d1b91586a` |
| 原版同头 | `tasks.md` | `e1541c8da66e001bbb31f989f20c938f0b75d97e` |
| 公开版 `3565e928c09c30a0db25eb46e2d91e8802dd6bcd` | `adoption.md` | `f4e9d89de500a4901a86f6a5a248594644f063ba` |
| 公开版同头 | `tasks.md` | `628fa50148fd1bc50653766f46cd6d06fbafa498` |

应保留的脱敏执行事实：官方原版与隔离修改副本的 A12 结果不同，官方共享回退仍失败；标准样例与独立 SEEAI 不共享批准。历史61/66分别为已绑定的传输/双预检证据，不是完整开发通过；68曾有1次真实尝试、HTTP 200，但协议拒绝且未写三文档；69撤销前未启动来宾，账本为0次真实模型尝试，不能把外层 null 改成新结论；70是 `candidateOnly:true, started:false` 的封存候选，没有实机复跑证据。不同版本、整批/局部、主动撤销/权限拒绝保持区别。本轮沿用修订175的维护后端实施边界，不重放这些请求，也不把公开保存点“实机验收已停止”解释成撤销后续已批准的独立无模型工作。

组合验证及局限以本轮实际日志补记；任何无模型夹具确认均不属于维护工作项或真实样例的文档/预览批准。S04、A12官方能力、真实标准/SEEAI和总体质量仍分别未放行。

组合检查记录在参考工作区 `output/dsh-combination-2026-11-28/`。收集为4185节点，对原3872节点增加314、移除1（原测试改名），新增三份 DSH 文件及真实消费者差集另列。DSH首轮407通过/20失败；纠正历史夹具、已核实旧版更新和预览界面后，427组为426通过/1失败，剩余原生桥13项完整复跑通过。Core/UI限定317节点为316通过/1夹具失败；配置名与实际契约前缀对齐后，原失败及相邻恢复卡2项通过，原“需要处理/框架”断言保留。新增消费者与贡献检查器40项通过；各组有重叠，不相加，不称一次全量通过。较早全组在无关宿主诊断的实际等待中主动中断，完整保留 `core-initial` 日志，不计完成。

原生预览状态卡现在只在 Core 已判为适用预览确认且当前运行证据通过时提供摘要，不把旧布尔 JSON 当运行证据。全生产 Ruff、Black和250模块Mypy、只读 Skill 同步检查通过；贡献范围重复归属及记录内空行已修正并重新通过。首次构建缺少独立 wheel 分发包，继而显式复用已安装 Setuptools 内置 wheel 0.46.3 的隔离子进程路径完成 wheel/sdist，无下载/安装/约束更改。原制品300包文件及主插件4成员与工作文件逐字节一致，8个真实制品 CLI 场景通过（含正确拒绝的退出1），保留BOM/CRLF/其他宿主及独立用户目录；预览摘要限定补修后的制品再次构建并核对。现有依赖另复制到无 .pth/现用配置的隔离 Python 运行目录，导入身份确认为制品目录。网站3210仅回环HTTP200通过，进程已正常清理；不算 DSH 或视觉验收。

首次组合定向测试为407通过、20失败。旧安装夹具曾把旧写入器与当前模板混用，现改为固定历史完整生成器，历史摘要断言保留；同时按参考基线保留已批准模板方向。预览夹具改用现有合成运行证据，旧布尔文件仍拒绝进入后端。更新器的旧版路径已通过现有精确路径/作用域/摘要核对，却因不等于当前模板被误拒绝；只允许该已核实旧版继续刷新，没有加入新路径、摘要或放宽用户内容保护。双技能从唯一模板同步，并以文件属性锁定 LF，避免 Windows 检出改变生成字节。唯一模板最终由本项认领，原 UI 指导贡献通过交叉引用保留。

- 在官方未修改的 rc.3 Windows 桌面版上，隔离环境中的安装、卸载及双原生命令显示/消失对照已通过（`PASS`）。曾以离线适配器验证 Core 文档与确认门，140 项 Core 回归和八份旧宿主渲染对照通过（`PASS`）；不等同正式开发验收。
- 绑定的标准合成样例已通过原生命令进入调研（`research`）。后续真实请求曾到达上游并收到 HTTP 200，但回复未通过本地协议检查，没有写成核心文档，也没有到达文档确认门。后续候选仅经本地检查，未在原版桌面复跑；实机验收已停止。
- 原版的共享技能回退对照 A12 仍失败（`FAIL`）；隔离修复对照不替代原版。标准样例的后续确认、预览、后端、质量与交付，以及独立 SEEAI 全流程，尚未完成。原始回执、运行环境配置、模型请求和制品均不随公开分支分发。

## 决定与回退

保留已验证的源码、回归用例及局部运行结论；不将其认定为完整适配或可发布。本分支只同步脱敏后的 Git 提交，不改变验收状态或已有确认。回退只撤回对应接入差异；卸载仅删除仍归属的托管内容，不重置仓库、不清理其他宿主或用户文件。完整维护记录和原始回执保留在本地。
