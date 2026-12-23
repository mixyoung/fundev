import { RELEASE_VERSION } from '@/lib/constants';
import { Nav } from '@/components/layout/Nav';
import { Footer } from '@/components/layout/Footer';
import { Badge } from '@/components/ui/Badge';
import type { SiteLocale } from '@/lib/site-locale';

const CHANGELOG = {
  zh: [
    {
      version: RELEASE_VERSION,
      date: '2026-12-23',
      type: 'major' as const,
      changes: [
        '最低运行版本提高到 Python 3.12。原有 Python 3.10 或 3.11 工具环境需要更换解释器。',
        '重新安装可补回由 Fundev 创建的缺失规则文件。涉及用户内容时保留现场，修复失败或必需文件缺失会明确报错。',
      ],
    },
    {
      version: '4.5.0',
      date: '2026-12-23',
      type: 'minor' as const,
      changes: [
        '并行生成遇到暂时性错误时只重试失败的文档。已验收的阶段在恢复时不会重复执行。',
        '命令行与 Web 共用项目运行锁。取消后等待任务收尾，遇到外部编辑时保留文件供核对。',
      ],
    },
    {
      version: '4.4.0',
      date: '2026-12-21',
      type: 'minor' as const,
      changes: [
        '统一设计合同、文档和参考样式的配色与字体，区分工作台、画布和阅读任务。',
        '修复图表与设计数据解析，改进中文检索，补充中文排版和 AI 操作反馈指南。',
      ],
    },
    {
      version: '4.3.0',
      date: '2026-12-15',
      type: 'minor' as const,
      changes: [
        '向导优先展示 12 项常用工具，区分桌面端与 CLI，单列手动接入和历史兼容项。',
        '可单独安装用户技能。改进 Windows 自定义目录识别，避免空输入安装全部工具。',
      ],
    },
    {
      version: '4.2.0',
      date: '2026-12-14',
      type: 'minor' as const,
      changes: [
        'WorkBuddy 和 ZCode 新增项目技能与写入钩子。Codex 和 Claude Code 可按当前阶段拦截提前写入。',
        '需求追溯保留原编号，区分实现与测试。命令和回调日志在记录前对敏感参数脱敏。',
      ],
    },
    {
      version: '4.1.1',
      date: '2026-12-14',
      type: 'patch' as const,
      changes: [
        'Doctor 只检查项目选择的工具，启动时显示进度，并列出需要处理的文件和下一步。',
        '修复 Windows 自更新时的文件占用，识别中断升级留下的旧版项目技能。',
      ],
    },
    {
      version: '4.1.0',
      date: '2026-12-14',
      type: 'minor' as const,
      changes: [
        '每个用户只需安装一次 CLI。向导默认只接入当前项目，跨项目共享技能可显式开启。',
        'DeepSeek Harness 支持首次请求时确认接入，也可从终端启用桌面插件。',
      ],
    },
    {
      version: '4.0.2',
      date: '2026-12-13',
      type: 'patch' as const,
      changes: ['中英文首页和 README 从主标题直接进入产品介绍，搜索和分享摘要同步更新。'],
    },
    {
      version: '4.0.1',
      date: '2026-12-13',
      type: 'patch' as const,
      changes: [
        '用预约示例讲解专业研发流水线，统一九阶段名称和交付与发布的验收边界。',
        '公开目录列出 31 个宿主，保留默认接入范围。知识条目与仓库导航更清晰。',
      ],
    },
    {
      version: '4.0.0',
      date: '2026-12-13',
      type: 'major' as const,
      summary: 'Python 核心已在 PyPI 发布，GitHub Release 提供安装包和校验和。npm 提供 fundev-dsh 插件和 fundev 引导器。',
      changes: [
        '一个 fundev-dsh 插件提供原生命令、状态查询和写入门禁。',
        '已接入项目的会话必须先绑定工作项才能写入。普通 DSH 项目沿用宿主权限。',
        '项目交付包使用产品自身版本，并与产品文档、变更记录和发布说明逐项核对。',
      ],
    },
    {
      version: '3.0.1',
      date: '2026-12-11',
      type: 'patch' as const,
      changes: [
        'Web 控制台使用 React，前端资源随发行包提供并通过本地 Fundev 服务同源加载。',
        '3.0.1 已在 GitHub Releases 和 PyPI 发布。',
      ],
    },
    {
      version: '3.0.0',
      date: '2026-12-11',
      type: 'major' as const,
      summary: 'Fundev 在宿主内提供阶段治理、用户确认、质量验证和可核对的交付证据。',
      changes: [
        'Python 发行包、模块和终端入口为 fundev',
        '项目配置为 fundev.yaml，状态存于 .fundev/，环境变量使用 FUNDEV_* 前缀',
        'Skill、Agent、命令和可选插件按宿主提供相应的接入面',
        '维护脚本、CI、容器与部署配置使用 Fundev 路径',
        'JAM 是 Fundev 的冲刺模式，入口为 fundev-jam；不支持的模式值会被拒绝',
        '可安装制品与校验文件以 GitHub Releases 为准',
      ],
    },
  ],
  en: [
    {
      version: RELEASE_VERSION,
      date: '2026-12-23',
      type: 'major' as const,
      changes: [
        'Fundev now requires Python 3.12 or later. Reinstall older CLI environments with a supported interpreter.',
        'Reinstalling restores missing rules created by Fundev. The installer protects user content and reports missing required files and failed repairs.',
      ],
    },
    {
      version: '4.5.0',
      date: '2026-12-23',
      type: 'minor' as const,
      changes: [
        'Retry only the documents that failed transiently. Resume skips phases with valid acceptance records.',
        'The CLI and web app share a project lock. Cancellation drains active work, and recovery preserves later edits.',
      ],
    },
    {
      version: '4.4.0',
      date: '2026-12-21',
      type: 'minor' as const,
      changes: [
        'Aligned colors and fonts across design contracts, documents, and reference styles for workspaces, canvases, and reading views.',
        'Fixed chart data parsing, improved Chinese search, and added guidance on typography and AI action feedback.',
      ],
    },
    {
      version: '4.3.0',
      date: '2026-12-15',
      type: 'minor' as const,
      changes: [
        'The wizard highlights 12 tools and separates manual and legacy setup from active integrations.',
        'Install user skills separately, detect custom Windows locations, and cancel on empty text input.',
      ],
    },
    {
      version: '4.2.0',
      date: '2026-12-14',
      type: 'minor' as const,
      changes: [
        'WorkBuddy and ZCode gain project skills and write hooks. Codex and Claude Code can block writes that fall outside the current phase.',
        'Traceability preserves requirement IDs and separates implementation from tests. Command and callback logs redact sensitive arguments before recording.',
      ],
    },
    {
      version: '4.1.1',
      date: '2026-12-14',
      type: 'patch' as const,
      changes: [
        'Doctor checks the tools selected for this project and shows progress, issues and next steps.',
        'Windows updates now handle locked launchers and recognize unchanged skills left behind by interrupted upgrades.',
      ],
    },
    {
      version: '4.1.0',
      date: '2026-12-14',
      type: 'minor' as const,
      changes: [
        'Install the CLI once per user. Setup now keeps skills in each project by default, with optional sharing across projects.',
        'Connect DeepSeek Harness on the first request or enable its desktop plugin from the terminal.',
      ],
    },
    {
      version: '4.0.2',
      date: '2026-12-13',
      type: 'patch' as const,
      changes: ['The English and Chinese homepages and READMEs lead directly into the product overview. Search and sharing descriptions now use the same introduction.'],
    },
    {
      version: '4.0.1',
      date: '2026-12-13',
      type: 'patch' as const,
      changes: [
        'Follow a booking example through nine engineering stages, with clear approvals and separate release verification.',
        'Explore 31 integrations with unchanged installation defaults, topic-focused knowledge and updated project navigation.',
      ],
    },
    {
      version: '4.0.0',
      date: '2026-12-13',
      type: 'major' as const,
      summary: 'The Python CLI is available on PyPI, with packages and checksums on GitHub Releases. npm hosts the fundev-dsh plugin and the fundev installer.',
      changes: [
        'The fundev-dsh plugin combines native commands, status checks and write gates.',
        'Enrolled projects require a bound work item before writes. Other DSH projects retain host permissions.',
        'Delivery uses the product version and checks it against project documents, the changelog and release notes.',
      ],
    },
    {
      version: '3.0.1',
      date: '2026-12-11',
      type: 'patch' as const,
      changes: [
        'The Web console uses React. Its bundled assets are served from the local Fundev origin.',
        '3.0.1 is available on GitHub Releases and PyPI.',
      ],
    },
    {
      version: '3.0.0',
      date: '2026-12-11',
      type: 'major' as const,
      summary: 'Fundev provides host-native workflow stages, user approvals, quality checks, and auditable delivery evidence.',
      changes: [
        'The Python distribution, module, and terminal entry point are fundev',
        'Project configuration uses fundev.yaml, state lives in .fundev/, and environment variables use FUNDEV_*',
        'Hosts expose the corresponding Skills, agents, commands, and optional plugins',
        'Maintenance scripts, CI, containers, and deployment configuration use Fundev paths',
        "JAM is Fundev's sprint mode, with fundev-jam as its entry. Unsupported mode values are rejected.",
        'Installable artifacts and checksums are listed on GitHub Releases',
      ],
    },
  ],
} as const;

const COPY = {
  zh: {
    title: '更新日志',
    body: '这里展示近期版本。2.7.x 及更早版本的发布记录请查阅',
    link: 'GitHub 完整记录',
    major: '主版本',
    minor: '功能更新',
    patch: '修复',
    fullNotes: '查看完整版本说明',
  },
  en: {
    title: 'Changelog',
    body: 'For 2.7.x and earlier releases, see the',
    link: 'full GitHub changelog',
    major: 'Major',
    minor: 'Minor',
    patch: 'Patch',
    fullNotes: 'Read full release notes',
  },
} as const;

export function ChangelogPageContent({ locale = 'zh' }: { locale?: SiteLocale }) {
  const copy = COPY[locale];
  const releases = CHANGELOG[locale];
  const typeBadge = { major: <Badge variant="certified">{copy.major}</Badge>, minor: <Badge variant="compatible">{copy.minor}</Badge>, patch: <Badge variant="compatible">{copy.patch}</Badge> };
  return (
    <>
      <Nav locale={locale} />
      <main className="pt-14 min-h-screen" id="main-content" lang={locale}>
        <section className="py-20 lg:py-24 bg-bg-primary">
          <div className="max-w-2xl mx-auto px-4 sm:px-6">
            <h1 className="text-4xl font-bold text-text-primary mb-2 tracking-tight">{copy.title}</h1>
            <p className="text-text-muted mb-12">{copy.body}{' '}<a href="https://github.com/mixyoung/fundev/blob/main/CHANGELOG.md" target="_blank" rel="noopener noreferrer" className="text-accent-blue hover:text-accent-blue-hover transition-colors">{copy.link}</a></p>
            <div className="space-y-10">
              {releases.map((release, index) => {
                const visibleChanges =
                  release.type === 'major'
                    ? release.changes.slice(0, index === 0 ? 8 : 5)
                    : release.changes.slice(0, 2);
                const showExpandedMajorView = index === 0 && release.type === 'major';
                const releaseNotesHref = `https://github.com/mixyoung/fundev/blob/main/docs/releases/${release.version}.md`;
                return (
                <article key={`${release.version}-${index}`} className="relative pl-6 border-l border-border-default">
                  <div className="absolute -left-1.5 top-1 w-3 h-3 rounded-full bg-accent-blue border-2 border-bg-primary" aria-hidden="true" />
                  <header className="flex items-center gap-3 mb-4">
                    <h2 className="text-lg font-mono font-bold text-text-primary">v{release.version}</h2>
                    {typeBadge[release.type]}
                    {release.date && <time dateTime={release.date} className="text-sm text-text-muted">{release.date}</time>}
                  </header>
                  {showExpandedMajorView && 'summary' in release ? (
                    <p className="mb-5 text-sm leading-7 text-text-secondary">
                      {release.summary}
                    </p>
                  ) : null}
                  <ul className="space-y-2" role="list">
                    {visibleChanges.map((change) => <li key={change} className="min-w-0 text-sm text-text-secondary flex items-start gap-2 [overflow-wrap:anywhere]"><span className="text-text-muted mt-0.5">-</span>{change}</li>)}
                  </ul>
                  {releaseNotesHref ? (
                    <div className="mt-4">
                      <a
                        href={releaseNotesHref}
                        className="text-sm text-accent-blue hover:text-accent-blue-hover transition-colors"
                      >
                        {copy.fullNotes}
                      </a>
                    </div>
                  ) : null}
                </article>
              );
              })}
            </div>
          </div>
        </section>
      </main>
      <Footer locale={locale} />
    </>
  );
}
