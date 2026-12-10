# Fundev 3.0.0 破坏性更名迁移指南

> 状态：**3.0.0 待发布**。本文中的 3.0.0 安装命令只能在维护者正式发布后执行；当前不指向可点击的安装包或 Release 页面。

Fundev 3.0.0 将原 `super-dev` / `Super Dev` 产品面一次性更名为 `fundev` / `Fundev`。这是一次破坏性改名，不提供旧命令别名、旧配置双读、旧环境变量回退、旧 Skill 别名或自动清理旧宿主文件。

## 1. 更名对照

| 2.x 及更早版本 | 3.0.0 | 说明 |
|---|---|---|
| Python 发行包 `super-dev` | `fundev` | 安装、卸载和依赖记录均使用新发行名 |
| Python 模块 `super_dev` | `fundev` | 自有脚本中的 import 必须更新 |
| 命令 `super-dev` | `fundev` | 不创建旧命令别名 |
| 项目配置 `super-dev.yaml` | `fundev.yaml` | 由用户手工改名 |
| 当前状态目录 `.super-dev/` | `.fundev/` | 由用户手工迁移；本仓库历史回执例外见下文 |
| 环境变量 `SUPER_DEV_*` | `FUNDEV_*` | 只读取新前缀 |
| Skill `super-dev` | `fundev` | 宿主注册名和安装目录同步改变 |
| 2.x 冲刺 Skill | `fundev-jam` | 使用新入口；既有工作项需[手工迁移](#迁移冲刺工作项) |
| 请求头 `X-Super-Dev-Key` | `X-Fundev-Key` | Web API 客户端必须更新 |
| 请求头 `X-Super-Dev-Signature` | `X-Fundev-Signature` | 签名负载和密钥本身不因改名改变 |
| 宿主触发 `/super-dev`、`$super-dev`、`super-dev:`、`super-dev：` | `/fundev`、`$fundev`、`fundev:`、`fundev：` | 在宿主中使用新入口 |

第一方源码仓库仍是 `mixyoung/super-dev`，既有 GitHub、Pages、上游和第三方 URL 不因本次产品更名而改变。仓库 slug 的保留不表示运行时仍接受旧命令或配置。

## 2. 开始之前

1. 退出正在使用旧版本的宿主会话和终端进程。
2. 备份项目配置、`.super-dev/` 状态目录，以及需要保留的宿主自定义文件。
3. 记录当前实际使用的环境变量名称和宿主接入范围；不要在日志、聊天或迁移文档中复制 API 密钥和签名密钥。
4. 如果多个项目共用用户级或全局宿主配置，先确定需要迁移的项目范围，避免覆盖其他项目的人工修改。

## 3. 卸载旧发行包并安装 Fundev

先按原安装方式卸载旧发行包：

```powershell
uv tool uninstall super-dev
```

如果原版本由 `pip` 安装到专用虚拟环境，则在该虚拟环境中执行：

```powershell
python -m pip uninstall super-dev
```

**以下 3.0.0 命令待发布，正式发布前不要执行：**

```powershell
uv tool install --force --from "git+https://github.com/mixyoung/super-dev.git@v3.0.0" fundev
```

安装后核对：

```powershell
fundev --version
```

正式发布版本应输出 `fundev 3.0.0`。3.0.0 不会安装 `super-dev` 可执行文件；如果本机其他环境仍存在旧命令，应由用户在对应旧环境中卸载，而不是由 Fundev 扫描或清理。

## 4. 迁移普通项目配置和状态

在项目根目录完成备份后，手工执行以下更名：

```text
super-dev.yaml  ->  fundev.yaml
.super-dev/     ->  .fundev/
```

Windows PowerShell 示例：

```powershell
Rename-Item -LiteralPath "super-dev.yaml" -NewName "fundev.yaml"
Rename-Item -LiteralPath ".super-dev" -NewName ".fundev"
```

如果目标文件或目录已经存在，不要直接覆盖。先比较两份内容并确认哪一份是当前项目状态，再由用户决定如何合并；Fundev 3.0.0 不会自动合并双份状态。

### 迁移冲刺工作项

如果程序提示冲刺模式已退役，先备份，再打开它指出的当前状态文件（通常是 `.fundev/workflow-state.json`），只把顶层 `flow_variant` 设为 `"jam"`。如果该字段还不存在，添加这一项即可。保留其他字段和原确认记录，然后用 `fundev-jam` 恢复原工作项；不需要修改历史记录。如果报错指向恢复快照，保留快照原件，先从备份恢复主状态，再修改主状态的字段。不想继续旧工作项，也可以在新的项目目录创建 JAM 工作项。程序不会自动改写状态或切到标准模式。

### 本仓库及保留历史回执的 checkout

本仓库 tracked `.super-dev/changes/**` 是不可改写的历史 change 回执，目录名也保持不变。此类 checkout 不应把整个旧目录直接改名：

1. 保留 `.super-dev/changes/**` 原路径和原内容。
2. 新建 `.fundev/`。
3. 只把需要继续使用的当前状态、规则、基线等非 `changes` 内容手工移到 `.fundev/` 对应位置。
4. 确认当前运行只读取 `.fundev/`，不要为了读取历史回执而增加旧状态目录回退。
5. 不删除、不改名、不移动 tracked 历史回执。

普通用户项目如果也需要保留自己的历史 change 回执，采用同样的拆分方式；不需要迁移的回执应留在备份中，而不是当作当前状态读取。

## 5. 更新环境变量和自动化

把所有当前使用的 `SUPER_DEV_*` 变量改为同后缀的 `FUNDEV_*`，包括：

- 用户级和系统级环境变量；
- shell 配置、启动脚本和本地未提交环境文件；
- CI/CD 变量、缓存配置和部署环境；
- 容器、编排系统、本地开发工具及远程运行环境。

例如 `SUPER_DEV_LANG` 对应 `FUNDEV_LANG`，`SUPER_DEV_API_KEY` 对应 `FUNDEV_API_KEY`。只更改变量名，不在迁移记录中暴露变量值。完成新变量配置后，由用户从不再使用的旧环境删除旧变量；运行时不会回退读取它们。

自有 Python 代码需要同步修改：

```python
from fundev.cli import main
from fundev.config import ConfigManager
```

旧的 `super_dev` 模块路径不能用于 3.0.0。

## 6. 迁移宿主集成

安装 Fundev 后，在目标项目根目录运行 `fundev`，按安装器提示重新接入需要的宿主。宿主内使用 `/fundev`、`$fundev`、`fundev:` 或 `fundev：`；冲刺模式使用 `fundev-jam` 对应入口。

旧宿主文件由用户备份并手工处理。常见位置包括：

```text
.claude/skills/super-dev/          ->  .claude/skills/fundev/
.claude/commands/super-dev.md      ->  .claude/commands/fundev.md
.agents/skills/super-dev/          ->  .agents/skills/fundev/
.codex/skills/super-dev/           ->  .codex/skills/fundev/
```

其他宿主采用同样的 Fundev 名称。不要直接覆盖用户已经修改的新文件；先检查安装器的 dry-run、差异和备份，再由用户决定保留或删除旧接入面。3.0.0 不会把“清理旧产品文件”作为安装或启动的前置动作。

## 7. 更新 Web API 和浏览器端集成

调用方必须改用以下请求头：

```text
X-Fundev-Key
X-Fundev-Signature
```

旧请求头不会被当作替代名称读取。签名算法和密钥值不因更名改变，但客户端需要同时更新发送的请求头名称。

官网当前浏览器存储键为 `fundevApiKey` 和 `fundev:github-stars`。旧 `superDevApiKey` 和 `super-dev:github-stars` 不做双读；用户如需重新设置密钥，应在当前页面重新输入。旧浏览器数据可由用户通过站点数据设置清除，不要把密钥复制到迁移报告。

## 8. 验证迁移结果

在一个新的临时项目中执行：

```powershell
fundev init demo
fundev status
```

检查实际结果：

- 生成 `fundev.yaml`、`.fundev/` 和正常项目输出；
- 不生成新的 `super-dev.yaml` 或 `.super-dev/` 当前状态；
- 宿主只注册 Fundev Skill 和触发词；
- 新环境变量生效，旧前缀不再影响程序；
- API 客户端使用 Fundev 请求头后正常工作；
- 本仓库 tracked `.super-dev/changes/**` 保持原样。

如需回到旧版本，应先停止使用 Fundev 3.0.0，再从迁移前备份恢复旧配置、状态和宿主文件，并在独立旧环境中重新安装原版本。不要用同一份当前状态同时运行两个版本，也不要依靠所谓兼容开关；3.0.0 没有这种开关。
