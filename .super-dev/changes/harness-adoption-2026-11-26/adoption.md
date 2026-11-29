# 吸收记录：LocalHarness 与 DeepSeek Harness 工程机制借鉴 + 文档口径收口（2026-11-26）

## 问题与现有覆盖

1. **文档边界口径存在残留歧义**：
   - `2026-11-25` 提交 `57d0cd6` 与 `4289b66` 已落地 U6 `.super-dev/parking-lot.json`（未决事项第二账本），但 [贡献准则](../../../docs/CONTRIBUTION_POLICY.md)、[ADR-REF-X01](../../../docs/references/decisions/ADR-REF-X01-upstream-soft-content-boundaries.md)、[REF-X01](../../../docs/references/reader_wiki/REF-X01-upstream.md)、[参考来源总表](../../../docs/REFERENCE_SOURCES.md) 与 [参考更新台账](../../../docs/REFERENCE_UPDATES.md) 仍笼统写作“第二状态机”，容易让用户误判为未完成闭环或与已落地的第二账本矛盾。
2. **既有工程治理能力缺口（基于 LocalHarness 1.0.1-beta.4 / DeepSeek Harness 0.2.2-rc.5 对照）**：
   - `ValidationRuleEngine` 缺少跨语言坏导入、具体 `NotImplementedError` 存根与内联高危凭据的 AST/tokenize 确定性清扫，且缺少基于反向依赖图的 `changed` 范围筛选；
   - `HostHooksConfigurator` 仅支持 `claude-code`，缺少连续未验证编辑债务跟踪、10 步防漂移提醒及验证命令通过清零；
   - `SessionBrief` 与 `context_compact.py` 缺少不可变主目标锚点与 `<=800` tokens 压缩后紧凑重定位卡片；
   - `reminders.py` 与 `KnowledgePusher` 尚未自动扫描 `go.mod`/`Cargo.toml`/`pyproject.toml`/`package.json` 注入紧凑规范并显式携带 `[verification: not-run]`；
   - `MemoryStore` 尚无 `propose -> approve` 审核门、`FAIL -> PASS` 修复胶囊抽取与不可信历史记忆参考包裹；
   - `KnowledgeAugmenter` 仍采用每次全盘遍历读文件匹配，缺少增量 SQLite FTS5 + BM25；`RepoMapBuilder` 缺少源码 SHA256 锚点过期检查；
   - `UIIntelligenceAdvisor` / `UIReviewReviewer` 与 Web 控制台缺少正交 `surface_intent`（`operate|persuade|read|experience`）评价及画布截图标注落盘。

## 来源与适用条件

- **主要来源**：
  - `REF-X15`：LocalHarness 本地安装核实版本 `1.0.1-beta.4`（内嵌 `deepseek-harness` `0.2.2-rc.5` 内核 commit `5bb558e3`，观察日期 `2026-11-26`）；
  - `REF-011`：DeepSeek Harness 本地对照版本 `0.2.2-rc.5`（commit `3f85d888`，观察日期 `2026-11-26`）；
  - `REF-X01`：UpstreamKnowledge U6 `parking-lot` 本地闭环回溯（提交 `57d0cd6` / `4289b66`）。
- **适用范围**：Python / TypeScript / JavaScript / Go / Rust / JVM 等项目开发与增量维护场景，通过现有质量门禁、宿主 Hook、Session 重定位、记忆审核门及 Web 控制台生效。
- **不适用范围**：不引入 Node/React/Electron 外部客户端运行时、不接管宿主 LLM 调用权，也不允许借编辑债务 Hook 或记忆召回跳过 `docs_confirm` / `preview_confirm` 两道主确认门禁；对未生成过 RepoMap 的新建仓库，RepoMap 锚点检查保持空通过不误报。

## 取舍与核心影响

- **核心口径收口**：明确区分**坚决拒绝的外部第二套主开发生命周期状态机**（如 `.upstream/coach`、`upstream continue`）与**绑定在既有主门禁和单写入者下的轻量附庸账本/只读索引**（如 `.super-dev/parking-lot.json`、`.super-dev/edit-debt.json`、`.super-dev/primary-task.json`、`.super-dev/knowledge-index.db`、`.super-dev/memory/proposals/`）。
- **零重型依赖与不侵入已锁定受控文件**：
  - 不新增外部运行时或重型向量/图数据库依赖，知识检索增量索引复用 Python 3 标准库 `sqlite3` `fts5`；
  - 静态清扫通过 `ValidationRuleEngine.register_custom_checker` 挂载至既有 `validation_rules.py` 与 `default_rules.yaml`，UI 意图检查置于 `UIReviewReviewer` 自身，避免改动既有 `upstream-method-absorption-2026-11-24` 已声明的核心门禁混合文件，保证范围清晰可独立回退。
- **批准状态**：2026-11-27 经项目维护者明示确认以下四项决定并合入：
  1. 批准 `docs/CONTRIBUTION_POLICY.md` v1.1 口径收口（拒绝平行第二套主开发生命周期状态机，允许绑定主门禁的附庸账本/只读索引）；
  2. 确认编辑债务默认策略保留 `edit_check_policy = "advise"`；
  3. 批准静态清扫分档方案：`MECH-001`（损坏导入与硬编码密钥）设为 `severity: critical` 阻断，新增 `MECH-002`（未声明依赖与非抽象 `NotImplementedError` 存根）设为 `severity: high` 告警，保留 `REPO-MAP-001` 为 `severity: medium`；
  4. 确认第三项（真实多宿主长会话压缩实机体验）不验收，以前两项实测证据收口合入。

## 改动范围

- docs/CONTRIBUTION_POLICY.md
- docs/REFERENCE_SOURCES.md
- docs/REFERENCE_UPDATES.md
- docs/references/README.md
- docs/references/decisions/ADR-REF-X01-upstream-soft-content-boundaries.md
- docs/references/decisions/ADR-REF-X15-local-harness-harness-adoption.md
- docs/references/reader_wiki/REF-X01-upstream.md
- docs/references/reader_wiki/REF-X15-local-harness.md
- super_dev/analyzer/repo_map.py
- super_dev/cli.py
- super_dev/cli_governance_mixin.py
- super_dev/cli_parser_mixin.py
- super_dev/design/ui_intelligence.py
- super_dev/enforcement/__init__.py
- super_dev/enforcement/edit_debt.py
- super_dev/enforcement/hook_runner.py
- super_dev/enforcement/host_hooks.py
- super_dev/extensions/repair_capsule.py
- super_dev/extensions/evidence.py
- super_dev/host_workflow_context.py
- super_dev/memory/__init__.py
- super_dev/memory/store.py
- super_dev/orchestrator/context_compact.py
- super_dev/orchestrator/knowledge.py
- super_dev/orchestrator/knowledge_pusher.py
- super_dev/orchestrator/standards_context.py
- super_dev/policy/manager.py
- super_dev/reminders.py
- super_dev/reviewers/__init__.py
- super_dev/reviewers/mechanical_sweep.py
- super_dev/reviewers/js_lexical.py
- super_dev/reviewers/rules/default_rules.yaml
- super_dev/reviewers/validation_rules.py
- super_dev/session/__init__.py
- super_dev/session/brief.py
- super_dev/web/api.py
- super_dev/web/frontend/dist/index.html
- tests/unit/test_harness_engineering_adoption.py
- tests/unit/test_harness_integration_regressions.py
- tests/unit/test_session_brief_paths.py
- tests/unit/test_edit_debt_reporting.py
- tests/unit/test_integration_acceptance_edges.py
- tests/unit/test_enforcement.py

## 验证与未验证

2026-11-30 分支吸纳安全补修：推送复核发现 `SessionBrief` 的直接写入可跟随 `.super-dev` 或叶文件链接，`primary-task.json` 同类写入也缺少保护。本机在一次性合成目录通过4个真实 Windows junction 路径、一个硬链接覆盖案例及一个重解析属性检查复现6项失败；4个叶符号链接案例因本机权限限制跳过，未提升权限。现在解析前逐层拒绝符号链接/重解析点并核对项目归属，简报、未决事项同步和锚点改用既有原子替换器，写入前重查路径，不直接截断目标 inode。覆盖已存在硬链接的项目内名称只替换本地目录项，不改外部硬链接内容；这不是对同 OS 用户恶意并发替换任意父目录的完整隔离证明。修复后的正常会话、未决事项及 LocalHarness 相邻回归为156通过、4跳过（本机无叶符号链接创建权限）；真实目录junction和硬链接案例已执行通过。Ruff、Black及该模块Mypy通过，原始红绿记录保存在 `output/branch-convergence-2026-11-30/`。未操作真实用户目录、活动工作流或参考区 S04 文件；回退只撤本段所述安全差异与直接回归。

### 2026-11-30 S04 择优吸纳边界

原写入会话停止后，已逐字节核对冻结18文件并在主集成工作区独立实跑，组合选集139通过、4平台跳过；独立静态复核随后确认显式执行入口仍有4项未闭合路径：未覆盖的pytest配置可隐藏取消选择并误清整个测试文件；捕获目录不在本次写入检查内；POSIX键盘中断未保证回收子进程；报告汇总I/O失败可把已执行误报未执行。静态问题不冒称已运行攻击验证，也不因部分测试通过而忽略。

按本轮维护者“仅吸纳验证后的合理功能/修复，未完成内容保留”的要求，不合入 `debt_verification.py`、其新命令、共享执行器抽取及其测试/实施资料；完整冻结候选继续保留在参考更新工作区和本地恢复证据中。只采用可独立成立的修复：普通pre/post工具通知不写入或清除账本；历史回执/空账本不赋予整项目已验证标签；停用的手动清除仍拒绝；只读查询的参数路由与窄终端JSON不再损坏。对应正例/反例改为执行真实检查但仍保留待验证项，不用通知伪造已验证。

缩小范围后重新执行正常Hook、规范标签、40/120列只读查询与旧清除拒绝、验证规则及原正式验证服务，190项全部通过（`bounded-safety-final`）。最终300包文件逐字节一致的wheel/sdist、4个隔离制品CLI入口及全生产Mypy通过；这些局部结果不与先前重叠测试相加，最终全量结果另记。

默认提示策略不变，不自动切换或降低用户的严格策略；显式结算能力暂不提供，待验证记录保持，提示明确说明当前入口仅记录与查询。正式完成前验证仍使用原服务和原交付阶段，未带入S04四项未闭合执行路径。后续若吸纳完整入口，需在参考线上修复并重新验证，不能用本批主线吸纳代签完成。

### 2026-11-28 宿主组合验收补充

限定修复已保存于本地集成提交 `7ce603b`，不是主线合并。宿主独立核对六份原始日志摘要、293 个 wheel 文件与源码字节、原参考树 39 文件及 DSH 状态保护摘要；均一致。S03 使用宿主自有隔离参数桩再次实跑，五种宿主均保留字面路径（`hook-quoting-green-01`）。不等于真实宿主安装或 PowerShell/cmd 验收。

实际运行 `85dd69025f40df689b9c96be50c2ae4fb7ad6656a3f497ef4d2b6407fb6b8dec` 安装包：8 个正式 CLI 场景完成中文提案不覆盖、批准、拒绝、列表及外部路径拒绝。首次脚本将标准参数错误退出码 2 误期望为 1，保留失败日志后重跑 `final-governance-cli-02`；外部测试文件字节未变。Web 真正点击新增未决项，未改文档时 400，写入实际定论后解除成功；真实画布框选与批注落盘。两版私有 GET 的缺/错 Key 均 401、正确 Key 均 200；过长说明/过多图形 422，超过8MiB请求 413。真实工具回执和截图见 `final-governance-web-01`，输入明确属于合成测试，不是产品预览批准。

首次全量组合测试因需补修而中断，不作为全仓通过。随后复现 U06 无条件复制缓存对象破坏原稳定缓存身份：只有动态规范实际变化时才替换并更新缓存；每次仍重读动态规范，未恢复陈旧验证卡片。`final-test-integrity-02` 的66项组合回归通过，覆盖原缓存合同、新鲜状态及完整仓库扫描；新补修测试文件由本项唯一认领，上游扫描器改动仍由其原记录认领。全目录 Mypy 在 UI 状态局部变量分离后247模块通过，归 UI 记录说明。

**新增未解决边界 S04**：`hook-receipt-trust-red-01/results.json` 实跑确认，直接调用公开 Hook 入口并自报匹配的 pre/post 事件和“1 passed”，未实际执行 pytest 也能清债。现有事件编号、摘要和 stdout 只核对一致性，不认证调用者或真实执行。不得把前述 U04 正例称为防伪造的宿主证明，也不据此宣称可合并。需要先明确同一OS身份可写源码/账本的信任边界与宿主可提供的受保护回执能力；本轮未伪造认证、未新增独立服务或擅自改变确认权。此边界单列后续设计任务，原默认 advise 和既有主流程未被静默改写。

### 2026-11-28 根集成树限定修复（未提交）

本轮授权及基线同上游方法记录新增段：`HEAD=33a5332`，main 不动，不运行代理、Skill、Orca 或第二流程。以审查 C/U 条目及补充 S02/S03 为范围，不整文件复制旧参考树。最终文件归属：本项认领记忆、债务、索引、机械清扫、恢复卡片、Web API/现有控件和共享 JS 词法掩码；UI 记录继续唯一认领 `quality_gate.py`、`cli_release_quality_mixin.py` 的最终文件。上游方法 C04/C02、UI 的历史 API 增量通过交叉引用保留，不撤销过去贡献。`extensions/evidence.py` 只排除运行时 edit-debt 账本，防止回执使自己的代码摘要失效，不排除新增源码、契约或确认文件。

| 条目 | 修复与验证映射 |
| --- | --- |
| U01 | 两种 API 前缀的 memory/proposals、ui-feedback/annotations GET 都要求合成测试 Key；缺失/错误返回401，正确返回200，父目录仍400，全目录快照证明 GET 不写状态。现有画布 GET 携带 apiAuthHeaders；页面没有记忆提案读取控件，不虚构新增界面。 |
| U02 | 存储层验证 basename、来源/目标边界和链接/重解析点；拒绝绝对、父级、反斜杠越界，批准目标以排他创建拒绝覆盖已有记忆，先校验索引链接；批准仅接受 proposed。真实符号链接创建因 Windows 1314 受阻，已改用明确标注的链接分支模拟，未冒称 OS 链接实测。 |
| U03 | CLI 保留中文/混合标题安全主干，存储用排他创建及冲突 UUID 后缀保留每条提案；不同中文、重复、中英混合标题及列表/批准/拒绝正例通过。 |
| U04 | 接入既有 pre/post Bash Hook 的 tool_use_id 和退出码/输出回执，pre-bash 在原债务账本绑定命令、当前工作项、当前代码摘要和编辑修订。缺退出码、中断、echo/版本查询/吞失败组合、无 pre 回执、过期版本不能清债；单文件 Ruff 只清该文件。真实 subprocess Ruff 与 pytest 回执正例通过。仅识别已核对的简单 pytest 全范围和 Ruff check 调用，其他工具/选择器不能凭字符串宣称验证。维护 CLI `--clear-verified` 的命令说明也不是执行证据，新增反例封堵手工清债旁路；旧公开路由先被维护门阻断的初次探针不算该旁路红测，以 `ref-fix-u04-cli-red-02` 为有效复现。 |
| U05 | 缺失/损坏状态区分，enforce 损坏阻断，advise 明确未验证；保留点目录、根边界和排除项顺序；复用 StateStore 项目锁和 atomic_write_text，8 个真实并发线程记账无丢失。未增加第二状态服务。 |
| U06 | 命令列表、旧平面 JSON、时间戳不是通过证据；当前身份与摘要须核对真实回执/已有完成前验证记录。动态规范卡每次注入重算，不复用阶段缓存的旧状态。真实 pytest 后切换工作项转未验证。 |
| U07 | 卡片锚点必须匹配主状态身份，任务只从明确绑定 change 读取；旧目标、较新无关任务不混用，未知锚点显示受阻。 |
| U08 | critical 在最终质量汇总中不可被高分抵消；high 保留告警，CLI 按 SweepReport.passed 返回，不另升阻断；severity/项目阈值未改。核心汇总改动归 UI 记录。 |
| U09/U10 | CLI/规则引擎消费 fallback_full；配置/锁文件/未知或删除目标保守全扫。Git 使用 NUL 和完整 untracked 文件，保留重命名两端；真实新目录/中文空格路径和 NUL 重命名样例覆盖。 |
| U11 | 函数内实际导入继续遍历；JS 注释/字符串不当导入；仅声明 Vite 时接受已知资源查询后缀；读取失败抛既有 SourceScanError，不算扫描成功。词法掩码不是完整 JS/模板/JSX 语义解析器。 |
| U12 | 两个新模块复用 tomllib→tomli 回退；模拟缺 tomllib 通过。没有安装运行时或提高 Python>=3.10，下限 3.10 未实跑。 |
| U13 | SQLite 索引迁移增加 content_digest，等长且原 mtime 的正文替换立即更新；删除清索引，不可读移除旧正文并报告 unreadable。没有新增数据库服务，也未声称性能提升。 |
| U14 | sk 密钥匹配完整含连字符/下划线值，历史及提案两出口合成反例不保留尾部。修复胶囊仍是未自动接入正常执行链的组件，不新增自动记忆生产。 |
| U15 | note4000字、shape文字2000字、50图形、每图2000点、矢量合计512KiB、JSON解析前8MiB请求上限；坐标有限值。保存前复用 UI 阶段 PNG 结构/受限解压校验，拒绝假图片；正常四类图形落盘通过，不恢复 Pillow/审美评分。 |
| U16 | 仅复跑已有无源码用途一致性未验证测试，不重复实现。 |
| S02 | 去掉行级 example/sample/mock/pattern 豁免；按每个匹配值判断已知占位，真占位不误报，无关注释及同一行的占位不能隐藏另一凭据。全部使用合成值。 |
| S03 | 生成器对解释器和项目路径逐参数 shlex.join，只声明 POSIX/Bash 语义。有效旧红证据是 `hook-quoting-red-02`；本轮 `ref-fix-g5-s03-red` 五宿主参数桩再次失败，修复后五宿主、各Hook的空格/单双引号/美元命令替换/反引号字面值均通过。没有执行真实宿主 Hooks、改用户 shell 或全局配置，不声称 PowerShell/cmd 兼容。 |

原始证据在 `output/branch-integration-2026-11-27/`。新增测试为 `test_harness_integration_regressions.py`；`ref-fix-g1-red` 15失败（其中2个真实链接创建权限受阻）、`ref-fix-g3-red` 12失败/1通过、`ref-fix-g4-red` 27失败/2通过、`ref-fix-g5-s03-red` 15失败/1通过，均保存。环境/测试夹具错误单独留痕：首次 GET 空目录断言忽略了既有隔离 home；tomllib 模拟首次未让 runpy 注册模块导致 dataclass 错误；质量汇总正例首次误用默认前端配置而受 UI 门约束。修正测试输入后没有改弱产品拒绝条件。

`ref-fix-all-new-green` 为86通过；后续 `ref-fix-affected-green-02` 为309通过/1未选中。既有 LocalHarness 正例改用真实执行回执；旧损坏 PNG 常量改为已有 synthetic_png 正例；缺凭据读取原本错误允许的断言改为鉴权读取。已有仓库全扫描超时不算通过，限定组未运行它；宿主负责最终全仓、真实浏览器、发行版本复核。跨真实宿主长会话仍按原决定免验，真实 Hook 安装/触发、OS 链接矩阵、Python3.10 和远端 Actions 未验证。

收尾实测（不同测试组有重叠，不能将数量相加）：`ref-fix-tests-final` 为109通过/1未选中；随后补 C01 决策子目录登记基线的红测 `ref-fix-c01-nested-red`，修正扫描范围并重跑 `ref-fix-last-regressions` 为108通过，覆盖全部91项新增回归和原未决事项文件。`ref-fix-preserved-contracts` 19通过，核对正式 runtime_targets 生成、预览范围保护和项目阈值；贡献检查器原回归 `ref-fix-contribution-tests` 31通过。网页鉴权输入变更后会重新加载批注，`ref-fix-frontend-syntax` 通过 Node 内嵌脚本语法检查；仍不代替宿主浏览器验收。

静态检查 `ref-fix-ruff-final` 通过，`ref-fix-black-final` 252文件通过，`ref-fix-mypy-final` 21个修改生产模块通过；首次 Mypy 的 ASGI Receive 返回类型错误已按 Message 修正，无类型忽略。贡献检查 `ref-fix-policy-first`（33a5332）和 `ref-fix-policy-main`（26b0cb6）均通过；`ref-fix-skills-readonly` 同步一致，只读且不调用 Skill。离线构建 `ref-fix-build-final` 通过后，最后两处补充已由 `ref-fix-build-final-02` 重建，最终制品目录为 `output/branch-integration-2026-11-27/ref-fix-dist-final/`；前一次 wheel 比对293文件零差异，不能当作最后一版摘要。`ref-fix-source-boundaries-final` 核对原参考树39文件/39未提交、零摘要差异、无额外路径，原参考 HEAD 不动；根 HEAD=33a5332、main=26b0cb6，两类 diff --check 通过。全过程未提交、未暂存、未切分支、未推送/创建PR/合并main，原 stash 和已有未跟踪 `.claude/launch.json`、`.claude/worktrees/` 不动。

最终交回补记：`ref-fix-last-lint`、`ref-fix-last-black`（本次选择249文件）、`ref-fix-last-types`、`ref-fix-policy-final` 与 `ref-fix-diff-final` 全部通过；`ref-fix-handoff-final` 再次确认零暂存、根分支/HEAD/main不变、原39文件摘要不变。最终 wheel 与293个生产包文件逐字节一致，SHA-256=`85dd69025f40df689b9c96be50c2ae4fb7ad6656a3f497ef4d2b6407fb6b8dec`，取代首轮构建；这不等于干净环境安装、全仓质量门或正式发布通过。原始记录已满足各问题的红绿回归与限制说明，最终提交/合并仍由宿主验收后决定。

2026-11-28 UI 集成归属调整：`super_dev/reviewers/ui_review.py` 最终文件转由 `ui-review-evidence-boundary/adoption.md` 唯一认领；本批原有 `surface_intent` 贡献及上述历史说明保留。本轮只处理重叠 U16：无源码不能给用途一致的通过/优点，其他 LocalHarness 问题不在本阶段修复。

2026-11-27 分支集成复验：按用户“各个分支判断价值后修、合并，必须运行再合”的明确要求，将原工作树 39 个文件的逐字节快照移入 `ocx/branch-integration-2026-11-27`，原分支及未提交文件保持原样。原参考分支加本增量的目标回归 53 项通过，与独立工作流修复合流后的本增量/校验规则/执行约束/策略/未决事项回归 148 项通过；全生产目录 Ruff、244 文件 Black、相对 `main` 的贡献范围检查通过。重新实际启动原参考分支的 `super-dev web`，在隔离合成项目通过真实浏览器框选并保存画布批注，POST 返回 200 且 PNG/形状数据落盘，也完成了未决事项新增交互。构建包含本增量的 wheel/sdist 通过。原始日志与快照位于 `output/branch-integration-2026-11-27/`。这些结果不代表最终全量组合验收；独立审查仍在进行，记忆提案 GET 鉴权线索尚待核实和修复，主线合并及发布未放行。以下保留原批次历史结果，不能代替本轮复验。

- **原基线**：分支 `mixyoung/reference-updates` HEAD `4289b66`，`pytest tests/unit/test_enforcement.py tests/unit/test_validation_rules.py tests/unit/test_policy_manager.py -q` 通过 `120` 项。
- **实际执行验证**：
  - `black super_dev/ --check`：244 个源文件通过；
  - `ruff check super_dev/ tests/unit/test_harness_engineering_adoption.py`：`All checks passed!`；
  - `scripts/check_type_gates.py`：`[PASS] type-gates (22 targets)`，22 个核心文件无错误；
  - `mypy super_dev`：`Success: no issues found in 244 source files`；
  - `bandit -ll -q -r super_dev`：无中高危安全告警；
  - `pytest tests/unit/ -q --timeout=60`：`2995 passed, 5 skipped`（5 个为现有环境/平台条件跳过；针对 Web UI 交互卡片微调后已复跑定向套）；
  - `pytest tests/integration/ tests/e2e/ -q --timeout=120`：`389 passed`（全量集成与端到端套件全部通过）；
  - Web UI 实机浏览器交互验收：在隔离项目启动 `super-dev web`（`127.0.0.1:17890`），通过内置浏览器真实点击切换“工作流执行”页签，在 `<canvas>` 上完成矩形框（`rect`）、箭头（`arrow`）与文字（`text`："Tighten Header"）绘制并填报 `X-Super-Dev-Key` 提交，验证 `POST /api/ui-feedback/annotations` 返回 `HTTP 200`，`.super-dev/ui-feedback/` 成功写入 PNG 与矢量坐标记录；
  - `scripts/check_contribution_policy.py --base HEAD` 与 `--base 26b0cb6`：均 `PASS`（零受控文件重复归属）；
  - `scripts/sync_super_dev_skills.py`：`SUPER_DEV_SKILLS_IN_SYNC=yes`；
  - `TestIntegrityChecker.scan_project('.')`：`passed=True`（blocking `0`）；`MechanicalSweep(Path('.')).scan()`：`passed=True`（316 个源码文件零坏导入/秘密误报，仅检出既有 `generator.py` 两处 `# TODO`）。
- **行为正例与反例**：
  - 正例：非抽象具体类中的 `NotImplementedError` 占位存根、相对坏导入与硬编码凭据被 `MechanicalSweep` 检出，`@abstractmethod` 与正则示例字符串不误报；`post-edit` 累计触发 `enforce` 拦截与 10 步防漂移提醒，`pytest` 成功即清零而普通 `echo` 不清零；清单未跑验证显示 `[verification: not-run]`；提案默认停留在 `proposals/` 审核后方入索引；FTS5 增量索引与 RepoMap SHA256 过期检测生效；Web UI 画布批注安全落盘 `.super-dev/ui-feedback/`。
  - 反例 / 不适用：空项目或尚未生成 `*-repo-map.json` 时 `REPO-MAP-001` 与 `standards_context` 静默跳过不制造误报阻断；任何记忆或 Hook 均不绕过文档确认门禁或预览确认门禁。
- **未验证/按决策免验事项**：
  - 编辑债务默认策略已按用户决定锁定为 `"advise"`；
  - 静态清扫分档规则已按维护者同意拆分为 `MECH-001 (critical)` + `MECH-002 (high)` + `REPO-MAP-001 (medium)`；
  - 跨真实宿主（Claude Code / Codex CLI / Gemini CLI）实机长会话压缩钩子体验按维护者决定保留为不验收。

## 决定与回退

- **决定**：采用（2026-11-27 经项目维护者明示确认 `CONTRIBUTION_POLICY.md` v1.1 口径收口、`edit_check_policy="advise"`、以及 `MECH-001 (critical)` / `MECH-002 (high)` / `REPO-MAP-001 (medium)` 分档策略，结合全量单元测试、集成/端到端套与实机浏览器画布验收证据合入）。
- **局部回退方案**：新增模块（`mechanical_sweep.py`、`edit_debt.py`、`hook_runner.py`、`standards_context.py`、`repair_capsule.py`）均高内聚独立，删除对应文件并撤回相关接入修改及本 `adoption.md`、测试文件即可完整退回基线 `4289b66`，不影响原有 9 阶段流水线与 `parking-lot` 功能。
