/**
 * 开发：Excellent（11964948@qq.com）
 * 功能：根布局组件
 * 作用：全局字体、元数据、主题提供
 * 创建时间：2026-03-08
 * 最后修改：2026-03-08
 */
import type { CSSProperties, ReactNode } from 'react';
import { Inter, JetBrains_Mono } from 'next/font/google';
import '@/styles/globals.css';
import { assetPath, type SiteLocale } from '@/lib/site-locale';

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
} as CSSProperties;

export function SiteDocument({ children, locale }: { children: ReactNode; locale: SiteLocale }) {
  return (
    <html lang={locale === 'zh' ? 'zh-CN' : 'en'} className={`${inter.variable} ${jetbrainsMono.variable}`}>
      <body className="bg-bg-primary text-text-primary antialiased" style={liquidArtwork}>
        {children}
      </body>
    </html>
  );
}
