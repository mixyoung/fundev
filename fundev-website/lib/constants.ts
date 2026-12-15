/**
 * 开发：Excellent（11964948@qq.com）
 * 功能：全局静态数据常量
 * 作用：宿主列表、站点统计与演示数据
 * 创建时间：2026-03-08
 * 最后修改：2026-03-08
 */

import type { SiteLocale } from './site-locale';

export const RELEASE_TAG = 'v4.3.0';
export const CONTACT_EMAIL = 'mixyoung@gmail.com';
export const RELEASE_VERSION = RELEASE_TAG.slice(1);
export const INSTALL_COMMAND = `uv tool install fundev`;
export const USER_SKILLS_COMMAND = 'fundev install --user-skills-only';
export const USER_SETUP_COMMAND = 'fundev install --with-user-skills';

export const PUBLIC_BRAND_COPY = {
  zh: {
    category: 'AI 开发驾驭工具 · AI Coding Harness',
    lead: '驾驭 AI 开发，',
    emphasis: '让结果如你所愿',
    intro: 'Fundev 是一款帮助你驾驭 AI 开发的专业工具。',
    body: '将软件工程方法、研发知识和质量验证融入你熟悉的 AI 编程工具，让 AI 沿着明确的研发流程推进，让你掌握关键决策并验收最终成果。',
  },
  en: {
    category: 'AI Coding Harness',
    lead: 'Steer AI development. ',
    emphasis: 'Build what you envisioned.',
    intro: 'Fundev helps you guide AI as it builds your software.',
    body: 'Bring engineering practices, technical guidance and quality checks into the coding tools you already use. You make the key decisions and review the results.',
  },
} as const;

export function publicTagline(locale: SiteLocale): string {
  const { lead, emphasis } = PUBLIC_BRAND_COPY[locale];
  return lead + emphasis;
}

export type HostStatus = 'certified' | 'compatible' | 'experimental';
export type HostTriggerMode = 'slash' | 'text';
export type HostCategory = 'cli' | 'ide' | 'assistant';

type LocalizedHostText = Record<SiteLocale, string>;

export interface Host {
  name: string;
  category: HostCategory;
  group: keyof typeof HOST_GROUP_TITLES;
  integration: HostStatus;
  runtime: HostStatus;
  abbr: string;
  trigger: HostTriggerMode;
  firstPrompt: string;
  acceptsGoal?: boolean;
  triggerLabel?: string | LocalizedHostText;
  protocol: LocalizedHostText;
  bestFor: LocalizedHostText;
}

export const HOSTS: Host[] = [
  { name: 'DeepSeek Harness', category: 'assistant', group: 'featured', abbr: 'D', integration: 'compatible', runtime: 'compatible', trigger: 'slash', firstPrompt: '/fundev', acceptsGoal: true, triggerLabel: '/fundev · /fundev-jam',
    protocol: { zh: 'DSH 原生技能、dsh-v1 和 Core 写入门禁', en: 'DSH native skills + dsh-v1 + Core write gates' },
    bestFor: { zh: '已完成当前版本的接入适配，额外桌面能力单独复核', en: 'Adapted for the current release. Additional desktop capabilities are verified separately.' },
  },
  { name: 'Claude Code', category: 'cli', group: 'featured', abbr: 'C', integration: 'certified', runtime: 'compatible', trigger: 'slash', firstPrompt: '/fundev', acceptsGoal: true,
    protocol: { zh: 'CLAUDE.md、设置、项目和用户技能、子代理', en: 'CLAUDE.md + settings + project/user skills + subagents' },
    bestFor: { zh: '在 CLI 中从需求研究开始，完成三份核心文档', en: 'Start with research and complete the three core documents in the CLI.' },
  },
  { name: 'Codex', category: 'assistant', group: 'featured', abbr: 'C', integration: 'certified', runtime: 'compatible', trigger: 'text', firstPrompt: '/fundev', triggerLabel: { zh: '桌面端：从 / 菜单选 fundev', en: 'App/Desktop: / → fundev' },
    protocol: { zh: 'AGENTS.md、技能和已启用的桌面端技能入口', en: 'AGENTS.md + skills + enabled App/Desktop skill entry' },
    bestFor: { zh: '在 Codex 桌面端通过技能菜单使用完整流程', en: 'Use the full workflow from the skill menu in Codex App/Desktop.' },
  },
  { name: 'Codex CLI', category: 'cli', group: 'featured', abbr: 'C', integration: 'certified', runtime: 'compatible', trigger: 'text', firstPrompt: '$fundev', triggerLabel: { zh: '命令行：$fundev', en: 'CLI: $fundev' },
    protocol: { zh: 'AGENTS.md、官方技能和 $skill 命令行入口', en: 'AGENTS.md + official skills + CLI $skill entry' },
    bestFor: { zh: '在命令行显式调用 Fundev 技能', en: 'Invoke the Fundev skill explicitly from the command line.' },
  },
  { name: 'GitHub Copilot（VS Code）', category: 'ide', group: 'featured', abbr: 'C', integration: 'experimental', runtime: 'experimental', trigger: 'slash', firstPrompt: '/fundev', acceptsGoal: true,
    protocol: { zh: 'VS Code 的 Copilot 项目指令与 .github/skills', en: 'VS Code Copilot instructions and .github/skills' },
    bestFor: { zh: '先在当前工作区验证入口及文档确认。', en: 'Check activation and document approval in your workspace.' },
  },
  { name: 'Grok Build（原 Cursor）', category: 'ide', group: 'featured', abbr: 'C', integration: 'experimental', runtime: 'experimental', trigger: 'slash', firstPrompt: '/fundev', acceptsGoal: true,
    protocol: { zh: 'Agent Chat、AGENTS.md 和规则，可选用测试版命令', en: 'Agent Chat + AGENTS.md + rules (+ beta commands)' },
    bestFor: { zh: '在 Agent Chat 中迭代界面和修改实现', en: 'Iterate on interfaces and revise implementations in Agent Chat.' },
  },
  { name: 'OpenCode', category: 'cli', group: 'featured', abbr: 'O', integration: 'experimental', runtime: 'experimental', trigger: 'slash', firstPrompt: '/fundev', acceptsGoal: true,
    protocol: { zh: 'AGENTS.md、命令和技能，代理作为补充', en: 'AGENTS.md + commands + skills (+ agents enhancement)' },
    bestFor: { zh: '通过原生命令和技能接入 Fundev', en: 'Use native slash commands and skills to start Fundev.' },
  },
  { name: 'Antigravity', category: 'ide', group: 'featured', abbr: 'A', integration: 'experimental', runtime: 'compatible', trigger: 'slash', firstPrompt: '/fundev', acceptsGoal: true,
    protocol: { zh: '推荐使用 GEMINI.md 和自定义命令，工作流作为补充', en: 'recommended GEMINI.md + custom commands (+ workflows enhancement)' },
    bestFor: { zh: '在 IDE 中验证 Gemini 项目上下文', en: 'Evaluate Gemini-style project context in the IDE.' },
  },
  { name: 'TRAE CN', category: 'ide', group: 'featured', abbr: 'T', integration: 'experimental', runtime: 'compatible', trigger: 'text', firstPrompt: 'fundev:', acceptsGoal: true,
    protocol: { zh: '推荐使用中文工作区技能及 /plan 和 /spec 入口', en: 'recommended CN workspace skills + /plan /spec model' },
    bestFor: { zh: '在中文工作区使用 /plan 和 /spec 组织文本交互', en: 'Use /plan and /spec for text-based work in a Chinese workspace.' },
  },
  { name: 'Qoder CN', category: 'ide', group: 'featured', abbr: 'Q', integration: 'experimental', runtime: 'experimental', trigger: 'slash', firstPrompt: '/fundev', acceptsGoal: true,
    protocol: { zh: '项目 .qoder/skills，用户 ~/.qoder-cn/skills', en: 'Project .qoder/skills, user ~/.qoder-cn/skills' },
    bestFor: { zh: '在 Qoder CN 的技能与指令中检查项目与用户来源，输入 /fundev。', en: 'Select /fundev in Qoder CN and check its scope.' },
  },
  { name: 'WorkBuddy', category: 'assistant', group: 'featured', abbr: 'W', integration: 'experimental', runtime: 'compatible', trigger: 'text', firstPrompt: 'fundev:', acceptsGoal: true,
    protocol: { zh: '项目技能、执行前钩子和可选 MCP', en: 'Project skills, pre-tool hooks and optional MCP' },
    bestFor: { zh: '通过桌面任务工作台继续多阶段流程', en: 'Continue a multi-stage workflow from the desktop task workbench.' },
  },
  { name: 'ZCode', category: 'assistant', group: 'featured', abbr: 'Z', integration: 'experimental', runtime: 'experimental', trigger: 'text', firstPrompt: '/skill fundev', acceptsGoal: true, triggerLabel: '/skill fundev · /skill fundev-jam',
    protocol: { zh: '项目技能、需审核的工作区钩子', en: 'Project skills and workspace hooks requiring review' },
    bestFor: { zh: '审核钩子并重新加载会话后验证', en: 'Review the hooks, then verify in a new session.' },
  },
  { name: 'Kimi Code', category: 'cli', group: 'common', abbr: 'K', integration: 'compatible', runtime: 'compatible', trigger: 'text', firstPrompt: 'fundev:', acceptsGoal: true, triggerLabel: 'fundev: · /skill:fundev · /flow:fundev',
    protocol: { zh: 'AGENTS.md、/skill: 和 /flow: 入口与原生续接，技能作为补充', en: 'AGENTS.md + explicit /skill:/flow entries + native resume (+ skills enhancement)' },
    bestFor: { zh: '通过显式入口和原生续接处理中文长流程项目', en: 'Work on long-running Chinese-language projects with explicit entry points and native resume.' },
  },
  { name: 'Qwen Code', category: 'cli', group: 'common', abbr: 'Q', integration: 'compatible', runtime: 'experimental', trigger: 'slash', firstPrompt: '/fundev', acceptsGoal: true,
    protocol: { zh: 'QWEN.md、命令、技能及检查点的保存与恢复', en: 'QWEN.md + commands + skills + checkpoint/restore' },
    bestFor: { zh: '用 QWEN.md 和命令从需求研究进入实现', en: 'Use QWEN.md and commands to go from research to implementation.' },
  },
  { name: 'CodeBuddy', category: 'ide', group: 'common', abbr: 'C', integration: 'experimental', runtime: 'compatible', trigger: 'slash', firstPrompt: '/fundev', acceptsGoal: true,
    protocol: { zh: 'CODEBUDDY.md、规则、技能和工作区续接', en: 'CODEBUDDY.md + rules + skills + workspace continuity' },
    bestFor: { zh: '在同一工作区内持续迭代团队项目', en: 'Iterate on team projects in the same workspace.' },
  },
  { name: 'Kiro', category: 'ide', group: 'common', abbr: 'K', integration: 'experimental', runtime: 'experimental', trigger: 'slash', firstPrompt: '/fundev', acceptsGoal: true,
    protocol: { zh: 'AGENTS.md、引导规则、技能和代理续接', en: 'AGENTS.md + steering + skills + agent continuity' },
    bestFor: { zh: '在 Kiro IDE 中沿用引导规则和代理上下文', en: 'Preserve steering and agent context in the Kiro IDE.' },
  },
  { name: 'Antigravity CLI', category: 'cli', group: 'common', abbr: 'A', integration: 'experimental', runtime: 'experimental', trigger: 'slash', firstPrompt: '/fundev', acceptsGoal: true,
    protocol: { zh: 'agy 原生技能与项目 .agents/skills', en: 'Native agy skills in .agents/skills' },
    bestFor: { zh: '在项目终端运行 /skills reload 后检查技能', en: 'Run /skills reload in the terminal and check both skills.' },
  },
  { name: 'Copilot CLI', category: 'cli', group: 'common', abbr: 'C', integration: 'compatible', runtime: 'experimental', trigger: 'text', firstPrompt: 'fundev:', acceptsGoal: true,
    protocol: { zh: 'copilot-instructions、AGENTS.md、技能和代理', en: 'copilot-instructions + AGENTS.md + skills + agents' },
    bestFor: { zh: '以仓库指令和规则约束文本触发的流程', en: 'Use repository instructions and rules to guide a text-triggered workflow.' },
  },
  { name: 'Devin Desktop', category: 'ide', group: 'common', abbr: 'W', integration: 'experimental', runtime: 'experimental', trigger: 'slash', firstPrompt: '/fundev', acceptsGoal: true,
    protocol: { zh: 'AGENTS.md、工作流和技能', en: 'AGENTS.md + workflows + skills' },
    bestFor: { zh: '在 IDE 工作区内组织多阶段任务', en: 'Coordinate multi-stage work within an IDE workspace.' },
  },
  { name: 'Droid CLI', category: 'cli', group: 'common', abbr: 'D', integration: 'compatible', runtime: 'compatible', trigger: 'slash', firstPrompt: '/fundev', acceptsGoal: true,
    protocol: { zh: 'AGENTS.md、.factory/rules、.factory/skills，并兼容命令入口', en: 'AGENTS.md + .factory/rules + .factory/skills (+ commands compatibility)' },
    bestFor: { zh: '在 Factory 会话中启动标准流程或竞赛冲刺模式', en: 'Start the standard workflow or competition sprint in a Factory session.' },
  },
  { name: 'Grok Build TUI', category: 'cli', group: 'common', abbr: 'C', integration: 'compatible', runtime: 'experimental', trigger: 'text', firstPrompt: 'fundev:', acceptsGoal: true,
    protocol: { zh: 'AGENTS.md、.cursor/rules 和原生续接', en: 'AGENTS.md + .cursor/rules + native resume' },
    bestFor: { zh: '在当前目录通过文本触发并继续流程', en: 'Start or resume in the current directory with a text trigger.' },
  },
  { name: 'Trae', category: 'ide', group: 'common', abbr: 'T', integration: 'compatible', runtime: 'experimental', trigger: 'text', firstPrompt: 'fundev:', acceptsGoal: true,
    protocol: { zh: '推荐先载入项目上下文，再使用兼容规则和可选技能', en: 'recommended project context + compatibility rules + optional skills' },
    bestFor: { zh: '通过项目上下文接手已有工作区', en: 'Use project context when taking over an existing workspace.' },
  },
  { name: 'JetBrains AI', category: 'ide', group: 'common', abbr: 'J', integration: 'experimental', runtime: 'experimental', trigger: 'text', firstPrompt: 'fundev:', acceptsGoal: true,
    protocol: { zh: '项目 .agents/skills，用户 ~/.agents/skills', en: 'Project .agents/skills, user ~/.agents/skills' },
    bestFor: { zh: '在 AI Assistant 的 Skills 设置中选择并启用对应的本地技能目录，再核对当前智能体。', en: 'Enable the local skills directory in AI Assistant settings and check the selected agent.' },
  },
  { name: 'Kimi Code Desktop', category: 'assistant', group: 'common', abbr: 'K', integration: 'experimental', runtime: 'experimental', trigger: 'text', firstPrompt: 'fundev:', acceptsGoal: true,
    protocol: { zh: '项目 .kimi-code/skills，用户 ~/.kimi-code/skills', en: 'Project .kimi-code/skills, user ~/.kimi-code/skills' },
    bestFor: { zh: '在 Kimi Code 桌面会话中从技能列表选择 fundev 或 fundev-jam。', en: 'Choose fundev or fundev-jam from the desktop skill list.' },
  },
  { name: 'CodeBuddyCN', category: 'ide', group: 'common', abbr: 'C', integration: 'compatible', runtime: 'compatible', trigger: 'slash', firstPrompt: '/fundev', acceptsGoal: true,
    protocol: { zh: 'CODEBUDDY.md、规则、技能和工作区续接', en: 'CODEBUDDY.md + rules + skills + workspace continuity' },
    bestFor: { zh: '在中文工作区持续协作和迭代', en: 'Collaborate and iterate in a Chinese workspace.' },
  },
  { name: 'CodeBuddy CLI', category: 'cli', group: 'common', abbr: 'C', integration: 'compatible', runtime: 'experimental', trigger: 'slash', firstPrompt: '/fundev', acceptsGoal: true,
    protocol: { zh: 'CODEBUDDY.md、规则、命令、技能和代理', en: 'CODEBUDDY.md + rules + commands + skills + agents' },
    bestFor: { zh: '在 CodeBuddy CLI 中协作完成长流程任务', en: 'Collaborate on long-running tasks in CodeBuddy CLI.' },
  },
  { name: 'Kiro CLI', category: 'cli', group: 'common', abbr: 'K', integration: 'compatible', runtime: 'experimental', trigger: 'slash', firstPrompt: '/fundev', acceptsGoal: true, triggerLabel: '/fundev · fundev:',
    protocol: { zh: 'AGENTS.md、引导规则、技能和原生续接', en: 'AGENTS.md + steering + skills + native resume' },
    bestFor: { zh: '用引导规则和技能共同约束 CLI 工作流', en: 'Guide a CLI workflow with steering and skills together.' },
  },
  { name: 'Qoder', category: 'ide', group: 'common', abbr: 'Q', integration: 'experimental', runtime: 'experimental', trigger: 'slash', firstPrompt: '/fundev', acceptsGoal: true,
    protocol: { zh: 'AGENTS.md、规则、命令和技能，代理作为补充', en: 'AGENTS.md + rules + commands + skills (+ agents enhancement)' },
    bestFor: { zh: '让同一工作区共享规则、命令和技能', en: 'Keep rules, commands, and skills together in the Qoder workspace.' },
  },
  { name: 'Qoder CLI', category: 'cli', group: 'common', abbr: 'Q', integration: 'compatible', runtime: 'experimental', trigger: 'slash', firstPrompt: '/fundev', acceptsGoal: true,
    protocol: { zh: 'AGENTS.md、规则、命令和技能，代理作为补充', en: 'AGENTS.md + rules + commands + skills (+ agents enhancement)' },
    bestFor: { zh: '在 Qoder CLI 中同时使用规则、命令和技能', en: 'Use rules, commands, and skills together in Qoder CLI.' },
  },
  { name: 'TRAE Work', category: 'assistant', group: 'common', abbr: 'T', integration: 'compatible', runtime: 'compatible', trigger: 'slash', firstPrompt: '/fundev', acceptsGoal: true,
    protocol: { zh: '推荐使用工作区规则，可搭配技能', en: 'recommended workspace rules + optional skills model' },
    bestFor: { zh: '在 TRAE Work 工作区内接入并继续当前流程', en: 'Set up in a TRAE Work workspace and resume the current workflow.' },
  },
  { name: 'Junie CLI', category: 'cli', group: 'common', abbr: 'J', integration: 'experimental', runtime: 'experimental', trigger: 'slash', firstPrompt: '/fundev', acceptsGoal: true,
    protocol: { zh: '项目 .junie/skills，用户 ~/.junie/skills', en: 'Project .junie/skills, user ~/.junie/skills' },
    bestFor: { zh: '在可信项目中启动 Junie CLI，检查 /fundev 和 /fundev-jam。', en: 'Run /fundev in a trusted project with Junie CLI.' },
  },
  { name: 'MiniMax Code', category: 'cli', group: 'experimental', abbr: 'M', integration: 'experimental', runtime: 'experimental', trigger: 'text', firstPrompt: 'fundev:', acceptsGoal: true,
    protocol: { zh: '项目 .minimax/skills，用户 ~/.minimax/skills', en: 'Project .minimax/skills, user ~/.minimax/skills' },
    bestFor: { zh: '在 mcode 中运行 /skills fundev，核对技能来源与启用状态。', en: 'Check the skill and its source with /skills fundev in mcode.' },
  },
  { name: 'Pi', category: 'cli', group: 'experimental', abbr: 'P', integration: 'experimental', runtime: 'experimental', trigger: 'slash', firstPrompt: '/skill:fundev', acceptsGoal: true,
    protocol: { zh: '项目 .pi/skills，用户 ~/.pi/agent/skills', en: 'Project .pi/skills, user ~/.pi/agent/skills' },
    bestFor: { zh: '先核对 Pi 项目信任状态，再用 /reload 加载并检查 /skill:fundev。', en: 'Check project trust in Pi, then run /reload and /skill:fundev.' },
  },
  { name: 'Warp', category: 'cli', group: 'experimental', abbr: 'W', integration: 'experimental', runtime: 'experimental', trigger: 'text', firstPrompt: 'fundev:', acceptsGoal: true,
    protocol: { zh: '项目 .warp/skills，用户 ~/.warp/skills', en: 'Project .warp/skills, user ~/.warp/skills' },
    bestFor: { zh: '在 Warp Agent 的 /skills 菜单核对当前项目下的 fundev 与 fundev-jam。', en: 'Check the skill in the Warp Agent /skills menu.' },
  },
  { name: 'GitHub Copilot App', category: 'assistant', group: 'experimental', abbr: 'G', integration: 'experimental', runtime: 'experimental', trigger: 'text', firstPrompt: 'fundev:', acceptsGoal: true,
    protocol: { zh: '项目 .github/skills，用户 ~/.copilot/skills', en: 'Project .github/skills, user ~/.copilot/skills' },
    bestFor: { zh: '在 Copilot App 的 Customize → Skills 中核对当前项目与个人技能。', en: 'Check repository and personal skills in Customize → Skills.' },
  },
  { name: 'Cline', category: 'ide', group: 'experimental', abbr: 'C', integration: 'experimental', runtime: 'experimental', trigger: 'text', firstPrompt: 'fundev:', acceptsGoal: true,
    protocol: { zh: '.clinerules、技能与项目规则', en: '.clinerules, skills and project instructions' },
    bestFor: { zh: '先在当前工作区验证入口及文档确认。', en: 'Check activation and document approval in your workspace.' },
  },
  { name: 'Kilo Code', category: 'ide', group: 'experimental', abbr: 'K', integration: 'experimental', runtime: 'experimental', trigger: 'text', firstPrompt: 'fundev:', acceptsGoal: true,
    protocol: { zh: '.kilocode 项目规则与命令', en: '.kilocode project rules and commands' },
    bestFor: { zh: '先在当前工作区验证入口及文档确认。', en: 'Check activation and document approval in your workspace.' },
  },
  { name: 'Claude', category: 'assistant', group: 'manual', abbr: 'C', integration: 'compatible', runtime: 'compatible', trigger: 'text', firstPrompt: 'fundev:', acceptsGoal: true, triggerLabel: 'fundev:',
    protocol: { zh: 'Projects（项目）、项目指令、项目知识和桌面扩展或 MCP', en: 'Projects + project instructions + project knowledge + desktop extensions/MCP' },
    bestFor: { zh: '在桌面端围绕项目指令、项目知识和 MCP 工作', en: 'Work with project instructions, project knowledge, and MCP on the desktop.' },
  },
  { name: 'Gemini CLI', category: 'cli', group: 'legacy', abbr: 'G', integration: 'compatible', runtime: 'experimental', trigger: 'slash', firstPrompt: '/fundev', acceptsGoal: true,
    protocol: { zh: 'GEMINI.md、设置和 TOML 命令', en: 'GEMINI.md + settings + TOML commands' },
    bestFor: { zh: '使用 GEMINI.md 和自定义斜杠命令启动流程', en: 'Start with GEMINI.md and custom slash commands.' },
  },
  { name: 'Trae SOLOCN', category: 'assistant', group: 'legacy', abbr: 'T', integration: 'compatible', runtime: 'compatible', trigger: 'text', firstPrompt: 'fundev:', acceptsGoal: true,
    protocol: { zh: '推荐使用中文工作区的 MTC、Code 和技能', en: 'recommended CN workspace MTC / Code + skills model' },
    bestFor: { zh: '在中文 SOLO 工作区完成竞赛和短周期交付', en: 'Use a Chinese SOLO workspace for competitions and short delivery cycles.' },
  },
  { name: 'Roo Code', category: 'ide', group: 'legacy', abbr: 'R', integration: 'experimental', runtime: 'experimental', trigger: 'text', firstPrompt: 'fundev:', acceptsGoal: true,
    protocol: { zh: '.roo 项目规则与命令', en: '.roo project rules and commands' },
    bestFor: { zh: '仅供旧项目兼容，官方产品已停止服务。', en: 'Legacy projects only. The upstream service has closed.' },
  },
];

const EXAMPLE_GOAL = { zh: '你的需求', en: 'your goal' } satisfies LocalizedHostText;

export function hostTriggerLabel(host: Host, locale: SiteLocale): string | undefined {
  return typeof host.triggerLabel === 'string' ? host.triggerLabel : host.triggerLabel?.[locale];
}

export function hostFirstPrompt(host: Host, locale: SiteLocale): string {
  return host.acceptsGoal ? `${host.firstPrompt} ${EXAMPLE_GOAL[locale]}` : host.firstPrompt;
}

export const SLASH_HOSTS = HOSTS.filter((host) => host.trigger === 'slash');
export const TEXT_TRIGGER_HOSTS = HOSTS.filter((host) => host.trigger === 'text');
export const PREFERRED_HOST = HOSTS[0];
export const HOST_COUNT = HOSTS.length;

export const PUBLIC_INTRO = {
  zh: '在 DeepSeek Harness、Claude Code、Codex 等工具里，沿九阶段专业研发流水线确认方案、预览体验、验证成果。',
  en: 'Guide AI through nine engineering stages in DeepSeek Harness, Claude Code or Codex, with approvals and verifiable results.',
} as const;

export const HOST_CATEGORY_TITLES = {
  cli: { zh: 'CLI', en: 'CLI' },
  ide: { zh: 'IDE', en: 'IDE' },
  assistant: { zh: '桌面助手', en: 'Desktop assistants' },
} satisfies Record<HostCategory, LocalizedHostText>;

export const HOST_INTEGRATION_LABELS = {
  certified: { zh: '已认证', en: 'Certified' },
  compatible: { zh: '兼容', en: 'Compatible' },
  experimental: { zh: '实验性', en: 'Experimental' },
} satisfies Record<HostStatus, LocalizedHostText>;

export const HOST_GROUP_TITLES = {
  featured: { zh: '优先展示', en: 'Featured tools' },
  common: { zh: '其他常用', en: 'More common tools' },
  experimental: { zh: '实验性', en: 'Experimental' },
  manual: { zh: '手动接入', en: 'Manual setup' },
  legacy: { zh: '历史兼容', en: 'Legacy compatibility' },
} as const;

export const HOST_MATRIX_GROUPS = Array.from(new Set(HOSTS.map((host) => host.group))).map((key) => ({
  key,
  hosts: HOSTS.filter((host) => host.group === key),
}));

const DEMO_HOST_NAMES = HOSTS.slice(0, 4).map((host) => host.name);

export const TERMINAL_LINES = {
  zh: [
    { type: 'input', text: `# 核对安装版本` },
    { type: 'input', text: 'fundev --version' },
    { type: 'success', text: `Fundev ${RELEASE_VERSION}` },
    { type: 'blank', text: '' },
    { type: 'input', text: 'fundev' },
    { type: 'brand', text: 'Fundev 安装器 · 宿主接入' },
    { type: 'info', text: `检测到的宿主：${DEMO_HOST_NAMES.join('、')}` },
    { type: 'info', text: `推荐宿主：${PREFERRED_HOST.name}` },
    { type: 'info', text: '已为项目写入 Fundev 接入配置' },
    { type: 'info', text: '三份核心文档完成后，等待你确认' },
    { type: 'blank', text: '' },
    { type: 'output', text: '下一步去宿主' },
    { type: 'output', text: `开始输入提示词：${hostFirstPrompt(PREFERRED_HOST, 'zh')}` },
  ],
  en: [
    { type: 'input', text: `# Check the installed version` },
    { type: 'input', text: 'fundev --version' },
    { type: 'success', text: `Fundev ${RELEASE_VERSION}` },
    { type: 'blank', text: '' },
    { type: 'input', text: 'fundev' },
    { type: 'brand', text: 'Fundev installer · Host setup' },
    { type: 'info', text: `Detected hosts: ${DEMO_HOST_NAMES.join(', ')}` },
    { type: 'info', text: `Recommended host: ${PREFERRED_HOST.name}` },
    { type: 'info', text: 'Wrote the Fundev setup files for this project' },
    { type: 'info', text: 'Review and approve the three core documents when they are ready' },
    { type: 'blank', text: '' },
    { type: 'output', text: 'Next, open your host' },
    { type: 'output', text: `Enter this prompt: ${hostFirstPrompt(PREFERRED_HOST, 'en')}` },
  ],
} as const;
