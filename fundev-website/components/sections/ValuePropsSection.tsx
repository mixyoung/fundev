import { Bot, FileCheck2, ShieldCheck } from 'lucide-react';
import { PREFERRED_HOST } from '@/lib/constants';
import type { SiteLocale } from '@/lib/site-locale';
import styles from './HomepageSections.module.css';

const COPY = {
  zh: {
    title: '从 AI 编码到可审查的交付',
    body: '宿主负责执行开发。Fundev 把研究、确认和交付要求组织成统一的工作流程。',
    cards: [
      {
        icon: Bot,
        title: '宿主负责模型和编码',
        body: `${PREFERRED_HOST.name}、Claude Code、Codex、Grok Build 和 Trae 等宿主负责联网、调用工具、改代码和运行项目。`,
      },
      {
        icon: ShieldCheck,
        title: 'Fundev 负责流程治理',
        body: '先研究需求、撰写三份核心文档并等待确认，再编写规范、实现前后端、通过质量门禁并交付。',
      },
      {
        icon: FileCheck2,
        title: '输出是可审计交付资产',
        body: '三份核心文档、规范、运行验证、质量报告和交付归档都有可核对的记录。',
      },
    ],
  },
  en: {
    title: 'From AI coding to reviewable delivery',
    body: 'The host carries out the development work. Fundev gives research, approvals, and delivery requirements a shared workflow.',
    cards: [
      {
        icon: Bot,
        title: 'The host handles models and coding',
        body: `Hosts such as ${PREFERRED_HOST.name}, Claude Code, Codex, Grok Build, and Trae handle browsing, tool calls, file edits, and runtime execution.`,
      },
      {
        icon: ShieldCheck,
        title: 'Fundev handles process governance',
        body: 'The host researches the request, writes the three core documents, and waits for approval before writing the specification, implementing, running quality checks, and delivering.',
      },
      {
        icon: FileCheck2,
        title: 'The output is auditable delivery assets',
        body: 'The three core documents, specification, runtime verification, quality reports, and delivery archives stay available for review.',
      },
    ],
  },
} as const;

export function ValuePropsSection({ locale = 'zh' }: { locale?: SiteLocale }) {
  const copy = COPY[locale];
  return (
    <section id="features" className={styles.section} aria-labelledby="why-title">
      <div className={styles.shell}>
        <div className={`${styles.sectionHeader} ${styles.splitHeader}`}>
          <h2 id="why-title" className="text-3xl font-semibold tracking-tight text-text-primary sm:text-4xl">{copy.title}</h2>
          <p className="text-base leading-relaxed text-text-secondary">{copy.body}</p>
        </div>

        <div className="grid gap-5 lg:grid-cols-3">
          {copy.cards.map((card) => {
            const Icon = card.icon;
            return (
              <article key={card.title} className={`${styles.surface} p-5 sm:p-6`}>
                <div className={`${styles.iconWell} mb-4 text-accent-blue`}>
                  <Icon size={20} aria-hidden="true" />
                </div>
                <h3 className="mb-3 text-xl font-semibold text-text-primary">{card.title}</h3>
                <p className="text-sm leading-7 text-text-secondary">{card.body}</p>
              </article>
            );
          })}
        </div>
      </div>
    </section>
  );
}
