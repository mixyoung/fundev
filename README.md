<div align="center">

<img src="https://raw.githubusercontent.com/mixyoung/fundev/main/fundev-website/public/fundev-lockup.png" alt="Fundev" width="326">

**AI 开发驾驭工具 · AI Coding Harness**

# 驾驭 AI 开发，让结果如你所愿

[九阶段研发流程](#workflow) · [快速开始](#install) · [官方网站](https://mixyoung.github.io/fundev/) · [使用文档](https://mixyoung.github.io/fundev/docs/) · [English](https://github.com/mixyoung/fundev/blob/main/README_EN.md)

</div>

## Fundev 是什么

Fundev 是一款帮助你驾驭 AI 开发的专业工具。

在你熟悉的 AI 编程工具里，Fundev 帮你把需求拆成可验证的任务。你可以先确认方案、试用界面，再对照最初的要求验收软件。

<table>
  <tr>
    <td width="18%" align="center" valign="middle">
      <a href="https://9fun.dev/">
        <picture>
          <source media="(max-width: 600px)" srcset="https://9fun.dev/official-site/assets/favicon.svg">
          <source media="(prefers-color-scheme: dark)" srcset="https://9fun.dev/official-site/assets/logo-dark.svg">
          <img src="https://9fun.dev/official-site/assets/logo-light.svg" alt="九方开发 9fun.dev" width="150">
        </picture>
      </a>
    </td>
    <td valign="middle">
      感谢 <strong><a href="https://9fun.dev/">九方开发 9fun.dev</a></strong> 对 Fundev 开源项目的支持！九方开发为开发者和团队提供企业级 AI 网关服务。在 DeepSeek Harness、Claude Code、Codex 等编程工具中配置网关地址和 API Key，即可接入 OpenAI、Claude、Gemini 等主流大模型。网关兼容 OpenAI、Anthropic Messages 和 Google Gemini 原生接口协议，支持流式输出和工具调用。你可以选择 FunKost 按量付费，也可以订阅 FunPass 30 天月卡。（广告）
    </td>
  </tr>
</table>

<a id="install"></a>

## 安装与快速开始

准备好 Python 3.10 或更高版本和 [uv](https://docs.astral.sh/uv/)。

**1. 为当前用户安装一次命令行工具（CLI）。** 所有项目共用这份 `fundev` 命令。

```bash
uv tool install fundev
fundev --version
```

**2. 在每个需要接入的项目根目录运行一次向导。** 换项目时只需重复这一步。

```bash
fundev
```

选择你的 AI 编程工具，按提示重新打开项目，在新会话里提出需求。当前源码版默认把规则和支持的技能（Skill）写入当前项目。希望其他项目也能使用用户级技能时，可改用 `fundev install --with-user-surfaces`。

> **PyPI 4.0.2 用户请注意**，该版向导可能同时写入用户级技能。使用 Codex 且只想接入当前项目时，第二步改用 `fundev integrate setup --target codex`。[查看安装范围](https://github.com/mixyoung/fundev/blob/main/docs/INSTALL_OPTIONS.md)

### DeepSeek Harness 用户

**要在 DSH 中使用原生命令、状态查询和分阶段写入控制，请安装并启用 `fundev-dsh` 插件。** 只需要项目技能的用户可以跳过这一步。

- **发布版 4.0.2**　打开终端，在项目根目录运行 `fundev install --host dsh --with-dsh-plugin`。在 DSH 中打开「插件 → 添加插件」，选择终端显示的目录，启用插件并重启 DSH。
- **当前源码版**　在 DSH 中添加并启用本地插件，首次提出需求时确认接入。也可以先打开一次 DSH 并完全退出，再运行 `fundev install --host dsh --enable-dsh-plugin` 一次完成安装和启用。

插件和 Python 核心的版本需一致。重新打开项目，在新会话中调用 `fundev_status` 检查接入情况。[查看两种安装方式及实机截图](https://github.com/mixyoung/fundev/blob/main/docs/DSH_PLUGIN.md)

[安装选项](https://github.com/mixyoung/fundev/blob/main/docs/INSTALL_OPTIONS.md) · [宿主使用指南](https://github.com/mixyoung/fundev/blob/main/docs/HOST_USAGE_GUIDE.md) · [正式版本与校验文件](https://github.com/mixyoung/fundev/releases)

## 支持的 AI 编程工具

[公开宿主矩阵](https://github.com/mixyoung/fundev/blob/main/docs/HOST_MATRIX.md)列出 **31 个宿主**，包括 12 个 CLI、13 个 IDE 和 6 个桌面助手。Cline、Kilo Code、Roo Code 和 VS Code 中的 Copilot 为按需接入的实验项。请按实际环境验证入口与权限。

| 工具 | 在工具里提出需求 |
| --- | --- |
| DeepSeek Harness | 选择项目技能，或通过已启用的插件输入 `/fundev 开发陶艺课预约系统` |
| Claude Code | `/fundev 开发陶艺课预约系统` |
| Codex 桌面端 | 在技能菜单选择 Fundev，再输入需求 |
| Codex CLI | `$fundev 开发陶艺课预约系统` |
| 支持文本触发的工具 | `fundev: 开发陶艺课预约系统` |

新项目从需求研究开始，已有项目先核对现状和改动范围。需要你确认方案或预览时，Fundev 会停下来等你决定。

## 为什么需要 Fundev

假设你要给陶艺工作室做一套预约系统。AI 很快写出了预约页面，按钮也能点击。可是，一节课只剩一个名额，两个人同时报名，谁能预约成功？如果有人取消，候补名单会怎样变化？

这些决定会影响界面、数据和测试。等到交付时才发现双方理解不同，往往需要同时修改好几个地方。

Fundev 帮你在开发前确定业务规则，开发中检查实际效果，交付时逐项验证。你可以从一个想法开始，也可以带着已有项目和明确的工程规范继续迭代。

## 怎样驾驭 AI 开发

- **你决定目标。** 确定产品方向，选择方案，提出修改，验收软件。
- **AI 编程工具执行工作。** 使用你选择的模型、项目上下文和开发工具，研究问题、编写代码、运行应用与测试。
- **Fundev 组织研发流程。** 提供软件工程知识、阶段要求、确认节点和质量检查，记录当前工作、阻断原因和下一步。

你可以随时询问「目前完成了什么，哪些选择需要我决定？」或「还有哪些需求没有验证？」让 AI 结合当前项目记录解释选项、影响和剩余工作。

<a id="workflow"></a>

## 九阶段专业研发流水线

以陶艺课预约系统为例，标准 UI 开发流程设有两次关键人工确认。每个阶段都给下一步提供具体依据。

| 阶段 | 预约系统里要做的事 | 成果与继续条件 |
| --- | --- | --- |
| 01 需求研究 | 调研同类产品，明确容量、重复报名和取消规则 | 研究报告列明场景、依据与待决定的问题 |
| 02 核心文档 | 写明每节课限 12 人，设计并发处理和候补界面 | 产品需求、技术架构和 UI/UX 设计相互一致 |
| **03 核心文档确认** | 你决定自动递补，首版不收款 | 确认当前版本的三份文档，再拆分任务 |
| 04 开发规格与任务拆解 | 把容量、候补顺序和取消行为分别列为任务 | 提案和任务清单覆盖约定的验收条件 |
| 05 前端实现与运行验证 | 在手机上体验有余位和已满员两种状态 | 前端可运行，有相应的运行证据 |
| **06 预览确认** | 你发现候补容易被误解为预约成功，要求改清楚 | 修正界面、重新运行，由你确认实际预览 |
| 07 后端实现与联调 | 存储预约、处理取消和递补，接通管理员名单 | 核对真实接口、数据变化和前端状态 |
| 08 质量验证 | 同时请求最后一个名额，重复提交取消操作 | 修正异常，重跑相关测试并通过适用质量门禁 |
| 09 交付与发布 | 对照名单、版本、运行说明和测试记录验收 | 准备交付清单，完成适用演练。正式发布需另行决定并核实 |

### 怎样约束开发过程

技能和项目规则告诉 AI 应遵循的流程。Fundev 核心程序在受管入口核对工作项、当前成果、确认记录和验证条件。缺少必要确认时，流程等待。成果有变化时，重新检查原确认是否适用。质量不符合要求时，先修正再验证。

工具调用能否在执行前被拦截，取决于宿主、版本和启用的插件。仅加载技能无法保证约束每次文件写入。

### 哪些决定由你作出

方案确认时，可以修改范围、技术方案或业务规则。预览确认时，可以要求调整界面并重新演示。发布前，你仍然可以拒绝不符合原定需求的成果。

已有项目通常先确认现状和影响范围。缺陷修复聚焦复现与回归，派生产品明确继承边界。无 UI 项目按适用范围处理前端和预览。中断后，从当前工作项及有效阶段记录恢复。

**JAM 冲刺模式**采用八阶段流程。研究、精简文档、文档确认和冲刺规格之后，进入前后端一体化开发、演示打磨、快速质量检查与交付讲解，不单独等待预览确认。

[阅读工作流指南](https://github.com/mixyoung/fundev/blob/main/docs/WORKFLOW_GUIDE.md)

<details>
<summary>各阶段使用的专业知识</summary>

这些角色代表不同的专业视角。同一模型切换角色属于自检，独立评审需要另有证据。表格同时列出基线检查和 JAM 冲刺的适用步骤。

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

## 实际使用示例

> 每节陶艺课限 12 人，满员后开放候补。取消时自动递补，工作人员能看到正式名单和候补顺序。

你可以要求 AI 比较人工和自动递补。工作室人手有限，选择自动递补能减少日常操作，但要让学员看清自己是否已经取得名额。确认这个取舍后，它同时进入产品要求、界面设计和验收用例。

交付时，用一节已有 11 人的课验证。最后两位同时报名，正式名单只能增加一人。取消一份有效预约后，只应递补一人。再次提交相同取消请求，名单应保持不变。如果结果不符，修复后重新验证。

这是业务流程示例，实际验收以你的项目运行结果为准。

## 验证、交付与持续维护

在项目根目录运行 `fundev web`，查看本地控制台中的项目进度、待确认文档和交付证据。

| 想了解的事 | 去哪里查看 |
| --- | --- |
| 现在做到哪一步，为什么停下 | `.fundev/SESSION_BRIEF.md` 和 `.fundev/workflow-state.json` |
| 承诺过哪些功能 | `output/` 中的研究和核心文档 |
| 具体实施了哪些任务 | `.fundev/changes/` 中的提案与任务清单 |
| 验证是否通过，交付还缺什么 | `output/` 中当前工作项的运行、质量、演练和交付记录 |

功能实现、测试通过、交付就绪、正式发布和生产部署分别需要证据。商业可用性还要结合目标业务、可靠性与运营要求判断。后续迭代时，先核对当前版本和变更范围，再复用有效的成果。

维护已安装版本时，先查看 [更新与恢复](https://github.com/mixyoung/fundev/blob/main/docs/FORK_UPDATES.md)。PyPI 安装使用 `uv tool upgrade fundev`，使用 GitHub 发布渠道时先核对 `fundev update --help`。

## 常见问题

**不熟悉软件工程也能使用吗？** 可以从业务问题开始。让 AI 解释本阶段的方案、取舍和验收方法，你负责作出决定。

**中途可以改需求吗？** 可以。说明改变的目标，先更新受影响的方案与任务，重新确认和验证。

**DSH 已启用插件，为什么还不能写入？** 在接入 Fundev 的项目中，新会话可以先读取文件和查询状态。用 `/fundev` 或 `/fundev-jam` 加上需求来绑定工作项，再按当前阶段的权限操作。`fundev_status` 只查询状态，不会绑定工作项。

## 社区与贡献

[文档中心](https://mixyoung.github.io/fundev/docs/) · [专属福利](https://mixyoung.github.io/fundev/benefits/) · [项目结构与技术资料](https://github.com/mixyoung/fundev/blob/main/docs/README.md) · [提交问题](https://github.com/mixyoung/fundev/issues) · [贡献指南](https://github.com/mixyoung/fundev/blob/main/CONTRIBUTING.md) · [项目演进与贡献准则](https://github.com/mixyoung/fundev/blob/main/docs/CONTRIBUTION_POLICY.md) · [更新日志](https://mixyoung.github.io/fundev/changelog/)

<img src="https://raw.githubusercontent.com/mixyoung/fundev/main/docs/assets/fundev-community-qr.jpg" width="360" alt="Fundev 微信与飞书交流社群">

[MIT 许可证](https://github.com/mixyoung/fundev/blob/main/LICENSE)
