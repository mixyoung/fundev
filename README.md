<div align="center">

<img src="https://raw.githubusercontent.com/mixyoung/fundev/main/fundev-website/public/fundev-lockup.png" alt="Fundev" width="326">

**AI 开发驾驭工具 · AI Coding Harness**

# 驾驭 AI 开发，让结果如你所愿

[![PyPI](https://img.shields.io/pypi/v/fundev)](https://pypi.org/project/fundev/)
[![Python](https://img.shields.io/pypi/pyversions/fundev)](https://pypi.org/project/fundev/)
[![CI](https://github.com/mixyoung/fundev/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/mixyoung/fundev/actions/workflows/ci.yml)
[![License](https://img.shields.io/github/license/mixyoung/fundev)](https://github.com/mixyoung/fundev/blob/main/LICENSE)

[官网](https://mixyoung.github.io/fundev/) · [快速开始](#install) · [研发流程](#workflow) · [示例教程](docs/tutorials/pottery-booking.md) · [文档](https://mixyoung.github.io/fundev/docs/) · [English](README_EN.md)

</div>

<strong>Fundev 是一款开源的帮助你驾驭 AI 开发的专业工具。</strong>将软件工程方法、研发知识和质量验证融入你熟悉的 AI 编程工具，让 AI 沿着明确的研发流程推进，让你掌握关键决策并验收最终成果。

> **[示例教程 · 开发陶艺课预约系统](docs/tutorials/pottery-booking.md)**
>
> 从需求评审到界面预览，再到并发测试，完整走一遍标准开发流程。

## 赞助商

<table>
  <tr>
    <td width="18%" align="center" valign="middle">
      <a href="https://9fun.dev/">
        <img src="https://9fun.dev/official-site/assets/favicon.svg" alt="九方开发 9fun.dev" width="64">
      </a>
    </td>
    <td valign="middle">
      感谢 <strong><a href="https://9fun.dev/">九方开发 9fun.dev</a></strong> 对 Fundev 开源项目的支持！九方开发为开发者和团队提供企业级 AI 网关服务。在 DeepSeek Harness、Claude Code、Codex 等编程工具中配置网关地址和 API Key，即可接入 OpenAI、Claude、Gemini 等主流大模型。网关兼容 OpenAI、Anthropic Messages 和 Google Gemini 原生接口协议，支持流式输出和工具调用。你可以选择 FunKost 按量付费，也可以订阅 FunPass 30 天月卡。（广告）
    </td>
  </tr>
</table>

## 核心能力

- **项目分析**　新项目从调研开始。改动已有系统时，先梳理代码和依赖，明确要改什么、要保留什么。
- **方案评审**　把需求、架构和界面设计写成三份文档，确认后再拆分开发任务。
- **写入控制**　启用相应的钩子或插件后，Fundev 可以阻止 AI 修改当前阶段不允许改动的文件。
- **需求追踪**　通过需求编号查找对应的任务、代码和测试，定位遗漏的功能和未覆盖的场景。
- **质量检查**　汇总运行结果、测试报告和代码审查意见，标出未通过的检查项，便于修复后复测。
- **进度恢复与交接**　文档和进度保存在项目里。换个会话可以接着做，换人接手也能查到之前的决定。

<a id="install"></a>

## 快速开始

### 让 AI 帮你安装

用能执行终端命令的 AI 编程工具打开项目，把下面这句话发到**对话框**里。默认会为检测到的所有工具安装用户级技能，并配置当前项目。

```text
请直接帮我安装 Fundev（https://github.com/mixyoung/fundev），只做安装和配置。  1. 检查 Python 3.12+ 和 uv，缺少时从官方渠道安装。用 uv 从 PyPI 为当前用户安装或更新 fundev，运行 fundev --version 确认版本。  2. 在当前项目根目录检测本机的 AI 编程工具，默认接入所有检测到的工具。 安装项目规则、命令和用户级技能 fundev、fundev-jam。  fundev detect --json --no-save  fundev install --auto --with-user-skills --yes  3. 对支持钩子的工具，用检测到的宿主 ID 替换 <ID>。先查状态，缺少钩子时再安装并复查。  fundev enforce status --host <ID> --json  fundev enforce install --host <ID>  4. 若检测到 DeepSeek Harness，确认桌面端已启动过且已完全退出，再安装并启用配套插件。  fundev install --host dsh --enable-dsh-plugin --yes  5. 运行 fundev doctor，逐一核对技能、钩子和插件。告诉我哪些已就绪，哪些还需我授权或重启，具体在哪里操作，最后给我一句可直接试用的指令。 保留已有配置和脚本，不要强制覆盖或代我授权。没检测到工具时先问我。 批量安装中断时，对其余工具逐个执行 fundev install --host <ID> --with-user-skills --yes。
```

按提示完成授权或重启后，就可以[开始使用](#start)。如果只想配置当前项目，请用下方的手动安装方式。

### 用户级、宿主级和项目级

| 概念 | 含义 |
| --- | --- |
| **用户级** | 对当前电脑上的用户账号生效。比如，`fundev` 命令只需安装一次，各个项目都能用。 |
| **宿主级** | 针对某一款 AI 编程工具进行配置。这款工具就是“宿主”。例如，WorkBuddy 和 ZCode 各有自己的技能目录。 |
| **项目级** | 只对当前项目生效。不同项目可以有各自的开发规则、技能和写入限制。 |

同一个宿主可以同时使用用户级和项目级配置。以 ZCode 为例，`~/.zcode/skills/` 里的技能可供当前用户的所有项目共用，项目根目录下 `.zcode/skills/` 里的技能只供这个项目使用。

### 安装与使用

安装前请准备好 Python 3.12 或更高版本和 [uv](https://docs.astral.sh/uv/)。**每个用户只需安装一次命令行工具。**

```bash
uv tool install fundev
fundev --version
```

**每个项目配置一次。** 在项目根目录运行下面的命令，选择你使用的 AI 编程工具。默认设置只对当前项目生效。

```bash
fundev
```

<a id="start"></a>

配置完成后，回到编程工具，新建会话并输入需求。

| 编程工具 | 启动方式 |
| --- | --- |
| DeepSeek Harness | 在技能菜单中选择 `fundev`，或启用插件后输入 `/fundev <需求>` |
| Claude Code | `/fundev <需求>` |
| Codex 桌面端 | 输入 `/`，选择 `fundev` 后描述需求 |
| Codex CLI | `$fundev <需求>` |
| WorkBuddy | `fundev: <需求>` |
| ZCode | `/skill fundev <需求>` |

<details>
<summary>跨项目使用技能</summary>

只安装当前用户的技能，保留项目文件和钩子不变。

```bash
fundev install --user-skills-only
```

配置当前项目的同时安装用户级技能，保留已有的用户规则和命令。

```bash
fundev install --with-user-skills
```

[安装范围、升级和卸载](https://github.com/mixyoung/fundev/blob/main/docs/INSTALL_OPTIONS.md)

</details>

## 支持的编程工具

[适配列表](https://github.com/mixyoung/fundev/blob/main/docs/HOST_MATRIX.md)收录了 **41 个宿主**，包括 17 个 CLI、15 个 IDE 和 9 个桌面助手。表中列出了各工具的启动方式和适配等级，也注明了哪些工具需要手动配置、哪些仅供旧项目使用。

DeepSeek Harness 的适配等级为 **Certified**。启用 [`fundev-dsh` 插件](https://github.com/mixyoung/fundev/blob/main/docs/DSH_PLUGIN.md)后，可以使用原生命令、查询任务状态，并按阶段限制文件写入。插件与 Fundev 核心需使用相同版本。

技能和项目规则用于指导 AI。具体能拦截哪些操作，取决于编程工具、版本和已启用的权限。[各工具配置说明](https://github.com/mixyoung/fundev/blob/main/docs/HOST_USAGE_GUIDE.md)

<a id="workflow"></a>

## 研发流程

标准流程分为九个阶段。开发带界面的应用时，有两次关键评审。第一次确认需求和设计方案，第二次试用实际运行的界面，确认后再开始后端开发。

| 阶段 | 主要工作 | 结果 |
| --- | --- | --- |
| 01–03 | 需求研究 → 核心文档 → **核心文档确认** | 明确开发范围、技术方案和验收条件 |
| 04–06 | 开发规格与任务拆解 → 前端实现与运行验证 → **预览确认** | 任务清单和可运行的前端 |
| 07–09 | 后端实现与联调 → 质量验证 → 交付与发布 | 联调结果、测试报告、版本和交付说明 |

没有界面的项目可以按实际情况跳过前端和预览步骤。交付前的检查通过后，由项目负责人决定何时发布和部署。

**JAM 冲刺模式**（`fundev-jam`）面向限时比赛和原型开发。它保留方案确认，合并前后端开发，不单独等待预览确认。八个阶段涵盖需求研究、方案设计、实现、演示准备和交付检查。

<details>
<summary>各阶段涉及的专业分工</summary>

Fundev 按任务组织产品、设计、工程和测试等专业知识。下表中的英文标识对应项目记录。同一个模型切换角色进行的检查属于自检。

| 专家标识 | 角色 | 参与阶段 |
| --- | --- | --- |
| PRODUCT | 产品负责人 | baseline, research, docs_confirm, preview_confirm, quality, delivery, polish |
| PM | 产品经理 | research, docs, docs_confirm, spec, build_fullstack |
| ARCHITECT | 系统架构师 | baseline, research, docs, spec, backend, build_fullstack |
| UI | 界面设计师 | docs, frontend, preview_confirm, build_fullstack, polish |
| UX | 交互设计师 | docs, frontend, preview_confirm, polish |
| SECURITY | 安全工程师 | quality |
| CODE | 开发工程师 | baseline, spec, frontend, backend, build_fullstack |
| DBA | 数据库工程师 | backend |
| QA | 质量工程师 | frontend, backend, quality, delivery, build_fullstack, polish |
| DEVOPS | 运维工程师 | delivery |
| RCA | 根因分析师 | quality |

</details>

## 项目记录与本地控制台

用 `fundev spec show <变更编号>` 查看验收条件与受阻原因，用 `fundev session reorient` 恢复当前工作。详见[任务验证、交接与生命周期成本](docs/HARNESS_EXECUTION.md)。

在项目根目录运行 `fundev web`，可以查看当前进度、待确认的文档和检查结果。项目里的主要文件也可以直接阅读。

在「交付与审查」中核对[项目归一性](docs/PROJECT_NORMALIZATION.md)，或执行 `fundev quality --type normalization`。用它定位术语、配置、设计令牌和模板副本的偏差，追溯从需求到测试的实现入口。

| 位置 | 内容 |
| --- | --- |
| `output/` | 需求研究、设计文档、运行记录、质量报告和交付清单 |
| `.fundev/changes/` | 每次变更的提案、规格和任务清单 |
| `.fundev/SESSION_BRIEF.md` | 当前阶段、暂停原因和下一步 |
| `.fundev/workflow-state.json` | 供程序读取和恢复进度的流程状态 |

## 文档与资源

[文档中心](https://mixyoung.github.io/fundev/docs/) · [工作流指南](https://github.com/mixyoung/fundev/blob/main/docs/WORKFLOW_GUIDE.md) · [示例教程](docs/tutorials/pottery-booking.md) · [仓库导航](docs/README.md)

- **安装与维护**　用 `fundev doctor` 检查当前项目的配置。通过 PyPI 安装时用 `uv tool upgrade fundev` 升级。使用 GitHub 发布包时，参阅 `fundev update --help` 和[更新与恢复指南](https://github.com/mixyoung/fundev/blob/main/docs/FORK_UPDATES.md)。
- **版本与下载**　[PyPI](https://pypi.org/project/fundev/) · [GitHub Releases 与校验文件](https://github.com/mixyoung/fundev/releases) · [更新日志](https://mixyoung.github.io/fundev/changelog/)

## 参与贡献

欢迎提交问题、改进文档和完善工具适配。报告问题时，请附上 Fundev 版本、编程工具版本、复现步骤和预期结果。

[提交问题](https://github.com/mixyoung/fundev/issues) · [贡献指南](https://github.com/mixyoung/fundev/blob/main/CONTRIBUTING.md) · [项目演进与贡献准则](https://github.com/mixyoung/fundev/blob/main/docs/CONTRIBUTION_POLICY.md) · [专属福利](https://mixyoung.github.io/fundev/benefits/)

<details open>
<summary>加入微信或飞书交流群</summary>

<img src="https://raw.githubusercontent.com/mixyoung/fundev/main/docs/assets/fundev-community-qr.jpg" width="360" alt="Fundev 微信与飞书交流社群">

</details>

## 许可证

Fundev 采用 [MIT 许可证](https://github.com/mixyoung/fundev/blob/main/LICENSE)。
