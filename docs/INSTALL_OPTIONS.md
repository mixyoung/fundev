# Fundev 安装方式

> [Fundev 5.2.0](releases/5.2.0.md) 的安装包见 [PyPI](https://pypi.org/project/fundev/5.2.0/)。

## 首次安装

准备好 Python 3.12 或更高版本和 [uv](https://docs.astral.sh/uv/)。在 Windows、macOS 或 Linux 的任意目录中运行以下命令。每个用户只安装一次命令行工具（CLI），所有项目共用。

```bash
uv tool install fundev
fundev --version
```

## 从旧版升级

Fundev 5.2.0 要求 Python 3.12 或更高版本。原来由 Python 3.10 或 3.11 运行的 uv 工具环境需要切换解释器。先结束正在运行的任务，再执行下面的命令。

```bash
uv tool install --force --python 3.12 --default-index https://pypi.org/simple "fundev==5.2.0"
fundev --version
```

升级 CLI 后，在需要接入的项目根目录运行 `fundev`。安装清单能确认文件原本由 Fundev 独立创建时，重装可补回缺失的规则文件。如果提示原文缺失或标记损坏，请先从 Git 或备份恢复含有用户内容和完整标记的版本。保留安装清单，不要通过删除整个 `.fundev` 目录强行重置。

## 安装范围

选择以下一种方式。仅用户技能可跨项目使用。需要项目规则或钩子时，在每个项目根目录接入一次，无需重新安装 CLI。

### 只接入当前项目（默认）

```bash
fundev
```

选择你的 AI 编程工具。向导会写入项目规则、命令和工具支持的技能（Skill）。以 Codex 为例，项目内会生成 `AGENTS.md`、`.agents/skills/fundev/SKILL.md` 和 `.agents/skills/fundev-jam/SKILL.md`。已有的用户级文件会保留。

### 仅安装用户级技能

交互向导第二项只写入用户技能和用户目录中的 Fundev 安装记录。已有同名文件如果归属不明或被手动改过，安装会停止。项目规则和钩子保持不变。示例命令为 `fundev install --user-skills-only --host workbuddy` 和 `fundev install --user-skills-only --host zcode`。

终端向导按工具名称从 A 到 Z 排列，自动勾选检测到的工具。文本模式沿用这个顺序，请按屏幕上的编号选择，空输入取消。非交互安装请指定 `--host` 或 `--auto`。单独使用 `fundev install --yes` 只处理检测到的宿主。确实需要全部常用候选时使用 `--all`。脚本非交互调用须显式传入 `--targets`。

### 当前项目及用户级技能

第三项接入项目，同时安装用户级技能，保留用户规则和命令。Qoder CN 与国际版分别使用 `~/.qoder-cn/skills` 和 `~/.qoder/skills`。Kimi Code 两端共用技能文件。

```bash
fundev install --with-user-skills
```

### 兼容命令（额外安装用户级规则和命令）

需要跨项目共享时，改用下面的命令。它会接入当前项目，并额外写入所选工具支持的用户级配置。

```bash
fundev install --with-user-surfaces
```

例如，Codex 可以从 `~/.agents/skills/` 加载共享技能。新项目仍需在根目录运行 `fundev` 以创建项目配置。DSH 的原生命令和写入检查需要[单独启用插件](DSH_PLUGIN.md)。

## 接入后怎么用

按向导提示重新打开项目，在编程工具内新建会话。Codex 桌面端从技能菜单选择 Fundev，Codex CLI 使用 `$fundev`，Claude Code 使用 `/fundev 你的需求`。其他工具见[宿主使用指南](HOST_USAGE_GUIDE.md)。

安装后可查看 `output/maintenance/host-onboard-smoke-*.md` 中的示例和自检步骤。运行 `fundev doctor` 检查所选工具的接入情况，再用实际会话确认项目规则和流程是否生效。

## 安装固定版本

以下示例固定安装 5.2.0。可从 [GitHub Release](https://github.com/mixyoung/fundev/releases/tag/v5.2.0) 下载同版 wheel、源码包和 `SHA256SUMS.txt`。

```bash
uv tool install --default-index https://pypi.org/simple "fundev==5.2.0"
```

这个命令适合需要精确复现 5.2.0 环境的用户。升级步骤见本页「升级到已发布版本」。

### GitHub 同版本切换到 PyPI

如果已经通过 GitHub 标签安装了 `5.2.0`，用以下命令重装同版本的 PyPI 制品。`--force` 用于主动更换安装来源。

```bash
uv tool install --force --default-index https://pypi.org/simple "fundev==5.2.0"
```

如需复现历史环境或回滚，请查阅[目标版本的发布说明和校验文件](https://github.com/mixyoung/fundev/releases)，先核对兼容性和安全限制。

## 从 GitHub 源码安装与开发

从 [v5.2.0 标签](https://github.com/mixyoung/fundev/tree/v5.2.0) 安装对应源码。

```bash
uv tool install --force --from "git+https://github.com/mixyoung/fundev.git@v5.2.0" fundev
```

二次开发和调试使用本地源码环境。

```bash
git clone https://github.com/mixyoung/fundev.git
cd fundev
uv sync
uv run fundev --help
```

## 使用 npm 引导器

[npm 引导器 fundev](https://www.npmjs.com/package/fundev) 可通过 `npx fundev` 检查 uv 的安装记录。运行 `npx fundev setup` 并确认后，引导器执行 `uv tool install fundev`。缺少 uv 时按提示安装。请勿使用 `npm i -g fundev`，避免同名命令冲突。

## 离线安装

在与目标环境的系统、架构和 Python 版本相同的联网机器上准备 Fundev 及全部依赖的 wheel。核对来源与校验和后，将整个 `wheelhouse` 复制到已装好 Python 和 uv 的目标机器。

```sh
python -m pip download --only-binary=:all: --dest wheelhouse "fundev==5.2.0"
```

在目标机器的 wheelhouse 父目录执行以下命令。

```sh
uv tool install --offline --no-index --find-links ./wheelhouse "fundev==5.2.0"
```

需要 DSH 原生命令时，另见[插件安装与重启](DSH_PLUGIN.md)。项目技能可单独使用。

## 检查项目接入

在项目根目录运行 `fundev doctor`，默认只检查项目选定的宿主。优先使用 `fundev.yaml` 中已强制启用的宿主列表，其次读取 `.fundev/install-manifest.json` 中的接入记录。没有接入记录时，使用项目配置里的宿主列表。只在电脑上安装了某个工具，不会让它自动成为项目的检查对象。

| 你想检查的内容 | 命令 |
| --- | --- |
| 当前项目的接入状态和下一步 | `fundev doctor` |
| 某一个宿主，例如 Codex | `fundev doctor --host codex` |
| 本机能检测到的宿主 | `fundev doctor --auto` |
| 全部常规宿主，包括未接入的工具 | `fundev doctor --all` |
| 当前范围的文件路径、协议和逐项建议 | `fundev doctor --detail` |
| 供脚本读取的完整结果 | `fundev doctor --json` |

没有可检查的目标时，Doctor 会提示先选择宿主，返回非零退出码，不会退回全量检查。取消安装向导不会清除以前登记的宿主。`--repair` 和 `--fix` 只处理本次检查范围内的配置。建议先检查，再按需指定一个宿主修复，例如 `fundev doctor --host codex --repair`。

## 升级到已发布版本

通过默认命令安装的用户可以运行以下命令。

```bash
uv tool upgrade fundev
fundev --version
```

如果安装时使用了 `==`，升级命令会保留版本约束。请按上方「安装固定版本」重装目标版本。使用 GitHub Release 渠道时，参阅[更新边界与恢复](FORK_UPDATES.md)。

升级后，在每个已接入的项目根目录运行 `fundev update` 和 `fundev doctor`。需要新增宿主钩子时，按[宿主使用指南](HOST_USAGE_GUIDE.md)为所选工具重新接入。

## 移除项目配置

先预览将要移除的文件。

```bash
fundev uninstall --dry-run
```

卸载会保留用户修改过的文件和其他已登记宿主仍在使用的共享文件。缺少可靠归属记录的文件会保留。核对预览结果后，再按需执行 `fundev uninstall`。清理报告位于 `output/maintenance/host-cleanup-*.md` 和对应的 JSON 文件。
