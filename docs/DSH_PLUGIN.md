# 在 DeepSeek Harness 使用 Fundev

DeepSeek Harness（DSH）在 [Fundev 宿主矩阵](HOST_MATRIX.md)中的适配等级为 **Certified**。

项目技能提供标准和冲刺两套流程说明。可选的 `fundev-dsh` 插件在当前 DSH 会话注册原生命令 `/fundev`、`/fundev-jam` 和只读工具 `fundev_status`。Python Core 持有工作项、核对阶段和写入范围，插件通过 `dsh-v1` 调用它。

插件需要同版 Fundev 核心。当前源码保留原有的 DSH `>=0.2.2 <0.3.0` 范围，支持 `0.4.0-alpha.1` 至 `0.4.0-rc.1`（含两端），并单独支持 `0.4.1-alpha.1`。使用 0.4.1-alpha.1 时请配对安装 5.6.0 的核心与插件。先装好 [uv](https://docs.astral.sh/uv/)，以下两个入口任选一个。

**使用 DSH 0.4 时先核对安装来源。** 已发布的 `fundev-dsh@5.5.1` 只支持到 0.4.0-rc.1。请用 `dsh --version` 和 `npm view fundev-dsh@latest engines.dsh` 核对。使用本地插件时查看该目录的 `package.json` 中的 `engines.dsh`。选用兼容的发布包或配套源码，保留 DSH 的版本检查。

请使用 DSH 的原生工具模式。程序化工具调用（PTC）只把 `run_code` 暴露给模型，Fundev 无法逐项核对其中的文件操作，因此受管会话会拒绝该调用。工作项的本地授权也不能转给其他执行主机。

DSH [版本检查](https://github.com/deepseek-ai/deepseek-harness/blob/dsh-v0.4.0-rc.1/packages/boot/app-boot/src/plugin-compatibility.ts#L45-L54)包含预发布版。当前范围允许 `0.3.0-rc.5`，排除 `0.3.0` 和 `0.4.0` 正式版。版本检查通过后，仍需在目标会话验证命令和写入范围。

状态工具检查当前本地工作目录所属的项目。启动和恢复命令仍核对原会话项目，已绑定权限不能跨项目转移。切换到其他项目或执行主机后，请在目标项目重新开会话。工具等待审批期间切换目录，也会阻止原调用继续执行。

## 从 DSH 插件页开始

1. 在「插件 → 添加插件」中输入 `fundev-dsh`，安装并启用，按提示重启。使用源码时选择本地目录 `fundev/integrations/dsh_plugin/`。两种方式都不需要添加索引。
2. 打开目标项目，发送 `/fundev 开发陶艺课预约系统` 或 `/fundev-jam 你的参赛需求`。首次没有配置解释器时，核对安装提示里的 uv 路径和项目目录，选择「安装并接入」。
3. 插件通过 `uv tool dir` 查找当前用户的 Fundev，缺少时从 PyPI 安装匹配版本。接入成功会继续原需求，取消则不启动任务。已有其他版本时保留原安装，请先统一版本。

插件调用 [DSH 用户问答服务](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/interaction/user-questions/README.zh.md) 征求本次安装许可。这次许可只用于接入，文档和预览仍需分别确认。查询、只读审查、恢复任务和加载插件本身都不会安装软件。没有问答服务时使用终端入口。

## 从终端开始

先打开一次 DSH 桌面端，初始化后完全退出。在项目根目录运行 `fundev`，选择 DeepSeek Harness 并同意启用插件。也可在 `fundev install --help` 包含以下选项时直接执行。

```sh
fundev install --host dsh --enable-dsh-plugin
```

两个入口共用同一个 Fundev 安装器，写入项目技能、规则、用户级插件副本和解释器配置。终端启用时先查询 `dsh --version`，已知版本不兼容时会在写入用户级副本和解释器配置前停止。随后调用 [DSH 桌面端官方命令](https://github.com/deepseek-ai/deepseek-harness/blob/master/apps/desktop/README.zh.md) 将本地组合包加入 `desktop` 配置档。已启用的同版插件还需匹配兼容范围才能复用。已有停用记录、版本不符或安装不完整时，请在插件页核对处理。单独指定 `--yes` 不会选装插件。

重新打开 DSH，在项目新会话中调用 `fundev_status` 检查项目技能和规则。成功登记只能说明配置档选中了插件，实际加载以会话中的命令和工具为准。以后换项目可以直接发送开发需求，原生命令能独立启动流程。如需新项目也有技能菜单和规则，在其根目录运行 `fundev install --host dsh --yes`。

## 手动接入与旧版兼容

已安装同版核心时，在项目根目录运行以下命令，只准备文件，保留 DSH 配置档。

```sh
fundev install --host deepseek-harness --with-dsh-plugin
```

1. 安装器写入项目技能和规则，复制插件到 `~/.fundev/dsh-plugin/<version>/`，将当前解释器绝对路径写入 `~/.fundev/dsh.json`。请使用安装器打印的绝对目录。
2. 打开 DSH 的插件管理，以本地组合包方式选择该目录。核对并启用 `fundev-dsh` 行，然后重启 DSH。
3. 在此项目新开会话，检查原生命令列表，调用无参数的 `fundev_status`。确认输出属于当前项目。

通过 npm 安装时，请选择与 [Python 核心](https://pypi.org/project/fundev/) 版本相同的 [fundev-dsh 插件](https://www.npmjs.com/package/fundev-dsh)。手动指定解释器时，请在工作项目之外的 Fundev 环境执行 `python -c "import sys, fundev; print(sys.executable)"` 取得路径。

插件首先使用加载行的 `config.pythonExecutable`。留空时读取用户配置 `~/.fundev/dsh.json`，例如下列 Windows 路径。Linux 和 macOS 请填写本机实际绝对路径。

```json
{
  "pythonExecutable": "C:/Tools/fundev/Scripts/python.exe"
}
```

两处均未配置、所填路径无效或解释器位于项目内时，查询受阻。已有配置文件或指定了解释器时，插件不会自动查找替代环境。请修正原配置后重试。

## 在 DSH 发现页查看插件

在插件页启用「自定义插件索引」，进入「发现」管理索引源。添加下列 [Fundev 官方索引](https://mixyoung.github.io/fundev/plugin-market/index.json)，刷新后搜索 `fundev-dsh`。

```text
https://mixyoung.github.io/fundev/plugin-market/index.json
```

核对条目中的包名、版本和来源，选择与 Python 核心一致的版本。索引只提供插件信息。可在仓库中查看[索引源文件](plugin-market/index.json)。

## 四种组合

| 项目技能 | 可用插件 | 当前会话可用能力 |
|---|---|---|
| 有 | 有 | 技能菜单提供流程说明，原生命令直接获取 Core 流程。已由原生命令接管的任务无需再加载同名技能。 |
| 有 | 无 | 可从技能菜单进入流程。没有插件注册的状态工具和命令写入门禁。 |
| 无 | 有 | 原生命令与只读工具可用。Core 提供流程正文，项目技能检查会显示缺失。 |
| 无 | 无 | 没有项目技能入口和插件命令。可先安装项目接入文件。 |

## 未绑定工作项时的写入限制

全局插件提供工具与命令。仅有项目技能、规则块、其他宿主的安装记录，或未关联有效任务的历史协议字段时，日常操作交由 DSH 处理。切换目录后按当前操作目标复查。直接编辑其他项目的文件仍检查文件所属项目。独立仓库与工作树分别处理。本地任务不能向远程主机转移权限。

| 模式 | 无任务时 | 任务执行、等待确认或返工时 |
|---|---|---|
| 未接入或停用 | 由 DSH 处理。停用后先重新选择模式再启动 | 已有有效绑定仍受保护，不能删除回执来解除 |
| 按需管理 | 普通开发由 DSH 处理 | 仅持有当前工作项的会话可在授权阶段修改 |
| 强制管理 | 可查询，修改前需要启动或恢复任务 | 同样核对身份、文档与预览 |

新接入默认按需。旧项目有 DSH 项目级安装记录且没有模式字段时沿用强制管理。空闲时在项目目录选择所需模式。以下命令从 5.6.0 开始提供。

```sh
fundev enforce status --host dsh
fundev enforce mode on-demand --host dsh
fundev enforce mode strict --host dsh
fundev enforce disable --host dsh
```

每次只执行需要的那一条。支持 `--json` 和完整宿主名 `deepseek-harness`。模式与安装分开管理，停用保留技能及插件。修改仅影响当前项目的目标宿主。活动任务或损坏记录须先由操作者核对。

受管操作支持原生读取、检索与有界查询，终端只接受可识别的特定形式，例如单独的 `git status` 和 `git log --oneline -3`。组合执行、输出重定向和无法核验的仓库设置会被拒绝。仍须信任终端环境及可执行文件。插件无法检查独立终端或任意程序内部的所有文件操作。

## 恢复、交接和取消

原会话用 `/fundev 继续当前流程` 恢复。换会话时，在目标项目用相同模式发送 `/fundev 申请交接` 或 `/fundev-jam 申请交接`。由操作者在终端运行返回的 `fundev enforce handoff` 命令预览项目、原会话和目标会话。核对无误后在原命令末尾追加 `--confirm`。目标会话随后按原模式继续。旧会话失去执行权限，确认记录保留。

要结束任务，先查看状态，再用实际工作项和修订替换占位符，运行 `fundev enforce cancel --host dsh --item <工作项> --revision <修订>`。默认只预览。明确取消才追加 `--confirm`。取消保留历史记录。关闭窗口或中断工具不等于取消。任务结束后按项目模式恢复日常操作。

## 实机示例

在新会话中调用 `fundev_status`，可以看到两套技能和项目规则的检查结果。即使三项都通过，当前会话也可能尚未绑定工作项。

![DSH 状态工具显示两个入口和项目规则均通过，当前未记录工作项](assets/dsh-status.png)

旧版截图展示了强制管理项目在无工作项时的行为。此时直接尝试写入时，展开工具卡查看拒绝原因。先通过 `/fundev` 或 `/fundev-jam` 绑定工作项，再按当前阶段允许的范围操作。

![DSH 写入工具返回未绑定工作项的拒绝原因和操作提示](assets/dsh-write-gate.png)

## 诊断和卸载

运行 `fundev doctor --host deepseek-harness --detail` 或使用 `--json` 查看 `dsh_plugin`。诊断不会启动 DSH 或修改配置档。

- `required_dsh` 来自当前核心所带的插件清单。用 `dsh --version` 核对宿主版本。
- `copy_ok` 比较受管副本和安装包，`version` 与 `expected_version` 核对版本，`config_ok` 检查用户配置中的路径。自管包或仅在加载行配置时，对应的检查可能为 false。
- `registered` 与 `profiles` 展示登记记录。`desktop_enabled` 还核对桌面配置档选中的组合包、插件版本和兼容范围。
- `runtime_status` 保持 `unverified`。实际运行请在 DSH 新会话检查两个原生命令并调用 `fundev_status`。

- 命令缺失时，确认选中了正确的 DSH 配置档，核对组合包加载行并重启。
- 状态工具受阻时，检查项目根目录、解释器路径和同版 Core 是否可以导入。只读工具不接受项目路径或命令参数。
- 工作项未绑定时，先核对当前会话和项目。文本确认不会写入批准，必须通过 Core 操作者入口完成确认。
- 若副本内容被修改，先核对本地差异。安装器和卸载器会保留有差异的副本。

卸载前在 DSH 移除插件登记并重启。执行 `fundev uninstall --host deepseek-harness --dry-run` 查看影响，再执行 `fundev uninstall --host deepseek-harness`，清理项目接入。仅清理有本项目创建记录且未被改动的当前插件副本与用户配置，缺少创建记录的旧文件会保留。已登记时会提示先从 DSH 移除。自管目录由其所有者维护。
