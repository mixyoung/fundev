import { Bot, FileCheck2, ShieldCheck } from 'lucide-react';
import { PREFERRED_HOST } from '@/lib/constants';
import type { SiteLocale } from '@/lib/site-locale';
import styles from './HomepageSections.module.css';

const COPY = {
  zh: {
    title: 'AI 能写代码，软件怎样才算完成？',
    body: '一节课只剩一个名额，两个人同时预约。页面能打开，能证明最后只会有一个人预约成功吗？',
    cards: [
      { icon: Bot, title: '你决定产品规则', body: '谁先取得名额？另一位学员能否候补？先把选择写进需求和验收标准。' },
      { icon: ShieldCheck, title: 'Fundev 管理研发流程', body: '把工程知识带到每个阶段，明确当前任务、必需成果和继续条件。需要确认时，流程停下来等你决定。' },
      { icon: FileCheck2, title: 'AI 实现并验证', body: `在 ${PREFERRED_HOST.name}、Claude Code 或 Codex 中实现预约逻辑，检查并发结果，留下供你验收的记录。` },
    ],
  },
  en: {
    title: 'AI can write code. How do you know the software works?',
    body: 'Two people try to book the last seat. A page that loads tells you little about who gets it.',
    cards: [
      { icon: Bot, title: 'You decide the rules', body: 'Who gets the seat? Can the other person join a waiting list? Define the expected behavior before building.' },
      { icon: ShieldCheck, title: 'Fundev guides the work', body: 'Apply engineering practices at each stage. Review the required outputs and decide when the work can proceed.' },
      { icon: FileCheck2, title: 'Your coding tool runs the checks', body: `Use ${PREFERRED_HOST.name}, Claude Code or Codex to build the feature, test concurrent requests and record the results.` },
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
