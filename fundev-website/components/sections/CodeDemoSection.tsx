'use client';
import { useRef, useState, type KeyboardEvent } from 'react';
import { ArrowRight, Download, FileText, Play } from 'lucide-react';
import type { LucideIcon } from 'lucide-react';
import Link from 'next/link';
import { CodeBlock } from '@/components/ui/CodeBlock';
import { CopyCommand } from '@/components/ui/CopyCommand';
import { TerminalWindow } from '@/components/ui/TerminalWindow';
import { INSTALL_COMMAND, PREFERRED_HOST, USER_SKILLS_COMMAND, USER_SETUP_COMMAND } from '@/lib/constants';
import { cn } from '@/lib/utils';
import { localizedPath, type SiteLocale } from '@/lib/site-locale';
import styles from './HomepageSections.module.css';

const TAB_ICONS: LucideIcon[] = [Download, Play, FileText];

const TABS = {
  zh: [
    {
      id: 'five-minute',
      label: '安装与接入',
    },
    {
      id: 'host-first',
      label: '第一条需求',
      filename: '首句提示示例',
      code: `# ${PREFERRED_HOST.name}（斜杠命令）
/fundev 开发陶艺课预约系统，每节课 12 个名额，满员后开放候补

# Codex CLI
$fundev

# Codex 桌面端
# 从 / 列表选择 fundev

# 支持文本触发的宿主
fundev: 开发陶艺课预约系统，每节课 12 个名额，满员后开放候补

# 1. 完成需求研究
# 2. 拟定三份核心文档：产品需求、技术架构和界面设计
# 3. 等待你确认文档，再拟定规范`,
    },
    {
      id: 'artifacts',
      label: '关键输出文件',
      filename: 'output/',
      code: `output/<project>-research.md
output/<project>-prd.md
output/<project>-architecture.md
output/<project>-uiux.md
.fundev/changes/<change>/proposal.md
.fundev/changes/<change>/tasks.md
output/<project>-frontend-runtime.json
output/delivery/<project>-delivery-manifest.json`,
    },
  ],
  en: [
    {
      id: 'five-minute',
      label: 'Installation',
    },
    {
      id: 'host-first',
      label: 'First prompt',
      filename: 'Example first prompts',
      code: `# ${PREFERRED_HOST.name} (slash entry)
/fundev Build a pottery class booking app with 12 seats and a waiting list

# Codex CLI
$fundev

# Codex App/Desktop
# choose fundev from the / list

# Text-first hosts
fundev: Build a pottery class booking app with 12 seats and a waiting list

# 1. Complete research
# 2. Draft the three core documents: product requirements, architecture, and UI/UX
# 3. Wait for document approval before writing the specification`,
    },
    {
      id: 'artifacts',
      label: 'What gets written',
      filename: 'output/',
      code: `output/<project>-research.md
output/<project>-prd.md
output/<project>-architecture.md
output/<project>-uiux.md
.fundev/changes/<change>/proposal.md
.fundev/changes/<change>/tasks.md
output/<project>-frontend-runtime.json
output/delivery/<project>-delivery-manifest.json`,
    },
  ],
} as const;

const COPY = {
  zh: {
    title: '在你的项目中开始使用 Fundev',
    body: '准备好 Python 3.10 或更高版本和 uv。每个用户只需安装一次命令行工具。换项目时，在新项目根目录运行 fundev 并选择编程工具即可。',
    dsh: '使用 DeepSeek Harness？安装并启用 fundev-dsh 插件后，即可在会话中查询状态、按阶段控制写入。',
    dshGuide: '查看 DSH 安装步骤',
    install: '1. 为当前用户安装一次 CLI',
    installer: '2. 在项目根目录二选一',
    project: '仅当前项目（默认）',
    skills: '仅用户技能（不写项目文件）',
    shared: '当前项目 + 用户级共享（可选）',
    scope: '用户级共享会把编程工具支持的技能、规则和命令额外写入用户目录。新项目仍需单独接入。',
    scopeGuide: '查看安装范围',
    docs: '查看完整文档',
  },
  en: {
    title: 'Get started with Fundev',
    body: 'With uv and Python 3.10 or later, install the CLI once for your account. For each new project, run fundev at its root and choose your coding tool.',
    dsh: 'Using DeepSeek Harness? Install and enable fundev-dsh to check project status and control which files the agent can edit at each stage.',
    dshGuide: 'Set up the DSH plugin',
    install: '1. Install the CLI once per user',
    installer: '2. Choose one command at the project root',
    project: 'This project only (default)',
    skills: 'User skills only (leaves the project unchanged)',
    shared: 'Project + user-level sharing (optional)',
    scope: 'Sharing also installs supported skills, rules and commands in your user directory. Connect each new project separately.',
    scopeGuide: 'Check installation scope',
    docs: 'Read full docs',
  },
} as const;

export function CodeDemoSection({ locale = 'zh' }: { locale?: SiteLocale }) {
  const [activeTab, setActiveTab] = useState(0);
  const tabList = useRef<HTMLDivElement>(null);
  const tabs = TABS[locale];
  const copy = COPY[locale];
  const active = tabs[activeTab];

  function moveTab(event: KeyboardEvent<HTMLButtonElement>, index: number) {
    const last = tabs.length - 1;
    const targets: Record<string, number | undefined> = {
      ArrowRight: index === last ? 0 : index + 1,
      ArrowLeft: index === 0 ? last : index - 1,
      Home: 0,
      End: last,
    };
    const next = targets[event.key];
    if (next === undefined) return;
    event.preventDefault();
    setActiveTab(next);
    tabList.current?.querySelectorAll('button')[next]?.focus();
  }

  return (
    <section className={styles.section} id="install" aria-labelledby="workflow-demo-title">
      <div className={styles.shell}>
        <div className={`${styles.sectionHeader} ${styles.splitHeader}`}>
          <span id="get-started" className="scroll-mt-24" />
          <h2 id="workflow-demo-title" className="text-3xl font-semibold tracking-tight text-text-primary sm:text-4xl">{copy.title}</h2>
          <p className="text-base leading-relaxed text-text-secondary">{copy.body}</p>
        </div>

        <div className={`${styles.surface} p-3 sm:p-5`}>
          <div ref={tabList} className="mb-4 flex flex-wrap gap-2" role="tablist" aria-labelledby="workflow-demo-title">
            {tabs.map((tab, index) => {
              const Icon = TAB_ICONS[index];
              return (
                <button
                  key={tab.id}
                  id={`workflow-demo-tab-${tab.id}`}
                  type="button"
                  onClick={() => setActiveTab(index)}
                  onKeyDown={(event) => moveTab(event, index)}
                  className={cn(
                    'inline-flex items-center gap-2 rounded-full border px-3 py-2 text-sm font-medium transition-colors sm:px-4',
                    activeTab === index
                      ? 'border-accent-blue bg-bg-tertiary text-text-primary'
                      : 'border-border-default bg-bg-primary text-text-secondary hover:text-text-primary'
                  )}
                  role="tab"
                  aria-controls="workflow-demo-panel"
                  aria-selected={activeTab === index}
                  tabIndex={activeTab === index ? 0 : -1}
                >
                  <Icon size={15} aria-hidden="true" />
                  {tab.label}
                </button>
              );
            })}
          </div>

          <div id="workflow-demo-panel" role="tabpanel" aria-labelledby={`workflow-demo-tab-${active.id}`} tabIndex={0}>
            {active.id === 'five-minute' ? (
              <div className="grid gap-4">
                <p className="text-sm font-semibold text-text-primary">{copy.install}</p>
                <CopyCommand command={INSTALL_COMMAND} tone="liquid" locale={locale} />
                <p className="text-sm font-semibold text-text-primary">{copy.installer}</p>
                <div className="grid min-w-0 gap-4">
                  <div className="min-w-0 space-y-2" role="group" aria-label={copy.project}>
                    <p className="text-sm text-text-secondary">{copy.project}</p>
                    <CopyCommand command="fundev" locale={locale} />
                  </div>
                  <div className="min-w-0 space-y-2" role="group" aria-label={copy.skills}>
                    <p className="text-sm text-text-secondary">{copy.skills}</p>
                    <CopyCommand command={USER_SKILLS_COMMAND} locale={locale} />
                  </div>
                  <div className="min-w-0 space-y-2" role="group" aria-label={copy.shared}>
                    <p className="text-sm text-text-secondary">{copy.shared}</p>
                    <CopyCommand command={USER_SETUP_COMMAND} locale={locale} />
                  </div>
                </div>
                <p className="text-sm leading-6 text-text-secondary">
                  {copy.scope}{' '}
                  <Link href={localizedPath(locale, '/docs#install')} className="font-medium text-accent-blue hover:underline">
                    {copy.scopeGuide}
                  </Link>
                </p>
                <TerminalWindow locale={locale} />
                <p className="text-sm leading-6 text-text-secondary">
                  {copy.dsh}{' '}
                  <Link href={localizedPath(locale, '/docs#dsh-setup')} className="font-medium text-accent-blue hover:underline">
                    {copy.dshGuide}
                  </Link>
                </p>
              </div>
            ) : (
              <CodeBlock code={active.code} filename={active.filename} locale={locale} />
            )}
          </div>
        </div>

        <div className="mt-8">
          <Link href={localizedPath(locale, '/docs')} className="inline-flex items-center gap-2 text-sm font-medium text-accent-blue transition-colors hover:text-accent-blue-hover">
            {copy.docs}
            <ArrowRight size={14} aria-hidden="true" />
          </Link>
        </div>
      </div>
    </section>
  );
}
