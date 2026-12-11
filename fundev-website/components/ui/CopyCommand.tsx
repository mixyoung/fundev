'use client';
/**
 * 开发：Excellent（11964948@qq.com）
 * 功能：命令复制组件
 * 作用：显示可一键复制的命令行，用于 Hero CTA
 * 创建时间：2026-03-08
 * 最后修改：2026-03-08
 */
import { useEffect, useState } from 'react';
import { Copy, Check } from 'lucide-react';
import type { SiteLocale } from '@/lib/site-locale';
import { cn } from '@/lib/utils';

const SURFACE_CLASSES = {
  default: 'rounded-lg border border-border-default bg-bg-secondary',
  terminal: 'rounded-lg border border-terminal-border bg-terminal-surface',
  liquid: 'liquid-command',
} as const;

interface CopyCommandProps {
  command: string;
  className?: string;
  locale?: SiteLocale;
  tone?: keyof typeof SURFACE_CLASSES;
}

export function CopyCommand({ command, className, locale = 'zh', tone = 'default' }: CopyCommandProps) {
  const [copied, setCopied] = useState(false);
  const dark = tone !== 'default';
  const labels = locale === 'zh'
    ? { copy: '复制', action: '复制安装命令', copied: '已复制命令' }
    : { copy: 'Copy', action: 'Copy install command', copied: 'Command copied' };

  useEffect(() => {
    if (!copied) return;
    const timeout = setTimeout(() => setCopied(false), 2000);
    return () => clearTimeout(timeout);
  }, [copied]);

  function handleCopy() {
    navigator.clipboard?.writeText(command).then(() => setCopied(true)).catch(() => setCopied(false));
  }

  return (
    <div
      className={cn(
        'flex items-center gap-3 px-4 py-3',
        SURFACE_CLASSES[tone],
        'text-left min-w-0 w-full sm:w-auto',
        className
      )}
    >
      <span aria-hidden="true" className={cn('shrink-0 font-mono text-sm select-none', dark ? 'text-terminal-blue' : 'text-text-muted')}>$</span>
      <span className={cn('min-w-0 flex-1 font-mono text-sm [overflow-wrap:anywhere]', dark ? 'text-terminal-ink' : 'text-text-primary')}>{command}</span>
      <button
        type="button"
        onClick={handleCopy}
        aria-label={copied ? labels.copied : labels.action}
        className={cn(
          'liquid-action-secondary inline-flex min-h-11 min-w-11 shrink-0 items-center justify-center gap-1 rounded-lg px-3 text-xs',
          copied && 'text-status-green',
        )}
      >
        {copied ? (
          <Check size={14} aria-hidden="true" />
        ) : (
          <Copy size={14} aria-hidden="true" />
        )}
        {dark && <span className="hidden sm:inline">{labels.copy}</span>}
      </button>
      <span className="sr-only" role="status">{copied ? labels.copied : ''}</span>
    </div>
  );
}
