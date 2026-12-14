# Fundev 安装方式

> [Fundev 4.2.0](releases/4.2.0.md) 的安装包见 [PyPI](https://pypi.org/project/fundev/4.2.0/)。

安装后运行 `fundev --version` 核对版本。要复现 3.0.1 环境，请按 [3.0.1 发布说明](releases/3.0.1.md) 安装。

- 默认使用 `uv tool install fundev` 从 PyPI 安装。指定版本和源码开发见下文。
- Windows、macOS 和 Linux 都只需为当前用户安装一次 CLI。每个要接入的项目，在根目录运行一次 `fundev` 并选择编程工具。已有项目的日常使用直接回到编程工具。
- macOS 和 Linux 用户安装 Fundev 后，也可从仓库运行 `install.sh` 打开宿主接入向导
- 安装真正完成的判断，不是“终端提示写入成功”，而是 `host-onboard-smoke` 里的首句、自检项、框架焦点和官方工作流检查都对上了

## 安装范围

| 使用场景 | 在哪里运行 | 命令 |
| --- | --- | --- |
| 首次安装 CLI | 任意目录，只需安装一次 | `uv tool install fundev` |
| 接入当前项目 | 项目根目录 | `fundev` |
| 同时接入用户级技能、规则和命令 | 项目根目录，替代上一步 | `fundev install --with-user-surfaces` |

安装向导默认只写项目配置。以 Codex 为例，项目内会生成 `AGENTS.md`、`.agents/skills/fundev/SKILL.md` 和 `.agents/skills/fundev-jam/SKILL.md` 等文件。显式选择用户级接入才会额外写入 `~/.agents/skills/` 和 Codex 用户规则。已有的用户级文件不会因项目接入被删除。部分工具使用项目规则或命令，不提供独立的项目技能。DSH 桌面插件需另行选择。

**旧版 4.0.2** 在部分宿主上还会额外安装用户级技能。该版本要限定 Codex 的接入范围，请在项目根目录用 `fundev integrate setup --target codex` 替代向导。可用 `fundev integrate audit --target codex --no-save --json` 检查接入结果。

[各编程工具的使用方式](HOST_USAGE_GUIDE.md)

## 方式 1：从 PyPI 安装固定版本

以下示例固定安装 4.2.0。可从 [GitHub Release](https://github.com/mixyoung/fundev/releases/tag/v4.2.0) 下载同版 wheel、源码包和 `SHA256SUMS`。

```bash
uv tool install --default-index https://pypi.org/simple "fundev==4.2.0"
```

这个命令适合需要精确复现 4.2.0 环境的用户。升级步骤见本页「升级到已发布版本」。

### GitHub 同版本切换到 PyPI

如果已经通过 GitHub 标签安装了 `4.2.0`，用以下命令重装同版本的 PyPI 制品。`--force` 用于主动更换安装来源。

```bash
uv tool install --force --default-index https://pypi.org/simple "fundev==4.2.0"
```

## 方式 2：安装指定版本（复现/回滚）

复现或回滚时，查阅目标版本的安装说明和校验文件，例如 [2.6.0 发布说明](releases/2.6.0.md)。安装前先核对该版本的兼容性和安全限制。

适用：需要稳定复现、灰度回滚。

安装完成后，直接执行：

```bash
fundev
```

默认会进入交互式宿主安装引导。当前矩阵统一按 `CLI / IDE / 桌面助手` 分组：

1. 顶部显示 `Fundev` 安装入口
2. `↑ / ↓` 选择宿主
3. `Space` 勾选宿主
4. `Enter` 开始安装
5. `A` 全选
6. `C` 仅选择 CLI 宿主
7. `I` 仅选择 IDE 宿主
8. `R` 清空选择

安装完成后，终端会显示所选编程工具的触发方式。不同版本和接入范围见上方说明。

1. 原生 slash 宿主：`/fundev 你的需求`
2. Codex App/Desktop：从 `/` 列表选择 `fundev`
3. Codex CLI：`$fundev`
4. Droid CLI：优先 `/fundev 你的需求`；冲刺模式 `/fundev-jam 比赛需求`；回退 `fundev: 你的需求`
5. 非 slash 宿主：`fundev: 你的需求` 或 `fundev：你的需求`

并且会直接显示：

1. `标准流第一句`
2. `比赛流第一句`
3. `接入后自检`
4. `框架焦点（Framework Coaching Focus）`
5. `官方工作流检查`
6. `修复优先级`

这样安装完就能直接判断：

- 这个宿主现在能不能直接开标准项目
- 这个宿主现在能不能直接开冲刺模式
- 对依赖用户级 Skills 的宿主，标准版 Skill 和冲刺模式 Skill 是否分别就绪
- 如果还没 ready，第一步该怎么补

并且会在仓库里落盘安装后烟测指南：

- `output/maintenance/host-onboard-smoke-*.json`
- `output/maintenance/host-onboard-smoke-*.md`

建议先按这份 smoke guide 验收：

1. 标准流第一句
2. 比赛流第一句
3. 接入后自检
4. 框架焦点、必验场景与交付证据
5. 官方工作流检查
6. 恢复指导和修复剧本

安装结束后，终端就应该退场。真正开发回到宿主里，先复制首句，再按 smoke guide 验证；如果宿主没进入 `research -> 三文档 -> 等待确认`，再回终端跑 `doctor`。

一句话记忆：

- 接入宿主：`fundev`
- 升级：从 PyPI 重新安装目标版本
- 清理前先预演：`fundev uninstall --dry-run`
- 真正开发：回宿主复制第一句，不要继续停留在终端

## 安装后 5 分钟应该完成什么

1. 按本页开头的默认命令安装当前公开版本
2. 在项目目录运行 `fundev`
3. 让安装器写入项目级接入面
4. 打开 `output/maintenance/host-onboard-smoke-*.md`
5. 先看 `标准流第一句` / `比赛流第一句`
6. 再看 `接入后自检`、`框架焦点`、`官方工作流检查`
7. 回到宿主触发第一句，确认宿主真的进入 `research -> 三文档 -> 等待确认`

用一次真实需求检查项目规则是否加载、当前阶段是否正确，以及到达确认节点时能否等待你的决定。

## 方式 3：从 GitHub 源码安装与开发

从 [v4.2.0 标签](https://github.com/mixyoung/fundev/tree/v4.2.0) 安装对应源码。

```bash
uv tool install --force --from "git+https://github.com/mixyoung/fundev.git@v4.2.0" fundev
```

二次开发和调试使用本地源码环境。

```bash
git clone https://github.com/mixyoung/fundev.git
cd fundev
uv sync
uv run fundev --help
```

## 方式 4　使用 npm 引导器

[npm 引导器 fundev 0.0.2](https://www.npmjs.com/package/fundev/v/0.0.2) 可通过 `npx fundev` 检查 uv 的安装记录。运行 `npx fundev setup` 并确认后，引导器执行 `uv tool install fundev`。缺少 uv 时按提示安装。请勿使用 `npm i -g fundev`，避免同名命令冲突。

## 方式 5　离线安装

在与目标环境的系统、架构和 Python 版本相同的联网机器上准备 Fundev 及全部依赖的 wheel。核对来源与校验和后，将整个 `wheelhouse` 复制到已装好 Python 和 uv 的目标机器。

```sh
python -m pip download --only-binary=:all: --dest wheelhouse "fundev==4.2.0"
```

在目标机器的 wheelhouse 父目录执行以下命令。

```sh
uv tool install --offline --no-index --find-links ./wheelhouse "fundev==4.2.0"
```

需要 DSH 原生命令时，另见[插件安装与重启](DSH_PLUGIN.md)。项目技能可单独使用。

## 检查项目接入

在项目根目录运行 `fundev doctor`。从 4.1.1 开始，默认只检查项目选定的宿主。优先使用 `fundev.yaml` 中已强制启用的宿主列表，其次读取 `.fundev/install-manifest.json` 中的接入记录。没有接入记录时，使用项目配置里的宿主列表。只在电脑上安装了某个工具，不会让它自动成为项目的检查对象。

| 你想检查的内容 | 命令 |
| --- | --- |
| 当前项目的接入状态和下一步 | `fundev doctor` |
| 某一个宿主，例如 Codex | `fundev doctor --host codex` |
| 本机能检测到的宿主 | `fundev doctor --auto` |
| 全部常规宿主，包括未接入的工具 | `fundev doctor --all` |
| 当前范围的文件路径、协议和逐项建议 | `fundev doctor --detail` |
| 供脚本读取的完整结果 | `fundev doctor --json` |

没有可检查的目标时，Doctor 会提示先选择宿主，返回非零退出码，不会退回全量检查。取消安装向导不会清除以前登记的宿主。`--repair` 和 `--fix` 只处理本次检查范围内的配置。建议先检查，再按需指定一个宿主修复，例如 `fundev doctor --host codex --repair`。

4.1.0 及此前版本中，直接运行 `fundev doctor` 可能检查所有常规宿主。可以用 `--host` 指定实际使用的工具。

如果已接入宿主，推荐在宿主内验证：

1. 支持原生映射的宿主：`/fundev 你的需求`
2. Codex App/Desktop：从 `/` 列表选择 `fundev`
3. Codex CLI：在会话内输入 `$fundev`
4. 自然语言回退宿主：输入 `fundev: 你的需求`
5. 对需要用户级增强面的宿主，只有显式启用 `--with-user-surfaces` 时才补齐用户/全局接入面；默认仍以项目级接入面为主

如果要清理接入面，先预演：

```bash
fundev uninstall --dry-run
```

卸载也会落盘 cleanup report：

- `output/maintenance/host-cleanup-*.json`
- `output/maintenance/host-cleanup-*.md`

先预演再清理，是当前推荐动作。它更像企业产品里的 cleanup audit，而不是“直接删完再说”。

如果你是在清理一次已经验收过的宿主接入，建议顺手保留：

- 本轮 `host-onboard-smoke` 报告
- `host-cleanup` 预演报告
- 当前宿主的 `框架焦点（Framework Coaching Focus）` 与交付证据

默认流程不是直接编码，而是：

1. 先研究同类产品，输出 `output/*-research.md`
2. 再生成 PRD、架构、UI/UX 三份核心文档
3. 等用户确认三份核心文档
4. 再生成 Spec 与 `tasks.md`
5. 最后才进入编码、质量门禁与交付

宿主接入完成后，普通用户应直接回宿主做真实触发与恢复验证。只有维护者在补正式验收证据时，才进入 `integrate smoke` 这条维护链。

## 升级到已发布版本

默认安装可使用 `uv tool upgrade fundev`。指定版本安装时，`==` 会锁定 Fundev 的版本。`uv tool upgrade` 会保留原来的版本约束。要升级 Fundev，先核对[目标版本已在 PyPI 发布](https://pypi.org/project/fundev/#history)，再将方式 1 命令中的版本号改为目标版本并重新安装。

使用 GitHub Release 渠道时，先运行 `fundev update --help` 查看选项，参阅[更新边界与恢复](FORK_UPDATES.md)。

升级后建议立刻做两件事：

1. 重开终端，执行 `fundev --version`
2. 如果宿主后续没有进入 `research -> 三文档 -> 等待确认`，再回终端执行 `fundev doctor --host <host> --repair --force`
