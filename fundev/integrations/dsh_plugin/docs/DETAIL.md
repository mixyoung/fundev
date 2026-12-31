# 在 DSH 中使用 Fundev

Fundev 将专业研发流程带入 DeepSeek Harness。你决定方案和验收结果，插件按工作项与阶段限制受管写入。

用 dsh --version 核对本机版本和本包 package.json 的 engines.dsh。此包支持 0.4.0-alpha.1 至 0.4.0-rc.1，以及 0.4.1-alpha.1，并保留此前的兼容范围。使用原生工具模式，切换项目或执行主机后请另开会话，原项目的写入权限不能转移。

先安装 uv，再启用本插件并按提示重启。打开目标项目，发送 `/fundev 你的需求`。首次未设置解释器时，核对项目和安装来源，选择「安装并接入」。插件会复用同版核心，缺少时通过 uv 从 PyPI 安装，然后接入项目并继续需求。

如需手动接入，可在项目外安装同版 Fundev，进入项目根目录执行以下命令。

    fundev install --host deepseek-harness --with-dsh-plugin

插件行配置 pythonExecutable 优先于 ~/.fundev/dsh.json。已有配置出错时请手动修正。解释器须位于项目外。查询和只读审查不会自动安装核心。

- /fundev 和 /fundev-jam 使用当前会话的项目，分别启动标准和冲刺流程。
- fundev_status 不接受参数，只读显示项目接入与已记录的任务。
- dsh-v1 将工作项绑定和阶段检查交给 Core。确认必须经 Core 操作者入口完成。
- DSH 技能独立提供流程说明，插件可独立注册命令和工具。

技能、规则和用户级安装不会单独接管项目。新接入默认按需管理，任务结束后恢复普通开发。旧项目存在有效项目级接入记录且未指定模式时沿用强制管理。

- 查看当前设置用 `fundev enforce status --host dsh`。
- 日常开发用 `fundev enforce mode on-demand --host dsh`。要求每次修改都有工作项时用 `fundev enforce mode strict --host dsh`。
- 项目没有活动任务时可用 `fundev enforce disable --host dsh` 停用管理，保留技能与插件。
- 新会话发送 `/fundev 申请交接`，操作者在目标项目预览生成的命令并核对修订、原会话与目标会话，确认后追加 `--confirm`。交接不批准文档或预览。

先在 DSH 移除加载行，再运行 fundev uninstall --host deepseek-harness。
