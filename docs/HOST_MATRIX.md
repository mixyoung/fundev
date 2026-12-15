# Fundev 统一接入宿主矩阵

> 在项目根目录运行 `fundev`，选择正在使用的 AI 编程工具。下表列出接入方式和首次使用入口。

[返回项目 README](../README.md) · [宿主使用指南](./HOST_USAGE_GUIDE.md) · [宿主接入面说明](./HOST_INSTALL_SURFACES.md)

公开目录包含 41 项。安装向导按优先展示、其他常用和实验性排列。仅对检测到的客户端预选，用户仍可调整。手动接入与历史兼容项不参与全选。

- 接入等级说明 Fundev 能为工具配置哪些功能。运行等级说明这些功能在会话中的支持程度。两项等级由 Fundev 评定，当前项目的权限、插件状态和验收结果单独记录。[等级说明](./HOST_USAGE_GUIDE.md#如何看懂两项等级)
- `Codex` 和 `Codex CLI` 是两个不同宿主，`Claude` 和 `Claude Code` 也是两个不同宿主
- 默认采用项目优先注入：先写项目级接入面，再按需补齐用户 / 全局接入面
- Grok Build 和 Grok Build TUI 对应内部标识 `cursor` 和 `cursor-cli`，沿用 `.cursor/` 配置路径。

### 首选宿主：DeepSeek Harness

DeepSeek Harness（DSH）的接入等级和运行等级均为 **Certified**。在项目会话中选择 `/fundev` 或 `/fundev-jam`，也可以用 `fundev:` 加需求。要查询进度或限制文件写入，请启用 [fundev-dsh 插件](./DSH_PLUGIN.md)。

TRAE 国内新版本在 TRAE CN 中切换 Agent 和 IDE 模式，Trae SOLOCN 只为存量版本保留。国际版 TRAE Work 继续沿用 `trae-solo`。Devin Desktop 沿用 `windsurf`。Kimi Code 桌面端和命令行共用技能。

### 优先展示

| 宿主 | 类型 | 入口 | 接入等级 | 运行等级 | 操作 |
| --- | --- | --- | --- | --- | --- |
| DeepSeek Harness（桌面版） | 桌面助手 | `/fundev` | Certified | Certified | 向导选择 `deepseek-harness` |
| Claude Code | CLI | `/fundev 需求` | Certified | Compatible | 向导选择 `claude-code` |
| Codex | 桌面助手 | `/fundev` | Certified | Compatible | 向导选择 `codex` |
| Codex CLI | CLI | `$fundev` | Certified | Compatible | 向导选择 `codex-cli` |
| GitHub Copilot（VS Code） | IDE | `/fundev 需求` | Compatible | Experimental | 向导选择 `vscode-copilot` |
| Grok Build（原 Cursor） | IDE | `/fundev 需求` | Compatible | Experimental | 向导选择 `cursor` |
| OpenCode | CLI | `/fundev 需求` | Compatible | Experimental | 向导选择 `opencode` |
| Antigravity | IDE | `/fundev 需求` | Compatible | Compatible | 向导选择 `antigravity` |
| TRAE CN | IDE | `fundev: 需求` | Compatible | Compatible | 向导选择 `trae-cn` |
| Qoder CN | IDE | `/fundev 需求` | Experimental | Experimental | 向导选择 `qoder-cn` |
| WorkBuddy | 桌面助手 | `fundev: 需求` | Compatible | Compatible | 向导选择 `workbuddy` |
| ZCode | 桌面助手 | `/skill fundev` | Compatible | Compatible | 向导选择 `zcode` |

### 其他常用

| 宿主 | 类型 | 入口 | 接入等级 | 运行等级 | 操作 |
| --- | --- | --- | --- | --- | --- |
| Kimi Code | CLI | `/skill:fundev 需求` | Compatible | Compatible | 向导选择 `kimi-code` |
| Qwen Code | CLI | `/fundev 需求` | Compatible | Experimental | 向导选择 `qwen-code` |
| CodeBuddy | IDE | `/fundev 需求` | Compatible | Compatible | 向导选择 `codebuddy` |
| Kiro | IDE | `/fundev 需求` | Compatible | Experimental | 向导选择 `kiro` |
| Antigravity CLI | CLI | `/fundev 需求` | Experimental | Experimental | 向导选择 `antigravity-cli` |
| Copilot CLI | CLI | `fundev: 需求` | Compatible | Experimental | 向导选择 `copilot-cli` |
| Devin Desktop | IDE | `/fundev 需求` | Compatible | Experimental | 向导选择 `windsurf` |
| Droid CLI | CLI | `/fundev 需求` | Compatible | Compatible | 向导选择 `droid-cli` |
| Grok Build TUI | CLI | `fundev: 需求` | Compatible | Experimental | 向导选择 `cursor-cli` |
| Trae | IDE | `fundev: 需求` | Compatible | Experimental | 向导选择 `trae` |
| JetBrains AI | IDE | `fundev: 需求` | Experimental | Experimental | 向导选择 `jetbrains-ai` |
| Kimi Code Desktop | 桌面助手 | `fundev: 需求` | Experimental | Experimental | 向导选择 `kimi-desktop` |
| CodeBuddyCN | IDE | `/fundev 需求` | Compatible | Compatible | 向导选择 `codebuddy-cn` |
| CodeBuddy CLI | CLI | `/fundev 需求` | Compatible | Experimental | 向导选择 `codebuddy-cli` |
| Kiro CLI | CLI | `/fundev 需求` | Compatible | Experimental | 向导选择 `kiro-cli` |
| Qoder | IDE | `/fundev 需求` | Compatible | Experimental | 向导选择 `qoder` |
| Qoder CLI | CLI | `/fundev 需求` | Compatible | Experimental | 向导选择 `qoder-cli` |
| TRAE Work | 桌面助手 | `/fundev 需求` | Compatible | Compatible | 向导选择 `trae-solo` |
| Junie CLI | CLI | `/fundev 需求` | Experimental | Experimental | 向导选择 `junie` |

### 实验性

| 宿主 | 类型 | 入口 | 接入等级 | 运行等级 | 操作 |
| --- | --- | --- | --- | --- | --- |
| MiniMax Code | CLI | `fundev: 需求` | Experimental | Experimental | 向导选择 `minimax-code` |
| Pi | CLI | `/skill:fundev 需求` | Experimental | Experimental | 向导选择 `pi` |
| Warp | CLI | `fundev: 需求` | Experimental | Experimental | 向导选择 `warp` |
| GitHub Copilot App | 桌面助手 | `fundev: 需求` | Experimental | Experimental | 向导选择 `copilot-app` |
| Cline | IDE | `fundev: 需求` | Experimental | Experimental | 向导选择 `cline` |
| Kilo Code | IDE | `fundev: 需求` | Experimental | Experimental | 向导选择 `kilo-code` |

### 手动接入

| 宿主 | 类型 | 入口 | 接入等级 | 运行等级 | 操作 |
| --- | --- | --- | --- | --- | --- |
| Claude | 桌面助手 | `fundev: 需求` | Compatible | Compatible | `fundev install --host claude` 查看指南 |

### 历史兼容

| 宿主 | 类型 | 入口 | 接入等级 | 运行等级 | 操作 |
| --- | --- | --- | --- | --- | --- |
| Gemini CLI | CLI | `/fundev 需求` | Compatible | Experimental | `fundev install --host gemini-cli` |
| Trae SOLOCN | 桌面助手 | `fundev: 需求` | Compatible | Compatible | `fundev install --host trae-solocn` |
| Roo Code | IDE | `fundev: 需求` | Experimental | Experimental | 官方服务已停止，仅供存量项目兼容 |

### 原生技能接入与验证

| 工具 | 项目目录 | 用户目录 | 会话核验 |
| --- | --- | --- | --- |
| [Qoder CN](https://docs.qoder.cn/user-guide/skills) | `.qoder/skills` | `~/.qoder-cn/skills` | 在 Qoder CN 的技能与指令中检查项目与用户来源，输入 /fundev。 |
| [Kimi Code Desktop](https://www.kimi.com/code/docs/kimi-code-desktop/settings-and-extensions.html) | `.kimi-code/skills` | `~/.kimi-code/skills` | 在 Kimi Code 桌面会话中从技能列表选择 fundev 或 fundev-jam。 |
| [JetBrains AI](https://www.jetbrains.com/help/ai-assistant/agent-skills.html) | `.agents/skills` | `~/.agents/skills` | 在 AI Assistant 的 Skills 设置中选择并启用对应的本地技能目录，再核对当前智能体。 |
| [Junie CLI](https://junie.jetbrains.com/docs/agent-skills.html) | `.junie/skills` | `~/.junie/skills` | 在可信项目中启动 Junie CLI，检查 /fundev 和 /fundev-jam。 |
| [MiniMax Code](https://github.com/MiniMax-AI/minimax-code) | `.minimax/skills` | `~/.minimax/skills` | 在 mcode 中运行 /skills fundev，核对技能来源与启用状态。 |
| [Pi](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/skills.md) | `.pi/skills` | `~/.pi/agent/skills` | 先核对 Pi 项目信任状态，再用 /reload 加载并检查 /skill:fundev。 |
| [Warp](https://docs.warp.dev/agents/capabilities/skills/) | `.warp/skills` | `~/.warp/skills` | 在 Warp Agent 的 /skills 菜单核对当前项目下的 fundev 与 fundev-jam。 |
| [GitHub Copilot App](https://docs.github.com/en/copilot/how-tos/github-copilot-app/customize-github-copilot-app) | `.github/skills` | `~/.copilot/skills` | 在 Copilot App 的 Customize → Skills 中核对当前项目与个人技能。 |

---

### 每个宿主如何使用

#### 1. Claude Code

安装：
```bash
fundev
```

触发位置：
在项目目录启动 Claude Code 当前会话后，直接在同一会话里触发。

触发命令：
```text
/fundev 你的需求
```
冲刺模式：
```text
/fundev-jam 比赛需求
```

自然语言回退：
```text
fundev: 你的需求
```

接入后是否需要重启：否

补充说明：
1. 推荐作为首选 CLI 宿主。
2. 维护者如需核对接入面，可执行 `fundev doctor --host claude-code`，确认项目根 `CLAUDE.md`、项目级 `.claude/CLAUDE.md`、可选 `.claude/settings*.json`、项目/用户级 skills 与 agents 一起生效。
3. Claude Code 当前按官方 `CLAUDE.md + settings + project/user skills + subagents` 模型对齐；`.claude/commands/` 仅作为兼容增强面保留，不再当主协议面。
4. 如需增强层，Fundev 还会补齐 `.claude-plugin/marketplace.json` 与 `plugins/fundev-claude/.claude-plugin/plugin.json`。

#### 2. Codex

安装：
```bash
fundev
```

触发位置：
在项目目录完成接入后，重启 `codex`，然后在新的 Codex 会话里触发。

触发命令：
```text
Codex App/Desktop: 在 `/` 列表里选择 fundev
Codex CLI: $fundev
回退入口: fundev: 你的需求
```

接入后是否需要重启：是

补充说明：
1. Codex App/Desktop 优先从 `/` 列表里直接选择 `fundev`；这是已启用 Skill 的官方入口，不是项目级自定义 slash 文件。
2. Codex CLI 优先显式输入 `$fundev`。
3. 如果当前已经在自然语言上下文里继续流程，也可以直接输入 `fundev: 你的需求`。
4. 默认基础接入面是项目根 `AGENTS.md` 与项目级 `.agents/skills/fundev/SKILL.md`；官方用户级 Skill `~/.agents/skills/fundev/SKILL.md` 仍会安装，`CODEX_HOME/AGENTS.md`（默认 `~/.codex/AGENTS.md`）改为显式 `--with-user-surfaces` 时才写入。
5. 同时会额外生成可选的 repo plugin 增强层：`.agents/plugins/marketplace.json` + `plugins/fundev-codex/.codex-plugin/plugin.json`，让 Codex App/Desktop 在 AGENTS + Skills 之外还能看到更完整的本地 plugin 面。
6. 更新器保留旧别名和用户改动；需要迁移命名时单独复核，不在更新中自动清理。
7. 如果旧会话没加载新 Skill，重启 `codex` 再试。
8. 无论使用 `/fundev`、`$fundev` 还是 `fundev:`，都必须进入同一条 Fundev 流程；长流程里继续修改、补充、确认或恢复时，优先沿用当前入口面。

#### 3. Gemini CLI

安装：
```bash
fundev
```

触发位置：
在项目目录启动 Gemini CLI 会话后触发。

触发命令：
```text
/fundev 你的需求
```

接入后是否需要重启：否

补充说明：
1. 官方主面已经收口到 `GEMINI.md + settings + custom commands`；项目内优先检查 `GEMINI.md`、可选 `.gemini/settings.json` 和 `.gemini/commands/*.toml`。
2. `/fundev` 是 Fundev 注入后的自定义命令面，不是 Gemini CLI 自带内建命令；若命令未刷新，优先重开当前 Gemini CLI 会话。
3. `~/.gemini/skills/` 只作为兼容增强面保留，不再当默认主协议面。
4. 优先在同一会话中完成 research -> 三文档 -> 用户确认 -> Spec -> 前端运行验证 -> 后端/交付；若宿主支持联网，先让它完成同类产品研究。

#### 4. OpenCode

安装：
```bash
fundev
```

触发位置：
在项目目录启动 OpenCode 会话后触发。

触发命令：
```text
/fundev 你的需求
```

接入后是否需要重启：否

补充说明：
1. 按 CLI slash 模式使用。
2. 若你使用全局命令目录，也建议保留项目级接入文件。

#### 5. Kiro CLI

安装：
```bash
fundev
```

触发位置：
在项目目录启动 Kiro CLI 会话后触发。

触发命令：
```text
/fundev 你的需求
```

接入后是否需要重启：是

补充说明：
1. Kiro CLI 当前优先使用宿主已暴露的 `/fundev` 入口；如果当前会话只接受自然语言，再回退到 `fundev: 需求`。
2. 官方接入面是 `AGENTS.md` + `.kiro/steering/fundev.md` + `.kiro/skills/fundev/SKILL.md`；全局增强面是 `~/.kiro/steering/fundev.md` 与 `~/.kiro/skills/fundev/SKILL.md`。
3. 完成接入后建议重开 Kiro CLI，让 steering 上下文与 skills 在新会话里一起生效。

#### 6. Grok Build TUI

安装：
```bash
fundev
```

触发位置：
在项目目录启动 Grok Build TUI 当前会话后触发。

触发命令：
```text
fundev: 你的需求
```

接入后是否需要重启：否

补充说明：
1. 适合终端内连续执行研究、文档和编码。
2. 官方项目上下文面是项目根 `AGENTS.md` 与 `.cursor/rules/`；根 `CLAUDE.md` 只继续作为兼容上下文，不再当默认主协议面。
3. 若项目上下文或规则面未刷新，可重开一次 Grok Build TUI 会话；恢复已有流程时优先使用 Grok Build TUI 自身的会话连续性。

#### 7. Qoder CLI

安装：
```bash
fundev
```

触发位置：
在项目目录启动 Qoder CLI 会话后触发。

触发命令：
```text
/fundev 你的需求
```

接入后是否需要重启：否

补充说明：
1. 适合命令行流水线开发。
2. 若 slash 未生效，先确认 `AGENTS.md`、`.qoder/commands/fundev.md` 已生成，并检查 `.qoder/rules/` 目录是否存在。
3. 官方接入面已切到 `AGENTS.md` + `.qoder/rules/fundev.md` + `.qoder/commands/fundev.md` + `.qoder/skills/` / `~/.qoder/AGENTS.md` + `~/.qoder/commands/` + `~/.qoder/skills/`；`.qoder/agents/` 继续只作为增强面。

#### 8. Copilot CLI

安装：
```bash
fundev
```

触发位置：
在项目目录启动 Copilot CLI 会话后触发。

触发命令：
```text
fundev: 你的需求
```

接入后是否需要重启：否

补充说明：
1. 官方主面是 `AGENTS.md`、`.github/copilot-instructions.md`、`.github/skills/` 与 `.github/agents/`；显式启用用户级 surface 时，再确认 `~/.copilot/skills/`、`~/.copilot/agents/` 与 `COPILOT_CUSTOM_INSTRUCTIONS_DIRS` 也已被会话读取。
2. 当前使用 `fundev: 你的需求` 作为主触发方式，不走项目级 `/fundev` 自定义 slash。
3. 若维护者需要排障或补齐接入面，再用 `fundev doctor --host copilot-cli` 做确认。

#### 9. CodeBuddy CLI

安装：
```bash
fundev
```

触发位置：
在项目目录启动 CodeBuddy CLI 会话后触发。

触发命令：
```text
/fundev 你的需求
```

接入后是否需要重启：否

补充说明：
1. 在当前 CLI 会话中直接输入即可。
2. 官方主面是 `CODEBUDDY.md` + `.codebuddy/rules/` + `.codebuddy/commands/` + `.codebuddy/skills/` + `.codebuddy/agents/`，并补充 `~/.codebuddy/CODEBUDDY.md`。
3. 如果会话已提前打开，建议重新加载项目规则后再试。
4. 黑客松/比赛场景优先使用 `/fundev-jam`，让宿主按半小时节奏压缩 research、三文档、Spec 和一体化开发。

#### 10. Antigravity

安装：
```bash
fundev
```

触发位置：
打开 Antigravity 的 Agent Chat / Prompt 面板，并确保当前工作区就是目标项目。

触发命令：
```text
/fundev 你的需求
```

接入后是否需要重启：是

补充说明：
1. Antigravity 当前按 `GEMINI.md + custom commands` 模式接入，`.agent/workflows` 继续作为推荐增强面。
2. 接入会写入项目级 `GEMINI.md`、`.gemini/commands/fundev.toml`、`.agent/workflows/fundev.md`。
3. 默认只写项目级 `GEMINI.md` 与项目内命令面；用户级 `~/.gemini/GEMINI.md` 与 `~/.gemini/commands/` 仅在显式 `--with-user-surfaces` 时写入，`~/.gemini/skills/` 继续只作为兼容增强层。
4. 完成接入后请重开 Antigravity 或至少新开一个 Agent Chat，再输入 `/fundev 你的需求`。

#### 11. Grok Build

安装：
```bash
fundev
```

触发位置：
打开 Grok Build 的 Agent Chat，并确保当前工作区就是目标项目。

触发命令：
```text
/fundev 你的需求
```
冲刺模式：
```text
/fundev-jam 比赛需求
```

接入后是否需要重启：否

补充说明：
1. 建议固定在同一个 Agent Chat 会话里完成整条流水线。
2. 如果项目规则没加载，先重新打开工作区或重新发起聊天。

#### 12. Devin Desktop

安装：
```bash
fundev
```

触发位置：
打开 Devin Desktop 的 Agent Chat / Workflow 入口，在项目上下文内触发。

触发命令：
```text
/fundev 你的需求
```

接入后是否需要重启：否

补充说明：
1. 当前按 `AGENTS.md + rules + workflow + skills` 模式适配。
2. 更适合在同一个 Workflow 里连续完成研究、文档、Spec 和编码。
3. 官方文档公开 `AGENTS.md`、`.windsurf/workflows/` 与 `.windsurf/skills/`；仓库继续把 `.windsurf/rules/` 保留为项目约束面。

#### 13. Kiro

安装：
```bash
fundev
```

触发位置：
打开 Kiro IDE 的 Agent Chat / AI 面板，在项目上下文内触发。

触发命令：
```text
/fundev 你的需求
```

接入后是否需要重启：是

补充说明：
1. Kiro IDE 当前优先使用宿主已暴露的 `/fundev` 入口；如果当前会话只接受自然语言，再回退到 `fundev: 你的需求`。
2. 接入会写入项目级 `AGENTS.md`、`.kiro/steering/fundev.md`、`.kiro/skills/fundev/SKILL.md`，并补充全局 `~/.kiro/steering/fundev.md` 与 `~/.kiro/skills/fundev/SKILL.md`；旧 `~/.kiro/steering/AGENTS.md` 仍作为兼容面保留。
3. 如果 steering 或 skills 未加载，先重开项目窗口或新开一个 Agent Chat。

#### 14. Qoder

安装：
```bash
fundev
```

触发位置：
打开 Qoder IDE 的 Agent Chat，在当前项目内触发。

触发命令：
```text
/fundev 你的需求
```

接入后是否需要重启：否

补充说明：
1. Qoder IDE 当前优先使用项目级 `AGENTS.md + commands + rules + skills` 模式，直接在 Agent Chat 输入 `/fundev 你的需求`。
2. 若新增命令未出现，先确认 `AGENTS.md`、`.qoder/commands/fundev.md` 已生成，并检查 `.qoder/rules/fundev.md` 是否存在，再重新打开项目或新开一个 Agent Chat。
3. 官方接入面已切到 `AGENTS.md` + `.qoder/rules/fundev.md` + `.qoder/commands/fundev.md` + `.qoder/skills/` / `~/.qoder/AGENTS.md` + `~/.qoder/commands/` + `~/.qoder/skills/`；`.qoder/agents/` 继续只作为增强面。

#### 15. Trae IDE

安装：
```bash
fundev
```

触发位置：
打开 Trae IDE 的 Agent Chat，在当前项目上下文内直接触发。

触发命令：
```text
fundev: 你的需求
```

接入后是否需要重启：否

补充说明：
1. Trae 当前使用 `fundev: 你的需求` 作为主触发方式。
2. 默认只写项目级 `.trae/project_rules.md`、`.trae/rules.md`；用户级 `~/.trae/user_rules.md`、`~/.trae/rules.md` 改成显式 `--with-user-surfaces` 才写入；如果检测到兼容技能目录，也会增强安装 `~/.trae/skills/fundev/SKILL.md`。
3. 完成接入后建议重开 Trae 或至少新开一个 Agent Chat，使规则生效；如果兼容 Skill 已安装，也会一起生效。
4. 随后按 `output/*` 与 `.fundev/changes/*/tasks.md` 推进开发。

#### 16. CodeBuddy

安装：
```bash
fundev
```

触发位置：
打开 CodeBuddy 的 Agent Chat，在项目上下文内触发。

触发命令：
```text
/fundev 你的需求
```

接入后是否需要重启：否

补充说明：
1. 建议在项目级 Agent Chat 中使用，不要脱离项目上下文。
2. 先让宿主完成 research，再继续文档和编码。
3. 当前按 `CODEBUDDY.md` + `.codebuddy/rules/fundev/RULE.mdc` + `.codebuddy/commands/` + `.codebuddy/agents/` + `.codebuddy/skills/` 接入。
4. 比赛场景建议固定在同一个 Agent Chat，会比频繁切换子会话更稳。

#### 17. Copilot (VS Code)

安装：
```bash
fundev install --host vscode-copilot
```

触发位置：
打开 VS Code 的 Copilot Chat 面板，在项目上下文内触发。

触发命令：
```text
fundev: 你的需求
```

接入后是否需要重启：否

补充说明：
1. 当前使用 `fundev: 你的需求` 作为主触发方式，通过项目规则文件驱动流程。
2. 若维护者需要排障或核对接入面，再用 `fundev doctor --host vscode-copilot` 做确认。
3. 在同一个 Copilot Chat 会话里完成整条流水线效果最佳。

#### 18. Roo Code

安装：
```bash
fundev install --host roo-code
```

触发位置：
打开 Roo Code 的 Agent Chat / AI 面板，在项目上下文内触发。

触发命令：
```text
fundev: 你的需求
```

接入后是否需要重启：否

补充说明：
1. 当前使用 `fundev: 你的需求` 作为主触发方式。
2. 默认写入项目级规则文件；若宿主提供官方用户级 Skill 目录，会同步增强安装 Skill，如需用户级协议/命令面再显式启用 `--with-user-surfaces`。
3. 若维护者需要排障或核对接入面，再用 `fundev doctor --host roo-code` 做确认。

#### 19. Kilo Code

安装：
```bash
fundev install --host kilo-code
```

触发位置：
打开 Kilo Code 的 Agent Chat / AI 面板，在项目上下文内触发。

触发命令：
```text
fundev: 你的需求
```

接入后是否需要重启：否

补充说明：
1. 当前使用 `fundev: 你的需求` 作为主触发方式。
2. 默认写入项目级规则文件；若宿主提供官方用户级 Skill 目录，会同步增强安装 Skill，如需用户级协议/命令面再显式启用 `--with-user-surfaces`。
3. 如果规则未加载，先重开项目窗口或新开一个 Agent Chat。

#### 20. Cline

安装：
```bash
fundev install --host cline
```

触发位置：
打开 Cline 的 Agent Chat 面板，在项目上下文内触发。

触发命令：
```text
fundev: 你的需求
```

接入后是否需要重启：否

补充说明：
1. 当前使用 `fundev: 你的需求` 作为主触发方式。
2. 接入会写入项目级 `.clinerules/` 目录下的规则文件。
3. 若维护者需要排障或核对接入面，再用 `fundev doctor --host cline` 做确认。
4. 在同一个 Agent Chat 会话里完成整条流水线效果最佳。

#### 21. Droid CLI

Droid CLI 走 Factory 官方宿主模型，无需额外插件包。核心接入面是：

- 项目根 `AGENTS.md`
- `.factory/rules/fundev.md`
- `.factory/skills/fundev/SKILL.md`
- `.factory/skills/fundev-jam/SKILL.md`
- 兼容增强面：`.factory/commands/fundev.md`、`.factory/commands/fundev-jam.md`
- 用户级 `~/.factory/AGENTS.md` / `~/.factory/commands/` / `~/.factory/skills/`（默认不写；仅在显式 `--with-user-surfaces` 时补齐）

安装：
```bash
fundev
```

在安装器里选择 `Droid CLI` 后，回到当前项目的 Droid 会话触发。

触发命令：
```text
/fundev 你的需求
```
回退入口：
```text
fundev: 你的需求
```
冲刺模式：
```text
/fundev-jam 比赛需求
```
需要 headless 续跑时：
```bash
droid exec --session-id <id> "continue with next steps"
```

补充说明：
1. Droid CLI 需要在目标项目目录里启动，让当前 session 先读取项目根 `AGENTS.md`。
2. `.factory/rules/` 与 `.factory/skills/` 是主协议面；`.factory/commands/` 继续作为兼容增强面承担 slash 触发补充，不再需要额外插件。
3. 比赛场景优先使用 `/fundev-jam`；如果 slash 面板刷新慢，再回退到 `fundev-jam:`。
4. 恢复已有流程时优先保持同一 Droid session，不要重新开题。

