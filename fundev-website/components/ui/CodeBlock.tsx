'use client';
/**
 * 开发：Excellent（11964948@qq.com）
 * 功能：代码块组件
 * 作用：展示带语法高亮的代码，支持一键复制
 * 创建时间：2026-03-08
 * 最后修改：2026-03-08
 */
import { useState } from 'react';
import { Copy, Check } from 'lucide-react';
import type { SiteLocale } from '@/lib/site-locale';
import { cn } from '@/lib/utils';

interface CodeBlockProps {
  code: string;
  language?: string;
  filename?: string;
  className?: string;
  locale?: SiteLocale;
}

const COPY_LABELS = {
  zh: { copyCode: '复制代码', copy: '复制', copied: '已复制' },
  en: { copyCode: 'Copy code', copy: 'Copy', copied: 'Copied' },
} as const;

export function CodeBlock({ code, filename, className, locale = 'zh' }: CodeBlockProps) {
  const [copied, setCopied] = useState(false);
  const labels = COPY_LABELS[locale];

  function handleCopy() {
    navigator.clipboard.writeText(code).then(() => {
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }).catch(() => {
      // clipboard API 不可用时静默失败
    });
  }

  return (
    <div
      className={cn(
        'rounded-xl border border-border-default bg-bg-elevated overflow-hidden',
        className
      )}
    >
      {/* 文件名标题栏 */}
      {filename && (
        <div className="flex items-center justify-between px-4 py-2.5 bg-bg-secondary border-b border-border-default">
          <span className="text-xs text-text-muted font-mono">{filename}</span>
          <button
            type="button"
            onClick={handleCopy}
            aria-label={copied ? labels.copied : labels.copyCode}
            className={cn(
              'liquid-action-secondary flex min-h-11 items-center gap-1.5 rounded-lg px-3 text-xs',
              copied ? 'text-status-green' : 'text-text-muted hover:text-text-secondary'
            )}
          >
            {copied ? (
              <Check size={12} aria-hidden="true" />
            ) : (
              <Copy size={12} aria-hidden="true" />
            )}
            {copied ? labels.copied : labels.copy}
          </button>
        </div>
      )}

      {/* 代码内容 */}
      <div className="overflow-x-auto">
        <pre className="whitespace-pre-wrap break-words p-5 text-sm font-mono leading-relaxed text-text-secondary">
          <code>{code}</code>
        </pre>
      </div>
    </div>
  );
}
