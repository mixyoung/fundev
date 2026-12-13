/**
 * 开发：Excellent（11964948@qq.com）
 * 功能：页脚组件
 * 作用：四栏链接布局 + 版权信息 + 多语言入口
 * 创建时间：2026-03-08
 * 最后修改：2026-03-08
 */
import Image from 'next/image';
import Link from 'next/link';
import { Github } from 'lucide-react';
import { CONTACT_EMAIL, publicTagline, RELEASE_TAG } from '@/lib/constants';
import { assetPath, localizedPath, type SiteLocale } from '@/lib/site-locale';

interface FooterProps {
  locale?: SiteLocale;
}

const COPY = {
  zh: {
    home: 'Fundev 首页',
    source: '在 GitHub 查看源代码',
    openSource: 'MIT 开源',
    license: '采用 MIT 许可证。',
    sections: [
      {
        title: '产品',
        links: [
          { label: '功能特性', href: '/#features' },
          { label: '宿主兼容性', href: '/#hosts' },
          { label: '更新日志', href: '/changelog' },
        ],
      },
      {
        title: '资源',
        links: [
          { label: '文档中心', href: '/docs' },
          { label: '专属福利', href: '/benefits' },
          { label: '项目说明', href: 'https://github.com/mixyoung/fundev#readme', external: true },
          { label: '发布', href: 'https://github.com/mixyoung/fundev/releases', external: true },
        ],
      },
      {
        title: '项目',
        links: [
          { label: 'GitHub', href: 'https://github.com/mixyoung/fundev', external: true },
          { label: '问题反馈', href: 'https://github.com/mixyoung/fundev/issues', external: true },
          { label: 'MIT 许可证', href: 'https://github.com/mixyoung/fundev/blob/main/LICENSE', external: true },
        ],
      },
      {
        title: '联系',
        links: [
          { label: CONTACT_EMAIL, href: `mailto:${CONTACT_EMAIL}` },
          { label: '贡献指南', href: 'https://github.com/mixyoung/fundev/blob/main/CONTRIBUTING.md', external: true },
          { label: 'mixyoung', href: 'https://github.com/mixyoung', external: true },
        ],
      },
    ],
  },
  en: {
    home: 'Fundev home',
    source: 'View source on GitHub',
    openSource: 'MIT Open Source',
    license: 'MIT License.',
    sections: [
      {
        title: 'Product',
        links: [
          { label: 'Features', href: '/#features' },
          { label: 'Hosts', href: '/#hosts' },
          { label: 'Changelog', href: '/changelog' },
        ],
      },
      {
        title: 'Resources',
        links: [
          { label: 'Docs', href: '/docs' },
          { label: 'Partner offers', href: '/benefits' },
          { label: 'README', href: 'https://github.com/mixyoung/fundev/blob/main/README_EN.md', external: true },
          { label: 'Releases', href: 'https://github.com/mixyoung/fundev/releases', external: true },
        ],
      },
      {
        title: 'Project',
        links: [
          { label: 'GitHub', href: 'https://github.com/mixyoung/fundev', external: true },
          { label: 'Issues', href: 'https://github.com/mixyoung/fundev/issues', external: true },
          { label: 'MIT License', href: 'https://github.com/mixyoung/fundev/blob/main/LICENSE', external: true },
        ],
      },
      {
        title: 'Contact',
        links: [
          { label: CONTACT_EMAIL, href: `mailto:${CONTACT_EMAIL}` },
          { label: 'Contributing', href: 'https://github.com/mixyoung/fundev/blob/main/CONTRIBUTING.md', external: true },
          { label: 'mixyoung', href: 'https://github.com/mixyoung', external: true },
        ],
      },
    ],
  },
} as const;

export function Footer({ locale = 'zh' }: FooterProps) {
  const currentYear = new Date().getFullYear();
  const copy = COPY[locale];
  const linkStyle = 'text-sm text-text-secondary transition-colors hover:text-accent-blue [overflow-wrap:anywhere]';

  return (
    <footer className="border-t border-border-muted bg-bg-secondary">
      <div className="mx-auto max-w-6xl px-4 py-12 sm:px-6 lg:py-14">
        <div className="grid grid-cols-2 gap-x-6 gap-y-8 md:grid-cols-[minmax(0,1.35fr)_repeat(4,minmax(0,1fr))] lg:gap-x-10">
          <div className="col-span-2 md:col-span-1">
            <Link
              href={localizedPath(locale, '/')}
              className="mb-3 flex w-fit max-w-full items-center"
              aria-label={copy.home}
            >
              <Image
                src={assetPath('/fundev-lockup.png')}
                alt=""
                width={652}
                height={150}
                className="h-[30px] w-auto max-w-full object-contain object-left"
              />
            </Link>
            <p className="max-w-[210px] text-sm leading-relaxed text-text-secondary">{publicTagline(locale)}</p>
            <a
              href="https://github.com/mixyoung/fundev"
              target="_blank"
              rel="noopener noreferrer"
              className="mt-4 inline-flex items-center gap-1.5 text-sm text-text-secondary transition-colors hover:text-accent-blue"
              aria-label={copy.source}
            >
              <Github size={14} aria-hidden="true" />
              {copy.openSource}
            </a>
          </div>

          {copy.sections.map((section) => (
            <div key={section.title}>
              <h3 className="mb-3 font-mono text-xs font-semibold uppercase tracking-wider text-text-primary">
                {section.title}
              </h3>
              <ul className="space-y-2.5" role="list">
                {section.links.map((link) => (
                  <li key={link.label}>
                    {link.href.startsWith('/') ? (
                      <Link href={localizedPath(locale, link.href)} className={linkStyle}>
                        {link.label}
                      </Link>
                    ) : (
                      <a
                        href={link.href}
                        target={'external' in link ? '_blank' : undefined}
                        rel={'external' in link ? 'noopener noreferrer' : undefined}
                        className={linkStyle}
                      >
                        {link.label}
                      </a>
                    )}
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </div>

        <div className="mt-9 flex flex-wrap items-center justify-between gap-3 border-t border-border-muted pt-4 font-mono text-xs text-text-muted">
          <p>&copy; 2025–{currentYear} mixyoung. {copy.license}</p>
          <Link href={localizedPath(locale, '/changelog')} className="transition-colors hover:text-accent-blue">
            {RELEASE_TAG}
          </Link>
        </div>
      </div>
    </footer>
  );
}
