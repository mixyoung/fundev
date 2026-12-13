import { ArrowRight } from 'lucide-react';
import { PUBLIC_BRAND_COPY } from '@/lib/constants';
import type { SiteLocale } from '@/lib/site-locale';
import { WorkflowPreview } from './WorkflowPreview';
import styles from './HeroSection.module.css';

export function HeroSection({ locale = 'zh' }: { locale?: SiteLocale }) {
  const brand = PUBLIC_BRAND_COPY[locale];
  const zh = locale === 'zh';
  const subtitleBreak = brand.subtitle.indexOf('，') + 1;
  const introBreak = brand.body.indexOf('，') + 1;
  return (
    <section className={styles.hero} aria-labelledby="hero-title">
      <div className={styles.content}>
        <div className={styles.copy}>
          <div className={styles.badges}><span className="font-semibold text-accent-blue">{brand.category}</span></div>
          <h1 className={styles.heading} id="hero-title">
            <span className={styles.lead}>{brand.lead}</span><span className={styles.highlight}>{brand.emphasis}</span>
          </h1>
          <p className={styles.subtitle}>
            {zh ? (
              <>
                {brand.subtitle.slice(0, subtitleBreak)}
                <span className={styles.subtitleTail}>{brand.subtitle.slice(subtitleBreak)}</span>
              </>
            ) : brand.subtitle}
          </p>
          <p className={styles.description}>
            {brand.intro}
            {zh ? (
              <>
                {brand.body.slice(0, introBreak)}
                <span className={styles.continuation}>{brand.body.slice(introBreak)}</span>
              </>
            ) : ` ${brand.body}`}
          </p>
          <div className={styles.actions}>
            <a className="liquid-action-primary" href="#pipeline">
              {zh ? '了解九阶段研发流程' : 'Explore the nine stages'}<ArrowRight size={15} aria-hidden="true" />
            </a>
            <a className="liquid-action-secondary" href="#get-started">{zh ? '开始使用' : 'Get started'}</a>
          </div>
        </div>
        <WorkflowPreview locale={locale} />
      </div>
    </section>
  );
}
