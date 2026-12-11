/**
 * 开发：Excellent（11964948@qq.com）
 * 功能：全局静态数据常量
 * 作用：宿主列表、站点统计与演示数据
 * 创建时间：2026-03-08
 * 最后修改：2026-03-08
 */

import { GITHUB_REPO_URL } from './github';

export const RELEASE_TAG = 'v3.0.1';
export const RELEASE_VERSION = RELEASE_TAG.slice(1);
export const INSTALL_COMMAND = `uv tool install --force --from "git+${GITHUB_REPO_URL}.git@${RELEASE_TAG}" fundev`;

export type HostStatus = 'certified' | 'compatible' | 'experimental';
export type HostTriggerMode = 'slash' | 'text';
export type HostCategory = 'cli' | 'ide' | 'assistant';

export interface Host {
  name: string;
  category: HostCategory;
  integration: HostStatus;
  runtime: HostStatus;
  abbr: string;
  trigger: HostTriggerMode;
  protocol: string;
  firstPrompt: string;
  bestFor: string;
  triggerLabel?: string;
}

export const HOSTS: Host[] = [
  { name: 'DeepSeek Harness', category: 'assistant', abbr: 'D', integration: 'compatible', runtime: 'compatible', trigger: 'slash', triggerLabel: '/fundev · /fundev-jam', protocol: 'DSH native skills + dsh-primary-v1 + Core write gates', firstPrompt: '/fundev 你的需求', bestFor: '当前版本已完成适配；额外桌面能力复核单独记录' },
  { name: 'Claude Code', category: 'cli', abbr: 'C', integration: 'certified', runtime: 'compatible', trigger: 'slash', protocol: 'CLAUDE.md + settings + project/user skills + subagents', firstPrompt: '/fundev 你的需求', bestFor: '最快进入 research 和三文档的旗舰 CLI 宿主' },
  { name: 'Codex', category: 'assistant', abbr: 'C', integration: 'certified', runtime: 'compatible', trigger: 'text', triggerLabel: 'App/Desktop: / → fundev', protocol: 'AGENTS.md + skills + enabled App/Desktop skill entry', firstPrompt: '/fundev', bestFor: 'Codex App/Desktop 里最完整的旗舰宿主体验' },
  { name: 'Codex CLI', category: 'cli', abbr: 'C', integration: 'certified', runtime: 'compatible', trigger: 'text', triggerLabel: 'CLI: $fundev', protocol: 'AGENTS.md + official skills + CLI $skill entry', firstPrompt: '$fundev', bestFor: 'Codex CLI 主战场，显式 skill 入口最稳' },
  { name: 'Droid CLI', category: 'cli', abbr: 'D', integration: 'certified', runtime: 'compatible', trigger: 'slash', protocol: 'AGENTS.md + .factory/rules + .factory/skills (+ commands compatibility)', firstPrompt: '/fundev 你的需求', bestFor: 'Factory 会话里最快进入标准流或冲刺模式' },
  { name: 'Copilot CLI', category: 'cli', abbr: 'C', integration: 'compatible', runtime: 'experimental', trigger: 'text', protocol: 'copilot-instructions + AGENTS.md + skills + agents', firstPrompt: 'fundev: 你的需求', bestFor: '规则和 instructions 驱动的文本入口' },
  { name: 'Gemini CLI', category: 'cli', abbr: 'G', integration: 'compatible', runtime: 'experimental', trigger: 'slash', protocol: 'GEMINI.md + settings + TOML commands', firstPrompt: '/fundev 你的需求', bestFor: 'GEMINI.md 和 custom commands 驱动的 slash 宿主' },
  { name: 'Kimi Code', category: 'cli', abbr: 'K', integration: 'compatible', runtime: 'compatible', trigger: 'text', triggerLabel: 'fundev: · /skill:fundev · /flow:fundev', protocol: 'AGENTS.md + explicit /skill:/flow entries + native resume (+ skills enhancement)', firstPrompt: 'fundev: 你的需求', bestFor: '中文长流程项目，显式 /skill:/flow 和原生继续链' },
  { name: 'OpenCode', category: 'cli', abbr: 'O', integration: 'experimental', runtime: 'experimental', trigger: 'slash', protocol: 'AGENTS.md + commands + skills (+ agents enhancement)', firstPrompt: '/fundev 你的需求', bestFor: 'commands/skills 驱动的原生 slash 宿主' },
  { name: 'Kiro CLI', category: 'cli', abbr: 'K', integration: 'compatible', runtime: 'experimental', trigger: 'slash', triggerLabel: '/fundev · fundev:', protocol: 'AGENTS.md + steering + skills + native resume', firstPrompt: '/fundev 你的需求', bestFor: 'steering + skills 一起约束的 CLI 宿主' },
  { name: 'Grok Build TUI', category: 'cli', abbr: 'C', integration: 'compatible', runtime: 'experimental', trigger: 'text', protocol: 'AGENTS.md + .cursor/rules + native resume', firstPrompt: 'fundev: 你的需求', bestFor: 'Grok Build TUI 当前目录直接续流程，不靠项目 slash' },
  { name: 'Qoder CLI', category: 'cli', abbr: 'Q', integration: 'compatible', runtime: 'experimental', trigger: 'slash', protocol: 'AGENTS.md + rules + commands + skills (+ agents enhancement)', firstPrompt: '/fundev 你的需求', bestFor: 'rules + commands + skills 同时工作的 Qoder CLI' },
  { name: 'CodeBuddy CLI', category: 'cli', abbr: 'C', integration: 'compatible', runtime: 'experimental', trigger: 'slash', protocol: 'CODEBUDDY.md + rules + commands + skills + agents', firstPrompt: '/fundev 你的需求', bestFor: '已经在 CodeBuddy CLI 里做长流程任务协作' },
  { name: 'Qwen Code', category: 'cli', abbr: 'Q', integration: 'compatible', runtime: 'experimental', trigger: 'slash', protocol: 'QWEN.md + commands + skills + checkpoint/restore', firstPrompt: '/fundev 你的需求', bestFor: 'QWEN.md + commands 模型，适合先研究再进实现' },
  { name: 'Antigravity', category: 'ide', abbr: 'A', integration: 'experimental', runtime: 'compatible', trigger: 'slash', protocol: 'recommended GEMINI.md + custom commands (+ workflows enhancement)', firstPrompt: '/fundev 你的需求', bestFor: '偏实验型 IDE，适合验证 Gemini-style project context' },
  { name: 'Grok Build', category: 'ide', abbr: 'C', integration: 'experimental', runtime: 'experimental', trigger: 'slash', protocol: 'Agent Chat + AGENTS.md + rules (+ beta commands)', firstPrompt: '/fundev 你的需求', bestFor: 'Agent Chat 里直接做 UI 和实现返工' },
  { name: 'Windsurf', category: 'ide', abbr: 'W', integration: 'experimental', runtime: 'experimental', trigger: 'slash', protocol: 'AGENTS.md + workflows + skills', firstPrompt: '/fundev 你的需求', bestFor: 'workflow 型 IDE 宿主，适合长链任务编排' },
  { name: 'Kiro', category: 'ide', abbr: 'K', integration: 'experimental', runtime: 'experimental', trigger: 'slash', protocol: 'AGENTS.md + steering + skills + agent continuity', firstPrompt: '/fundev 你的需求', bestFor: 'Kiro IDE 里保持 steering 和 agent continuity' },
  { name: 'Qoder', category: 'ide', abbr: 'Q', integration: 'experimental', runtime: 'experimental', trigger: 'slash', protocol: 'AGENTS.md + rules + commands + skills (+ agents enhancement)', firstPrompt: '/fundev 你的需求', bestFor: 'IDE 里 rules/commands/skills 一起拉齐 Qoder 工作区' },
  { name: 'CodeBuddy', category: 'ide', abbr: 'C', integration: 'compatible', runtime: 'compatible', trigger: 'slash', protocol: 'CODEBUDDY.md + rules + skills + workspace continuity', firstPrompt: '/fundev 你的需求', bestFor: '工作区连续性强，适合团队项目迭代' },
  { name: 'Trae', category: 'ide', abbr: 'T', integration: 'compatible', runtime: 'experimental', trigger: 'text', protocol: 'recommended project context + compatibility rules + optional skills', firstPrompt: 'fundev: 你的需求', bestFor: '先用项目上下文稳定接管旧项目工作区' },
  { name: 'TraeCN', category: 'ide', abbr: 'T', integration: 'compatible', runtime: 'compatible', trigger: 'text', protocol: 'recommended CN workspace skills + /plan /spec model', firstPrompt: 'fundev: 你的需求', bestFor: '中文工作区 + /plan /spec 组合的文本入口' },
  { name: 'CodeBuddyCN', category: 'ide', abbr: 'C', integration: 'compatible', runtime: 'compatible', trigger: 'slash', protocol: 'CODEBUDDY.md + rules + skills + workspace continuity', firstPrompt: '/fundev 你的需求', bestFor: '中文工作区协作与连续返工' },
  { name: 'Claude', category: 'assistant', abbr: 'C', integration: 'compatible', runtime: 'compatible', trigger: 'text', triggerLabel: 'fundev:', protocol: 'Projects + project instructions + project knowledge + desktop extensions/MCP', firstPrompt: 'fundev: 你的需求', bestFor: 'Project / Knowledge / MCP 驱动的桌面助手' },
  { name: 'WorkBuddy', category: 'assistant', abbr: 'W', integration: 'compatible', runtime: 'compatible', trigger: 'text', protocol: 'recommended task workbench + skills + MCP model', firstPrompt: 'fundev: 你的需求', bestFor: '任务工作台驱动的桌面助手连续工作流' },
  { name: 'Trae SOLO', category: 'assistant', abbr: 'T', integration: 'compatible', runtime: 'compatible', trigger: 'slash', protocol: 'recommended workspace rules + optional skills model', firstPrompt: '/fundev 你的需求', bestFor: 'SOLO 工作区里快速接入并继续当前流程' },
  { name: 'Trae SOLOCN', category: 'assistant', abbr: 'T', integration: 'compatible', runtime: 'compatible', trigger: 'text', protocol: 'recommended CN workspace MTC / Code + skills model', firstPrompt: 'fundev: 你的需求', bestFor: '中文 SOLO 工作区，适合比赛和短平快交付' },
];

export function hostTrigger(name: string): string {
  const host = HOSTS.find((item) => item.name === name);
  if (!host) {
    throw new Error(`Unknown host: ${name}`);
  }
  return host.triggerLabel ?? host.firstPrompt.replace(' 你的需求', '');
}

export const SLASH_HOSTS = HOSTS.filter((host) => host.trigger === 'slash');
export const TEXT_TRIGGER_HOSTS = HOSTS.filter((host) => host.trigger === 'text');
export const PREFERRED_HOST = HOSTS[0];
export const HOST_COUNT = HOSTS.length;

const INTRO_HOSTS = HOSTS.slice(0, 3).map((host) => host.name);
export const PUBLIC_INTRO = {
  zh: `Fundev 为 ${INTRO_HOSTS.join('、')} 等 AI 编程宿主提供研发流程、质量门禁与交付追溯。`,
  en: `Fundev brings engineering workflows, quality gates, and delivery traceability to ${INTRO_HOSTS.join(', ')}, and other AI coding hosts.`,
} as const;

const CATEGORY_TITLES: Record<HostCategory, string> = {
  cli: 'CLI',
  ide: 'IDE',
  assistant: 'Desktop assistants',
};

export const HOST_MATRIX_GROUPS = Array.from(new Set(HOSTS.map((host) => host.category))).map((key) => {
  const title = CATEGORY_TITLES[key];
  const hosts = HOSTS.filter((host) => host.category === key);
  return { key, title, label: `${title} ${hosts.length}`, hosts };
});

export const STATS = {
  zh: [
    { value: String(HOST_COUNT), label: '支持宿主' },
    { value: '9', label: '治理阶段' },
    { value: '2', label: '强制确认门' },
  ],
  en: [
    { value: String(HOST_COUNT), label: 'Supported hosts' },
    { value: '9', label: 'Governed stages' },
    { value: '2', label: 'Required approval gates' },
  ],
} as const;

const DEMO_HOST_LINES = [
  { type: 'info', text: `Detected hosts: ${HOSTS.slice(0, 4).map((host) => host.name).join(', ')}` },
  { type: 'info', text: `Recommended host: ${PREFERRED_HOST.name}` },
] as const;

export const TERMINAL_LINES = {
  zh: [
    { type: 'input', text: `# ${RELEASE_VERSION} 已发布，以下安装命令可直接执行` },
    { type: 'input', text: INSTALL_COMMAND },
    { type: 'output', text: 'Collecting fundev' },
    { type: 'output', text: 'Installing collected packages: fundev' },
    { type: 'success', text: `Successfully installed fundev-${RELEASE_VERSION}` },
    { type: 'blank', text: '' },
    { type: 'input', text: 'fundev' },
    { type: 'brand', text: 'Fundev 安装器 — 终端只负责接入与升级' },
    ...DEMO_HOST_LINES,
    { type: 'info', text: 'Writing project-first protocol surfaces' },
    { type: 'info', text: 'Current project focus: Next.js · preview the real page before backend-heavy work' },
    { type: 'info', text: 'UI visual gate: screenshot-level review blocks flat template-like pages' },
    { type: 'info', text: 'Copy the first prompt → return to the host → start with research' },
    { type: 'blank', text: '' },
    { type: 'output', text: 'Next in host: /fundev 或 fundev:' },
    { type: 'output', text: 'First prompt: /fundev 你的需求' },
    { type: 'blank', text: '' },
    { type: 'input', text: 'fundev update' },
    { type: 'info', text: 'Upgrading Fundev and migrating onboarded hosts' },
    { type: 'success', text: 'Upgrade complete. Reopen your host and continue there.' },
  ],
  en: [
    { type: 'input', text: `# Version ${RELEASE_VERSION} is released. Run the install command directly.` },
    { type: 'input', text: INSTALL_COMMAND },
    { type: 'output', text: 'Collecting fundev' },
    { type: 'output', text: 'Installing collected packages: fundev' },
    { type: 'success', text: `Successfully installed fundev-${RELEASE_VERSION}` },
    { type: 'blank', text: '' },
    { type: 'input', text: 'fundev' },
    { type: 'brand', text: 'Fundev installer — terminal only handles onboarding and upgrade' },
    ...DEMO_HOST_LINES,
    { type: 'info', text: 'Writing project-first protocol surfaces' },
    { type: 'info', text: 'Current project focus: Next.js · preview the real page before backend-heavy work' },
    { type: 'info', text: 'UI visual gate: screenshot-level review blocks flat template-like pages' },
    { type: 'info', text: 'Copy the first prompt → return to the host → start with research' },
    { type: 'blank', text: '' },
    { type: 'output', text: 'Next in host: /fundev or fundev:' },
    { type: 'output', text: 'First prompt: /fundev your goal' },
    { type: 'blank', text: '' },
    { type: 'input', text: 'fundev update' },
    { type: 'info', text: 'Upgrading Fundev and migrating onboarded hosts' },
    { type: 'success', text: 'Upgrade complete. Reopen your host and continue there.' },
  ],
} as const;
