import { Archive, BadgeCheck, BookCopy, PackageCheck, ShieldCheck, Users } from 'lucide-react';
import { STATS } from '@/lib/constants';
import type { SiteLocale } from '@/lib/site-locale';
import styles from './HomepageSections.module.css';

const PROOF = {
  zh: {
    title: '可核对的交付证据',
    body: '运行验证、质量报告与交付归档都会保存下来，便于审查和交接。',
    items: [
      { icon: BadgeCheck, title: 'MIT 开源，PyPI 发布', body: '默认从 PyPI 安装指定版本。PyPI 提供发行包和文件校验和，公开代码可用于追溯发布版本。' },
      { icon: PackageCheck, title: '多宿主接入与验收中心', body: '同一套治理逻辑可安装到 CLI 和 IDE 宿主，并通过 Host Validation Center 跟踪前置条件、运行时验收和交付就绪状态。' },
      { icon: BookCopy, title: '本地知识库优先', body: 'knowledge/ 和 knowledge bundle 会优先进入 research、三文档、Spec、质量与交付。' },
      { icon: ShieldCheck, title: 'UI Review、Spec Quality 与 Release Readiness', body: '运行验证、质量门禁、Spec Quality 和发布检查都会明确产出结果，方便判断项目是否达到交付标准。' },
      { icon: Archive, title: '交付产物可审计', body: 'Repo Map、Dependency Graph、Impact Analysis、Regression Guard、Proof Pack 等交付证据都会落盘，便于复盘、交接和审查。' },
      { icon: Users, title: '11 位领域专家协作', body: 'PRODUCT、PM、ARCHITECT、UI、UX、SECURITY、CODE、DBA、QA、DEVOPS 和 RCA 共 11 位专家按阶段分工，以各自专业标准约束宿主产出。' },
    ],
  },
  en: {
    title: 'Evidence you can review',
    body: 'Runtime verification, quality reports, and delivery archives stay available for review and handoff.',
    items: [
      { icon: BadgeCheck, title: 'MIT open source and PyPI distribution', body: 'Install a pinned version from PyPI by default. PyPI lists the packages and their checksums, and the source code is public.' },
      { icon: PackageCheck, title: 'Multi-host integration and validation', body: 'The same governance model installs into CLI and IDE hosts, while the Host Validation Center tracks prerequisites, runtime acceptance, and delivery readiness.' },
      { icon: BookCopy, title: 'Local knowledge first', body: 'knowledge/ and knowledge bundles are reused in research, the three core docs, spec generation, quality, and delivery.' },
      { icon: ShieldCheck, title: 'UI Review, Spec Quality, and Release Readiness', body: 'The work is not done when code is generated. It must pass runtime validation, quality gates, spec-quality scoring, and release checks.' },
      { icon: Archive, title: 'Auditable delivery artifacts', body: 'Repo Map, Dependency Graph, Impact Analysis, Regression Guard, Proof Pack, and release artifacts are written to disk.' },
      { icon: Users, title: '11 Domain Experts Collaborating', body: 'The 11 experts—PRODUCT, PM, ARCHITECT, UI, UX, SECURITY, CODE, DBA, QA, DEVOPS, and RCA—govern their respective stages and hold host output to professional standards.' },
    ],
  },
} as const;

export function SocialProofBand({ locale = 'zh' }: { locale?: SiteLocale }) {
  const proof = PROOF[locale];

  return (
    <section className={styles.section} aria-labelledby="trust-title">
      <div className={styles.shell}>
        <div className={`${styles.sectionHeader} ${styles.splitHeader}`}>
          <h2 id="trust-title" className="text-3xl font-semibold tracking-tight text-text-primary sm:text-4xl">{proof.title}</h2>
          <p className="text-base leading-relaxed text-text-secondary">{proof.body}</p>
        </div>

        <dl className={`${styles.surface} ${styles.metrics} grid sm:grid-cols-3`}>
          {STATS[locale].map((stat) => (
            <div key={stat.label} className="flex flex-col px-5 py-4 sm:py-5">
              <dt className="order-last mt-1 text-sm text-text-secondary">{stat.label}</dt>
              <dd className="text-3xl font-semibold font-mono text-text-primary">{stat.value}</dd>
            </div>
          ))}
        </dl>

        <div className="mt-6 grid gap-5 md:grid-cols-2 lg:grid-cols-3">
          {proof.items.map((item) => {
            const Icon = item.icon;
            return (
              <article key={item.title} className={`${styles.surface} p-5 sm:p-6`}>
                <div className={`${styles.iconWell} mb-4 text-accent-blue`}>
                  <Icon size={20} aria-hidden="true" />
                </div>
                <h3 className="mb-3 text-xl font-semibold text-text-primary">{item.title}</h3>
                <p className="text-sm leading-7 text-text-secondary">{item.body}</p>
              </article>
            );
          })}
        </div>
      </div>
    </section>
  );
}
