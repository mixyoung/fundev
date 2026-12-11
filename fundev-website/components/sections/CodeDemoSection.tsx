'use client';
import { useRef, useState, type KeyboardEvent } from 'react';
import { ArrowRight, Download, FileText, Play } from 'lucide-react';
import type { LucideIcon } from 'lucide-react';
import Link from 'next/link';
import { CodeBlock } from '@/components/ui/CodeBlock';
import { CopyCommand } from '@/components/ui/CopyCommand';
import { TerminalWindow } from '@/components/ui/TerminalWindow';
import { INSTALL_COMMAND, PREFERRED_HOST } from '@/lib/constants';
import { cn } from '@/lib/utils';
import { localizedPath, type SiteLocale } from '@/lib/site-locale';
import styles from './HomepageSections.module.css';

const TAB_ICONS: LucideIcon[] = [Download, Play, FileText];

const TABS = {
  zh: [
    {
      id: 'five-minute',
      label: '5 分钟上手',
    },
    {
      id: 'host-first',
      label: '回宿主开工',
      filename: 'Host trigger',
      code: `# ${PREFERRED_HOST.name}（Slash 宿主）
/fundev 开发一个可交付的项目

# Codex CLI
$fundev

# Codex App/Desktop
# 从 / 列表选择 fundev

# 文本宿主
fundev: 开发一个可交付的项目

# 第一轮不是直接写码
# 1. 先 research
# 2. 再写 research / PRD / Architecture / UIUX
# 3. 三文档完成后暂停，等你确认`,
    },
    {
      id: 'artifacts',
      label: '关键落盘',
      filename: 'output/',
      code: `output/<project>-research.md
output/<project>-prd.md
output/<project>-architecture.md
output/<project>-uiux.md
.fundev/changes/<change>/proposal.md
.fundev/changes/<change>/tasks.md
output/<project>-frontend-runtime.json
output/delivery/manifest.json`,
    },
  ],
  en: [
    {
      id: 'five-minute',
      label: 'Five-minute path',
    },
    {
      id: 'host-first',
      label: 'Back into the host',
      filename: 'Host trigger',
      code: `# ${PREFERRED_HOST.name} (slash entry)
/fundev Build a shippable product

# Codex CLI
$fundev

# Codex App/Desktop
# choose fundev from the / list

# Text-first hosts
fundev: Build a shippable product

# The first pass is not coding
# 1. research
# 2. research / PRD / Architecture / UIUX
# 3. stop and wait for approval before Spec or implementation`,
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
output/delivery/manifest.json`,
    },
  ],
} as const;

const COPY = {
  zh: {
    title: '从终端接入，回宿主开始开发',
    body: '安装器会给出推荐宿主、标准与竞赛流程的首句，以及接入自检和官方工作流检查。回到宿主后，从研究开始。',
    docs: '查看完整文档',
  },
  en: {
    title: 'Set up in the terminal, then work in your host',
    body: 'The installer prints a recommended host, the first prompts for standard and competition workflows, and the checks to run after setup. Return to your host to begin research.',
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
    <section className={styles.section} aria-labelledby="workflow-demo-title">
      <div className={styles.shell}>
        <div className={`${styles.sectionHeader} ${styles.splitHeader}`}>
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
                <TerminalWindow locale={locale} />
                <CopyCommand command={INSTALL_COMMAND} locale={locale} className="max-w-full sm:justify-self-start" />
              </div>
            ) : (
              <CodeBlock code={active.code} filename={active.filename} />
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
