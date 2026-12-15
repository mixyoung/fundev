import Link from 'next/link';
import type { LucideIcon } from 'lucide-react';
import {
  ArrowRight,
  BookOpen,
  Boxes,
  Command,
  FolderTree,
  LifeBuoy,
  Package,
  RefreshCw,
  Search,
  Sparkles,
  Terminal,
  Workflow,
  Zap,
} from 'lucide-react';
import { Badge } from '@/components/ui/Badge';
import { CodeBlock } from '@/components/ui/CodeBlock';
import { CopyCommand } from '@/components/ui/CopyCommand';
import {
  HOST_CATEGORY_TITLES,
  HOST_COUNT,
  HOST_INTEGRATION_LABELS,
  HOST_MATRIX_GROUPS,
  INSTALL_COMMAND,
  USER_SKILLS_COMMAND,
  USER_SETUP_COMMAND,
  PREFERRED_HOST,
  RELEASE_TAG,
  RELEASE_VERSION,
  SLASH_HOSTS,
  TEXT_TRIGGER_HOSTS,
  hostFirstPrompt,
  hostTriggerLabel,
} from '@/lib/constants';
import { GITHUB_REPO_URL } from '@/lib/github';
import { localizedPath, type SiteLocale } from '@/lib/site-locale';
import { getWorkflowStages, type WorkflowStageId } from '@/lib/workflow-copy';

const SLASH_HOST_NAMES = SLASH_HOSTS.map((host) => host.name);
const TEXT_TRIGGER_HOST_NAMES = TEXT_TRIGGER_HOSTS.map((host) => host.name);

type SectionLink = { id: string; label: string; icon: LucideIcon };
type SurfaceGroup = { title: string; body: string; points: string[] };
type TriggerCard = { title: string; command: string; hosts: readonly string[]; note: string; variant: 'certified' | 'compatible' };
type Content = {
  heroKicker: string;
  heroTitle: string;
  heroBody: string;
  sections: SectionLink[];
  governanceTitle: string;
  governanceBody: string;
  governanceCards: { title: string; body: string }[];
  installTitle: string;
  installBody: string;
  installBullets: string[];
  installCode: string;
  firstMinutesTitle: string;
  firstMinutesBody: string;
  firstMinutesCards: { title: string; body: string; bullets: string[] }[];
  surfacesTitle: string;
  surfacesBody: string;
  surfaces: SurfaceGroup[];
  triggerTitle: string;
  triggerBody: string;
  triggerCards: TriggerCard[];
  matrixTitle: string;
  matrixBody: string;
  pipelineTitle: string;
  pipelineBody: string;
  pipelineDescriptions: Record<WorkflowStageId, string>;
  controlTitle: string;
  controlBody: string;
  controlCards: { title: string; body: string; code: string }[];
  operationsTitle: string;
  operationsBody: string;
  operationsCards: { title: string; body: string; bullets: string[] }[];
  commandsTitle: string;
  commandsBody: string;
  commands: { title: string; code: string; filename: string }[];
  troubleshootingTitle: string;
  troubleshootingBody: string;
  troubleshootingSteps: string[];
  smokeTitle: string;
  smokeCode: string;
  highlightsTitle: string;
  highlightsBody: string;
  highlightsCards: { title: string; body: string }[];
};

const zhContent: Content = {
  heroKicker: '文档中心',
  heroTitle: '使用 Fundev 驾驭 AI 开发',
  heroBody:
    '从安装与接入开始，了解如何确认方案、验证软件并准备交付与发布。',
  sections: [
    { id: 'highlights', label: `${RELEASE_TAG} 版本重点`, icon: Zap },
    { id: 'governance', label: '核心路径', icon: BookOpen },
    { id: 'install', label: '安装方式', icon: Package },
    { id: 'first-minutes', label: '首次使用', icon: Sparkles },
    { id: 'surfaces', label: '安装器会写什么', icon: Boxes },
    { id: 'triggers', label: '首句提示', icon: Command },
    { id: 'hosts', label: '宿主矩阵', icon: Terminal },
    { id: 'pipeline', label: '流水线', icon: Workflow },
    { id: 'control', label: '宿主里怎么继续', icon: RefreshCw },
    { id: 'operations', label: '调研、预览与交付检查', icon: FolderTree },
    { id: 'commands', label: '只需要记住的入口', icon: Package },
    { id: 'troubleshooting', label: '排障', icon: LifeBuoy },
  ],
  governanceTitle: '回到宿主开始开发',
  governanceBody:
    '在终端完成安装、升级和清理。需求研究、核心文档确认、开发规格与任务拆解、前端预览确认和后续交付都在宿主中推进。',
  governanceCards: [
    { title: '终端只做接入', body: '安装器负责把当前宿主接好，让用户知道下一句该怎么说。' },
    { title: '宿主里完成第一轮', body: '在宿主中发起需求研究、确认三份文档，并审阅前端预览。' },
    { title: '关键产物都会落盘', body: '需求研究报告、产品需求文档（PRD）、架构设计、界面与交互设计（UI/UX）、规范、运行验证和交付证据都保存在项目中。' },
  ],
  installTitle: '安装方式',
  installBody:
    `用 uv 为当前用户安装一次 Fundev ${RELEASE_VERSION} 命令行工具（CLI）。换项目时只需重复第二步。`,
  installBullets: [
    `准备好 Python 3.10 或更高版本、uv 和你常用的 AI 编程工具，例如 ${PREFERRED_HOST.name}、Claude Code 或 Codex。`,
    '在项目根目录运行 fundev，选择编程工具。接入完成后重新打开项目，在新会话中提出需求。',
    '默认只写入当前项目。若选择用户级共享，向导还会将支持的技能、规则和命令写入用户目录。',
  ],
  installCode:
    `# 1. 每个用户只安装一次\n${INSTALL_COMMAND}\nfundev --version\n\n# 2. 在每个项目根目录运行一次\nfundev`,
  firstMinutesTitle: '第一次用 Fundev 开发',
  firstMinutesBody: '回到你的 AI 编程工具，打开项目并新建会话。可以先用一个小需求试试。',
  firstMinutesCards: [
    {
      title: '描述你想要的结果',
      body: '例如，给陶艺工作室做一个预约页面，满员后允许学员加入候补名单。',
      bullets: ['告诉 AI 谁会使用这个功能', '说明什么情况算预约成功'],
    },
    {
      title: '选择开发方式',
      body: '按安装向导给出的提示开始。普通项目用标准流程，比赛项目可以选 JAM 冲刺模式。',
      bullets: ['新项目先调研需求', '已有项目先核对现状和影响范围'],
    },
    {
      title: '确认方案',
      body: '查看产品需求、技术架构和界面设计，确认它们对同一条规则的描述一致。',
      bullets: ['满员后如何排队', '取消预约时由谁递补'],
    },
    {
      title: '试用实际界面',
      body: '在标准流程中，先试用可以操作的预览。发现问题就提出修改，满意后再确认。',
      bullets: ['在手机和电脑上各试一次', '检查学员能否分清预约成功和候补'],
    },
  ],
  surfacesTitle: '安装后，文件存在哪里？',
  surfacesBody: '安装向导会列出写入的文件。你可以按项目检查，也可以查看自己选择启用的用户配置。',
  surfaces: [
    {
      title: '项目配置',
      body: 'AI 编程工具通过项目里的技能和规则识别 Fundev。不同工具读取的路径各有不同。',
      points: ['默认仅接入当前项目', '重新打开会话后检查是否生效'],
    },
    {
      title: '用户配置',
      body: '部分工具允许你在多个项目间共用配置。启用前，向导会提示你确认。',
      points: ['按需开启', '安装 DSH 插件时会记录 Python 解释器路径'],
    },
    {
      title: '开发记录',
      body: '需求、方案、任务和验证报告保存在项目中，方便你回顾决策、继续开发和验收成果。',
      points: ['output/', '.fundev/changes/', '.fundev/SESSION_BRIEF.md'],
    },
  ],
  triggerTitle: '首句提示',
  triggerBody: '大多数用户只需要记住自己宿主的第一句。斜杠命令宿主用 /fundev，Codex CLI 用 $fundev，文本触发宿主用 fundev:。其他方式见宿主矩阵。',
  triggerCards: [
    {
      title: '斜杠命令宿主',
      command: '/fundev 你的需求',
      hosts: SLASH_HOST_NAMES,
      note: '当安装器已经把当前宿主需要的项目级接入文件写好时，直接用这句进入 Fundev。Codex 桌面应用也会在 `/` 列表中显示已启用的 Fundev 技能。',
      variant: 'certified',
    },
    {
      title: '文本触发宿主',
      command: 'fundev: 你的需求',
      hosts: TEXT_TRIGGER_HOST_NAMES,
      note: '在支持文本触发的宿主中直接输入首句提示。安装器会显示宿主当前的接入状态。',
      variant: 'compatible',
    },
  ],
  matrixTitle: '宿主矩阵',
  matrixBody: `首选宿主为 ${PREFERRED_HOST.name}。目录覆盖全部 ${HOST_COUNT} 个宿主。向导列出 27 个候选，支持仅项目、仅用户技能和项目加用户共享三种范围。接入等级与运行等级分别列出。`,
  pipelineTitle: '流水线',
  pipelineBody: '标准 UI 流程需要确认核心文档和实际预览。无界面项目按范围判断适用阶段。JAM 采用八阶段冲刺，保留文档确认，合并前后端实施，单独进行演示打磨和快速质量检查。',
  pipelineDescriptions: {
    research: '用宿主的联网工具研究同类产品、交互方式和差异化机会，同时补足需求边界、异常路径与验收标准。',
    docs: '编写产品需求文档（PRD）、架构设计和界面与交互设计（UI/UX）三份核心文档。',
    docs_confirm: '等用户确认三份文档后，再制定规范并开始编码。',
    spec: '根据确认的文档生成变更提案和任务清单，明确范围、顺序及验收条件。',
    frontend: '实现可运行的前端，提供真实预览供用户检查。',
    preview_confirm: '由用户确认前端预览。收到确认后，才能进入后端实现。',
    backend: '完成接口、服务、数据层与前后端联调。',
    quality: '执行界面评审、红队审查以及安全、性能和架构检查。',
    delivery: '整理交付包及验证证据，完成交付前检查。',
  },
  controlTitle: '流程控制',
  controlBody: '公开主路径里，不再要求用户记住一串终端治理命令。安装完成后，继续、返工、确认、补充，都优先在宿主里用自然语言推进。',
  controlCards: [
    {
      title: '继续改三文档',
      body: '用户补需求、业务范围变化、或者需要重做方案时，不用回终端跳阶段，直接在宿主里继续围绕三文档修改。',
      code: '/fundev 这里补一下业务范围，先继续改产品需求文档、架构设计和界面与交互设计，不要开始编码\n\nfundev: 这个方案还不对，继续改三文档并等待我再次确认',
    },
    {
      title: '继续当前阶段',
      body: '界面改版、接口调整、交付前复检，都优先在宿主里继续当前流程，按当前工作项确认变更范围。',
      code: '/fundev 继续当前流程\n/fundev 现在下一步是什么\n\nfundev: 继续当前流程，不要重新开题',
    },
    {
      title: '确认关键门',
      body: '先检查当前工作项及成果，再提交确认。DSH 原生命令中的文字不能代替 Core 操作者批准。',
      code: '请列出待确认的文档、预览证据和当前工作项。确认后再继续。',
    },
  ],
  operationsTitle: '研究、预览与交付门',
  operationsBody: '结合本地知识、前端预览和交付检查，验证项目是否达到当前阶段要求。',
  operationsCards: [
    {
      title: '知识库优先',
      body: '当 knowledge/ 和知识包存在时，宿主先读本地知识，再做外部研究。',
      bullets: ['研究前读取本地知识', '按阶段写入三份核心文档', '质量检查和交付沿用已确认的基线'],
    },
    {
      title: '改动前先看影响范围',
      body: '接手旧仓库、修改登录流、重构 API 或动关键状态流前，先跑 repo-map、feature-checklist 和 impact，把范围覆盖率、受影响模块和回归重点确认清楚。',
      bullets: ['fundev repo-map', 'fundev feature-checklist', 'fundev impact "变更描述" --files ...'],
    },
    {
      title: '代码库理解与回归守卫',
      body: '复杂仓库不要靠宿主临场猜结构。先生成依赖图，再把影响分析转换成可执行的回归清单。',
      bullets: ['fundev dependency-graph', 'fundev regression-guard "变更描述" --files ...', '先补回归重点再修改关键路径'],
    },
    {
      title: '前端运行验证门',
      body: '前端运行验证通过后，由用户确认预览。项目如已约定框架实施指南，还需要验证对应的执行和交付证据。',
      bullets: ['preview.html', 'frontend-runtime.json', '真实预览证据与交付材料', '用户确认预览后进入后端'],
    },
    {
      title: '质量与交付门',
      body: '交付前核对界面审查、规范完整性、交付包和最终检查结果。视觉审查以实际页面截图为依据。',
      bullets: ['界面审查', '页面截图验收', '规范完整性', '交付前检查'],
    },
  ],
  commandsTitle: '只需要记住的入口',
  commandsBody: '通过 PyPI 安装后，运行 fundev 查看接入选项，运行 uv tool upgrade fundev 升级。',
  commands: [
    {
      title: '安装与维护',
      code: `# 每个用户一次\n${INSTALL_COMMAND}\n\nfundev           # 在每个项目根目录运行一次\n# fundev uninstall 仅在需要移除项目配置时运行`,
      filename: '终端',
    },
    {
      title: '宿主内正常使用',
      code: '/fundev 你的需求\n/fundev 继续当前流程\n/fundev 现在下一步是什么\n/fundev 文档确认，可以继续\n\nfundev: 你的需求\nfundev: 继续当前流程\nfundev: 质量整改已完成，继续当前流程',
      filename: '宿主会话',
    },
  ],
  troubleshootingTitle: '排障',
  troubleshootingBody: '大多数问题都出在宿主没有重新加载当前项目的接入文件。先确认安装器生成的项目级文件存在，再确认宿主已重开并用了新会话。',
  troubleshootingSteps: [
    '重新运行 fundev，确认安装器仍然识别到当前宿主。',
    '确认安装引导提示的项目级文件和你选择的用户级文件均已生成。',
    '完全关闭宿主，重新打开项目，并新建一个会话。',
    '先发送安装自检提示词。',
    '如果宿主直接开始开发，优先判断当前会话没有重新加载规则。',
  ],
  highlightsTitle: `${RELEASE_TAG} 当前版本重点`,
  highlightsBody: '用 DSH 插件查看任务进度、按阶段控制文件写入。打包时，Fundev 还会核对各处的版本号。',
  highlightsCards: [
    { title: '启用 DSH 插件', body: '安装与 Python 核心同版的 fundev-dsh 插件，在 DSH 插件页启用后重启。只使用项目技能时可以跳过。' },
    { title: '绑定工作项', body: '在已接入项目中，用 /fundev 或 /fundev-jam 绑定工作项。未绑定时可以查看状态，不能直接写入。' },
    { title: '只读检查', body: '调用 fundev_status 查看项目规则、技能和工作项状态。查询不会推进流程。' },
    { title: '核对产品版本', body: '打包时从项目清单获取版本，与 PRD、架构、变更记录和发布说明逐项核对。' },
  ],
  smokeTitle: '安装自检',
  smokeCode:
    '# 斜杠命令宿主\n/fundev "请先不要开始编码，只回复 SMOKE_OK，并说明你会先做需求研究、再写三份核心文档并等待确认。"\n\n# 文本触发宿主\nfundev: 请先不要开始编码，只回复 SMOKE_OK，并说明你会先做需求研究、再写三份核心文档并等待确认。',
};

const enContent: Content = {
  heroKicker: 'Documentation Center',
  heroTitle: 'Guide AI development with Fundev',
  heroBody:
    'Connect your coding tool. Follow the nine stages, review designs and verify the delivered software against your requirements.',
  sections: [
    { id: 'highlights', label: `${RELEASE_TAG} Release Highlights`, icon: Zap },
    { id: 'governance', label: 'How it works', icon: BookOpen },
    { id: 'install', label: 'Installation', icon: Package },
    { id: 'first-minutes', label: 'First project', icon: Sparkles },
    { id: 'surfaces', label: 'What the installer writes', icon: Boxes },
    { id: 'triggers', label: 'First prompt', icon: Command },
    { id: 'hosts', label: 'Host Matrix', icon: Terminal },
    { id: 'pipeline', label: 'Pipeline', icon: Workflow },
    { id: 'control', label: 'Resume work', icon: RefreshCw },
    { id: 'operations', label: 'Research, preview, and delivery gates', icon: FolderTree },
    { id: 'commands', label: 'Quick reference', icon: Package },
    { id: 'troubleshooting', label: 'Troubleshooting', icon: LifeBuoy },
  ],
  governanceTitle: 'Work in the coding tool you already use',
  governanceBody:
    'Use the terminal for installation, upgrades, and removal. Start the workflow in the host, approve the three core documents, and confirm the frontend preview before backend implementation.',
  governanceCards: [
    { title: 'Connect your project', body: 'Choose your coding tool in the installer and follow the prompts to start your first task.' },
    { title: 'Review the work as it progresses', body: 'Discuss the research, approve the three design documents and try the first working preview in your coding tool.' },
    { title: 'Keep a record in your project', body: 'Fundev saves the research, requirements, architecture, UI design, task list and verification reports alongside your code.' },
  ],
  installTitle: 'Installation',
  installBody:
    `Use uv to install the Fundev ${RELEASE_VERSION} CLI once for your account. Repeat only step 2 for each new project.`,
  installBullets: [
    `You’ll need Python 3.10 or later, uv and a coding tool such as ${PREFERRED_HOST.name}, Claude Code or Codex.`,
    'Run fundev at the project root and select your coding tool. Reopen the project and start a new session.',
    'The wizard sets up this project by default. User-level sharing also installs supported skills, rules and commands in your user directory.',
  ],
  installCode:
    `# 1. Install once per user\n${INSTALL_COMMAND}\nfundev --version\n\n# 2. Run once at each project root\nfundev`,
  firstMinutesTitle: 'Your first project',
  firstMinutesBody: 'Open your project in a new session and try a small, concrete request.',
  firstMinutesCards: [
    {
      title: 'Describe the outcome',
      body: 'For example, ask for a booking page where students can join a waiting list when a pottery class fills up.',
      bullets: ['Explain who will use it', 'Describe what a successful booking looks like'],
    },
    {
      title: 'Choose a workflow',
      body: 'Start with the prompt the installer suggests for your tool. Use the standard workflow for everyday projects or JAM for a competition sprint.',
      bullets: ['Explore requirements for a new project', 'Check what already works before changing an existing one'],
    },
    {
      title: 'Review the plan',
      body: 'Check that the requirements, architecture and interface design agree on the rules before you approve them.',
      bullets: ['How does the waiting list work?', 'Who gets the next seat after a cancellation?'],
    },
    {
      title: 'Try the preview',
      body: 'In the standard workflow, test the interface yourself and ask for changes before you approve it.',
      bullets: ['Try it on a phone and a computer', 'Make sure students can tell a confirmed booking from a spot on the waiting list'],
    },
  ],
  surfacesTitle: 'Where to find your files',
  surfacesBody: 'The setup wizard lists the files it creates. Most belong to your project, while settings you choose to share live in your user account.',
  surfaces: [
    {
      title: 'Project settings',
      body: 'Your coding tool reads skills and instructions from the project. The exact paths depend on the tool.',
      points: ['Setup applies to the current project by default', 'Open a new session to check that the settings took effect'],
    },
    {
      title: 'User settings',
      body: 'Some tools can share settings across projects. The wizard asks before adding them.',
      points: ['Enable only what you need', 'DSH plugin setup saves the path to your Python interpreter'],
    },
    {
      title: 'Project records',
      body: 'Fundev keeps plans, tasks and test results with your project so you can pick up where you left off.',
      points: ['output/', '.fundev/changes/', '.fundev/SESSION_BRIEF.md'],
    },
  ],
  triggerTitle: 'First prompt',
  triggerBody: 'Start your request with /fundev in tools that support slash commands, $fundev in Codex CLI or fundev: in tools that accept plain text. Check the list below for your tool.',
  triggerCards: [
    {
      title: 'Slash commands',
      command: '/fundev your requirement',
      hosts: SLASH_HOST_NAMES,
      note: 'Type /fundev followed by your request. In the Codex desktop app, open the / menu and select the Fundev skill.',
      variant: 'certified',
    },
    {
      title: 'Plain text',
      command: 'fundev: your requirement',
      hosts: TEXT_TRIGGER_HOST_NAMES,
      note: 'Type fundev: followed by a short description of what you want to build. You can use this in a regular chat with your coding tool.',
      variant: 'compatible',
    },
  ],
  matrixTitle: 'Host matrix',
  matrixBody: `${PREFERRED_HOST.name} is the preferred host. The catalog has ${HOST_COUNT} entries. Choose from 27 tools for project setup, user skills only, or both. Integration and runtime ratings are separate.`,
  pipelineTitle: 'Pipeline',
  pipelineBody: 'Standard UI work requires document and preview approval. UI-free work follows applicable stages. The eight-stage JAM sprint retains document approval and combines implementation, followed by demo polish and rapid quality checks.',
  pipelineDescriptions: {
    research: 'Use the host’s web tools to study comparable products, interactions, and opportunities. Clarify boundaries, edge cases, and acceptance criteria.',
    docs: 'Write the product requirements (PRD), architecture, and UI/UX design documents.',
    docs_confirm: 'Wait for the user to approve the three documents before drafting the specification or writing code.',
    spec: 'Create a change proposal and task list that define the approved scope, sequence, and acceptance criteria.',
    frontend: 'Build a working frontend and make a real preview available for the user to review.',
    preview_confirm: 'Wait for the user to approve the frontend preview before starting backend implementation.',
    backend: 'Complete the APIs, services, data layer, and frontend-to-backend integration.',
    quality: 'Run UI review, red-team review, and checks for security, performance, and architecture.',
    delivery: 'Package the deliverables and verification evidence, then complete the final checks.',
  },
  controlTitle: 'Workflow control',
  controlBody: 'Ask your coding tool to explain the current stage, revise a proposal or resume recorded work. Use the supported approval controls for your environment.',
  controlCards: [
    {
      title: 'Keep revising the three core docs',
      body: 'When scope changes or the user adds requirements, keep the work inside the host and continue revising PRD / Architecture / UI/UX instead of bouncing back to terminal flow-control commands.',
      code: '/fundev Add the missing scope and keep revising PRD / Architecture / UI/UX. Do not start coding.\n\nfundev: The plan is still wrong. Keep revising the three core docs and wait for confirmation again.',
    },
    {
      title: 'Continue the current stage',
      body: 'When UI, APIs, or release checks need another pass, keep the user in the host conversation and continue the same Fundev flow.',
      code: '/fundev Continue the current flow\n/fundev What is the next step right now?\n\nfundev: Continue the current flow. Do not restart the project from scratch.',
    },
    {
      title: 'Review pending approvals',
      body: 'Review the active work item and its artifacts before approval. DSH command text cannot substitute for Core operator approval.',
      code: 'Show the current work item, review evidence and wait for recorded approval.',
    },
  ],
  operationsTitle: 'Knowledge and gates',
  operationsBody: 'Local knowledge, approval gates, runtime verification, and delivery standards define how the workflow runs.',
  operationsCards: [
    {
      title: 'Knowledge-first execution',
      body: 'When knowledge/ and a knowledge bundle exist, the host reads them before external research.',
      bullets: ['knowledge before research', 'phase-based mapping into PRD / Architecture / UI/UX', 'continued reuse in quality and delivery'],
    },
    {
      title: 'Inspect impact before changing critical flows',
      body: 'Before refactoring a mature repo, changing auth, reshaping APIs, or touching major state flows, run repo-map, feature-checklist, and impact analysis so the host starts with scope truth instead of guesses.',
      bullets: ['fundev repo-map', 'fundev feature-checklist', 'fundev impact "change description" --files ...'],
    },
    {
      title: 'Codebase intelligence and regression guard',
      body: 'Do not let the host guess its way through a large repo. Generate the dependency graph first, then turn impact analysis into an executable regression checklist.',
      bullets: ['fundev dependency-graph', 'fundev regression-guard "change description" --files ...', 'lock the regression focus before modifying critical paths'],
    },
    {
      title: 'Frontend runtime gate',
      body: 'A page file existing is not enough. A passing frontend runtime report is required before later stages continue; when a framework playbook exists, its execution and delivery evidence become part of the gate too.',
      bullets: ['preview.html', 'frontend-runtime.json', 'real preview evidence and delivery materials', 'backend starts after the user approves the preview'],
    },
    {
      title: 'Quality & delivery gates',
      body: 'UI review, specification completeness, delivery packaging, and the final review pass define completion. The screenshot-grade visual gate now blocks flat, overly empty, template-looking pages.',
      bullets: ['UI Review', 'Screenshot-level visual gate', 'Specification quality', 'Final delivery checks'],
    },
  ],
  commandsTitle: 'Quick reference',
  commandsBody: 'For a standard PyPI installation, run uv tool upgrade fundev to get the latest release.',
  commands: [
    {
      title: 'Setup and maintenance',
      code: `# Once per user\n${INSTALL_COMMAND}\n\nfundev           # Once per project, at its root\n# Run fundev uninstall only to remove the integration`,
      filename: 'Terminal',
    },
    {
      title: 'Normal usage inside the host',
      code: '/fundev your requirement\n/fundev Continue the current flow\n/fundev What is the next step right now?\n/fundev The core docs are approved. Continue.\n\nfundev: your requirement\nfundev: Continue the current flow\nfundev: Quality remediation is finished. Continue the current flow.',
      filename: 'Host Conversation',
    },
  ],
  troubleshootingTitle: 'Troubleshooting',
  troubleshootingBody: 'Most failures happen because the host did not reload the project files written by onboarding. First check that the project files exist, then verify the host was fully reopened and a fresh session was used.',
  troubleshootingSteps: [
    'Run fundev again and confirm the installer still recognizes the current host.',
    'Verify that the project-level and user-level surfaces reported by onboarding actually exist.',
    'Close the host completely, reopen the project, and start a fresh chat.',
    'Use a smoke prompt before trying the real requirement.',
    'If the host starts coding immediately, assume the current session did not reload the rules.',
  ],
  highlightsTitle: `${RELEASE_TAG} Release Highlights`,
  highlightsBody: 'The DSH plugin lets you track tasks and restrict edits by stage. Fundev also checks that version numbers match when you package a release.',
  highlightsCards: [
    { title: 'Enable the DSH plugin', body: 'Match the fundev-dsh version to your Python core, enable the plugin and restart DSH. You can skip the plugin if you only need project skills.' },
    { title: 'Bind a work item', body: 'Use /fundev or /fundev-jam in an enrolled project. Until the session has a work item, status checks are available and writes are blocked.' },
    { title: 'Inspect project status', body: 'Use fundev_status to inspect rules, skills and the work item without advancing the workflow.' },
    { title: 'Verify the product version', body: 'Packaging checks the project manifest against the PRD, architecture, changelog and release notes.' },
  ],
  smokeTitle: 'Smoke validation',
  smokeCode:
    '# slash hosts\n/fundev "Do not start coding. Reply only with SMOKE_OK and explain that you will do research first, then generate the three core docs, then wait for confirmation."\n\n# non-slash hosts\nfundev: Do not start coding. Reply only with SMOKE_OK and explain that you will do research first, then generate the three core docs, then wait for confirmation.',
};

function SectionShell({
  id,
  icon: Icon,
  label,
  title,
  body,
  children,
}: {
  id: string;
  icon: LucideIcon;
  label: string;
  title: string;
  body: string;
  children: React.ReactNode;
}) {
  return (
    <section id={id} className="scroll-mt-24 border-b border-border-default/70 pb-10 last:border-b-0 last:pb-0">
      <div className="mb-6 flex items-start gap-4">
        <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl border border-border-default bg-bg-tertiary text-accent-blue">
          <Icon size={20} />
        </div>
        <div className="max-w-4xl">
          <p className="mb-2 text-xs font-mono uppercase tracking-[0.22em] text-accent-blue">{label}</p>
          <h2 className="mb-3 text-2xl font-bold tracking-tight text-text-primary sm:text-[2rem]">{title}</h2>
          <p className="text-[15px] leading-8 text-text-secondary">{body}</p>
        </div>
      </div>
      {children}
    </section>
  );
}

export function DocsPageContent({ locale = 'zh' }: { locale?: SiteLocale }) {
  const content = locale === 'en' ? enContent : zhContent;
  const homeHref = localizedPath(locale, '/');
  const stages = getWorkflowStages(locale);

  return (
    <main className="min-h-screen bg-bg-primary pt-14" id="main-content" lang={locale}>
      <section className="border-b border-border-muted bg-bg-primary">
        <div className="mx-auto w-full max-w-[1380px] px-4 py-14 sm:px-6 lg:px-8 lg:py-16">
          <div className="grid gap-8 lg:grid-cols-[minmax(0,1fr)_340px]">
            <div className="max-w-[860px]">
              <div className="mb-5 flex flex-wrap items-center gap-2">
                <Badge variant="version">{content.heroKicker}</Badge>
                <Badge variant="certified">{RELEASE_TAG} · {locale === 'en' ? 'Released' : '已发布'}</Badge>
                <Badge variant="compatible">{locale === 'en' ? 'Bilingual' : '中英双语'}</Badge>
              </div>
              <h1 className="max-w-[900px] text-4xl font-bold leading-[1.08] tracking-tight text-text-primary sm:text-5xl lg:text-[3.5rem]">
                {content.heroTitle}
              </h1>
              <p className="mt-5 max-w-[760px] text-lg leading-8 text-text-secondary">{content.heroBody}</p>
              <div className="mt-8 flex flex-wrap gap-3">
                <Link
                  href="#first-minutes"
                  className="liquid-action-primary inline-flex items-center gap-2 rounded-xl px-5 py-3 text-sm font-semibold"
                >
                  {locale === 'en' ? 'Open the first 5 minutes' : '先看首次使用'}
                  <ArrowRight size={16} />
                </Link>
                <Link
                  href="#install"
                  className="liquid-action-secondary inline-flex items-center gap-2 rounded-xl px-5 py-3 text-sm font-semibold"
                >
                  {locale === 'en' ? 'Open install guide' : '查看安装方式'}
                </Link>
                <Link
                  href={homeHref}
                  className="inline-flex items-center gap-2 rounded-xl border border-border-default px-5 py-3 text-sm font-semibold text-text-secondary transition-colors hover:bg-bg-tertiary hover:text-text-primary"
                >
                  {locale === 'en' ? 'Back to website' : '返回官网'}
                </Link>
              </div>
            </div>

            <div className="rounded-[24px] border border-border-default bg-bg-secondary p-5">
              <div className="mb-4 flex items-center justify-between gap-3">
                <div className="flex items-center gap-2 text-sm font-semibold text-text-primary">
                  <Sparkles size={16} className="text-accent-blue" />
                  {locale === 'en' ? 'Install command' : '安装指令'}
                </div>
                <Badge variant="default">{locale === 'en' ? 'Two steps' : '两步接入'}</Badge>
              </div>
              <p className="mb-5 text-sm leading-7 text-text-secondary">
                {locale === 'en'
                  ? `Install the CLI once per user. Run fundev at each project root to select your coding tool.`
                  : `每个用户只需安装一次 CLI。每个项目首次接入时，在根目录运行 fundev，选择编程工具。`}
              </p>
              <div className="rounded-2xl border border-border-default bg-bg-primary p-4">
                <CopyCommand command={INSTALL_COMMAND} locale={locale} className="w-full" />
                <div className="mt-3">
                  <CodeBlock
                    locale={locale}
                    code={locale === 'en' ? '# At the project root\nfundev' : '# 在项目根目录运行\nfundev'}
                    filename={locale === 'en' ? 'Install' : '安装'}
                    className="bg-bg-primary"
                  />
                </div>
              </div>
            </div>
          </div>

        </div>
      </section>

      <section className="mx-auto w-full max-w-[1380px] px-4 py-10 sm:px-6 lg:px-8 lg:py-14">
        <div className="grid gap-8 xl:grid-cols-[220px_minmax(0,860px)]">
          <aside className="hidden xl:block">
            <div className="sticky top-24 rounded-[24px] border border-border-default bg-bg-secondary p-4">
              <div className="mb-3 text-xs font-mono uppercase tracking-[0.18em] text-text-muted">
                {locale === 'en' ? 'On this page' : '本页目录'}
              </div>
              <nav className="space-y-1.5">
                {content.sections.map((section) => {
                  const Icon = section.icon;
                  return (
                    <a
                      key={section.id}
                      href={`#${section.id}`}
                      className="flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm text-text-secondary transition-colors hover:bg-bg-tertiary hover:text-text-primary"
                    >
                      <Icon size={15} className="text-accent-blue" />
                      <span>{section.label}</span>
                    </a>
                  );
                })}
              </nav>
            </div>
          </aside>

          <div className="space-y-8">
            <SectionShell id="highlights" icon={Zap} label={content.sections[0].label} title={content.highlightsTitle} body={content.highlightsBody}>
              <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
                {content.highlightsCards.map((card) => (
                  <div key={card.title} className="rounded-2xl border border-border-default bg-bg-secondary p-5">
                    <h3 className="mb-2 text-base font-semibold text-text-primary">{card.title}</h3>
                    <p className="text-sm leading-7 text-text-secondary">{card.body}</p>
                  </div>
                ))}
              </div>
            </SectionShell>

            <SectionShell id="governance" icon={BookOpen} label={content.sections[1].label} title={content.governanceTitle} body={content.governanceBody}>
              <div className="grid gap-4 lg:grid-cols-2">
                {content.governanceCards.map((item) => (
                  <div key={item.title} className="rounded-2xl border border-border-default bg-bg-secondary p-5">
                    <h3 className="mb-2 text-base font-semibold text-text-primary">{item.title}</h3>
                    <p className="text-sm leading-7 text-text-secondary">{item.body}</p>
                  </div>
                ))}
              </div>
            </SectionShell>

            <SectionShell id="install" icon={Package} label={content.sections[2].label} title={content.installTitle} body={content.installBody}>
              <div className="grid gap-4 lg:grid-cols-[minmax(0,0.9fr)_minmax(0,1.1fr)]">
                <div className="rounded-2xl border border-border-default bg-bg-secondary p-5">
                  <h3 className="mb-4 text-lg font-semibold text-text-primary">{locale === 'en' ? 'Installation notes' : '安装说明'}</h3>
                  <ul className="space-y-3 text-sm leading-7 text-text-secondary">
                    {content.installBullets.map((bullet) => (
                      <li key={bullet} className="flex gap-3">
                        <span className="mt-2 h-1.5 w-1.5 rounded-full bg-accent-blue" />
                        <span>{bullet}</span>
                      </li>
                    ))}
                  </ul>
                </div>
                <div className="min-w-0 space-y-3">
                  <CodeBlock locale={locale} code={content.installCode} filename={locale === 'en' ? 'Terminal' : '终端'} />
                  <p className="text-sm leading-6 text-text-secondary">
                    {locale === 'en' ? 'Install user skills only and leave the project unchanged.' : '仅安装用户技能，保留现有项目文件和钩子。'}
                  </p>
                  <CopyCommand command={USER_SKILLS_COMMAND} locale={locale} />
                  <p className="text-sm leading-6 text-text-secondary">
                    {locale === 'en'
                      ? 'Optional user-level sharing — use this command instead of step 2.'
                      : '可选用户级共享。需要跨项目共享时，第二步改用下方命令。'}
                  </p>
                  <CopyCommand command={USER_SETUP_COMMAND} locale={locale} />
                </div>
              </div>
              <div id="dsh-setup" className="mt-5 scroll-mt-24 space-y-3 rounded-2xl border border-border-default bg-bg-secondary p-5 text-sm leading-7 text-text-secondary [overflow-wrap:anywhere]">
                <h3 className="text-lg font-semibold text-text-primary">
                  {locale === 'zh' ? '安装并启用 DeepSeek Harness 插件' : 'Set up the DeepSeek Harness plugin'}
                </h3>
                {locale === 'zh' ? (
                  <>
                    <p>在项目根目录运行 <code>fundev install --host dsh --with-dsh-plugin</code>。打开 DSH 的「插件 → 添加插件」，选择终端显示的目录，启用 <code>fundev-dsh</code> 并重启。新开会话，调用 <code>fundev_status</code> 检查接入情况。</p>
                    <p>也可以在 DSH 添加并启用 fundev-dsh 插件，首次提交需求时确认接入。若希望从终端启用，先打开一次 DSH 并完全退出，再运行 <code>fundev install --host dsh --enable-dsh-plugin</code>。</p>
                  </>
                ) : (
                  <>
                    <p>Run <code>fundev install --host dsh --with-dsh-plugin</code> in your project. In DSH, open <strong>Plugins → Add plugin</strong>, select the directory shown in the terminal and enable <code>fundev-dsh</code>. Restart DSH and run <code>fundev_status</code> in a new session to check that it’s working.</p>
                    <p>You can also enable fundev-dsh in DSH, then approve setup when you send your first request. For terminal setup, open DSH once, quit it completely and run <code>fundev install --host dsh --enable-dsh-plugin</code>.</p>
                  </>
                )}
                <a className="inline-flex items-center gap-1 font-medium text-accent-blue hover:underline" href={`${GITHUB_REPO_URL}/blob/main/docs/DSH_PLUGIN.md`}>
                  {locale === 'zh' ? '插件配置与故障排查' : 'Configuration and troubleshooting'}
                  <ArrowRight size={14} aria-hidden="true" />
                </a>
              </div>
            </SectionShell>

            <SectionShell id="first-minutes" icon={Sparkles} label={content.sections[3].label} title={content.firstMinutesTitle} body={content.firstMinutesBody}>
              <div className="grid gap-4 lg:grid-cols-2">
                {content.firstMinutesCards.map((card) => (
                  <div key={card.title} className="rounded-2xl border border-border-default bg-bg-secondary p-5">
                    <h3 className="mb-3 text-lg font-semibold text-text-primary">{card.title}</h3>
                    <p className="mb-4 text-sm leading-7 text-text-secondary">{card.body}</p>
                    <ul className="space-y-2 text-sm text-text-secondary">
                      {card.bullets.map((bullet) => (
                        <li key={bullet} className="flex gap-2">
                          <Sparkles size={16} className="mt-1 text-accent-blue" />
                          <span>{bullet}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                ))}
              </div>
            </SectionShell>

            <SectionShell id="surfaces" icon={Boxes} label={content.sections[4].label} title={content.surfacesTitle} body={content.surfacesBody}>
              <div className="grid gap-4 lg:grid-cols-2">
                {content.surfaces.map((surface) => (
                  <div key={surface.title} className="rounded-2xl border border-border-default bg-bg-secondary p-5">
                    <h3 className="mb-3 text-lg font-semibold text-text-primary">{surface.title}</h3>
                    <p className="mb-4 text-sm leading-7 text-text-secondary">{surface.body}</p>
                    <ul className="space-y-2 text-sm text-text-secondary">
                      {surface.points.map((point) => (
                        <li key={point} className="flex gap-2">
                          <span className="mt-2 h-1.5 w-1.5 rounded-full bg-accent-blue" />
                          <span>{point}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                ))}
              </div>
            </SectionShell>

            <SectionShell id="triggers" icon={Command} label={content.sections[5].label} title={content.triggerTitle} body={content.triggerBody}>
              <div className="space-y-4">
                {content.triggerCards.map((card) => (
                  <div key={card.title} className="rounded-2xl border border-border-default bg-bg-secondary p-5">
                    <div className="mb-3 flex items-center justify-between gap-3">
                      <h3 className="text-lg font-semibold text-text-primary">{card.title}</h3>
                      <Badge variant={card.variant}>{card.variant === 'certified'
                        ? (locale === 'en' ? 'Slash command' : '斜杠命令')
                        : (locale === 'en' ? 'Text trigger' : '文本触发')}</Badge>
                    </div>
                    <div className="mb-4 rounded-xl border border-border-default bg-bg-primary px-4 py-3 font-mono text-sm text-accent-blue">{card.command}</div>
                    <p className="mb-4 text-sm leading-7 text-text-secondary">{card.note}</p>
                    <div className="flex flex-wrap gap-2">
                      {card.hosts.map((host) => (
                        <Badge key={host} variant="default" className="font-mono">{host}</Badge>
                      ))}
                    </div>
                  </div>
                ))}
              </div>
            </SectionShell>

            <SectionShell id="hosts" icon={Terminal} label={content.sections[6].label} title={content.matrixTitle} body={content.matrixBody}>
              <div className="space-y-4">
                {HOST_MATRIX_GROUPS.map(({ key, hosts }) => (
                  <div key={key} className="rounded-2xl border border-border-default bg-bg-secondary p-5">
                    <div className="mb-5 flex items-center justify-between gap-3">
                      <h3 className="text-lg font-semibold text-text-primary">{HOST_CATEGORY_TITLES[key][locale]}</h3>
                      <Badge variant="version">{hosts.length}</Badge>
                    </div>
                    <div className="space-y-3">
                      {hosts.map((host) => {
                        const entry = hostTriggerLabel(host, locale);
                        return (
                          <div key={host.name} className="rounded-xl border border-border-default bg-bg-primary p-4">
                            <div className="mb-2 flex items-center justify-between gap-3">
                              <div className="font-mono text-sm text-text-primary">{host.name}</div>
                              <Badge variant={host.integration}>
                                {HOST_INTEGRATION_LABELS[host.integration][locale]}
                              </Badge>
                            </div>
                            <p className="mb-2 text-xs text-text-secondary">{locale === 'zh' ? '运行等级' : 'Runtime'} · {HOST_INTEGRATION_LABELS[host.runtime][locale]}</p>
                            <div className="mb-2 font-mono text-xs text-accent-blue">{hostFirstPrompt(host, locale)}</div>
                            {entry && <p className="mb-2 text-xs text-text-secondary">{entry}</p>}
                            <div className="text-sm leading-6 text-text-secondary [overflow-wrap:anywhere]">{host.protocol[locale]}</div>
                          </div>
                        );
                      })}
                    </div>
                  </div>
                ))}
              </div>
            </SectionShell>

            <SectionShell id="pipeline" icon={Workflow} label={content.sections[7].label} title={content.pipelineTitle} body={content.pipelineBody}>
              <div className="space-y-4">
                {stages.map((stage, index) => (
                  <div key={stage.id} className="grid gap-4 rounded-2xl border border-border-default bg-bg-secondary p-5 lg:grid-cols-[88px_minmax(0,1fr)]">
                    <div className="flex items-center gap-3 lg:block">
                      <div className="inline-flex h-12 w-12 items-center justify-center rounded-2xl border border-border-default bg-bg-tertiary font-mono text-sm text-accent-blue">
                        {String(index + 1).padStart(2, '0')}
                      </div>
                      {index < stages.length - 1 ? <div className="hidden h-10 w-px translate-x-6 bg-border-default lg:block" /> : null}
                    </div>
                    <div>
                      <h3 className="mb-2 text-lg font-semibold text-text-primary">{stage.label}</h3>
                      <p className="text-sm leading-7 text-text-secondary">{content.pipelineDescriptions[stage.id]}</p>
                    </div>
                  </div>
                ))}
              </div>
            </SectionShell>

            <SectionShell id="control" icon={RefreshCw} label={content.sections[8].label} title={content.controlTitle} body={content.controlBody}>
              <div className="grid gap-4 lg:grid-cols-3">
                {content.controlCards.map((card) => (
                  <div key={card.title} className="rounded-2xl border border-border-default bg-bg-secondary p-5">
                    <h3 className="mb-3 text-lg font-semibold text-text-primary">{card.title}</h3>
                    <p className="mb-4 text-sm leading-7 text-text-secondary">{card.body}</p>
                    <CodeBlock locale={locale} code={card.code} filename={locale === 'en' ? 'Control' : '控制'} />
                  </div>
                ))}
              </div>
            </SectionShell>

            <SectionShell id="operations" icon={FolderTree} label={content.sections[9].label} title={content.operationsTitle} body={content.operationsBody}>
              <div className="space-y-4">
                {content.operationsCards.map((card) => (
                  <div key={card.title} className="rounded-2xl border border-border-default bg-bg-secondary p-5">
                    <h3 className="mb-3 text-lg font-semibold text-text-primary">{card.title}</h3>
                    <p className="mb-4 text-sm leading-7 text-text-secondary">{card.body}</p>
                    <ul className="space-y-2 text-sm text-text-secondary">
                      {card.bullets.map((bullet) => (
                        <li key={bullet} className="flex gap-2">
                          <Search size={16} className="mt-1 text-accent-blue" />
                          <span>{bullet}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                ))}
              </div>
            </SectionShell>

            <SectionShell id="commands" icon={Package} label={content.sections[10].label} title={content.commandsTitle} body={content.commandsBody}>
              <p className="mb-4 text-sm">
                <a className="text-accent-blue hover:underline" href={`${GITHUB_REPO_URL}/blob/main/docs/INSTALL_OPTIONS.md`}>
                  {locale === 'en' ? 'Installation and upgrade guide' : '安装与升级指南'}
                </a>
              </p>
              <div className="space-y-4">
                {content.commands.map((command) => (
                  <div key={command.title} className="rounded-2xl border border-border-default bg-bg-secondary p-5">
                    <h3 className="mb-4 text-lg font-semibold text-text-primary">{command.title}</h3>
                    <CodeBlock locale={locale} code={command.code} filename={command.filename} />
                  </div>
                ))}
              </div>
            </SectionShell>

            <SectionShell id="troubleshooting" icon={LifeBuoy} label={content.sections[11].label} title={content.troubleshootingTitle} body={content.troubleshootingBody}>
              <div className="space-y-4">
                <div className="rounded-2xl border border-border-default bg-bg-secondary p-5">
                  <h3 className="mb-4 text-lg font-semibold text-text-primary">{locale === 'en' ? 'Troubleshooting order' : '排查顺序'}</h3>
                  <ol className="space-y-3 text-sm leading-7 text-text-secondary">
                    {content.troubleshootingSteps.map((step, index) => (
                      <li key={step} className="flex gap-3">
                        <span className="inline-flex h-6 w-6 shrink-0 items-center justify-center rounded-full border border-border-default bg-bg-tertiary font-mono text-xs text-accent-blue">
                          {index + 1}
                        </span>
                        <span>{step}</span>
                      </li>
                    ))}
                  </ol>
                  <div className="mt-6 border-t border-border-default pt-6">
                    <h3 className="mb-4 text-lg font-semibold text-text-primary">{content.smokeTitle}</h3>
                    <CodeBlock locale={locale} code={content.smokeCode} filename={locale === 'en' ? 'Smoke test' : '安装自检'} />
                  </div>
                </div>
              </div>
            </SectionShell>
          </div>
        </div>
      </section>
    </main>
  );
}
