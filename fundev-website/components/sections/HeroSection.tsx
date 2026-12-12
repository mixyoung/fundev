import { ArrowRight } from 'lucide-react';
import { CopyCommand } from '@/components/ui/CopyCommand';
import { HOSTS, INSTALL_COMMAND, PUBLIC_BRAND_COPY, RELEASE_TAG, STATS } from '@/lib/constants';
import type { SiteLocale } from '@/lib/site-locale';
import { HostMarquee } from './HostMarquee';
import { WorkflowPreview } from './WorkflowPreview';
import styles from './HeroSection.module.css';

const primaryHosts = HOSTS.slice(0, 3).map((host) => host.name);

const COPY = {
  zh: {
    versionLabel: '源码定版',
    openSource: 'MIT 开源',
    body: `宿主继续写代码。Fundev 为 ${primaryHosts.join('、')} 等宿主补上研究、三份核心文档、两道人工确认、质量门禁与交付证据。`,
    install: '安装 Fundev',
    pipeline: '看九阶段怎么走',
  },
  en: {
    versionLabel: 'Source version',
    openSource: 'MIT Open Source',
    body: `Your host keeps writing the code. Fundev brings research, three core documents, two human approvals, quality gates, and delivery evidence to ${primaryHosts.join(', ')}, and other hosts.`,
    install: 'Install Fundev',
    pipeline: 'Explore the nine stages',
  },
} as const;

export function HeroSection({ locale = 'zh' }: { locale?: SiteLocale }) {
  const copy = COPY[locale];
  const brand = PUBLIC_BRAND_COPY[locale];

  return (
    <section className={styles.hero} aria-labelledby="hero-title">
      <div className={styles.content}>
        <div className={styles.copy}>
          <ul className={styles.badges}>
            <li><span className={styles.releaseDot} aria-hidden="true" />{RELEASE_TAG} · {copy.versionLabel}</li>
            <li>{copy.openSource}</li>
            <li className={styles.stats}>
              {STATS[locale].map(({ value, label }) => <span key={label}>{value} {label}</span>)}
            </li>
          </ul>

          <h1 className={styles.heading} id="hero-title">
            {brand.lead}{locale === 'zh' && <br aria-hidden="true" />}
            <span className={styles.highlight}>{brand.emphasis}</span>
          </h1>
          <p className={styles.subtitle}>{brand.subtitle}</p>
          <p className={styles.description}>{copy.body}</p>

          <div className={styles.actions}>
            <a className="liquid-action-primary" href="#get-started">
              {copy.install}<ArrowRight size={15} aria-hidden="true" />
            </a>
            <a className="liquid-action-secondary" href="#pipeline">{copy.pipeline}</a>
          </div>

          <div className={styles.install} id="get-started">
            <CopyCommand command={INSTALL_COMMAND} tone="liquid" locale={locale} className="sm:w-full" />
          </div>
        </div>

        <HostMarquee locale={locale} />
        <WorkflowPreview locale={locale} />
      </div>
    </section>
  );
}
