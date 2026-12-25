# Fundev 快速开始

> [Fundev 5.1.1](releases/5.1.1.md) 的安装包见 [PyPI](https://pypi.org/project/fundev/5.1.1/)。参阅[安装方式](INSTALL_OPTIONS.md)和 [DSH 插件指南](DSH_PLUGIN.md)。

## 1. Fundev 能帮你做什么

Fundev 是一款开源的帮助你驾驭 AI 开发的专业工具。

将软件工程方法、研发知识和质量验证融入你熟悉的 AI 编程工具，让 AI 沿着明确的研发流程推进，让你掌握关键决策并验收最终成果。

## 2. 环境要求

- Python `3.12+`
- `uv`

```bash
python3 --version
```

## 3. 安装

**用户级**指当前电脑上的用户账号，**宿主级**指使用 Fundev 的编程工具，**项目级**指你正在开发的项目。

例如，你用 ZCode 开发两个项目，只需为当前用户安装一次命令行工具。ZCode 可以在两个项目里共用用户级技能，每个项目也可以有自己的规则和技能。换用 WorkBuddy 时，在向导里选择 WorkBuddy 即可，无需重新安装命令行工具。

```bash
uv tool install fundev
fundev --version
```

## 4. 接入项目

在每个项目的根目录选择一种方式。默认只在当前项目写入规则、命令和宿主支持的技能。

```bash
fundev
```

仅需跨项目使用技能时，选择向导第二项或运行 `fundev install --user-skills-only`。这种方式不修改项目文件，也不添加项目钩子。

需要接入项目并跨项目使用技能时，选择第三项或运行下方命令。用户级规则和命令保持不变。

```bash
fundev install --with-user-skills
```

选择编程工具后，按提示重新打开项目。要在 DSH 中启用原生命令和状态查询，请按 [DSH 插件指南](DSH_PLUGIN.md) 单独接入。指定版本、升级和离线安装见[安装选项](INSTALL_OPTIONS.md)。

打开 `output/maintenance/host-onboard-smoke-*.md`，按所选工具的提示检查接入结果。回到编程工具，新建会话并输入第一句需求。

宿主里的推荐表达：

```text
/fundev 构建一个电商后台，包含登录、订单、支付
/fundev 继续当前流程
/fundev 现在下一步是什么
/fundev-jam 比赛需求

fundev: 构建一个电商后台，包含登录、订单、支付
fundev: 继续当前流程
fundev: 现在下一步是什么
fundev-jam: 比赛需求
```

成功标志：

- 新项目从调研（`research`）开始，已有项目先确认基线，恢复任务沿用已记录的阶段
- 三份核心文档完成后会停下来等你确认
- 已有项目没有跳过 `baseline -> baseline confirmation -> 差量 research -> 三文档 -> 确认门 -> Spec -> frontend -> backend -> quality`
- 安装后烟测指南已经告诉你这个宿主当前是否 `标准流可直接开工`、`冲刺模式可直接开工`

工作模式：

- `new`：新项目，从 0 到 1
- `evolve`：已有项目增量迭代
- `variant`：从现有项目派生新版本或新包装
- `patch`：在现有项目上修 bug / 做整改
- `resume`：恢复当前中断流程

关键规则：

- `evolve / variant / patch` 必须先 `baseline -> baseline confirmation`，系统先分析现有功能、架构、代码与 UI，再进入差量文档。
- 恢复是默认场景，不是补充场景。窗口关闭、电脑重启、第二天继续，都优先在宿主里说“继续当前流程”。

如果你是第二天回来、重开电脑、重开宿主、或者刚完成返工，不要先回终端找流程命令，优先回到宿主里说：

- `继续当前流程`
- `现在下一步是什么`
- `baseline 已确认，可以继续`
- `文档确认，可以继续`
- `前端预览确认，可以继续`

只有安装、升级、诊断、兼容修复或治理收尾时，才需要再回终端。

## 5. 安装后先验什么

安装成功不等于宿主已经真实跑通。先看这些高价值信号：

1. `output/maintenance/host-onboard-smoke-*.md`
2. `标准流第一句` / `比赛流第一句`
3. `框架焦点（Framework Coaching Focus）`
4. `官方工作流检查`
5. `修复优先级`

如果当前项目已经冻结了 `framework playbook`，smoke guide 会直接告诉你框架指导重点、必验场景和交付证据，不需要你自己翻 UI 合同或 runtime 报告。

如果第一轮 UI 看起来过平、过空、模板味太重，不要把它留到最后再“补美化”。截图级视觉门会继续在：

- `UI review`
- `quality gate`
- `proof-pack`
- `release readiness`

里拦截这个状态。

## 6. 维护边界

其余 CLI 能力仍然存在，但属于维护 / 治理入口，不应当成日常开发主路径：
- `skill / integrate / doctor / detect / onboard`：宿主接入、兼容性诊断、真人验收
- `config / enforce / generate / clean`：内部维护与底层执行工具
- `run / review / release / quality / spec / task`：治理桥接层，只在报告明确要求时再用
- 真正的业务开发仍应优先在宿主里说“继续当前流程”“现在下一步是什么”
- 已有项目做 `evolve / variant / patch` 时，不要先到终端里手工推进阶段，优先让宿主完成 `baseline -> baseline confirmation`
- 只是恢复昨天的流程时，不要先到终端里找 `jump / confirm / next`，优先在宿主里走 `resume`

如果只是想先看卸载会删什么，用：

```bash
fundev uninstall --dry-run
```

并查看：

- `output/maintenance/host-cleanup-*.json`
- `output/maintenance/host-cleanup-*.md`

## 7. 维护者：发布前质量门禁

```bash
./scripts/preflight.sh
```

预检会执行：`ruff`、`mypy`、`pytest`、`delivery-smoke`、`bandit(-ll)`、`pip-audit`、benchmark、build、twine check。

如果你在真实项目里用 Fundev 编码，额外建议宿主在每轮实现后补做这 4 项：

1. 跑项目原生 `build / compile / type-check / test / runtime smoke`
2. 确认新增函数、方法、字段、模块都已经接入调用链
3. 确认没有新增 `unused code` 或新增 warning
4. 对本次 diff 做一次最小自审，再汇报完成

## 8. 下一步

- 普通用户到这里就够了，继续看全量说明：[`README.md`](../README.md)
- 只有维护者准备正式发版时，才继续阅读：
  - 发布入口：[`docs/PUBLISHING.md`](./PUBLISHING.md)
  - 完整作战手册：[`docs/RELEASE_RUNBOOK.md`](./RELEASE_RUNBOOK.md)

## 更新本机控制台

在终端执行 `fundev update`，更新完成后重新启动 `fundev web`。在浏览器中检查服务版本，刷新后仍显示旧版时请确认终端中的可执行文件路径。
