'use client';
/**
 * 开发：Excellent（11964948@qq.com）
 * 功能：顶部导航栏
 * 作用：固定导航、响应式汉堡菜单、GitHub Star 数显示、官方群弹窗
 * 创建时间：2026-03-08
 * 最后修改：2026-03-26
 */
import { useEffect, useRef, useState } from 'react';
import Image from 'next/image';
import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { Github, Menu, X, Star, Users, Copy, Check, Mail } from 'lucide-react';
import { cn } from '@/lib/utils';
import { Button } from '@/components/ui/Button';
import { LocaleSwitch } from '@/components/ui/LocaleSwitch';
import { RELEASE_TAG } from '@/lib/constants';
import { formatStarCount, GITHUB_REPO_URL } from '@/lib/github';
import { useGithubStars } from '@/lib/useGithubStars';
import { assetPath, localizedPath, type SiteLocale } from '@/lib/site-locale';

const CONTACT_EMAIL = 'mixyoung@gmail.com';
const NAV_LINK_STYLE =
  'liquid-action-secondary inline-flex items-center whitespace-nowrap rounded-lg font-medium focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent-blue aria-[current=page]:font-semibold aria-[current=page]:underline aria-[current=page]:underline-offset-4 aria-[current=page]:[border-image-source:var(--liquid-secondary-pressed)]';

interface NavProps {
  locale?: SiteLocale;
}

const COPY = {
  zh: {
    nav: [
      { label: '功能', href: '/#features' },
      { label: '宿主', href: '/#hosts' },
      { label: '案例', href: '/showcase' },
      { label: '文档', href: '/docs' },
      { label: '更新', href: '/changelog' },
    ],
    start: '联系开发者',
    contactTitle: '联系 Fundev 开发者',
    mobileOpen: '打开菜单',
    mobileClose: '关闭菜单',
    ariaHome: 'Fundev 首页',
    ariaNav: '主导航',
    ariaMobileNav: '移动端导航',
    github: 'GitHub',
  },
  en: {
    nav: [
      { label: 'Features', href: '/#features' },
      { label: 'Hosts', href: '/#hosts' },
      { label: 'Showcase', href: '/showcase' },
      { label: 'Docs', href: '/docs' },
      { label: 'Changelog', href: '/changelog' },
    ],
    start: 'Contact',
    contactTitle: 'Contact the Fundev Developer',
    mobileOpen: 'Open menu',
    mobileClose: 'Close menu',
    ariaHome: 'Fundev home',
    ariaNav: 'Main navigation',
    ariaMobileNav: 'Mobile navigation',
    github: 'GitHub',
  },
} as const;

export function Nav({ locale = 'zh' }: NavProps) {
  const [mobileOpen, setMobileOpen] = useState(false);
  const [copied, setCopied] = useState(false);
  const mobileToggle = useRef<HTMLButtonElement>(null);
  const contactDialog = useRef<HTMLDialogElement>(null);
  const stars = useGithubStars();
  const copy = COPY[locale];
  const pathname = usePathname()?.replace(/\/$/, '') || '/';
  const navLinks = copy.nav.map((link) => {
    const href = localizedPath(locale, link.href);
    return { ...link, href, current: pathname === href };
  });

  useEffect(() => {
    document.documentElement.lang = locale === 'en' ? 'en' : 'zh-CN';
  }, [locale]);

  useEffect(() => {
    if (!mobileOpen) return;
    function closeOnEscape(event: KeyboardEvent) {
      if (event.key !== 'Escape') return;
      setMobileOpen(false);
      mobileToggle.current?.focus();
    }

    document.body.classList.add('max-lg:overflow-hidden');
    window.addEventListener('keydown', closeOnEscape);
    return () => {
      document.body.classList.remove('max-lg:overflow-hidden');
      window.removeEventListener('keydown', closeOnEscape);
    };
  }, [mobileOpen]);

  function openContact(fromMobile = false) {
    if (fromMobile) {
      mobileToggle.current?.focus();
      setMobileOpen(false);
    }
    setCopied(false);
    contactDialog.current?.showModal();
  }

  async function copyEmail() {
    try {
      await navigator.clipboard.writeText(CONTACT_EMAIL);
      setCopied(true);
    } catch {
      setCopied(false);
    }
  }

  return (
    <>
      <header className="fixed inset-x-0 top-0 z-50 border-b border-border-muted bg-bg-primary">
        <nav
          className="mx-auto flex h-14 max-w-6xl items-center justify-between gap-4 px-4 sm:px-6"
          aria-label={copy.ariaNav}
        >
          <Link
            href={localizedPath(locale, '/')}
            className="flex shrink-0 items-center rounded-md focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-accent-blue"
            aria-label={copy.ariaHome}
          >
            <Image
              src={assetPath('/fundev-lockup.png')}
              alt=""
              width={652}
              height={150}
              className="h-7 w-auto sm:h-8"
              priority
            />
          </Link>

          <ul className="hidden items-center gap-1.5 lg:mr-auto lg:flex" role="list">
            {navLinks.map((link) => (
              <li key={link.label}>
                <Link
                  href={link.href}
                  aria-current={link.current ? 'page' : undefined}
                  className={cn(NAV_LINK_STYLE, 'min-h-9 min-w-14 justify-center px-2.5 py-1.5 text-sm xl:px-3')}
                >
                  {link.label}
                </Link>
              </li>
            ))}
          </ul>

          <div className="hidden shrink-0 items-center gap-2 lg:flex xl:gap-3">
            <LocaleSwitch />
            <a
              href={GITHUB_REPO_URL}
              target="_blank"
              rel="noopener noreferrer"
              className={cn(
                'flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-sm',
                'border border-border-default bg-bg-secondary text-text-secondary',
                'hover:border-border-emphasis hover:text-text-primary',
                'transition-all duration-150'
              )}
              aria-label={locale === 'zh' ? 'GitHub 仓库' : 'GitHub repository'}
            >
              <Github size={14} aria-hidden="true" />
              <Star size={12} aria-hidden="true" />
              {stars > 0 && <span className="font-mono">{formatStarCount(stars)}</span>}
            </a>
            <span className="hidden font-mono text-xs tabular-nums text-text-muted xl:inline">
              {RELEASE_TAG}
            </span>
            <Button type="button" size="sm" onClick={() => openContact()}>
              <Users size={14} aria-hidden="true" />
              {copy.start}
            </Button>
          </div>

          <button
            ref={mobileToggle}
            type="button"
            className="rounded-xl border border-border-default bg-bg-secondary p-2 text-text-primary transition-colors hover:bg-bg-tertiary lg:hidden"
            onClick={() => setMobileOpen((prev) => !prev)}
            aria-expanded={mobileOpen}
            aria-controls="mobile-menu"
            aria-label={mobileOpen ? copy.mobileClose : copy.mobileOpen}
          >
            {mobileOpen ? <X size={20} aria-hidden="true" /> : <Menu size={20} aria-hidden="true" />}
          </button>
        </nav>
      </header>

      <nav
        className="fixed inset-0 z-40 overflow-y-auto bg-bg-primary pt-14 lg:hidden"
        id="mobile-menu"
        hidden={!mobileOpen}
        aria-label={copy.ariaMobileNav}
      >
        <div className="mx-auto flex max-w-6xl flex-col gap-2 px-4 py-5 sm:px-6">
          {navLinks.map((link) => (
            <Link
              key={link.label}
              href={link.href}
              onClick={() => setMobileOpen(false)}
              aria-current={link.current ? 'page' : undefined}
              className={cn(NAV_LINK_STYLE, 'min-h-11 px-5 py-2 text-base')}
            >
              {link.label}
            </Link>
          ))}
          <div className="mt-4 pt-4 border-t border-border-muted flex flex-col gap-3">
            <LocaleSwitch className="justify-center bg-bg-secondary" />
            <a
              href={GITHUB_REPO_URL}
              target="_blank"
              rel="noopener noreferrer"
              className="flex items-center gap-2 py-3 px-4 text-text-secondary hover:text-text-primary"
            >
              <Github size={16} aria-hidden="true" />
              {copy.github}
              {stars > 0 && (
                <span className="inline-flex items-center gap-1 font-mono text-xs">
                  <Star size={12} aria-hidden="true" />
                  {formatStarCount(stars)}
                </span>
              )}
            </a>
            <Button
              type="button"
              size="lg"
              className="w-full"
              onClick={() => openContact(true)}
            >
              <Users size={16} aria-hidden="true" />
              {copy.start}
            </Button>
          </div>
        </div>
      </nav>

      <dialog
        ref={contactDialog}
        className="m-auto w-[calc(100%_-_2rem)] max-w-sm rounded-2xl border border-border-default bg-bg-secondary text-text-primary backdrop:bg-slate-950/40"
        aria-labelledby="fundev-contact-title"
        onClick={(event) => {
          if (event.target === event.currentTarget) event.currentTarget.close();
        }}
      >
        <div className="relative p-5 sm:p-8">
          <button
            type="button"
            className="absolute top-3 right-3 p-1 text-text-muted hover:text-text-primary transition-colors rounded-md"
            onClick={() => contactDialog.current?.close()}
            aria-label={locale === 'zh' ? '关闭' : 'Close'}
          >
            <X size={20} aria-hidden="true" />
          </button>
          <div className="text-center">
            <h3 id="fundev-contact-title" className="mb-2 text-lg font-bold text-text-primary">{copy.contactTitle}</h3>
            <div className="mb-5 mt-4 flex flex-wrap items-center justify-center gap-2">
              <span className="max-w-full rounded-lg border border-border-default bg-bg-primary px-3 py-1.5 font-mono text-sm text-text-primary [overflow-wrap:anywhere]">
                {CONTACT_EMAIL}
              </span>
              <button
                type="button"
                onClick={copyEmail}
                className={cn(
                  'flex items-center gap-1 px-3 py-1.5 rounded-lg text-sm font-medium transition-all duration-150',
                  copied
                    ? 'bg-bg-tertiary text-status-green border border-border-default'
                    : 'bg-bg-primary text-accent-blue border border-border-default hover:bg-bg-tertiary'
                )}
                aria-live="polite"
              >
                {copied ? <Check size={14} /> : <Copy size={14} />}
                {copied ? (locale === 'zh' ? '已复制' : 'Copied') : (locale === 'zh' ? '复制' : 'Copy')}
              </button>
            </div>
            <a
              href={`mailto:${CONTACT_EMAIL}`}
              className="liquid-action-primary inline-flex w-full items-center justify-center gap-2 rounded-xl px-4 py-2.5 text-sm font-medium"
            >
              <Mail size={16} aria-hidden="true" />
              {locale === 'zh' ? '发送邮件' : 'Send email'}
            </a>
            <p className="text-xs text-text-muted mt-4">
              {locale === 'zh' ? '邮件是联系开发者的方式，欢迎反馈问题与需求' : 'Email is the way to reach the developer — issues and ideas welcome'}
            </p>
          </div>
        </div>
      </dialog>
    </>
  );
}
