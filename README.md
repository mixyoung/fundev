# Super Dev

<div align="center">

<img src="docs/assets/super-dev-logo.png" alt="Super Dev - AI PIPELINE ORCHESTRATOR" width="100%">

### 面向商业级交付的宿主教练系统 · 知识驱动治理

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/downloads/)
[![Type Checks](https://img.shields.io/badge/type%20checks-mypy-success)](https://mypy-lang.org/)
[![Lint](https://img.shields.io/badge/lint-ruff-success)](https://docs.astral.sh/ruff/)
[![CI / Actions](https://img.shields.io/badge/Actions-CI%20%26%20Watcher-brightgreen)](https://github.com/mixyoung/super-dev/actions)

[English](README_EN.md) | 简体中文

</div>

## 简介与版本

Super Dev 在 Claude Code、Codex、OpenCode 等宿主内提供研发流程治理：宿主负责模型与执行，Super Dev 负责文档、阶段门禁、质量验证和交付证据。

当前版本：`2.7.1`，已于 2026-12-06 通过 GitHub Release 发布。

- [2.7.1 发布说明](docs/releases/2.7.1.md)
- [GitHub Release：v2.7.1](https://github.com/mixyoung/super-dev/releases/tag/v2.7.1)
- [流水线与巡检动态](https://github.com/mixyoung/super-dev/actions)
- 参与本仓库开发前，请阅读 [贡献指南](CONTRIBUTING.md) 与 [项目演进与贡献准则](docs/CONTRIBUTION_POLICY.md)；这些规则不改变普通用户的使用方式。

## 项目介绍

Super Dev 不是另一套命令集合或脚手架壳，也不是独立的模型服务。它把宿主已有的推理、搜索和编码能力组织成稳定、清晰、可审计的商业软件交付流程。

- **宿主负责执行**：模型调用、联网研究、代码生成、终端命令和文件修改。
- **Super Dev 负责治理**：PRD、架构和 UI/UX 图纸，流程与确认门，设计约束，质量门禁，审计产物与交付标准。

它重点解决“宿主会写代码，但交付过程不稳定”的问题：

- 把需求沉淀为可落地、可追踪的文档、Spec、任务和交付清单。
- 用固定阶段与确认门组织开发，支持中断恢复、已有项目迭代和正式返工。
- 将安全、UI、测试与发布检查前置到过程，而不是只在收尾时补救。
- 让 26 个 CLI、IDE 和桌面宿主共享同一套项目优先的接入与交付标准。

## 核心功能

### 1. 可恢复的流水线与确认门

- 新项目：`research -> docs -> docs_confirm -> spec -> frontend -> preview_confirm -> backend -> quality -> delivery`。
- 已有项目：先完成 `baseline -> baseline_confirm`，再进入差量研究、三文档与后续阶段。
- 三文档和前端预览都有明确确认门；文档、预览、UI 改版、架构返工和质量整改留在同一状态机中。
- `new / evolve / variant / patch / resume` 覆盖新建、迭代、派生、修复与恢复；`.super-dev/SESSION_BRIEF.md` 和工作流状态保存恢复依据。
- SEEAI 比赛模式保留研究、三文档、文档确认和 Spec，随后进入前后端一体化冲刺，不另设预览确认门。

### 2. 三文档、Spec 与专家协作

| 产物 | 主要内容 |
| --- | --- |
| PRD | 用户画像、功能矩阵、验收标准、竞品研究与商业规则 |
| Architecture | 系统架构、数据模型、接口契约、安全策略与部署方案 |
| UIUX | 设计 Token、页面骨架、组件清单、交互状态与响应式策略 |
| Spec / tasks | 已确认文档对应的实施范围、任务和验证要求 |

11 个领域专家覆盖产品、项目、架构、UI、UX、安全、开发、数据库、质量、运维和根因分析。每个专家都有适用条件、输入输出、权限边界、证据和交接合同，并按阶段获得知识与规则；同一模型切换角色仍属于自检，不冒充独立评审。

<details>
<summary>查看 11 位专家与阶段注入表</summary>

| 专家 | 角色 | 注入阶段 |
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

缺陷修复使用轻量补丁路径，仍记录现象、复现条件、影响范围和回归风险；分析阶段默认排除 `.venv`、`site-packages`、`node_modules` 等非项目源码目录。

### 3. 知识驱动治理

- 从项目 `knowledge/` 检索与当前需求相关的架构、安全、设计、测试、运维等本地知识。
- 通过 L1 索引、L2 文件内容和 L3 段落引用渐进加载，并控制 Token 预算。
- 命中的标准、场景包和检查清单进入三文档、Spec 与实现阶段；已有知识包缓存可直接继承。
- 支持把宿主联网研究与本地知识结合；知识使用跟踪为后续权重优化提供依据。

### 4. UI 设计契约与运行验证

- 119 套配色、39 个组件库、17 套字体预设，覆盖 11 个前端技术栈和 10 个行业方向。
- 冻结色阶、排版、间距、阴影、动效、组件状态和页面骨架，并覆盖暗色、响应式与无障碍要求。
- `output/*-uiux.md`、`output/*-ui-contract.json` 和 `output/frontend/design-tokens.css` 形成同一份 UI 契约。
- UI review、前端运行验证、质量门禁、交付证据包和发布就绪检查共同核对契约是否真正落到源码与运行结果。

### 5. 质量门禁与可审计交付

- YAML 声明式规则、`default / balanced / enterprise` 策略、Spec 质量与 Spec-Code 一致性检查。
- 覆盖无障碍、性能预算、安全与架构红队审查，并给出按优先级排序的修复建议。
- `product-audit` 区分“流水线走完”和“范围真正完成”，把范围缺口交给质量整改与发布判断。
- `proof-pack`、交付清单、追溯矩阵、前端运行证据和 `release readiness` 组成可复查的交付闭环。

### 6. 宿主接入与维护边界

- 统一接入 12 个 CLI、9 个 IDE 和 5 个桌面助手，默认先写项目级接入面，用户级或全局面需显式选择。
- 安装器与诊断报告提供宿主推荐、首句、重启要求、准备度和修复指引；支持 dry-run、稳定宿主筛选及自定义路径。
- 已接入不等于已验证，真实宿主首句和运行证据才是验收依据。
- `doctor / review / quality / release / spec / task` 等保留为维护面，不作为普通用户的日常开发入口。

## 5 分钟上手

先完成下方安装，然后在目标项目根目录启动接入：

```bash
cd /path/to/your/project
super-dev
```

1. 在安装器中选择目标宿主，默认写入项目级接入面；只有明确需要跨项目复用时才增加用户级或全局面。
2. 打开 `output/maintenance/host-onboard-smoke-*.md`，复制“标准流第一句”或“比赛流第一句”，并查看接入后先验、框架焦点和官方工作流检查。
3. 回到宿主触发首句。常见入口如下，实际以生成的 smoke guide 为准：

```text
/super-dev your requirement
super-dev: your requirement
/super-dev-seeai your competition brief
```

4. 确认首次回复进入 `research -> 三文档 -> 等待确认`。已有项目应先完成基线确认，恢复工作时直接在宿主里说“继续当前流程”。

终端主要负责接入、升级、Dashboard 和卸载；真正的需求、文档、确认、编码与交付都回到宿主。清理前可先运行 `super-dev uninstall --dry-run` 查看范围。

## 安装

本项目仅通过 GitHub Release 发布，未发布到 PyPI。推荐用 `uv` 安装已校验的 Release wheel。

### 首次安装

要求 Python 3.10+，并已安装 `uv`：

```bash
uv tool install --force --from "https://github.com/mixyoung/super-dev/releases/download/v2.7.1/super_dev-2.7.1-py3-none-any.whl" super-dev
super-dev --version
```

版本应显示 `2.7.1`。随后按“5 分钟上手”完成项目接入；Windows、macOS 和 Linux 使用同一个 `super-dev` 入口。仓库内的 `install.sh` 只是 macOS/Linux 便捷入口。

### 从 2.4.0 升级

1. **直接安装 2.7.1**：重复上方首次安装命令即可，无需逐版本升级。公开入口统一为 `super-dev`，旧的 `super-dev-core` 别名已移除。
2. **重开终端并核对版本**：关闭旧终端，打开新终端后运行以下命令，结果应为 `2.7.1`。

   ```bash
   super-dev --version
   ```

3. **刷新每个老项目**：进入项目目录后运行以下命令。默认只刷新当前项目中已存在且仍与旧模板一致的托管文本，不修改工作流状态或自定义内容。

   ```bash
   cd /path/to/your/project
   super-dev update
   ```

4. **按需刷新用户级接入面**：只有以前安装过用户级内容且本次也要更新时，才显式运行以下命令。它不会安装新宿主；新增宿主请重新运行 `super-dev`。

   ```bash
   super-dev update --include-user
   ```

2.5.1 / 2.6.0 用户也可先运行 `super-dev update --check`，再运行 `super-dev update`；2.5.0 或更早版本同样直接安装 `v2.7.1`。源码或 editable 安装不会被更新器猜测归属或自动改装。

### 依赖边界与可选初始化

`uv` 会安装 Super Dev 自己的 Python 依赖，包括 `rich`、`pyyaml`、`ddgs`、`requests`、`beautifulsoup4`、`fastapi` 和 `uvicorn`。

它不会替用户安装宿主软件、Node.js、Docker、数据库或项目业务依赖，也不会准备宿主账号登录、联网权限和浏览器能力。

如需在接入前显式初始化项目契约：

```bash
super-dev bootstrap --name my-project --platform web --frontend next --backend node
```

这会生成 `.super-dev/WORKFLOW.md` 和 `output/*-bootstrap.md`，固定初始化规范、触发方式和阶段顺序。

完整安装、固定版本与源码开发方式见 [安装方式](docs/INSTALL_OPTIONS.md)；更新范围、备份与恢复见 [更新边界与恢复](docs/FORK_UPDATES.md)。

## 本地 Web 可视化控制台（Dashboard）

在项目根目录运行：

```bash
super-dev web
```

默认访问 `http://127.0.0.1:7890`；端口被占用时会自动递增探测。服务在当前终端前台运行，使用期间需保持终端开启，按 `Ctrl+C` 或关闭窗口会停止服务。

```bash
# Use explicit command-line options
super-dev web --host 127.0.0.1 --port 8080

# Or set the port for this command
SUPER_DEV_API_PORT=8080 super-dev web
```

Dashboard 集中展示：

1. 当前流水线阶段，以及文档确认门和前端预览确认门的等待、阻断与通过状态。
2. 11 位专家的审查结果、质量门禁、测试完整性和架构一致性检查。
3. 需求到代码与测试的追溯矩阵，以及交付证据包中的真实运行与测试证据。

## 系统如何工作

1. 用户在项目目录运行 `super-dev`，安装引导把规则、Skill 和适用的命令映射写入目标宿主。
2. 用户通过宿主支持的 `/super-dev`、`super-dev:` 或对应 Skill 入口提出需求。
3. 宿主进入 Super Dev 流程，读取相关知识，由 11 个专家按阶段约束产物。
4. 宿主负责研究、推理、编码和实际执行；Super Dev Core 负责唯一的生命周期状态、确认门与恢复边界。
5. 文档得到确认后才生成 Spec 和任务；前端经过运行验证与预览确认后，再进入后端、测试和交付。
6. 项目状态与证据落在 `.super-dev/` 和 `output/`，质量报告和交付产物可通过本地 CLI 生成或刷新。

## 架构概览

Super Dev 由五个职责面协同：宿主接入、合同与编排核心、知识与专家注入、生成与实现指导、验证与交付审计。每张静态图都保留 Archify JSON 图源和可交互 HTML。

### 系统高阶流转架构

展示用户、宿主工具、编排引擎与最终产物之间的关系。

[交互原图](https://github.com/mixyoung/super-dev/blob/main/docs/assets/architecture/system-overview.html) · [Archify 图源](https://github.com/mixyoung/super-dev/blob/main/docs/assets/architecture/system-overview.archify.json)

![系统高阶流转架构](docs/assets/architecture/system-overview.png)

### 标准九阶段核心工作流

展示每次宿主触发后的阶段推进、确认门与恢复路径。

[交互原图](https://github.com/mixyoung/super-dev/blob/main/docs/assets/architecture/pipeline-12-phase.html) · [Archify 图源](https://github.com/mixyoung/super-dev/blob/main/docs/assets/architecture/pipeline-12-phase.archify.json)

![标准九阶段核心工作流](docs/assets/architecture/pipeline-12-phase.png)

### 核心模块调用拓扑

展示 `super_dev` 下核心源码目录的职责边界和调用关系。

[交互原图](https://github.com/mixyoung/super-dev/blob/main/docs/assets/architecture/module-topology.html) · [Archify 图源](https://github.com/mixyoung/super-dev/blob/main/docs/assets/architecture/module-topology.archify.json)

![核心模块调用拓扑](docs/assets/architecture/module-topology.png)

## 宿主接入矩阵

当前公开矩阵为 12 个 CLI、9 个 IDE 和 5 个桌面助手，共 26 个宿主。默认采用项目优先接入；`Codex` 与 `Codex CLI`、`Claude` 与 `Claude Code` 分别作为不同宿主处理。

- **Certified**：已完成专门适配，优先推荐。
- **Compatible**：接入链路完整，仍需更多长期运行验证。
- **Experimental**：可接入试用，仍需更广泛的真实项目验证。

完整清单、逐宿主触发方式、重启要求和接入面说明不在主页重复维护：

- [统一接入宿主矩阵](docs/HOST_MATRIX.md)
- [宿主使用指南](docs/HOST_USAGE_GUIDE.md)
- [宿主接入面说明](docs/HOST_INSTALL_SURFACES.md)

## 社群

<div align="center">

<img src="docs/assets/superdev-community-qr.jpg" alt="SuperDev AI 技术交流微信群和飞书群二维码" width="420">

扫码加入 SuperDev AI 技术交流微信群或飞书群。

</div>

## 关键文档

- [文档总览](docs/README.md)
- [快速开始](docs/QUICKSTART.md)
- [安装方式](docs/INSTALL_OPTIONS.md)
- [工作流指南](docs/WORKFLOW_GUIDE.md)
- [集成指南](docs/INTEGRATION_GUIDE.md)
- [宿主使用指南](docs/HOST_USAGE_GUIDE.md)
- [宿主能力审计](docs/HOST_CAPABILITY_AUDIT.md)
- [宿主运行时验收矩阵](docs/HOST_RUNTIME_VALIDATION.md)
- [产品审查](docs/PRODUCT_AUDIT.md)
- [外部参考知识库看板](docs/references/README.md)
- [2.7.1 发布说明](docs/releases/2.7.1.md)
- [贡献指南](CONTRIBUTING.md) 与 [项目演进与贡献准则](docs/CONTRIBUTION_POLICY.md)

## License

[MIT](LICENSE)
