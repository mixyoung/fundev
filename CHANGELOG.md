# Changelog

本文件记录 Fundev 的所有重要变更。格式基于 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)。

## 冲刺模式

JAM 是 Fundev 的冲刺模式，入口为 `fundev-jam`，变体值为 `jam`。不支持的 `flow_variant` 值会被拒绝。

## [5.6.0] - 2027-01-01

- 增加 DeepSeek Harness 0.4.1-alpha.1 的精确兼容声明、原生组件验证和 Windows 工具适配。其他 0.4.1 构建须单独验证。
- DSH 按项目接入策略和活动任务判断写入权限，技能或规则残留不会单独触发拦截。新项目默认按需管理，旧项目有效接入记录保留原限制。
- 新增 `fundev enforce` 项目模式、停用、任务交接与取消操作，统一 DSH 状态查询、诊断与跨目录检查。

- 专项组件验证核对当前工作项已确认的文档，修正 Go 技术名识别和旧版检查缓存失效问题。

## [5.5.1] - 2026-12-29

- 修复 DeepSeek Harness 0.4.0-alpha.1 至 0.4.0-rc.1 拒绝安装 Fundev 插件的问题，保留原有兼容范围。
- 切换工作目录或执行主机时重新核对项目授权，防止原项目的写入权限转移。
- 启用插件前检查 DSH 版本。诊断区分插件登记、桌面配置和会话加载，插件发现页按 npm 实际发布记录更新。

## [5.5.0] - 2026-12-29

- 宿主生态默认展示全部受支持工具，可按名称、别名、类型和接入状态筛选。未登记项目仍能查看接入步骤。
- 项目配置区分交付目标、前端技术、所属行业和应用场景。保留原有配置和自定义场景，缺少执行模板时给出说明。
- 保存配置时只更新有变化的字段，保留其他工具写入的配置值。工作流没有对应模板时明确提示，避免把不兼容的技术替换为 React。

## [5.4.0] - 2026-12-28

- 在 Web 工作台的「交付与审查」查看项目质量评分、扣分依据、历史和整改建议。分数达标但必检项未通过时，直接显示原因，区分尚未复审与复审未通过。
- 统一工作台、流程恢复、发布演练和交付检查的判断。拒绝误用相似工作项、旧代码或结论冲突的报告。流水线指标更新后重新评估并同步交付包。
- 增加项目归一性检查和按任务核对源码、用例与测试结果的能力。优化知识检索和沟通提示，切换任务或修改资料后重新选择相关内容。
- 修复 Windows 上完成前验证反复扫描外层仓库导致的超时，保留原有时间限制。重跑组件验证时保留仍然适用的自检，旧记录变更时先归档。

## [5.3.0] - 2026-12-27

- Web 新增「设计与体验」分组。可以浏览项目约束和设计参考，试选配色、排版与布局，并排比较两套方案在不同状态下的表现。
- 支持导入设计数据、导出简报与令牌，核对差异后应用到当前项目。保留原有审批流程，回退时拒绝覆盖后续改动。
- 支持从本地组件声明和 Storybook 清单查看组件，关联 Figma 设计来源，按页面、组件、视口和版本复查截图。区分草稿示例、运行证据与人工结论。
- 完善文档审阅、运行历史、任务选择、项目业务领域和编程语言偏好、专家资料和项目宿主接入。修复未决事项详情中文竖排。

## [5.2.0] - 2026-12-26

- 工作流概览直接读取当前项目的进度和三份核心文档。没有 Web 运行记录时也能查看九阶段和待办，继续开发与发起新运行分开操作。
- 本机交互终端提供一次性授权链接，显式设置的 API 密钥继续优先使用。配置页补充参数含义，默认收起高级要求。
- 交付审查改为按需执行，支持取消。后台扫描期间仍能访问控制台，识别 Cargo 标记的编译缓存，保留普通同名源码目录。
- 修复启动请求被阶段或审批检查拒绝后仍会写入配置的问题。控制台加载静态文件和轮询健康状态不再占用业务接口的请求额度。

## [5.1.1] - 2026-12-25

- 修复安装时自动刷新可能覆盖自定义技能、命令和插件配置的问题。卸载按文件归属清理，保留个人文件和其他宿主仍需使用的内容。
- 重装和修复时核对完整路径清单，正确执行跳过技能和命令的选项。安装和探测不再改写开发进度。
- 兼容 Windows 上 Git 统一转换换行符的情况。详细诊断遇到缺失的合规报告时直接标明缺失，避免为此扫描整个项目。

## [5.1.0] - 2026-12-24

- 更新本机 Web 控制台，使用 Astryx 组件与 Fundev 品牌，支持浅色、深色和跟随系统。可按编号查找已加载的运行，分开查看项目材料和所选运行的审查结果。
- 完善配置保存、未决事项、截图批注和人工确认。提交已受理但刷新失败时提示重新核对，避免重复提交。
- 修复部分 Windows 浏览器获取空归档时无法阅读文档的问题。阅读和下载复用同一份归档校验，拒绝不完整响应。
- 字体、样式和脚本随 Python 包分发。使用控制台无需另装 Node.js 或启动前端开发服务。

## [5.0.0] - 2026-12-23

- 最低 Python 版本提高到 3.12，停止支持 3.10 和 3.11。稳定版测试覆盖 3.12 至 3.15。
- 重装时可补回确认由 Fundev 独立创建的缺失规则文件。原文件含有用户内容、归属不明确或标记损坏时，保留现场并提示处理。
- 修复失败不再显示成功，缺失必需规则文件会导致接入和诊断校验失败。保留其他宿主的安装记录。

## [4.5.0] - 2026-12-23

- 文档并行生成只重试遇到暂时性错误的项目。阶段执行共用超时预算，收到停止请求后等待在途工作收尾。
- 命令行和 Web 共用项目运行锁。生成文件与检查点按工作流版本提交，中断后可恢复，遇到用户后续修改时保留现场。
- 保留文档和预览确认，避免仅恢复已完成阶段时重复通知。更新测试工具和 CI 模板，增加 Python 3.16 预览专项。

## [4.4.0] - 2026-12-21

- 统一 UIUX 文档、设计合同与前端参考样式的配色和字体，复核时保留已有设计决定。
- 修复图表与设计数据解析，改进中文检索和页面任务判断，新增组件、布局与动效资料。
- 更新无障碍、前端性能与安全知识，按项目版本选择 Next.js 参考模板。详见 [4.4.0 发布说明](docs/releases/4.4.0.md)。

## [4.3.0] - 2026-12-15

- 新增仅用户级技能安装，改进 Windows 自定义路径识别与交互预选。
- 优先展示 12 个工具，增加 Qoder CN、JetBrains AI、Junie CLI、Kimi Code Desktop 等技能入口。手动和历史兼容项单列。
- 文本选择空输入取消，非交互全选需要明确指定。详见 [4.3.0 发布说明](docs/releases/4.3.0.md)。

## [4.2.0] - 2026-12-14

- WorkBuddy 和 ZCode 新增项目技能和写入钩子。ZCode 需在工作区审查并信任钩子。
- Codex 和 Claude Code 可在工具执行前按工作项和阶段检查写入。Claude Desktop 的 Code、Cowork 和普通聊天分别说明适用条件。
- DSH 插件收紧受管会话中的写入范围。需求追溯保留原编号，区分实现与测试，并改进命令日志脱敏和上游更新检查。
- Python 核心与 DSH 插件同步为 4.2.0，npm 引导器保持 0.0.2。详见 [4.2.0 发布说明](docs/releases/4.2.0.md)。

## [4.1.1] - 2026-12-14

- Doctor 默认只检查项目选择的宿主，启动即显示进度，分区列出结果和下一步。保留 `--all` 全量检查。
- 修复 Windows 上 uv 自更新的启动器占用、旧版项目技能刷新和中文错误显示问题。
- 核对共享路径的宿主归属，避免重复更新误改项目文件。项目接入时不再写入用户目录的版本缓存。
- Python 核心与 DSH 插件同步为 4.1.1，npm 引导器保持 0.0.2。详见 [4.1.1 发布说明](docs/releases/4.1.1.md)。

## [4.1.0] - 2026-12-14

- CLI 每个用户安装一次。向导默认只在项目中接入规则、命令和支持的技能。跨项目共享请显式使用 `fundev install --with-user-surfaces`。
- 修复重复接入、自动修复和项目升级可能改写用户级配置的问题。保留已有的用户级技能。
- DeepSeek Harness 插件支持首次请求时确认接入，也可使用 `fundev install --host dsh --enable-dsh-plugin` 启用桌面插件。
- 更新中英文安装说明和官网。Python 核心与 DSH 插件版本同步为 4.1.0，npm 引导器保持 0.0.2。详见 [4.1.0 发布说明](docs/releases/4.1.0.md)。

## [4.0.2] - 2026-12-13

- 中英文 README、官网首页与分享摘要统一使用品牌主标题和产品介绍。
- Python 核心与 DSH 插件配套版本为 4.0.2，安装引导器保持 0.0.2。详见 [4.0.2 发布说明](docs/releases/4.0.2.md)。

## [4.0.1] - 2026-12-13

- 明确 Fundev 的 AI Coding Harness 定位。中英文 README 和官网以课程预约示例解释从需求到验收的全过程。
- 统一九阶段公开名称。第九阶段为「交付与发布」，内部步骤单独记录。
- 公开目录列出 31 个宿主，默认安装范围保持不变。示例与部署配置分别集中在 `examples/`、`deploy/`。
- 知识条目以技术主题作为标题，去除个人与团队落款。更新说明见 [4.0.1](docs/releases/4.0.1.md)。

## [4.0.0] - 2026-12-13

- [PyPI](https://pypi.org/project/fundev/4.0.0/) 和 [GitHub Release](https://github.com/mixyoung/fundev/releases/tag/v4.0.0) 已发布。npm 提供 [fundev-dsh 4.0.0](https://www.npmjs.com/package/fundev-dsh/v/4.0.0) 和 [fundev 0.0.1 引导器](https://www.npmjs.com/package/fundev/v/0.0.1)。
- **破坏性变更**：DSH 使用 `dsh-v1` 绑定工作项。无法核实当前绑定时，已接入项目的会话须先用 `/fundev` 或 `/fundev-jam` 绑定工作项才能写入。普通 DSH 项目沿用宿主权限。
- `fundev-dsh` 在一个插件中提供两个原生命令、`fundev_status` 查询和写入门禁。安装器支持 `--with-dsh-plugin`，诊断可检查副本、版本、配置和登记。
- 交付项目独立定版。打包器依据项目清单核对产品文档、变更记录和发布说明，拒绝版本冲突。
- 使用要求和验证范围见 [4.0.0 版本说明](docs/releases/4.0.0.md)。

## [3.0.1] - 2026-12-11

- 正式 Web 控制台采用 React 流程工作台，在首屏展示当前阶段、人工确认和下一步操作。
- 样式、脚本、图标和品牌图片随安装包提供。启动控制台后，浏览器通过 Fundev 服务同源加载资源。
- 通过现有 API 查看真实核心文档和产物，三文档确认及前端预览确认由用户提交。
- 安装方式和验收范围见 [3.0.1 版本说明](docs/releases/3.0.1.md)。

## [3.0.0] - 2026-12-11

### 版本能力

- Fundev 提供终端入口 `fundev` 及宿主内的文档、阶段确认、质量验证与交付证据。
- 项目配置为 `fundev.yaml`，当前状态存于 `.fundev/`，环境变量使用 `FUNDEV_*` 前缀。
- 宿主接入、维护脚本、CI、官网和安装文档使用当前项目地址。

### 安装与验证

- 版本能力、安装条件和验证方式见 [3.0.0 版本说明](docs/releases/3.0.0.md)。
- 可安装制品与校验文件以 [GitHub Releases](https://github.com/mixyoung/fundev/releases) 为准。

## [2.7.2] - 2026-12-08（待发布）

### 安装与事实修复

- #40 补齐 DSH 安装入口，保持非交互终端默认 `all` 和检测到宿主默认全选（包括 Experimental）；Codex 与 Codex CLI 分别显示真实主入口 `/super-dev` 与 `$super-dev`，自然语言回退继续保留。
- 安装器按 DSH、Claude Code、Codex、Codex CLI 的共享顺序置顶；卸载需要二次确认，删除失败保持可见且可重试，窄屏减少可见行并压缩已选摘要。
- 修正 27 个公开宿主、11 位专家、Grok Build 命名与 Copilot CLI 等级等当前事实；官网保持静态镜像，并由测试对照后端宿主顺序和真实入口。
- 修复 `super-dev web` 的端口优先级：显式 `--port` 优先，其次读取 `SUPER_DEV_API_PORT`，最后回退到 7890。

### 归一性原则与仓库检查

- #41 增加归一性原则，登记术语、事实来源、行为实现、模板副本四类规则及豁免，不改变产品方向、确认门或质量阈值。
- #43 增加术语、版本、生成物三条可执行检查和隔离 pytest 运行器，复用既有 Skill 同步器；补反向样例、三类用户文案注入和 Git 文件受控状态测试。
- #44 更新终态回执与 NRM-005 状态，明确检查已合入 main 但未接入 CI。

### 验证边界

- 本段当前为待发布记录，不把基线预检、定向测试或旧提交 CI 写成 2.7.2 发布通过证据；候选与最终提交的实际验证见对应 `adoption.md`。
- 三条归一性检查仍可手动运行，未接入 CI 或 preflight；NRM-003 安装命令重复和 NRM-004 两套宿主机制仍待处理。

## [2.7.1] - 2026-12-06

### 修复与 DSH 适配

- 对齐本机最新 DeepSeek Harness 0.2.3-alpha.4：移除新版桌面下阻止 `apply()` 的未使用 `tools` 注入，`engines.dsh` 使用宽松范围 `>=0.2.2`，通过宿主正常引擎检查，不使用版本豁免。
- 只读 Git 快照同时以 `core.fsmonitor=false` 禁止仓库配置的可执行 fsmonitor 钩子；sentinel 对照证明直接状态查询可触发而快照不再执行。
- 修复只读 Git 身份快照的 textconv 命令执行边界：工作区与暂存区 diff 均增加 `--no-textconv`，防止预备项目中的仓库级 diff 驱动在 DSH 禁子进程钩子安装前执行；回归覆盖两种差异路径和直接对照。
- 将维护与审计链路的 `filelock` 安全下限提高到 4.3.0，锁文件实际解析为 4.3.3，消除 4.2.1 的已知漏洞报告；不改变运行时用锁流程。
- 修复交付冒烟中 Python 验证误用其他 `python3` 的问题：编译与 pytest 均使用当前管线的 `sys.executable`，保留真实失败和任务门禁，不伪造完成状态。正式 pytest 配置仅以 `tests/` 为测试根，避免误收集 `output/` 历史副本。

### 状态与边界

- **2.7.1 已于 2026-12-06 通过 GitHub-only 正式发布**： [GitHub Release](https://github.com/mixyoung/super-dev/releases/tag/v2.7.1)，annotated tag 与 Release 均绑定合并提交 `d5eeceee6b9a9a61d3c82525afd7d790358479ce`。发布不代表已部署或全部 DSH 交互复核完成。
- 发布前 PR #37 与 main push CI 均全绿；在合并提交上重新构建并绑定制品，上传后回读摘要一致。详见 [2.7.1 发布说明](docs/releases/2.7.1.md)。
- 保留 DSH 工作项、会话绑定和确认门；`inspect` 的只读产物投影与持久化写边界有明确区分。

## [2.7.0] - 2026-12-01

### 新增与强化

- 开发期限定验证（S04）：按项目已允许的固定测试计划执行，依据完整收集记录和当前输入清除可证明的直接测试文件记录；不推断未映射的生产覆盖，不替代正式质量门。
- Web/UI 工作台与宿主界面对齐，分离源码检查、浏览器运行和视觉评审证据；缺失或过期证据不算通过，只读请求不触发隐式写入。
- DeepSeek Harness 接入源码包含原生规格、范围绑定、进度与取消、共享保存和归档一致性。仍为实验性，桌面与真实模型验收未完成。
- 保留并加强未决事项停泊、工作项绑定、确认门和项目质量阈值；参考来源巡检默认不启用外部写入。

### 修复与发布安全

- 修复验证取消、输出捕获路径别名、报告写入失败及并发后的待验证清单显示等边界。
- 交付冒烟在隔离临时项目中使用真实 Chromium 执行完整页面/状态/视口矩阵，导入实际截图和交互记录后再经过原预览门；不伪造视觉或真实宿主验收。
- 维护发布入口统一为 GitHub Release-only；旧 `publish.sh` 仅作为兼容入口，默认不发布，PyPI/TestPyPI 路径直接拒绝。
- 发布前拒绝已有标签/Release、调试跳过参数和未合入主线的提交；校验版本、包内容、源码输入与制品摘要，删除自动覆盖旧附件的路径。
- 修正 Windows 发布脚本测试的 Git Bash 路径识别，避免把整组跳过当成通过；持续集成运行浏览器回归并严格执行既有格式检查要求。
- 将锁定文件中已被上游撤回的 `primp 1.2.2` 更新为相邻的 `1.2.3`；Playwright 仅作为开发测试依赖。

### 状态与边界

- **2.7.0 已于 2026-12-01 正式发布**：[GitHub Release](https://github.com/mixyoung/super-dev/releases/tag/v2.7.0)，标签绑定提交 `8d4c0ef09557e9e00d8df114a4a98c3796cbc9fc`。发布不代表已部署或 DSH 实机验收通过。
- 用户原图与展示保持原样；旧版发布说明、历史迁移资料和既有发布附件不被覆盖。
- 安装升级、兼容性与验证口径见 [docs/releases/2.7.0.md](docs/releases/2.7.0.md)。

## [2.6.0] - 2026-09-18

### 可靠性收敛

- `workflow-state.json` 成为唯一当前流程状态，并新增修订冲突、跨平台锁、原子提交、历史快照和恢复基础。
- `SESSION_BRIEF.md` 改为根据最新状态自动生成并携带工作项与状态修订。
- `pipeline-state.json` 只允许一次迁移，成功后删除；引擎和专家阶段检查统一读取当前状态与阶段记录。
- 新增候选绑定的证据信封，区分代码、输入和制品摘要；代码变化后旧验证不再支持当前通过。
- 新增正式发布观察记录，只更新 `released`，不推导部署或运营成功。
- Fresh Verification 改用受控临时文件收集输出，不再被测试内后台子进程继承的管道拖住；长时运行每分钟显示心跳，并强化正常结束、超时与取消时的子进程清理。可选的目标隔离模式会在同一候选和总预算下分别运行各测试目标，避免长生命期 pytest 进程的跨文件资源累积，最后汇总为一份 JUnit 和证据信封。
- 本版本不增加阶段、Agent Runtime、多项目调度、Memory 2.0、UI 或通用插件市场。

### 发布

- 通过 `mixyoung/super-dev` 的 GitHub Release 正式发布 wheel、sdist 与 `SHA256SUMS.txt`，不上传 PyPI。
- 发布标签为 `v2.6.0`，正式说明见 [docs/releases/2.6.0.md](docs/releases/2.6.0.md)。

## [2.5.1] - 2026-09-16

### 新增与强化

- 建立 L0-L4 内容权威、确定性知识信封与状态/工具控制守卫；仓库和外部指令只作为待审数据，不能自行取得权限。
- 收敛阶段专家单一真源与 ExpertProfile v2，记录适用性、输入输出、权限、证据、停止和交接合同；独立评审必须绑定真实会话与候选。
- 为标准流程增加 Spec 前工作项身份、文档摘要绑定和原子状态写入；已有 change、确认与证据不能污染新任务。
- 解耦 `delivery_ready`、`released`、`deployed`、`operating` 四类事实；候选摘要排除用户本地配置与机器级 Git ignore 差异。
- 修正 Feature Checklist 将研究优先级误判为缺口的问题；纯路线图只有关联当前未完成任务时才计作 gap，unknown 不伪装为 covered。

### 修复

- 提示生成绑定明确的当前变更，恢复未完成任务，不再按最新文件或固定阶段猜测执行上下文。
- 对齐只读请求、标准预览确认与无界面项目的适用边界，保留既有确认和质量要求。
- 对齐知识、专家、宿主及框架提示；无显式适用条件的知识要求继续默认强制，明确条件按条件执行。
- 修复常规 QA 被验证变体覆盖、专家自定义设定未进入提示及引号解析问题，补充相关回归。

### 保留边界

- 不增加主流程、专家或知识自循环，不改变默认质量阈值。
- 比赛流程与文案保持不变；赛事 Skill 仅同步版本元数据，不更新用户全局安装。
- 本版本仅通过 `mixyoung/super-dev` GitHub Release 发布 wheel、sdist 与校验和，不上传 PyPI，也不执行部署。详见 [2.5.1](docs/releases/2.5.1.md)。

## [2.5.0] - 2026-09-07

本 fork 的 GitHub-only 发行版；保留宿主执行、Fundev 治理的使用方式。完整说明见 [2.5.0](docs/releases/2.5.0.md)。

### 新增与完善

- 结构化范围声明、只读阶段影子台账与对照；不授予影子台账流程控制权。
- 最小扩展机制与完成前验证：来源锁、权限、执行器、证据、所有权和路径检查。
- 择优吸收 Forge、需求审查与 Grill 的软内容；固定贡献和演进边界，不引入独立外部程序或新必经阶段。
- Windows 测试隔离与真实必过 CI，项目必需/用户可选的宿主就绪口径。

### 修复

- 类型与外部输入边界、缓存类型隔离、UI 契约安全文件名、中文编码、跨平台路径、日志释放与 Git Bash 选择。
- 规则解析内容缓存与实例隔离，知识索引绑定目标项目；性能脚本失败正确返回非零。
- 七个依赖的已知漏洞版本下限，修正安全 CI 的错误调用和吞错。
- 补齐发行包遗漏的既有规则 YAML、设计数据、文档模板及 Web 静态入口。

### 发布边界

- 不上传原作者 PyPI 包；安装/升级使用本 fork 的 Git 标签或 Release wheel。
- 标准流程、确认权与质量阈值不变；冷启动和热初始化指标分别报告。
- 可选宿主插件包不作为本次独立发行制品，旧开发任务的应用验收状态不冒充包发布结果。

## [2.3.4] - 2026-04-10

### 主题

Plan-Execute 编排升级 + Overseer 监督者 + Claude/Codex 混合审查

### 致谢

- 感谢 **staruhub** 提交并推动合入 [PR #10](https://github.com/shangyankeji/super-dev/pull/10)，本次版本的核心能力来自这次贡献。

### 新增

- **Plan-Execute 执行引擎**：结构化执行计划、拓扑波次排序、步骤状态机、步骤级验证门、失败预算和持久化计划状态。
- **Overseer 监督者角色**：独立质量观察者，在阶段与步骤检查点持续监控计划偏差、质量下降和未解决审查结果，并可在关键问题下中止流水线。
- **Claude Code + Codex 混合模式**：Claude Code 负责实现、Codex 负责独立审查，审查结果由 Overseer 统一跟踪和校验。
- 新增配置项：`execution_mode`、`overseer_enabled`、`codex_review_enabled`、`codex_review_phases`、`overseer_halt_on_critical`、`plan_failure_budget`。

### 变更

- 官网首页已同步到 `2.3.4`。
- 官网更新历史页已新增 `2.3.4` 条目。
- README、发布说明和版本真源已统一到 `2.3.4`。

## [2.3.3] - 2026-04-07

### 主题

宿主适配质量 + 安装升级体验

### 废弃

- **Claude Code 不再安装 `super-dev-core` 别名**：统一为 `super-dev` 单一入口。升级后自动清理旧版残留（对用户无感）。

### 新增

- **`super-dev update` 升级后自动迁移**：pip/uv 升级完成后自动调用新版 `super-dev migrate`，一步完成升级+迁移。
- **`super-dev` 无参数自动迁移旧版**：检测到项目配置版本低于当前 CLI 版本时自动迁移。
- **`super-dev migrate` 全宿主迁移**：重写为全宿主迁移引擎，自动检测所有已接入宿主并重建配置/Skill/slash/协议到最新版。
- **`--auto` 同族宿主智能去重**：同时检测到 cursor + cursor-cli 等同族宿主时自动选择功能更完整的 CLI 版本。
- **Roo Code**：IntegrationTarget 补齐 `.roo/commands/super-dev.md`。
- **OpenCode**：IntegrationTarget 补齐 `.opencode/commands/super-dev.md`。
- **Kilo Code**：补齐项目级 `.kilocode/skills/super-dev-core/SKILL.md` 和用户级 Skill surface。
- **VS Code Copilot**：补齐 HOST_CERTIFICATIONS 认证条目。

### 修复

- **commands 文件内容错误**：`setup()` 生成 `.roo/commands/`、`.opencode/commands/` 等 command 文件时走 fallback 生成了通用 rules 内容而非 slash command 格式。
- **SkillFrontmatter 默认 name**：从 `"super-dev-core"` 改为 `"super-dev"`。
- **所有 `skill_name="super-dev-core"` 硬编码**：全部改为 target-aware 或统一为 `"super-dev"`。
- **`install.sh` Skill 提示**：去除 `super-dev-core` 名称。
- **版本提示**：统一为 `super-dev update` 而非 `pip install -U`。

### 测试验证

- 全量 2151 测试通过，0 失败。

## [2.3.2] - 2026-04-06

### 新增

- Claude Code 按 `CLAUDE.md + .claude/skills + ~/.claude/skills + optional plugin enhancement` 收口。
- Codex 按 `AGENTS.md + .agents/skills + repo plugin enhancement` 收口，并区分 App/Desktop、CLI、fallback 三入口。
- `session_resume_card`、`doctor`、`detect`、`start`、`continue`、Web API 显示现实场景卡（第二天回来继续开发、只想知道当前唯一下一步、当前确认门内继续修改、本地流程中断后恢复）。
- `.super-dev/SESSION_BRIEF.md` 新增 `## 现实场景怎么做` 段落。
- 新增/强化 `workflow-history`、语义 workflow 事件、`hook-history`、`workflow/framework/hook/operational harness`、`recent operational timeline`，已进入 `proof-pack`、`release readiness`、恢复卡、`SESSION_BRIEF`。
- `framework_playbook` 覆盖 `uni-app`、`Taro`、`React Native`、`Flutter`、`Desktop Web Shell`，进入提示词、UIUX 文档、`ui-contract.json`、frontend/implementation builder、runtime/quality gate/proof-pack/release readiness。

### 变更

- 21 个宿主口径继续收正：`20` 个统一接入宿主 + `1` 个 OpenClaw 手动插件宿主。
- Kiro / Qoder / Cursor / Trae / CodeBuddy 等宿主的官网说明、安装引导、能力审计页与代码模型重新对齐。
- emoji 作为功能图标被系统级禁止，被 runtime、UI review、quality gate、release readiness 一起拦截。

## [2.3.1] - 2026-04-03

### 新增

- Codex 深度适配：`AGENTS.md + Skills + repo plugin 增强` 双层模型。
- Codex 三入口统一：App/Desktop `/super-dev`、CLI `$super-dev`、回退 `super-dev: 你的需求`。
- Claude Code 深度适配：`CLAUDE.md + .claude/skills + ~/.claude/skills + optional plugin enhancement`。

### 变更

- 安装引导不再使用"slash 宿主 / 非 slash 宿主"二分法，改为基于宿主真实入口模型。
- Codex 标记为 skill-first 模式（App/Desktop `/super-dev`、CLI `$super-dev`）。
- Claude Code 标记为 `CLAUDE.md + Skills` 主模型，`commands / agents` 仅作为兼容层保留。
- Onboard 完成页删除过期 `/super-dev init` 提示，改为真实宿主入口指导。
- 版本真源统一为 `2.3.1`，README / README_EN / QUICKSTART / HOST_USAGE_GUIDE / INSTALL_OPTIONS 同步更新。
- 官网首页 Hero、终端演示、更新历史同步到 `2.3.1`。

## [2.3.0] - 2026-03-31

### 新增

#### Enforcement 执行层

- `super-dev enforce install` — 自动为宿主配置 hooks（PreToolUse emoji 检查等）。
- `super-dev enforce validate` — 运行验证脚本，检查 emoji/import/color/route 合规性。
- `super-dev enforce status` — 查看当前执行层配置状态。
- `super-dev detect --auto` 时自动安装 enforcement hooks。

#### Memory 记忆系统

- `super-dev memory list` — 列出所有项目记忆。
- `super-dev memory show <name>` — 查看指定记忆内容。
- `super-dev memory forget <name>` — 删除指定记忆。
- `super-dev memory consolidate` — 触发 Dream 整合。
- 4 种记忆类型：user、feedback、project、reference。
- MEMORY.md 索引，200 行 / 25KB 自动限制。
- Dream 整合器：4 阶段后台记忆合并（去重、聚合、摘要、写回）。

#### 代码生成器

- `super-dev generate scaffold --frontend next` — Next.js App Router 项目脚手架（16 个文件）。
- `super-dev generate components` — UI 组件脚手架（Button/Card/Input/Modal/Nav/Layout）。
- `super-dev generate types` — 从架构文档生成共享 TypeScript 类型。
- `super-dev generate tailwind` — 从 UIUX 设计 tokens 生成 Tailwind 配置。

#### Expert 专家系统

- `super-dev experts list` — 列出所有专家（内置 + 自定义）。
- `super-dev experts show <name>` — 查看专家定义。
- 12 位内置专家 Markdown 定义：PM、ARCHITECT、UI、UX、SECURITY、CODE、DBA、QA、DEVOPS、RCA、PRODUCT、VERIFICATION。
- 用户可通过 `.super-dev/experts/*.md` 自定义专家。
- 新增对抗性验证专家（VERIFICATION.md），在质量门禁中担任"红方"角色。

#### Hook 系统

- `super-dev hooks list` — 列出已配置的 hooks。
- `super-dev hooks test <event>` — 测试 hook 执行。
- 8 种 hook 事件：PrePhase、PostPhase、PreDocument、PostDocument、PreQualityGate、PostQualityGate、OnError、SessionStart。
- 在 `super-dev.yaml` 中通过 YAML 配置，支持 Shell 和 Python 执行器。

#### Context Compact（上下文压缩）

- `super-dev compact list` — 列出各阶段的压缩摘要。
- `super-dev compact show` — 查看指定阶段的压缩内容。
- 9 段结构化摘要模板，自动在阶段切换时保存/恢复上下文。

#### Web API

- 11 个新端点：记忆管理、hooks 管理、专家查询、上下文压缩、会话状态等。

#### 条件规则系统

- 新模块 `super_dev/rules/` — 支持 `.super-dev/rules/*.md` 条件规则。
- 规则可通过 frontmatter `paths` 指定只对特定文件生效，支持排除模式。

#### UX 增强

- 首次使用引导：3 步快速开始面板，最多显示 4 次后自动隐藏。
- Tips 提示系统：根据当前阶段显示上下文相关的操作建议。
- 项目模板：`super-dev init --template ecommerce/saas/dashboard/mobile/api/blog/miniapp`。
- `doctor --fix`：自动修复检测到的安装问题。
- Shell 补全：`super-dev completion bash/zsh/fish`。
- 版本更新检查：PyPI 24h 缓存，有新版时提示升级。
- `super-dev feedback`：快速打开 GitHub Issues 反馈。
- `super-dev migrate`：2.2.0 → 2.3.0 一键迁移。

### 变更

- Skill 模板引擎升级：支持宿主特定 frontmatter 渲染、编码前门禁、常见错误速查、阶段宣告机制。
- Prompt 生成器重构为分层注册制（9 段优先级架构），支持数据驱动规则和行为约束模板。
- Pipeline 引擎集成 Hook 系统、上下文压缩、记忆提取、Session Brief 全链路增强。
- CLAUDE.md 增强：编码约束段、技术栈预研要求、图标与视觉规则、前后端对齐规则、每文件自检要求。
- 4-Agent 并行审查框架（复用 + 质量 + 效率 + 安全）。
- 验证脚本增强：多级输出（Level 1 阻塞 / Level 2 警告 / Level 3 建议），新增 console.log / hardcoded localhost / TODO-FIXME / 大文件 / package.json scripts 检查。
- `--help` 分组显示（核心 / 治理 / 分析）。
- 品牌输出使用纯 ASCII 字符，兼容所有终端。
- 版本号全面统一为 2.3.0。

### 破坏性变更

- 版本号从 2.2.0 升级至 2.3.0。
- `super-dev.yaml` 中 version 字段默认值变更为 2.3.0。
- 配置迁移：运行 `super-dev detect --auto` 以更新宿主集成配置。

### 修复

- `detect --auto` 现在会实际安装文件（之前仅生成报告）。
- `detect` 与 `doctor` 现在使用相同的检测逻辑（不再出现互相矛盾的结果）。
- `super-dev` 无参数时显示欢迎信息而非内部状态。
- `super-dev status` 在初始化后显示"已初始化，等待开始"。
- SKILL.md 中 `config show` 修正为 `config list`。
- 仓库地址修正为 `shangyankeji/super-dev`。

### 测试验证

- 全量测试：1643 passed。
- `ruff check`：通过。
- `python3 -m compileall super_dev`：通过。

## [2.2.0] - 2026-03-29

### 新增

- 重构工作流状态机与恢复链，补齐 `resume / next / SESSION_BRIEF / workflow-state` 语义，支持下班后、宿主关闭后、第二天回来继续当前流程。
- 宿主接入与诊断链路升级，统一 `start / detect / doctor / Web API` 的决策卡与恢复卡。
- UI 系统正式接入主流程：新增 `ui-contract.json`、`design-tokens.css`、`ui-contract-alignment`，从需求到 release 全链路治理。
- Release / proof-pack / quality gate / release readiness 进一步打通。
- UI 组件生态偏向 `shadcn/ui + Radix + Tailwind`，允许基于场景选择更合适方案。
- UI review 新增对主题入口、导航骨架、组件导入路径、反模式命中的结构化检查。
- `quality gate`、`proof-pack`、`release readiness`、`frontend-runtime` 均已纳入 UI 契约执行校验。
- 支持 Windows / 自定义安装路径发现逻辑，支持 `SUPER_DEV_HOST_PATH_<HOST>` 覆盖。

### 变更

- 正式产品口径统一为 `20` 个统一接入宿主，`OpenClaw` 改为手动插件安装路径。
- 宿主安装、检测、恢复、继续、返工、发布动作语义统一。
- 显式指定宿主时，系统会围绕该宿主给出决策，不再被自动检测结果带偏。

### 测试验证

- 全量测试：1281 passed。
- `ruff check`：通过。
- `python3 -m compileall super_dev`：通过。
