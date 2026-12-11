import { Badge } from '@/components/ui/Badge';
import { HOST_COUNT, HOST_MATRIX_GROUPS, HOSTS, PREFERRED_HOST, type HostCategory, type HostStatus } from '@/lib/constants';
import type { SiteLocale } from '@/lib/site-locale';
import styles from './HomepageSections.module.css';

type DisplayStatus = 'recommended' | 'compatible';

const DISPLAY_BADGE_VARIANT: Record<DisplayStatus, 'certified' | 'compatible'> = {
  recommended: 'certified',
  compatible: 'compatible',
};

const CATEGORY_LABELS: Record<HostCategory, string> = {
  cli: 'CLI',
  ide: 'IDE',
  assistant: 'Desktop assistants',
};

const COPY = {
  zh: {
    title: `${HOST_COUNT} 个宿主的接入方式与首句`,
    body: '查看宿主分类、接入后会读取的内容，以及回到宿主时使用的第一句。',
    matrixTitle: '宿主矩阵',
    host: '宿主',
    protocol: '会先读什么',
    category: '分组',
    trigger: '宿主第一句',
    fit: '最适合',
    readiness: '状态',
    labels: { recommended: '推荐', compatible: '兼容' },
    dshTitle: PREFERRED_HOST.name,
    preferred: '首选宿主',
    dshBody: '已在 DSH 0.2.3-alpha.4 桌面验证插件装载、原生命令、写入门禁、回执与从研究到文档的流程。遮挡场景与 computer-use 授权目前受阻，待单独复核。',
  },
  en: {
    title: `Onboarding and first prompts for ${HOST_COUNT} hosts`,
    body: 'See which group each host belongs to, what Fundev loads on startup, and the first prompt to use in your host.',
    matrixTitle: 'Host matrix',
    host: 'Host',
    protocol: 'Loads first',
    category: 'Group',
    trigger: 'First prompt',
    fit: 'Best for',
    readiness: 'Status',
    labels: { recommended: 'Recommended', compatible: 'Compatible' },
    dshTitle: PREFERRED_HOST.name,
    preferred: 'Preferred host',
    dshBody: 'Plugin loading, native commands, write gates, receipts, and the research-to-docs flow were verified on DSH 0.2.3-alpha.4 Desktop. Obscured-window scenarios and computer-use authorization remain blocked and require separate verification.',
  },
} as const;

function hostDisplayStatus(host: { integration: HostStatus; runtime: HostStatus }): DisplayStatus {
  return host.integration === 'certified' || host.runtime === 'certified' ? 'recommended' : 'compatible';
}

function HostChip({ label }: { label: string }) {
  return <span className="rounded-full border border-border-default bg-bg-secondary px-3 py-1.5 text-sm text-text-primary">{label}</span>;
}

export function HostCompatSection({ locale = 'zh' }: { locale?: SiteLocale }) {
  const copy = COPY[locale];

  return (
    <section id="hosts" className={`${styles.section} ${styles.soft}`} aria-labelledby="hosts-title">
      <div className={styles.shell}>
        <div className={`${styles.sectionHeader} ${styles.splitHeader}`}>
          <h2 id="hosts-title" className="text-3xl font-semibold tracking-tight text-text-primary sm:text-4xl">{copy.title}</h2>
          <p className="text-base leading-relaxed text-text-secondary">{copy.body}</p>
        </div>

        <aside className={`${styles.surface} mb-5 p-5 sm:p-6`} aria-label={copy.dshTitle}>
          <div className="flex flex-wrap items-center gap-2">
            <h3 className="text-base font-semibold text-text-primary">{copy.dshTitle}</h3>
            <Badge variant="version">{copy.preferred}</Badge>
          </div>
          <p className="mt-2 max-w-4xl text-sm leading-7 text-text-secondary">{copy.dshBody}</p>
        </aside>

        <div className="grid gap-5 lg:grid-cols-3">
          {HOST_MATRIX_GROUPS.map((group) => (
            <article key={group.key} className={`${styles.surface} p-5 sm:p-6`}>
              <div className="mb-3 flex items-center justify-between gap-3">
                <h3 className="text-xl font-semibold text-text-primary">{group.title}</h3>
                <Badge variant="version">{group.label}</Badge>
              </div>
              <p className="mb-5 text-sm leading-7 text-text-secondary">
                {group.key === 'cli' ? (
                  locale === 'en'
                    ? 'CLI hosts are best when you want the shortest install-to-first-prompt path and a clear terminal or app companion workflow.'
                    : 'CLI 宿主最适合“装完就回当前会话开始做事”的路径，入口最短。'
                ) : group.key === 'ide' ? (
                  locale === 'en'
                    ? 'IDE hosts keep workspace context, rules, commands, and longer-running implementation loops together.'
                    : 'IDE 宿主更适合长时间停留在同一个工作区里做实现、返工和联调。'
                ) : (
                  locale === 'en'
                    ? 'Desktop assistants are better for project instructions, knowledge-heavy work, and continuity across broader conversations.'
                    : '桌面助手更适合 Project Instructions、知识注入和跨会话继续项目。'
                )}
              </p>
              <div className="flex flex-wrap gap-2">
                {group.hosts.map((host) => (
                  <HostChip key={host.name} label={host.name} />
                ))}
              </div>
            </article>
          ))}
        </div>

        <div className={`${styles.surface} mt-7 p-4 sm:p-6`}>
          <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
            <h3 id="host-matrix-title" className="text-xl font-semibold text-text-primary">{copy.matrixTitle}</h3>
            <div className="flex flex-wrap gap-2">
              {(Object.keys(copy.labels) as DisplayStatus[]).map((status) => (
                <Badge key={status} variant={DISPLAY_BADGE_VARIANT[status]}>{copy.labels[status]}</Badge>
              ))}
            </div>
          </div>

          <div className="overflow-x-auto rounded-xl" tabIndex={0} role="region" aria-labelledby="host-matrix-title">
            <table className={`${styles.hostTable} min-w-full border-collapse text-left text-sm`}>
              <thead>
                <tr className="text-text-muted">
                  <th scope="col" className="whitespace-nowrap px-3 py-2 font-medium">{copy.host}</th>
                  <th scope="col" className="whitespace-nowrap px-3 py-2 font-medium">{copy.category}</th>
                  <th scope="col" className="whitespace-nowrap px-3 py-2 font-medium">{copy.trigger}</th>
                  <th scope="col" className="min-w-[12rem] px-3 py-2 font-medium">{copy.protocol}</th>
                  <th scope="col" className="min-w-[12rem] px-3 py-2 font-medium">{copy.fit}</th>
                  <th scope="col" className="whitespace-nowrap px-3 py-2 font-medium">{copy.readiness}</th>
                </tr>
              </thead>
              <tbody>
                {HOSTS.map((host) => (
                  <tr key={host.name}>
                    <td className="rounded-l-xl whitespace-nowrap px-3 py-3 font-mono text-text-primary">{host.name}</td>
                    <td className="px-3 py-3"><Badge variant="default">{CATEGORY_LABELS[host.category]}</Badge></td>
                    <td className="whitespace-nowrap px-3 py-3 font-mono text-accent-blue">{host.triggerLabel ?? host.firstPrompt}</td>
                    <td className="px-3 py-3 text-text-secondary">{host.protocol}</td>
                    <td className="px-3 py-3 text-text-secondary">{host.bestFor}</td>
                    <td className="rounded-r-xl whitespace-nowrap px-3 py-3">
                      <Badge variant={DISPLAY_BADGE_VARIANT[hostDisplayStatus(host)]}>{copy.labels[hostDisplayStatus(host)]}</Badge>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </section>
  );
}
