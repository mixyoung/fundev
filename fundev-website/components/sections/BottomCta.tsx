import { Github } from 'lucide-react';
import { CopyCommand } from '@/components/ui/CopyCommand';
import { INSTALL_COMMAND, RELEASE_VERSION } from '@/lib/constants';
import type { SiteLocale } from '@/lib/site-locale';
import styles from './HomepageSections.module.css';

const COPY = {
  zh: {
    title: '安装 Fundev，回到宿主开工',
    body: '安装器会准备项目级接入配置，并给出首选宿主和启动提示。',
    steps: [
      '从 PyPI 安装指定版本。',
      '运行 fundev，按安装器提示选择宿主。',
      '复制首句提示，回到宿主会话开始需求研究。',
    ],
    installNote: `以上命令从 PyPI 安装 Fundev ${RELEASE_VERSION}。`,
    installer: '启动安装引导',
    github: '在 GitHub 查看源代码',
  },
  en: {
    title: 'Install Fundev and start in your host',
    body: 'The installer prepares the project setup and recommends a host and first prompt.',
    steps: [
      'Install a pinned release from PyPI.',
      'Run fundev and choose a host in the installer.',
      'Copy the first prompt and return to your host to start research.',
    ],
    installNote: `The command above installs Fundev ${RELEASE_VERSION} from PyPI.`,
    installer: 'Open the installer',
    github: 'View source on GitHub',
  },
} as const;

export function BottomCta({ locale = 'zh' }: { locale?: SiteLocale }) {
  const copy = COPY[locale];
  return (
    <section id="install" className={`${styles.section} ${styles.darkBand}`} aria-labelledby="bottom-cta-title">
      <div className={`${styles.shell} text-center`}>
        <h2 id="bottom-cta-title" className="mx-auto max-w-3xl text-balance text-3xl font-semibold tracking-tight sm:text-4xl">{copy.title}</h2>
        <p className="mx-auto mt-3 max-w-xl text-base leading-7 text-terminal-secondary">{copy.body}</p>
        <ol className="mx-auto mt-4 w-fit max-w-xl list-decimal space-y-1 pl-5 text-left text-sm leading-6 text-terminal-ink">
          {copy.steps.map((step) => <li key={step} className="pl-1">{step}</li>)}
        </ol>
        <div className="mt-4 grid min-w-0 gap-2">
          <div className={`liquid-surface ${styles.installOrnament}`} aria-hidden="true" />
          <div className={`${styles.surface} ${styles.installDeck} p-4 sm:p-6`}>
            <CopyCommand command={INSTALL_COMMAND} locale={locale} tone="terminal" className="w-full sm:w-full" />
            <p className="mt-3 text-sm leading-6 text-terminal-secondary">{copy.installNote}</p>
            <div className="mt-4 flex flex-wrap items-center justify-center gap-3">
              <div role="group" aria-label={copy.installer}>
                <CopyCommand command="fundev" locale={locale} tone="terminal" />
              </div>
              <a href="https://github.com/mixyoung/fundev" target="_blank" rel="noopener noreferrer" className="inline-flex items-center gap-2 text-sm text-terminal-secondary transition-colors hover:text-terminal-ink">
                <Github size={16} aria-hidden="true" />
                <span>{copy.github}</span>
              </a>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
