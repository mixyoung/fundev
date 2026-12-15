<div align="center">

<img src="https://raw.githubusercontent.com/mixyoung/fundev/main/fundev-website/public/fundev-lockup.png" alt="Fundev" width="326">

**AI 开发驾驭工具 · AI Coding Harness**

# 驾驭 AI 开发，让结果如你所愿

[快速开始](#install) · [预约系统示例](#workflow) · [官方网站](https://mixyoung.github.io/fundev/) · [使用文档](https://mixyoung.github.io/fundev/docs/) · [English](https://github.com/mixyoung/fundev/blob/main/README_EN.md)

</div>

Fundev 让你在 AI 写代码之前先看方案，交付时再逐条核对需求。

假设你要给陶艺教室做个预约系统。一节课只剩一个名额，两个人同时点了“报名”，会不会都收到成功通知？用 Fundev，你可以先定好规则，再让 AI 把这件事写进测试。交付时，看看报名名单和候补名单，就知道结果对不对。

你照常在 DeepSeek Harness、Claude Code 或 Codex 里提需求。AI 负责写代码、跑测试，Fundev 把方案和进度记在项目里。**做带界面的软件时，先由你确认方案，再由你试用并确认界面。**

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

<a id="install"></a>

## 快速开始

### 1. 安装 Fundev

先准备好 Python 3.10 或更高版本和 [uv](https://docs.astral.sh/uv/)。打开终端，运行下面两条命令。**同一个用户账号只需安装一次。**

```bash
uv tool install fundev
fundev --version
```

### 2. 选好项目和编程工具

在项目的最外层文件夹（根目录）打开终端，运行下面的命令。如果还没建项目，先建一个空文件夹就行。

```bash
fundev
```

第一次用，建议选 **仅当前项目**。向导会勾选检测到的工具。用方向键移动，按空格勾选或取消，按回车安装。以后换项目，在新项目的根目录再运行一次 `fundev`。

<details>
<summary>想在多个项目里共用技能？</summary>

技能（Skill）是一份写给 AI 编程工具的操作说明。向导里还有两个选项。

**仅用户级技能**适合想先试用、又不想改动项目文件的人。用下面的命令可以直接选择这个范围。

```bash
fundev install --user-skills-only
```

**当前项目及用户级技能**会给当前项目加上规则，同时让其他项目也能用这套技能。你原有的用户规则和命令保持不变。

```bash
fundev install --with-user-skills
```

技能可以告诉 AI 该怎么做。要让工具在改文件之前检查权限，还需在项目中启用相应的钩子或插件。[查看各选项会写入哪些文件](https://github.com/mixyoung/fundev/blob/main/docs/INSTALL_OPTIONS.md)

</details>

### 3. 回到编程工具，说说你想做什么

按提示重新打开项目，新建一次对话。下面的例子都在**编程工具的对话框里**输入。

| 你用的工具 | 第一句怎么说 |
| --- | --- |
| DeepSeek Harness | 在技能菜单选 `fundev`，再说“帮我做一个陶艺课预约系统”。启用插件后也可以输入 `/fundev 帮我做一个陶艺课预约系统` |
| Claude Code | `/fundev 帮我做一个陶艺课预约系统` |
| Codex 桌面端 | 输入 `/`，选 `fundev`，再描述需求 |
| Codex CLI | `$fundev 帮我做一个陶艺课预约系统` |
| WorkBuddy | `fundev: 帮我做一个陶艺课预约系统` |
| ZCode | `/skill fundev 帮我做一个陶艺课预约系统` |

新项目可以从一句话开始。改已有项目时，AI 会先查看现有代码，和你确认要改哪里、哪些行为要保留。

没找到你用的工具？[查看完整列表](https://github.com/mixyoung/fundev/blob/main/docs/HOST_MATRIX.md)。能运行 Fundev 的编程工具统称为“宿主”。列表收录了 **41 个宿主**，包括 17 个 CLI、15 个 IDE 和 9 个桌面助手。

### 在 DeepSeek Harness 里启用插件

DeepSeek Harness（DSH）在 Fundev 的接入和运行两项评级中都是 **Certified**（已认证）。如果你只想用技能菜单，可以跳过这一步。需要原生命令、进度查询和文件写入检查时，请启用 `fundev-dsh` 插件。

1. 打开一次 DSH，然后完全退出。
2. 在项目根目录运行 `fundev install --host dsh --enable-dsh-plugin`。
3. 重新打开 DSH，在项目里新建对话，让 AI 调用 `fundev_status` 检查安装情况。

如果想手动添加插件，运行 `fundev install --host dsh --with-dsh-plugin`，在 DSH 的「插件 → 添加插件」中选择终端显示的目录，启用后重启。插件和 Fundev 的版本要一致。[查看安装截图](https://github.com/mixyoung/fundev/blob/main/docs/DSH_PLUGIN.md)

<a id="workflow"></a>

## 陶艺课预约系统，怎样才算做好了？

你可以直接把这段话发给 AI。

> 每节课限 12 人。满员后还能排队，有人取消时，排在最前面的人自动补上。老师要能看到报名名单和候补顺序。第一版先不收款。

做带界面的软件时，标准流程有两次关键确认。**第一次看方案**，决定业务规则。**第二次试界面**，看看学员和老师能不能用明白。哪儿不合适，直接说要怎么改，改完再确认。

| 阶段 | 这一步要解决什么问题 |
| --- | --- |
| 01 需求研究 | 别的教室怎么安排候补？同一个人能重复报名吗？ |
| 02 核心文档 | AI 写清楚要做哪些功能、数据怎么存、页面怎么用。 |
| **03 核心文档确认** | 你决定有人取消时自动递补，老师不用逐个打电话确认。 |
| 04 开发规格与任务拆解 | 把名额、排队、取消分别列成任务，写清每项怎么验收。 |
| 05 前端实现与运行验证 | AI 把页面跑起来，你能在手机上试着报名和排队。 |
| **06 预览确认** | 如果候补也显示“报名成功”，就让 AI 改成“候补第 1 位”，你再试一次。 |
| 07 后端实现与联调 | 报名后刷新页面，学员看到的状态要和老师手里的名单一致。 |
| 08 质量验证 | 让两个人同时抢最后一个名额，再试试连续两次取消同一笔预约。 |
| 09 交付与发布 | 核对测试结果、版本和使用说明。什么时候上线，由你决定。 |

**怎么判断做对了？** 让 AI 用已有 11 人报名的课程做测试。两人同时报名后，正式名单应有 12 人，候补名单应有 1 人。取消一笔有效预约，候补学员应当补上。再提交一次相同的取消请求，两份名单都不应再变。你可以让 AI 把每一步的名单列出来给你看。

在 Fundev 管理的流程里，缺少必要确认时，下一步会暂停。能否在 AI 改文件之前拦住它，还取决于编程工具、版本和已启用的插件。没有界面的项目可以按实际情况跳过前端和预览步骤。

参加比赛时，可以选 **JAM 冲刺模式**（`fundev-jam`）。它把流程缩为八步，保留方案确认，前后端一起开发，留出时间准备演示和检查成品。中间不再单独等你确认界面。[查看完整流程](https://github.com/mixyoung/fundev/blob/main/docs/WORKFLOW_GUIDE.md)

<details>
<summary>各阶段会用到哪些专业知识？</summary>

下表列出了各个角色参与的步骤，英文标识和项目记录里的名称一致。同一个模型换个角色检查自己的工作，仍然属于自检。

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

## 做到一半，怎么接着做？

重新打开同一个项目，对 AI 说“继续上次的工作。先说说已经做了什么，接下来有哪些事要我决定？”

也可以在项目根目录运行 `fundev web`，打开本地控制台。

| 想查什么 | 去哪里看 |
| --- | --- |
| 上次停在哪一步 | `.fundev/SESSION_BRIEF.md`，程序读取的进度在 `.fundev/workflow-state.json` |
| 当时怎么定的方案 | `output/` 下的需求、架构和界面设计文档 |
| 哪些任务还没完成 | `.fundev/changes/` 下对应任务的 `tasks.md` |
| 哪些功能测过了 | `output/` 下的运行记录和测试报告。确认线上情况时，还要看部署记录。 |

## 常见问题

**我不会写代码，怎么验收？** 说一个真实场景，告诉 AI 你希望看到什么结果，让它演示给你看。比如“取消一笔预约，给我看取消前后的两份名单”。

**中途想改需求怎么办？** 直接说新规则。比如“开课前两小时内不再自动递补”。让 AI 先说明哪些页面和测试会受影响，再更新方案、请你确认，最后重跑相关测试。

**DSH 插件已启用，为什么还不能改文件？** 新对话可以先读文件、查进度。用 `/fundev` 或 `/fundev-jam` 加上需求开始任务后，插件才会按当前阶段允许的范围放行。`fundev_status` 只查状态。

**怎么升级？** 从 PyPI 安装的用户可以运行 `uv tool upgrade fundev`。使用 GitHub 发布包时，先看 `fundev update --help`。[更新与恢复](https://github.com/mixyoung/fundev/blob/main/docs/FORK_UPDATES.md) · [版本和校验文件](https://github.com/mixyoung/fundev/releases) · [各工具使用指南](https://github.com/mixyoung/fundev/blob/main/docs/HOST_USAGE_GUIDE.md)

## 社区与贡献

[文档中心](https://mixyoung.github.io/fundev/docs/) · [专属福利](https://mixyoung.github.io/fundev/benefits/) · [项目结构与技术资料](https://github.com/mixyoung/fundev/blob/main/docs/README.md) · [提交问题](https://github.com/mixyoung/fundev/issues) · [贡献指南](https://github.com/mixyoung/fundev/blob/main/CONTRIBUTING.md) · [项目演进与贡献准则](https://github.com/mixyoung/fundev/blob/main/docs/CONTRIBUTION_POLICY.md) · [更新日志](https://mixyoung.github.io/fundev/changelog/)

<img src="https://raw.githubusercontent.com/mixyoung/fundev/main/docs/assets/fundev-community-qr.jpg" width="360" alt="Fundev 微信与飞书交流社群">

[MIT 许可证](https://github.com/mixyoung/fundev/blob/main/LICENSE)
