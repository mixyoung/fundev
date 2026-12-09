# Fundev 3.0.0 重命名映射表

> 状态：维护者已确认 D01–D03 并附加执行边界，同意开始第 1 阶段；第 1 阶段报告完成后，再进入第 2 阶段。
>
> 基线：`origin/main` = `eb9bd3e0adea21dd326dfdb3c50e72a5f9d45096`；统计日期：2026-12-09；确认日期：2026-12-09。
> 工作分支：`chore/rename-fundev-3.0`。本地 `main` 原有领先提交不纳入本分支。
> 目标：一次性完成破坏性重命名，不提供旧命令、旧配置、旧环境变量、旧宿主名称的兼容层、双读或弃用提示。

## 1. 统计口径与总览

### 1.1 统计方法

- 每个写法分别执行 `git grep -I -n --fixed-strings -- <旧值>`。
- “出现次数”按每行内容中的字面出现次数求和；“命中行”是 grep 行数；“文件数”是去重后的 tracked 文件数。
- 另用大小写不敏感的 `super[-_ ]?dev|superdev` 扫描补漏；因此下表文件数会重叠，不能直接相加。
- 路径使用 `git ls-files` 后按同一旧名规则匹配。`superpowers` 等不包含旧产品名的路径不计入。
- 本统计不含未跟踪/忽略的缓存，也不把二进制文件当作可安全做字面替换的文本。
- 本文件是在基线之后新增的审查材料，不计入下列基线数字。

### 1.2 字面形式统计

| 旧值 | 新值（默认） | 出现次数 | 命中行 | 文件数 | 类别 | 是否自动替换 | 白名单理由 |
|---|---|---:|---:|---:|---|---|---|
| `super-dev` | `fundev` | 7,792 | 6,376 | 520 | 发行名、CLI、路径、配置 | 是，仅适用阶段和非白名单区域 | 历史发布、历史 change、外部 URL 等见第 7 节 |
| `super_dev` | `fundev` | 2,390 | 2,219 | 380 | Python 模块、制品、标识符 | 是，仅适用阶段和非白名单区域 | 历史渲染器及固定旧提交路径除外 |
| `SUPER_DEV` | `FUNDEV` | 270 | 265 | 116 | 环境变量前缀、常量、标记 | 是，仅适用阶段和非白名单区域 | 历史条目除外 |
| `Super Dev` | `Fundev` | 1,456 | 1,413 | 353 | 品牌、文案、注释 | 是，仅适用阶段和非白名单区域 | 历史发布原文及第三方原文除外 |
| `superdev` | `fundev` | 129 | 128 | 69 | 紧凑标识符、示例域名、变量 | 是，仅适用阶段和非白名单区域 | 仅明确的外部内容例外 |
| `SuperDev` | `Fundev` | 348 | 348 | 43 | 类名、紧凑品牌 | 是，仅适用阶段和非白名单区域 | 历史渲染对照数据除外 |
| `SUPER DEV` | `FUNDEV` | 110 | 101 | 10 | 宿主托管块、全大写标题 | 是，仅适用阶段和非白名单区域 | 历史渲染对照数据除外 |
| `SUPERDEV` | `FUNDEV` | 45 | 45 | 1 | 模板占位符前缀 | 是 | 无 |
| `Super-Dev` | `Fundev` | 26 | 26 | 12 | HTTP 请求头等复合标识 | 是，历史条目除外 | 官网历史更新日志除外 |
| `superDev` | `fundev` | 2 | 2 | 1 | 浏览器存储键 | 是 | 无 |
| **合计（各字面形式分别计数）** | — | **12,568** | **10,639（大小写补漏扫描）** | **796（大小写补漏扫描去重）** | — | — | — |

补充结果：

- 旧名 tracked 路径共 **591** 个；其中 `super_dev/` 303 个、`.super-dev/changes/` 164 个、官网目录 77 个、插件目录 12 个、`.super-dev/` 其他路径 9 个，其余分布在宿主、脚本、文档、示例和测试路径。
- 新名 `fundev`（大小写不敏感）在基线文本和 tracked 路径中均为 **0**，没有仓内命名碰撞。
- 拼接字符串专项检查只发现 Python 内建名 `super`（`super_dev/reviewers/test_integrity.py:88`），不是产品名，不得替换。
- JSON 字段名专项发现 250 个旧名键，全部位于两个本地快照文件；它们是路径映射键，不是可盲目跳过的普通值。
- 共提取到 46 个 `SUPER_DEV_...` 形式的环境变量/常量标识；其中也包含流程常量、同步结果标记和文档文件名，不全是进程环境变量，统一在第 2 阶段处理当前产品面。

### 1.3 文件分布

下表“合集文件”使用大小写补漏扫描去重；其余五列是各指定写法的文件数，彼此可重叠。

| 区域 | 合集文件 | `super-dev` | `super_dev` | `SUPER_DEV` | `Super Dev` | `superdev` |
|---|---:|---:|---:|---:|---:|---:|
| `tests/` | 215 | 138 | 207 | 24 | 26 | 7 |
| `super_dev/` | 185 | 132 | 56 | 27 | 99 | 5 |
| `.super-dev/` | 108 | 88 | 47 | 15 | 49 | 3 |
| `docs/` | 70 | 48 | 29 | 7 | 57 | 0 |
| `knowledge/` | 62 | 3 | 2 | 0 | 11 | 50 |
| `super-dev-website/` | 30 | 15 | 0 | 1 | 24 | 0 |
| 根目录文件 | 24 | 20 | 17 | 8 | 18 | 4 |
| `scripts/` | 18 | 11 | 11 | 4 | 8 | 0 |
| `plugins/` | 12 | 12 | 3 | 5 | 10 | 0 |
| `backend/` | 11 | 2 | 1 | 0 | 10 | 0 |
| `.claude/` | 9 | 9 | 0 | 5 | 8 | 0 |
| `artifacts-local/` | 8 | 8 | 2 | 2 | 0 | 0 |
| `charts/` | 7 | 1 | 0 | 0 | 7 | 0 |
| `.github/` | 6 | 5 | 2 | 2 | 1 | 0 |
| `k8s/` | 5 | 5 | 1 | 0 | 0 | 0 |
| `.cursor/` | 4 | 4 | 0 | 3 | 4 | 0 |
| `.agents/`、`.openclaw/`、`templates/` | 各 3 | 各 3 | 0 / 1 / 0 | 2 / 3 / 0 | 各 3 | 0 |
| `.dsh/`、`.roo/`、`tools/` | 各 2 | 2 / 2 / 1 | 0 / 0 / 1 | 2 / 2 / 0 | 2 / 2 / 1 | 0 |
| 其他单文件区域 | 各 1 | 见原始 grep | 见原始 grep | 见原始 grep | 见原始 grep | 见原始 grep |

历史路径占比：

| 区域 | 文件数 | 命中行 |
|---|---:|---:|
| `docs/releases/` | 14 | 152 |
| `.super-dev/changes/` | 101 个文本文件；164 个 tracked 路径 | 1,209 |
| `CHANGELOG.md` | 1 | 57 |
| `tests/fixtures/` 基线现有命中 | 2 | 3 |
| 上述路径之外 | 678 | 9,218 |

注意：`tests/fixtures/__init__.py:1` 和 `tests/fixtures/shadow_scenarios.py:7-8` 是当前通用夹具，不是历史渲染样本，必须随当前代码改名；不能豁免整个 `tests/fixtures/`。

## 2. 执行器约束

| 编号 | 旧值/规则 | 新值/规则 | 类别 | 是否自动替换 | 白名单理由 |
|---|---|---|---|---|---|
| E01 | 第 1.2 节十种字面形式 | 按表中对应新值 | 字面映射 | 是，但只读取本表列明的作用域 | 第 7 节区域先排除或做区间保护 |
| E02 | 直接整库 sed、整库正则替换 | 禁止；使用一次性、可审计的映射执行器 | 实施纪律 | 否 | 防止误改历史、URL、Python 内建名和外部名称 |
| E03 | 逐行遇 URL 就跳过 | 禁止；只保护 URL 的精确字符区间，URL 外的当前产品名仍须替换 | URL 安全 | 否 | 防止同一行的旧 CLI/包名被漏掉 |
| E04 | 统一文本重写并规范行尾 | 禁止；按字节进行字面替换，保留原编码与 CRLF/LF | 差异控制 | 否 | 避免无关格式化 |
| E05 | 从其他来源另造替换词 | 禁止；每批替换记录本表映射 ID | 可追溯性 | 否 | 保证替换只来自已确认映射表 |
| E06 | 把历史值改成新值来“修复”旧证据 | 禁止；历史值保留，非白名单的当前生成证据重新生成或删除过期副本 | 证据完整性 | 否 | 不伪造历史观察结果 |
| E07 | 一次性执行器作为新产品命令提交 | 不提交；执行器放在仓库外，只读取本表并输出操作清单 | 产品边界 | 否 | 避免把迁移工具误变成兼容运行路径 |

路径修改统一使用明确的 `git mv` 清单，不根据运行时猜测批量移动。每阶段提交报告：改动文件数、增删行数、路径变更数、验证命令、白名单跳过文件数及 URL/局部区间跳过数。

## 3. 第 1 阶段：包与 CLI

| 编号 | 旧值/位置 | 新值/位置 | 类别 | 是否自动替换 | 白名单理由 |
|---|---|---|---|---|---|
| P1-01 | `super_dev/`（303 个 tracked 路径） | `fundev/` | Python 包目录 | `git mv super_dev fundev` | 无 |
| P1-02 | `import super_dev...`、`from super_dev...` | `import fundev...`、`from fundev...` | 全库当前 Python import | 是，AST/明确字面目标 | 历史渲染器的 `git show` 路径不属于当前 import |
| P1-03 | 字符串形式的当前模块目标，如 monkeypatch、`importlib`、`python -m` | 对应 `fundev` 模块目标 | 动态 import/测试 | 半自动，逐处核对 | 历史模块加载例外见 W05 |
| P1-04 | `name = "super-dev"`（`pyproject.toml:6`） | `name = "fundev"` | 发行元数据 | 是，单字段 | 无 |
| P1-05 | `super-dev = "super_dev.cli:main"`（`pyproject.toml:108-109`） | `fundev = "fundev.cli:main"` | CLI entry point | 是，只保留这一项 | 不保留旧别名 |
| P1-06 | `include = ["super_dev*"]`（`pyproject.toml:111-113`） | `include = ["fundev*"]` | 包发现 | 是 | 无 |
| P1-07 | `pyproject.toml:115-120` 的 `super_dev` package-data 键 | 对应 `fundev` 键 | package-data | 是 | 无 |
| P1-08 | `pyproject.toml:143-170` 的 mypy 模块名 | 对应 `fundev` 模块名 | 类型检查配置 | 是 | 无 |
| P1-09 | `SuperDevCLI` 及其他当前 Python `SuperDev*` 标识符 | `FundevCLI` 及对应 `Fundev*` | 类名/标识符 | 是，代码和当前测试 | 历史 fixture 中的模块名除外 |
| P1-10 | 当前 wheel/sdist 导入与安装断言 | `fundev` 包、仅 `fundev` 可执行文件 | 测试 | 半自动 | 已发布版本制品名留在历史发布说明 |
| P1-11 | `pyproject.toml:103-106` 第一方仓库 URL | 仓库 slug 保持；仅后续当前安装引用更新版本/制品部分 | 外部链接 | 否 | W07；不擅自改远端仓库 |

本阶段不提前改配置、状态目录、环境变量、宿主文案或普通文档。最低验证：`python -c "import fundev"`、隔离入口 `fundev --version`（此阶段仍是基线版本号）、`pytest tests/unit -q`。因历史渲染器在本阶段移动，另须运行全量 `pytest`。完整 3.0.0 版本断言在第 4 阶段执行。

第 1 阶段提交后、进入第 2 阶段前，必须交付：按文件分组的旧名剩余命中、每个白名单项的逐条理由、非白名单剩余项所属后续阶段，以及实际 pytest 结果。分组结果写入 `docs/RENAME_VERIFICATION.md`，聊天中给出摘要和文件链接。

## 4. 第 2 阶段：配置、状态、环境变量与宿主

| 编号 | 旧值/位置 | 新值/位置 | 类别 | 是否自动替换 | 白名单理由 |
|---|---|---|---|---|---|
| P2-01 | 根目录及示例中的 `super-dev.yaml` | `fundev.yaml` | 配置文件路径 | `git mv` + 当前代码引用替换 | 历史条目不变 |
| P2-02 | `.super-dev/` 当前状态目录 | `.fundev/` | 状态目录常量与生成路径 | 是，当前代码和当前测试 | 仅 `.super-dev/changes/**` 保留，见 W04 |
| P2-03 | 本仓库 `.super-dev/` 下非 changes 的 9 个 tracked 路径 | 对应 `.fundev/` 路径 | 仓库状态/说明文件 | 明确 `git mv` 清单 | changes 不移动 |
| P2-04 | 所有当前 `SUPER_DEV_*` 环境变量 | 同后缀 `FUNDEV_*` | 环境变量 | 是，仅当前代码、当前测试和配置模板 | 历史发布/change 条目不变 |
| P2-05 | `SUPER_DEV_FLOW_CONTRACT_V1`、`SUPER_DEV_SEEAI_FLOW_CONTRACT_V1` | `FUNDEV_FLOW_CONTRACT_V1`、`FUNDEV_SEEAI_FLOW_CONTRACT_V1` | 流程常量 | 是 | 历史渲染对照除外 |
| P2-06 | `super-dev` Skill；`super-dev-seeai` 补充 Skill | `fundev`；`fundev-seeai` | Skill 注册名与入口 | 是，当前宿主面 | 历史 renderer 输入名通过 fixture 映射 |
| P2-07 | `/super-dev`、`$super-dev`、`super-dev:`、`super-dev：` | `/fundev`、`$fundev`、`fundev:`、`fundev：` | 宿主触发词 | 是，当前模板和生成副本 | 历史发布原文除外 |
| P2-08 | 各宿主中的 `super-dev(.md)`、`super-dev-seeai(.md)`、同名 Skill 目录 | 对应 `fundev` 名称 | 宿主路径 | 明确 `git mv` 清单 | 无 |
| P2-09 | `plugins/super-dev-claude`、`plugins/super-dev-codex`、`plugins/super-dev-dsh` | `plugins/fundev-claude`、`plugins/fundev-codex`、`plugins/fundev-dsh` | 插件目录 | `git mv` | 无 |
| P2-10 | 插件注册名 `super-dev-claude/codex/dsh`、`super-dev-local` | `fundev-claude/codex/dsh`、`fundev-local` | 插件清单 | 是 | 上游 URL 保留 |
| P2-11 | `@local/super-dev-dsh`、`@local/super-dev-dsh-primary` | `@local/fundev-dsh`、`@local/fundev-dsh-primary` | DSH 包名 | 是，manifest 与 lock 同步 | 无 |
| P2-12 | `super_dev_status`（`plugins/super-dev-dsh/test/status.test.js:9`） | `fundev_status` | DSH 工具注册名 | 是，实现与断言同步 | 无 |
| P2-13 | `BEGIN/END SUPER DEV ...` 托管块 | `BEGIN/END FUNDEV ...` | 宿主标记 | 是，当前模板与当前宿主文件 | 历史渲染对照数据除外 |
| P2-14 | `X-Super-Dev-Key`、`X-Super-Dev-Signature` | `X-Fundev-Key`、`X-Fundev-Signature` | Web API 合同 | 是，实现、内置页面和测试同步 | 历史更新日志条目除外 |
| P2-15 | `superDevApiKey`、`super-dev:github-stars` | `fundevApiKey`、`fundev:github-stars` | 浏览器存储键 | 是，无双读 | 无 |
| P2-16 | `super-dev-browser-run/v1` | `fundev-browser-run/v1` | 证据格式值 | 是，生成器、模板、测试同步 | 已生成历史证据按 E06 |
| P2-17 | `__SUPERDEV_*__` 模板占位符 | `__FUNDEV_*__` | 代码生成模板 | 是 | 无 |
| P2-18 | 代码生成器中的 `com.superdev`、`.eslintrc.superdev.json` 等当前生成标识 | `com.fundev`、`.eslintrc.fundev.json` | 生成代码/配置 | 是，适用文件 | 第三方真实名称不扩大处理 |
| P2-19 | 旧 Skill/Agent/配置/状态的 alias、fallback、cleanup 运行时读取 | 删除预重命名读取和清理路径；只生成/读取新名 | 无兼容层 | 否，逐函数审查 | 不把“清理旧名”当成允许的旧名双读 |
| P2-20 | 通用宿主兼容面、非产品名版本迁移 | 保留，不因本次改名扩大删除范围 | 范围控制 | 否 | 仅移除与旧产品名直接绑定的路径/别名 |
| P2-21 | 当前 Skill 模板和所有宿主生成副本 | 从唯一模板重新生成 Fundev 副本 | 生成物 | 否，运行同步生成器 | 不手改生成副本后伪称同步 |

### 4.1 历史渲染器的处理

当前历史加载器明确从旧提交读取 `super_dev/skills/skill_template.py`，并设置旧模块包名（`tests/support/frozen_skill_template.py:11-20`）。历史哈希断言也使用旧 Skill 名（`tests/unit/test_dsh_integration.py:335-365`、`tests/unit/test_dsh_primary_bridge.py:275-295`）。

采用以下方案，不豁免整个测试文件：

1. 将历史加载器以内容不变的方式移到 `tests/fixtures/frozen_skill_template.py`；其旧提交路径、旧模块名和旧渲染输入全部属于 W05。
2. 在 `tests/fixtures/` 增加仅用于历史比较的旧名/新名字面对照数据；当前测试通过 helper 把 Fundev 名称映射为历史输入，不在 `tests/unit` 留旧名字面量。验证“旧名不被读取”的负向测试也引用这份 fixture，不另建运行时旧名常量。
3. 当前渲染器只接受 Fundev 名称；历史字节长度和 SHA-256 基线不修改。
4. 历史比较允许“版本 + 已登记文案 + 本次重命名”的明确归一化，再比较旧字节；该逻辑只在测试支持代码中，不进入产品运行时。
5. 当前通用 fixture、当前路径断言、当前快照和当前 API 测试全部改用新名。
6. 历史模板的相对导入需要旧包名；只允许在 `tests/fixtures/` 增加历史渲染专用的测试解析桥，不进入 `fundev/`、发行入口或产品运行时。
7. 移动必须使用 `git mv`，移动前后文件 SHA-256 完全一致；历史夹具继续使用旧名，原字节长度和哈希断言不改。移动后全量 `pytest` 必须通过，不接受以夹具移动解释失败。

## 5. 第 3 阶段：脚本、CI、文档与官网

| 编号 | 旧值/位置 | 新值/位置 | 类别 | 是否自动替换 | 白名单理由 |
|---|---|---|---|---|---|
| P3-01 | `scripts/sync_super_dev_skills.py` | `scripts/sync_fundev_skills.py` | 维护脚本路径 | `git mv` + 引用同步 | 无 |
| P3-02 | `scripts/validate-superdev.sh` | `scripts/validate-fundev.sh` | 验证脚本路径 | `git mv` + 生成器引用同步 | 无 |
| P3-03 | `docs/SUPER_DEV_EXTENSION_PLATFORM_PLAN.md` | `docs/FUNDEV_EXTENSION_PLATFORM_PLAN.md` | 文档路径 | `git mv` + 引用同步 | 无 |
| P3-04 | `tests/unit/test_super_dev_skill_contracts.py` | `tests/unit/test_fundev_skill_contracts.py` | 测试路径 | `git mv` + 配置引用同步 | 无 |
| P3-05 | `super-dev-website/` | `fundev-website/` | 官网目录 | `git mv` | 外部 Pages URL 另按 W07 |
| P3-06 | `docs/assets/super-dev-logo.png` | `docs/assets/fundev-logo.png` | 品牌图片 | 路径可自动；图片需重新制作 | 图片内旧字样不能靠文本替换 |
| P3-07 | `docs/assets/superdev-community-qr.jpg` | `docs/assets/fundev-community-qr.jpg` | 社区图片 | 路径可自动；画面需重新制作 | 只改底部品牌字，二维码 payload 不变 |
| P3-08 | `super-dev-icon.svg` 及 SVG 注释 | `fundev-icon.svg`；注释改 Fundev | 官网静态资源 | 路径 `git mv`；文本自动 | 无 |
| P3-09 | `super-dev-website/public/demo.mp4` | `fundev-website/public/demo.mp4`，重新核对/录制旧 CLI 画面 | 演示媒体 | 否 | 二进制不可机械替换；抽帧工具当前未成功，发布前必须实际查看 |
| P3-10 | 脚本中的包路径、配置路径、制品名、临时目录前缀、User-Agent | 对应 Fundev 形式 | 维护脚本内容 | 是，按字面映射；制品规则手工核对 | 第一方仓库 slug 保留 |
| P3-11 | `super_dev-*.whl/.tar.gz`、`super_dev.egg-info` | `fundev-*.whl/.tar.gz`、`fundev.egg-info` | 发布制品检查 | 是，检查器与测试同步 | 已发布文件名只在历史说明保留 |
| P3-12 | `.github/workflows/` 中包路径、同步脚本、官网 working directory/cache dependency/artifact path | 对应 Fundev 路径 | GitHub Actions | 是，逐 key 核对 | 外部 Pages URL 不改远端 |
| P3-13 | CI job 名、cache key、artifact 显示名 | 当前通用名称保持不变；仅含旧名的实际值才改 | CI 防过度修改 | 否 | 基线未见旧名 job/cache/artifact 显示名 |
| P3-14 | Dockerfile、Compose、Jenkins、GitLab、Azure、Bitbucket、k8s 中资源/容器/用户/数据库名 | 对应 `fundev` 形式 | 部署配置 | 是，逐文件 | 示例外部域名按 W07 |
| P3-15 | README、README_EN、当前 docs、knowledge、charts、示例、前后端源码中的旧品牌/命令；知识示例中的 `@superdev.com` | Fundev / `fundev`；`@fundev.com` | 文档与示例 | 是，非白名单文本；引用逐处复核 | 历史发布、第三方原文和 URL 除外 |
| P3-16 | 官网标题、description、keywords、OG/Twitter、静态常量、终端演示、安装示例 | Fundev / `fundev`；3.0.0 命令在发布前标“待发布”且不放置可点击安装/Release 链接 | 官网与 SEO | 是，版本在第 4 阶段统一 | Pages 外部路径按 W07 |
| P3-17 | `super-dev-website` npm 包名及 lockfile 根记录 | `fundev-website` | 官网包元数据 | 半自动，用包管理器重建 lock | 第三方依赖名不变 |
| P3-18 | 官网历史更新日志旧版本条目 | 原样保留；仅页面当前品牌和新增 3.0.0 条目使用 Fundev | 历史发布说明 | 否 | W03；不得整文件替换 |
| P3-19 | `artifacts-local/core-verification/` 过期旧名快照与 XML | 用新代码重新生成当前证据；不能再生的过期本地副本删除并列明 | 本地生成证据 | 否 | 不机械篡改 before/after 历史观察；它不在原白名单 |
| P3-20 | 架构 HTML/JSON/PNG 等当前生成图 | 从改名后的代码重新生成；固定旧提交深链按 URL 白名单 | 文档生成物 | 否 | 不直接篡改历史提交链接 |
| P3-21 | 新增 `docs/MIGRATION_3.0.md` | 破坏性改名与手工迁移说明 | 迁移文档 | 否 | 文档必须引用旧名，见 D01 |

迁移说明至少覆盖：卸载旧发行包；安装 Fundev 3.0.0；普通项目手工改名配置和状态目录；本仓库 checkout 保留 tracked `.super-dev/changes/`；手工更新环境变量、API 请求头和宿主集成；旧宿主文件由维护者/用户手工处理；没有兼容开关或自动双读。

## 6. 第 4 阶段：版本与验证

| 编号 | 旧值/位置 | 新值/位置 | 类别 | 是否自动替换 | 白名单理由 |
|---|---|---|---|---|---|
| P4-01 | 主版本 `2.7.2`（`pyproject.toml:7`、`super_dev/__init__.py:9`、`super-dev.yaml:82`） | `3.0.0`，对应 Fundev 路径 | 主版本真源 | 是，仅当前版本字段 | 旧发布条目不变 |
| P4-02 | 当前 Skill 生成副本版本 | 从主版本派生 `3.0.0` | 生成物 | 否，重新生成 | 历史渲染输入仍用其固定版本 |
| P4-03 | 当前 Claude/Codex 插件 manifest 的 `2.3.8` / `2.3.0` | `3.0.0` | 第一方当前插件版本 | 是，清单与测试同步 | 官网历史条目里的 2.x 不变；DSH 的 0.1.0 不强行改 |
| P4-04 | 当前安装示例、官网终端输出、发行检查中的 2.7.2 | 3.0.0 / Fundev 制品；发布前仅展示标“待发布”的非链接命令，不创建可点击的 3.0.0 安装或 Release 链接 | 当前发布文案 | 半自动 | 旧版本示例和历史发布条目不改；正式 Release 后才更新为真实链接 |
| P4-05 | `CHANGELOG.md` 旧条目 | 顶部新增 `## [3.0.0] - 待发布`；旧条目原样保留 | 更新日志 | 否，只插入新段 | W02 |
| P4-06 | 新增 `docs/releases/3.0.0.md` | 发布说明草稿，醒目标“待发布” | 发布说明 | 否 | 不打 tag、不建 Release |
| P4-07 | 官网更新日志当前顶部 | 新增 3.0.0 待发布条目 | 官网发布说明 | 否 | 旧条目按 W03 |
| P4-08 | 新增 `.fundev/changes/fundev-3-0-rename/adoption.md` | 来源、取舍、逐文件范围、验证、未验证、回退 | 吸纳记录 | 否 | 不写入历史 `.super-dev/changes/` |
| P4-09 | 回退方式 | 按相反顺序 revert 第 4→1 阶段提交；本机状态由维护者手工恢复 | 回退 | 否 | 不用整库 reset 覆盖其他工作 |
| P4-10 | 建立并持续更新 `docs/RENAME_VERIFICATION.md` | 第 1 阶段分组报告，以及最终原始旧名扫描输出、逐条白名单分类、扣除白名单后的 0 命中及路径扫描 | 验证证据 | 否 | 必要旧名仅限 W10 审计用途 |

### 6.1 必跑验证

1. 原始旧名 `git grep` 全量输出 + 白名单分类结果；另外扫描 tracked 路径，不能只扫文件内容。
2. 白名单分类器只遮蔽允许的精确路径、历史条目区间、fixture 数据或 URL 字符区间，再断言其他旧名为 0；不得“该行有 URL 就整行放行”。
3. `fundev --version` 输出 `3.0.0`；隔离环境中没有 `fundev` 以外的本产品 CLI，也没有 `super-dev` entry point/可执行文件。
4. 在临时目录执行 `fundev init demo`，核对实际生成物只有 Fundev 配置和 `.fundev/` 状态路径，不创建旧路径。
5. 构建 wheel，在新的临时虚拟环境安装并运行一次 `init`、`status`；同时检查没有旧 distribution 和旧 entry point。宿主机器已有旧命令不作为新 venv 的失败或清理对象。
6. `pytest` 全量；`ruff check fundev/ tests/`；`black fundev/ --check`；`git diff --check`。
7. `python scripts/check_normalization.py` 0 命中；`python scripts/check_contribution_policy.py --base origin/main` 通过。
8. 官网执行依赖锁定安装、build、lint、type-check；检查生成页面中的 metadata/OG 文案和实际静态资源。发布前额外断言 3.0.0 安装/Release URL 不进入可点击链接，且相邻文案明确标“待发布”。
9. 核对当前 CI 矩阵的 14 项：5 个 Core、2 个 Contribution、3 个 Quality、1 个 Security、3 个 Windows baseline（`.github/workflows/ci.yml:10-235`）。必须由同一最终提交的 PR 实际运行并全绿，本地不声称 CI 已通过。
10. 不打标签、不发布、不改远端设置、不推 main、不自动合并。CI 需要在全部本地阶段完成后推送该功能分支并开 PR；合并另由维护者审查决定。

## 7. 白名单与逐项跳过规则

下表同时是执行器的跳过清单。除明确“整文件/整目录”的项外，不得扩大为整行或整文件豁免。

| 编号 | 旧值/位置 | 新值 | 类别 | 是否自动替换 | 白名单理由 |
|---|---|---|---|---|---|
| W01 | `docs/releases/*.md`（既有文件原样；新增 3.0.0 草稿只写当前发布事实） | 既有文件原样；3.0.0 草稿标“待发布” | 历史发布说明与当前发布草稿 | 否，既有整文件跳过；新文件单独撰写 | 目标第 2.1 节 |
| W02 | `CHANGELOG.md:5` 起所有既有版本条目 | 原样；仅在顶部插入 3.0.0 | 历史更新日志 | 否，保护既有区间 | 目标第 2.1 节 |
| W03 | 官网 `ChangelogPageContent.tsx` 既有 1.0.0–2.6.0 中英文条目（基线 `super-dev-website/components/pages/ChangelogPageContent.tsx:8-534`） | 原样；目录可改名，历史条目不替换 | 历史发布说明 | 否，按条目区间跳过 | 属于第 2.1 节的历史发布说明；不能豁免文件其他部分 |
| W04 | `.super-dev/changes/**` 全部 164 个 tracked 路径及内容 | 原样，目录名也不改；不新增本任务文件 | 历史 change 回执 | 否，整目录跳过 | 目标第 2.2 节 |
| W05 | 移入 `tests/fixtures/` 的历史 renderer、历史旧名对照数据和仅测试用的历史包解析桥（同时供负向测试引用） | 保留旧值 | 历史渲染夹具与断言 | 否，仅这些明确文件跳过 | 目标第 2.3 节；当前通用 fixture 不在此列 |
| W06 | `https://github.com/shangyankeji/super-dev` 及其深链；第三方原文/库名 | 原样 | 上游仓库/第三方内容 | 否，保护精确名称或 URL 区间 | 目标第 2.4 节 |
| W07 | 第一方外部位置：`mixyoung/super-dev` 仓库 slug、GitHub/API/SSH URL、`mixyoung.github.io/super-dev/`、`/super-dev` Pages base path，以及由其派生的 `repoName`/`SITE_BASE_PATH` 常量；`dev.super-dev.example.com`、`super-dev.example.com` | 保持外部位置；品牌文字改 Fundev | 外部链接/部署位置 | 否，保护精确 slug/URL/hostname/派生常量区间 | 目标第 2.4 节；本任务不改远端仓库或 Pages 设置 |
| W08 | 固定到旧提交的 GitHub 深链、旧 Release 资产 URL、负向测试中的外部 URL | 原样 | 外部链接/历史复现 | 否，保护完整 URL 区间 | 目标第 2.1、2.3、2.4 节 |
| W09 | 已发布 git tag、GitHub Release、远端仓库设置 | 原样 | 远端历史与权限 | 否，不调用写操作 | 目标第 2.1、10.5 节 |
| W10 | `docs/RENAME_MAP.md`、`docs/MIGRATION_3.0.md`、`.fundev/changes/fundev-3-0-rename/adoption.md`、`docs/RENAME_VERIFICATION.md` 中的必要旧名 | 仅为映射/迁移/审计保留 | 本任务审计材料 | 否，仅这四个逐文件列明的路径；不接受通配符或整目录豁免 | **维护者已确认 D01；生产代码、配置键、环境变量、CLI 名和 Skill 名不得使用此豁免** |

## 8. 容易漏掉的专项检查结论

| 检查面 | 基线发现 | 处理方式 |
|---|---|---|
| f-string/字符串拼接 | 未发现产品名被拆成 `"super" + "dev"` 的候选；唯一 `super` 是 Python 内建名（`super_dev/reviewers/test_integrity.py:88`） | 不改内建名；最终再跑同项扫描 |
| JSON/状态字段 | 250 个旧名键全在两个 `artifacts-local/core-verification/user-surfaces-*.json` 路径映射中 | 重新生成/删除过期快照；运行时格式值按 P2-16 |
| 宿主注册表/Skill 模板/安装清单 | 唯一模板、生成副本、Claude/Codex/DSH manifest、托管块和工具注册名均有旧名 | 第 2 阶段先生成新副本，第 3 阶段改同步脚本名 |
| 测试路径断言/快照 | 大量当前断言；历史 renderer 混在 `tests/support` 与两个 DSH 测试文件中 | 当前断言改；历史输入抽入 fixture，不整文件跳过 |
| 官网常量/metadata/OG | `app/layout.tsx:25-83`、`lib/constants.ts:26-133` 等有品牌、命令、版本；`lib/github.ts:5` 有存储键 | 文案和存储键改；仓库 API URL 保留 |
| CI cache/artifact/job | 当前 14 项 job 名及 cache/artifact 显示名多为通用名；官网路径和同步脚本含旧名 | 只改真实旧名值和路径，不为凑改名而改通用 job 名 |
| 视觉媒体 | 文档 logo 明确含旧品牌；二维码图片底部含旧紧凑品牌；SVG 注释含旧名；视频尚未成功抽帧 | 图片重制/ caption 更新；视频必须实际查看后重录或确认无旧名 |
| 生成锁文件 | `uv.lock`、`requirements.lock`、npm lock 的根包记录与当前包名相关 | 只更新第一方根记录，第三方名称和版本不机械替换 |
| 兼容/迁移代码 | 存在旧 Skill alias、cleanup、旧托管块验证及升级读取路径 | 删除预重命名运行时读取；保留与产品名无关的普通宿主兼容能力 |

## 9. 提交前必须确认的边界

### D01 — 审计交付物与“旧名零残留”冲突

映射表、迁移指南、逐文件 `adoption.md` 和最终 grep 证据都必须记录旧名，但它们不在原第 2 节白名单内。若不允许 W10，第 9.1/9.3/9.5/9.6 项交付物与第 10.2 项完成判据无法同时成立。

**维护者已确认 W10，但仅限逐文件列明的四个路径**：映射表、迁移指南、本任务 adoption 和最终扫描证据。生产代码、配置键、环境变量、CLI 名、Skill 名不得使用此豁免；不接受通配符或整目录豁免。最终报告分别给出“原始 grep 输出”和“扣除明确白名单后的 0 命中”。

### D02 — 外部链接与可用安装命令

**维护者已确认**：上游和第三方 URL 完全不变；本轮不改第一方 GitHub 仓库 slug 与 Pages 路径。历史版本 URL 完整保留。

正式发布前，文档和官网中的 3.0.0 安装命令必须明确标为“待发布”，不得提供会跳到 404 的可点击 3.0.0 安装/Release 链接；可使用非链接代码块说明发布后的命令。正式 Release 后再由单独授权的工作把真实制品链接激活。

### D03 — 历史渲染断言的位置

基线真正的历史 renderer 在 `tests/support`，并非 `tests/fixtures`。**维护者已确认**“内容不变地移入 fixture + 抽出旧名对照数据 + 当前测试全部用新名”。移动必须使用 `git mv`，移动前后内容逐字节一致；历史夹具继续用旧名并保持原哈希断言。移动后全量 `pytest` 必须通过，不能用夹具移动解释失败。

## 10. 审查与提交顺序

1. 第 0 阶段：只提交本映射表，等待维护者确认。
2. 第 1–4 阶段：在同一分支按顺序独立提交；每个提交只承担上述范围，阶段失败先修复再进入下一阶段。
3. 所有阶段完成后才推送功能分支并开 PR，以实际最终提交跑 14 项 CI。
4. 发布、打 tag、建 Release、改远端设置、推 main 和自动合并均不在本任务授权内。
