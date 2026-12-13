import type { Metadata } from 'next';
import { PREFERRED_HOST, PUBLIC_INTRO, publicTagline } from '@/lib/constants';
import { assetPath, localizedPath, SITE_URL, type SiteLocale } from '@/lib/site-locale';

const PAGE_COPY = {
  zh: {
    home: {
      title: `Fundev · AI 开发驾驭工具｜${publicTagline('zh')}`,
      description: PUBLIC_INTRO.zh,
    },
    docs: {
      title: '文档中心',
      description: 'Fundev 的安装、宿主接入、触发方式、九阶段流水线、知识库、质量门禁与交付标准。',
    },
    changelog: {
      title: '更新日志',
      description: '查看 Fundev 版本、功能变化、宿主接入要求及可下载制品。',
    },
    benefits: {
      title: '专属福利',
      description: '查看 Fundev 合作伙伴提供的专属福利、领取链接、优惠码和使用条件。',
    },
  },
  en: {
    home: {
      title: `Fundev · AI Coding Harness | ${publicTagline('en')}`,
      description: PUBLIC_INTRO.en,
    },
    docs: {
      title: 'Documentation',
      description: 'Fundev installation, host onboarding, trigger syntax, the nine-stage pipeline, knowledge base usage, quality gates, and delivery standards.',
    },
    changelog: {
      title: 'Changelog',
      description: 'Explore Fundev releases, integration requirements and downloadable packages.',
    },
    benefits: {
      title: 'Partner offers',
      description: 'Explore offers for Fundev users, copy a promo code or follow a partner link to claim a deal.',
    },
  },
} as const;

type SitePage = keyof (typeof PAGE_COPY)['zh'];

export function getLayoutMetadata(locale: SiteLocale): Metadata {
  return {
    metadataBase: new URL(SITE_URL),
    keywords: [
      'AI Coding Harness', 'Harness Engineering', 'Spec-driven development',
      PREFERRED_HOST.name,
      'Claude Code',
      'Codex',
      'Grok Build',
      'Windsurf',
      'Fundev',
      ...(locale === 'zh'
        ? ['AI 开发驾驭工具', '九阶段研发流水线', 'AI 编程', 'AI 开发流程', '代码质量门禁', '工程交付']
        : ['AI coding', 'AI development workflow', 'code quality gates', 'engineering delivery']),
    ],
    authors: [{ name: 'mixyoung' }],
    icons: {
      icon: { url: assetPath('/favicon.png'), type: 'image/png', sizes: '32x32' },
      apple: { url: assetPath('/apple-touch-icon.png'), type: 'image/png', sizes: '180x180' },
    },
    robots: {
      index: true,
      follow: true,
      googleBot: { index: true, follow: true },
    },
  };
}

function pageUrl(locale: SiteLocale, page: SitePage) {
  const relativePath = localizedPath(locale, page === 'home' ? '/' : `/${page}`).slice(1);
  return new URL(relativePath ? `${relativePath}/` : '', SITE_URL).href;
}

export function getPageMetadata(locale: SiteLocale, page: SitePage): Metadata {
  const copy = PAGE_COPY[locale][page];
  const title = page === 'home' ? copy.title : `${copy.title} | Fundev`;
  const url = pageUrl(locale, page);
  const image = {
    url: new URL('logo.png', SITE_URL),
    width: 1200,
    height: 630,
    type: 'image/png',
    alt: locale === 'zh' ? 'Fundev 品牌标识' : 'Fundev wordmark',
  };

  return {
    title,
    description: copy.description,
    alternates: {
      canonical: url,
      languages: { 'zh-CN': pageUrl('zh', page), en: pageUrl('en', page), 'x-default': pageUrl('zh', page) },
    },
    openGraph: {
      type: 'website',
      locale: locale === 'zh' ? 'zh_CN' : 'en_US',
      alternateLocale: locale === 'zh' ? 'en_US' : 'zh_CN',
      url,
      siteName: 'Fundev',
      title,
      description: copy.description,
      images: [image],
    },
    twitter: {
      card: 'summary_large_image',
      title,
      description: copy.description,
      images: [image],
    },
  };
}
