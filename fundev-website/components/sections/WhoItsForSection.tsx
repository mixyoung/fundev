import { Briefcase, Rocket, UserRound } from 'lucide-react';
import { PREFERRED_HOST } from '@/lib/constants';
import type { SiteLocale } from '@/lib/site-locale';
import styles from './HomepageSections.module.css';

const COPY = {
  zh: {
    title: '个人开发者与团队',
    body: '把日常 AI 开发整理成方便回看、审查和交接的流程。',
    cards: [
      {
        icon: UserRound,
        title: 'AI coding 重度个人开发者',
        body: `你已经在使用 ${PREFERRED_HOST.name}、Claude Code、Codex、Grok Build 或 Trae，希望每次输出都更稳定、更完整。`,
      },
      {
        icon: Rocket,
        title: '小团队 / 创业团队',
        body: '你们要快速做 MVP、快速验证商业可行性，但不想让 AI 开发过程失控，也不想把代码和决策都埋进聊天记录里。',
      },
      {
        icon: Briefcase,
        title: '需要规范宿主开发流程的项目团队',
        body: '你们要让不同成员在不同宿主里保持同样的流程纪律、质量标准和交付证据。',
      },
    ],
  },
  en: {
    title: 'For individual developers and teams',
    body: 'Bring a repeatable review and handoff process to the AI development work you already do.',
    cards: [
      {
        icon: UserRound,
        title: 'Heavy AI coding individuals',
        body: `You already use ${PREFERRED_HOST.name}, Claude Code, Codex, Grok Build, or Trae and want more reliable, complete deliverables.`,
      },
      {
        icon: Rocket,
        title: 'Small teams and startup teams',
        body: 'You need to ship MVPs and test business viability fast, but you do not want the AI development process to drift or disappear into chat history.',
      },
      {
        icon: Briefcase,
        title: 'Project teams standardizing host workflows',
        body: 'You want different members using different hosts to follow the same process discipline, quality standards, and delivery evidence model.',
      },
    ],
  },
} as const;

export function WhoItsForSection({ locale = 'zh' }: { locale?: SiteLocale }) {
  const copy = COPY[locale];
  return (
    <section className={styles.section} aria-labelledby="who-title">
      <div className={styles.shell}>
        <div className={`${styles.sectionHeader} ${styles.splitHeader}`}>
          <h2 id="who-title" className="text-3xl font-semibold tracking-tight text-text-primary sm:text-4xl">{copy.title}</h2>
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
