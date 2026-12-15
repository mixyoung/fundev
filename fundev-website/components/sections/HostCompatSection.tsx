import { HostMarquee } from './HostMarquee';
import { Badge } from '@/components/ui/Badge';
import { HOST_CATEGORY_TITLES, HOST_GROUP_TITLES, HOST_COUNT, HOST_INTEGRATION_LABELS, HOST_MATRIX_GROUPS, HOSTS, PREFERRED_HOST, hostFirstPrompt, hostTriggerLabel, type HostStatus } from '@/lib/constants';
import type { SiteLocale } from '@/lib/site-locale';
import styles from './HomepageSections.module.css';

const COPY = {
  zh: {
    title: `${HOST_COUNT} 个宿主，继续用你熟悉的工具`,
    body: '优先体验 DeepSeek Harness、Claude Code 和 Codex。向导仅预选检测到的工具。接入等级看能配置哪些功能，运行等级看这些功能在会话中能做什么。',
    matrixTitle: '宿主矩阵',
    host: '宿主',
    protocol: '会先读什么',
    category: '分组',
    trigger: '首句提示',
    fit: '最适合',
    readiness: '接入等级',
    dshTitle: PREFERRED_HOST.name,
    preferred: '首选宿主',
    dshBody: '用 /fundev 开始任务，或用 /fundev-jam 进入冲刺模式。启用 fundev-dsh 插件后，输入 fundev_status 查看进度。插件会在写入文件前检查当前阶段的权限。',
    groups: {
      featured: '按推荐顺序展示。选择前请核对实际使用的客户端。',
      common: '同一产品的桌面端与终端可分别选择。',
      experimental: '在目标版本的新会话中核对技能和权限。',
      manual: '运行 fundev install --host claude 查看操作指南。',
      legacy: '仅用于旧项目。Roo Code 官方服务已关闭。',
    },
  },
  en: {
    title: `Onboarding and first prompts for ${HOST_COUNT} hosts`,
    body: 'Start with DeepSeek Harness, Claude Code or Codex. Only detected tools are preselected. Integration covers setup. Runtime covers what the tool can do during a session.',
    matrixTitle: 'Host matrix',
    host: 'Host',
    protocol: 'Loads first',
    category: 'Group',
    trigger: 'First prompt',
    fit: 'Best for',
    readiness: 'Integration rating',
    dshTitle: PREFERRED_HOST.name,
    preferred: 'Preferred host',
    dshBody: 'Start a task with /fundev or a sprint with /fundev-jam. The optional fundev-dsh plugin lets you check progress with fundev_status and checks write permissions before a tool changes a file.',
    groups: {
      featured: 'Choose the clients you actually use.',
      common: 'Select desktop and terminal clients independently.',
      experimental: 'Verify skills and permissions in a new session.',
      manual: 'Run fundev install --host claude to view the guide.',
      legacy: 'For older projects only. Roo Code services have closed.',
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

        <HostMarquee locale={locale} />
        <aside className={`${styles.surface} mb-5 p-5 sm:p-6`} aria-label={copy.dshTitle}>
          <div className="flex flex-wrap items-center gap-2">
            <h3 className="text-base font-semibold text-text-primary">{copy.dshTitle}</h3>
            <Badge variant="version">{copy.preferred}</Badge>
            <Badge variant={PREFERRED_HOST.integration}>
              {copy.readiness} · {HOST_INTEGRATION_LABELS[PREFERRED_HOST.integration][locale]}
            </Badge>
            <Badge variant={PREFERRED_HOST.runtime}>
              {locale === 'zh' ? '运行等级' : 'Runtime'} · {HOST_INTEGRATION_LABELS[PREFERRED_HOST.runtime][locale]}
            </Badge>
          </div>
          <p className="mt-2 max-w-4xl text-sm leading-7 text-text-secondary">{copy.dshBody}</p>
        </aside>

        <div className="grid gap-5 lg:grid-cols-3">
          {HOST_MATRIX_GROUPS.map((group) => (
            <article key={group.key} className={`${styles.surface} p-5 sm:p-6`}>
              <div className="mb-3 flex items-center justify-between gap-3">
                <h3 className="text-xl font-semibold text-text-primary">{HOST_GROUP_TITLES[group.key][locale]}</h3>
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

        <details id="host-directory" className={`scroll-mt-24 ${styles.surface} mt-7 p-4 sm:p-6`}>
          <summary className="cursor-pointer font-semibold text-accent-blue">{locale === 'zh' ? '展开接入方式、首句提示与运行等级' : 'Show integration details, first prompts and runtime ratings'}</summary>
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
                  <th scope="col" className="whitespace-nowrap px-3 py-2 font-medium">{locale === 'zh' ? '运行等级' : 'Runtime'}</th>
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
                      <td className="px-3 py-3"><Badge variant={host.runtime}>{HOST_INTEGRATION_LABELS[host.runtime][locale]}</Badge></td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </details>
      </div>
    </section>
  );
}
