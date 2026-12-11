/**
 * 开发：Excellent（11964948@qq.com）
 * 功能：根布局组件
 * 作用：全局字体、元数据、主题提供
 * 创建时间：2026-03-08
 * 最后修改：2026-03-08
 */
import type { Metadata } from 'next';
import { Inter, JetBrains_Mono } from 'next/font/google';
import '@/styles/globals.css';
import { PREFERRED_HOST, PUBLIC_INTRO } from '@/lib/constants';
import { assetPath, SITE_URL } from '@/lib/site-locale';

const inter = Inter({
  subsets: ['latin'],
  variable: '--font-inter',
  display: 'swap',
});

const jetbrainsMono = JetBrains_Mono({
  subsets: ['latin'],
  variable: '--font-jetbrains',
  display: 'swap',
});

const liquidArtwork = {
  '--liquid-primary': `url("${assetPath('/liquid-button-primary.webp')}")`,
  '--liquid-primary-pressed': `url("${assetPath('/liquid-button-primary-pressed.webp')}")`,
  '--liquid-secondary': `url("${assetPath('/liquid-button-secondary.webp')}")`,
  '--liquid-secondary-pressed': `url("${assetPath('/liquid-button-secondary-pressed.webp')}")`,
  '--liquid-command': `url("${assetPath('/liquid-command.webp')}")`,
  '--liquid-accent': `url("${assetPath('/liquid-accent.webp')}")`,
} as React.CSSProperties;

const shareImage = {
  url: `${SITE_URL}logo.png`,
  width: 1200,
  height: 630,
  type: 'image/png',
  alt: 'Fundev — AI 编码工具的流程治理层',
};

export const metadata: Metadata = {
  metadataBase: new URL(SITE_URL),
  title: {
    default: 'Fundev — AI 编码工具的流程治理层',
    template: '%s | Fundev',
  },
  description: PUBLIC_INTRO.zh,
  keywords: [
    'AI 编程',
    PREFERRED_HOST.name,
    'Claude Code',
    'Grok Build',
    'Windsurf',
    'AI 开发流程',
    '代码质量门禁',
    '商业级交付',
    'fundev',
  ],
  authors: [{ name: 'mixyoung' }],
  icons: {
    icon: { url: assetPath('/favicon.png'), type: 'image/png', sizes: '32x32' },
    apple: { url: assetPath('/apple-touch-icon.png'), type: 'image/png', sizes: '180x180' },
  },
  openGraph: {
    type: 'website',
    locale: 'zh_CN',
    url: SITE_URL,
    siteName: 'Fundev',
    title: 'Fundev — AI 编码工具的流程治理层',
    description: PUBLIC_INTRO.zh,
    images: [shareImage],
  },
  twitter: {
    card: 'summary_large_image',
    title: 'Fundev — AI 编码工具的流程治理层',
    description: PUBLIC_INTRO.zh,
    images: [shareImage],
  },
  robots: {
    index: true,
    follow: true,
    googleBot: {
      index: true,
      follow: true,
    },
  },
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="zh-CN" className={`${inter.variable} ${jetbrainsMono.variable}`}>
      <body className="bg-bg-primary text-text-primary antialiased" style={liquidArtwork}>
        {children}
      </body>
    </html>
  );
}
