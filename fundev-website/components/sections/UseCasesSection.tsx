import { Boxes, RefreshCw, Rocket, ShieldAlert } from 'lucide-react';
import type { SiteLocale } from '@/lib/site-locale';
import styles from './HomepageSections.module.css';

const COPY = {
  zh: {
    title: '使用场景',
    cards: [
      { icon: Rocket, title: '从 0 到 1 做 MVP', body: '输入需求后，先研究同类产品，再生成三文档、Spec 和前端验证，快速做出可演示、可验证的 MVP。'},
      { icon: RefreshCw, title: '接手已有项目继续开发', body: '先生成代码库地图、依赖图和改动影响范围，再补文档、回归守卫和约束，让宿主按流水线接手。'},
      { icon: Boxes, title: '统一团队里的 AI 开发流程', body: '不同成员可以继续使用各自习惯的宿主，但 Fundev 统一触发方式、协议面、质量门禁、交付产物，以及跨阶段回退与恢复命令。'},
      { icon: ShieldAlert, title: '把宿主从直接写代码拉回商业交付路径', body: '当宿主倾向于直接开始开发时，Fundev 强制它先 research、先三文档、先确认，再进入实现，并在修 bug 时走专门的轻量补丁路径。'},
    ],
  },
  en: {
    title: 'Use cases',
    cards: [
      { icon: Rocket, title: 'Build an MVP from zero to one', body: 'Start with similar-product research, then generate the three core docs, the spec, and frontend validation to ship a demoable MVP fast.'},
      { icon: RefreshCw, title: 'Take over an existing project', body: 'Generate a repo map, inspect the dependency graph and impact radius, then rebuild constraints, regression guard, and docs before the host starts changing code.'},
      { icon: Boxes, title: 'Standardize AI development across a team', body: 'Different members can keep their preferred hosts while Fundev standardizes triggers, protocol surfaces, quality gates, delivery outputs, and workflow control commands.'},
      { icon: ShieldAlert, title: 'Pull the host back from direct coding into a delivery path', body: 'When the host wants to jump into implementation, Fundev forces research, the three core docs, approval, and only then implementation, while bugfix work follows a dedicated lightweight patch path.'},
    ],
  },
} as const;

export function UseCasesSection({ locale = 'zh' }: { locale?: SiteLocale }) {
  const copy = COPY[locale];
  return (
    <section className={`${styles.section} ${styles.soft}`} aria-labelledby="use-cases-title">
      <div className={styles.shell}>
        <div className={styles.sectionHeader}>
          <h2 id="use-cases-title" className="text-3xl font-semibold tracking-tight text-text-primary sm:text-4xl">{copy.title}</h2>
        </div>

        <div className="grid gap-5 md:grid-cols-2">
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
