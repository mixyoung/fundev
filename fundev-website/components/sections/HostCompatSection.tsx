import { Badge } from '@/components/ui/Badge';
import { HOST_CATEGORY_TITLES, HOST_COUNT, HOST_INTEGRATION_LABELS, HOST_MATRIX_GROUPS, HOSTS, PREFERRED_HOST, hostFirstPrompt, hostTriggerLabel, type HostStatus } from '@/lib/constants';
import type { SiteLocale } from '@/lib/site-locale';
import styles from './HomepageSections.module.css';

const COPY = {
  zh: {
    title: `${HOST_COUNT} 个宿主的接入方式与首句提示`,
    body: '查看每类宿主的接入方式、接入时读取的内容，以及启动流程的首句提示。',
    matrixTitle: '宿主矩阵',
    host: '宿主',
    protocol: '会先读什么',
    category: '分组',
    trigger: '首句提示',
    fit: '最适合',
    readiness: '接入等级',
    dshTitle: PREFERRED_HOST.name,
    preferred: '首选宿主',
    dshBody: '已在 DeepSeek Harness 0.2.3-alpha.4 桌面端验证插件加载、原生命令、写入门禁、回执，以及从需求研究到文档的流程。窗口遮挡场景与计算机操作授权目前受阻，待单独复核。',
    groups: {
      cli: '安装后可以回到当前终端或配套应用的会话，提交首句提示。',
      ide: '适合在同一工作区内持续实现、返工和联调。',
      assistant: '适合使用项目指令和项目知识，以及跨会话继续项目。',
    },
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
    readiness: 'Integration rating',
    dshTitle: PREFERRED_HOST.name,
    preferred: 'Preferred host',
    dshBody: 'Plugin loading, native commands, write gates, receipts, and the workflow from research through documentation were verified on DeepSeek Harness 0.2.3-alpha.4 Desktop. Obscured-window scenarios and computer-use authorization remain blocked and require separate verification.',
    groups: {
      cli: 'After installation, give the first prompt in your current terminal or companion app session.',
      ide: 'Best for implementation, revisions, and integration work in the same workspace.',
      assistant: 'Best for project instructions, project knowledge, and continuing across sessions.',
    },
  },
} as const;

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
                <h3 className="text-xl font-semibold text-text-primary">{HOST_CATEGORY_TITLES[group.key][locale]}</h3>
                <Badge variant="version">{group.hosts.length}</Badge>
              </div>
              <p className="mb-5 text-sm leading-7 text-text-secondary">
                {copy.groups[group.key]}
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
              {(Object.keys(HOST_INTEGRATION_LABELS) as HostStatus[]).map((status) => (
                <Badge key={status} variant={status}>{HOST_INTEGRATION_LABELS[status][locale]}</Badge>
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
                {HOSTS.map((host) => {
                  const entry = hostTriggerLabel(host, locale);
                  return (
                    <tr key={host.name}>
                      <td className="rounded-l-xl whitespace-nowrap px-3 py-3 font-mono text-text-primary">{host.name}</td>
                      <td className="px-3 py-3"><Badge variant="default">{HOST_CATEGORY_TITLES[host.category][locale]}</Badge></td>
                      <td className="min-w-[10rem] px-3 py-3">
                        <code className="whitespace-nowrap text-accent-blue">{hostFirstPrompt(host, locale)}</code>
                        {entry && <p className="mt-1 text-xs text-text-secondary">{entry}</p>}
                      </td>
                      <td className="px-3 py-3 text-text-secondary">{host.protocol[locale]}</td>
                      <td className="px-3 py-3 text-text-secondary">{host.bestFor[locale]}</td>
                      <td className="rounded-r-xl whitespace-nowrap px-3 py-3">
                        <Badge variant={host.integration}>{HOST_INTEGRATION_LABELS[host.integration][locale]}</Badge>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </section>
  );
}
