'use client';
import { useEffect, useRef, useState } from 'react';
import { cn } from '@/lib/utils';
import { TERMINAL_LINES } from '@/lib/constants';
import type { SiteLocale } from '@/lib/site-locale';

type LineType = 'input' | 'output' | 'success' | 'blank' | 'brand' | 'info' | 'certified';

function getLineStyle(type: string): string {
  const styles: Record<LineType, string> = {
    input: 'text-terminal-ink',
    output: 'text-terminal-secondary',
    success: 'text-terminal-green',
    blank: '',
    brand: 'text-terminal-blue font-medium',
    info: 'text-terminal-muted',
    certified: 'text-terminal-green',
  };
  return styles[type as LineType] ?? 'text-terminal-secondary';
}

function getLinePrefix(type: string): string {
  if (type === 'input') return '$ ';
  return '  ';
}

interface TerminalWindowProps {
  className?: string;
  locale?: SiteLocale;
}

export function TerminalWindow({ className, locale = 'zh' }: TerminalWindowProps) {
  const [visibleLines, setVisibleLines] = useState(0);
  const [started, setStarted] = useState(false);
  const element = useRef<HTMLDivElement>(null);
  const lines = TERMINAL_LINES[locale];

  useEffect(() => {
    if (!element.current || !('IntersectionObserver' in window)) {
      setStarted(true);
      return;
    }
    const observer = new IntersectionObserver(([entry]) => {
      if (!entry.isIntersecting) return;
      setStarted(true);
      observer.disconnect();
    });
    observer.observe(element.current);
    return () => observer.disconnect();
  }, []);

  useEffect(() => {
    setVisibleLines(0);
  }, [locale]);

  useEffect(() => {
    if (!started || visibleLines >= lines.length) return;
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
      setVisibleLines(lines.length);
      return;
    }
    const delay = lines[visibleLines].type === 'blank' ? 80 : 120;
    const timer = setTimeout(() => setVisibleLines((prev) => prev + 1), delay);
    return () => clearTimeout(timer);
  }, [started, visibleLines, lines]);

  return (
    <div
      ref={element}
      className={cn(
        'rounded-2xl border border-terminal-border bg-terminal-surface overflow-hidden',
        className
      )}
    >
      <div className="flex items-center gap-2 px-4 py-3 bg-terminal-header border-b border-terminal-border">
        <span className="text-xs text-terminal-muted font-mono">
          {locale === 'zh' ? '模拟终端输出' : 'Simulated terminal output'}
        </span>
      </div>

      <div className="p-5 font-mono text-sm leading-relaxed min-h-[320px]">
        {lines.slice(0, visibleLines).map((line, index) => (
          <div key={index} className={cn('whitespace-pre-wrap [overflow-wrap:anywhere]', getLineStyle(line.type))}>
            {line.type === 'blank' ? (
              <span>&nbsp;</span>
            ) : (
              <>
                <span className="text-terminal-blue">{getLinePrefix(line.type)}</span>
                {line.text}
              </>
            )}
          </div>
        ))}
        {started && visibleLines < lines.length && (
          <span className="inline-block w-2 h-4 bg-terminal-blue animate-blink" aria-hidden="true" />
        )}
      </div>
    </div>
  );
}
