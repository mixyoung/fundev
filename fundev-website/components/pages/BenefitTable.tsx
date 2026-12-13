'use client';

import Image from 'next/image';
import { useEffect, useState } from 'react';
import { ArrowUpRight, Check, Copy, Gift, Mail, Sparkle } from 'lucide-react';
import { activeBenefits, type Benefit } from '@/lib/benefits';
import { CONTACT_EMAIL } from '@/lib/constants';
import { assetPath, type SiteLocale } from '@/lib/site-locale';

const COPY = {
  zh: {
    partner: '合作伙伴',
    offer: '专属福利',
    code: '优惠码',
    visit: '前往',
    link: '领取链接',
    copy: '复制优惠码',
    copied: '已复制',
    failed: '自动复制失败，请手动复制。',
    until: '有效期至',
    empty: '更多专属福利正在筹备中',
    invite: '欢迎为 Fundev 用户提供试用额度、订阅折扣或其他专属福利。',
    contact: '联系合作',
  },
  en: {
    partner: 'Partner',
    offer: 'Offer',
    code: 'Promo code',
    visit: 'View offer',
    link: 'Redeem',
    copy: 'Copy promo code',
    copied: 'Copied',
    failed: 'Copy the code manually.',
    until: 'Valid through',
    empty: 'New offers are on the way',
    invite: 'Get in touch to share a free trial, a discount or another perk with Fundev users.',
    contact: 'Partner with us',
  },
} as const;

function PromoCode({ code, locale }: { code: string; locale: SiteLocale }) {
  const copy = COPY[locale];
  const [status, setStatus] = useState<'idle' | 'copied' | 'failed'>('idle');

  useEffect(() => {
    if (status !== 'copied') return;
    const timeout = window.setTimeout(() => setStatus('idle'), 2000);
    return () => window.clearTimeout(timeout);
  }, [status]);

  async function copyCode() {
    try {
      await navigator.clipboard.writeText(code);
      setStatus('copied');
    } catch {
      setStatus('failed');
    }
  }

  return (
    <>
      <button
        type="button"
        aria-label={`${copy.copy} ${code}`}
        onClick={copyCode}
        className="inline-flex min-h-10 max-w-full items-center gap-2 rounded-lg border border-border-default bg-bg-primary px-2.5 py-1.5 font-mono text-xs font-medium transition-colors hover:border-accent-blue hover:text-accent-blue md:min-h-8"
      >
        <span className="min-w-0 select-all [overflow-wrap:anywhere]">{code}</span>
        {status === 'copied'
          ? <Check size={15} className="shrink-0 text-status-green" aria-hidden="true" />
          : <Copy size={14} className="shrink-0" aria-hidden="true" />}
      </button>
      <span role="status" className="block text-xs empty:hidden mt-2">
        {status === 'copied' && <span className="text-status-green">{copy.copied}</span>}
        {status === 'failed' && <span className="text-status-red">{copy.failed}</span>}
      </span>
      {status === 'failed' && (
        <input
          aria-label={copy.code}
          className="mt-1 w-full min-w-0 rounded-lg border border-border-default p-2 font-mono text-xs"
          value={code}
          readOnly
          onFocus={event => event.currentTarget.select()}
          onClick={event => event.currentTarget.select()}
        />
      )}
    </>
  );
}

function ComingSoon({ locale }: { locale: SiteLocale }) {
  const copy = COPY[locale];
  return (
    <div className="flex flex-col items-center px-5 py-10 text-center sm:py-12">
      <div aria-hidden="true" className="relative mb-6 h-16 w-32">
        <div className="absolute inset-y-1 left-4 w-24 -rotate-12 rounded-xl border border-border-default bg-bg-elevated" />
        <div className="absolute inset-y-1 left-4 flex w-24 rotate-6 items-center justify-between rounded-xl border border-accent-blue/40 bg-bg-tertiary pl-4 text-accent-blue shadow-md shadow-accent-blue/10">
          <Gift size={30} strokeWidth={1.7} />
          <span className="h-full w-7 border-l-2 border-dashed border-accent-blue/40" />
        </div>
        <Sparkle className="absolute -top-1 right-0 fill-bg-elevated text-accent-blue" size={16} />
        <Sparkle className="absolute bottom-0 left-0 text-accent-blue" size={12} />
      </div>
      <h2 className="text-xl font-semibold">{copy.empty}</h2>
      <p className="mt-2 max-w-md text-balance text-sm leading-6 text-text-muted">{copy.invite}</p>
      <a
        className="liquid-action-secondary mt-5 inline-flex items-center gap-2 rounded-xl px-5 py-3 text-sm font-medium"
        href={`mailto:${CONTACT_EMAIL}`}
      >
        <Mail size={16} aria-hidden="true" /> {copy.contact}
      </a>
    </div>
  );
}

function deadline(day: string, locale: SiteLocale) {
  return new Intl.DateTimeFormat(locale === 'zh' ? 'zh-CN' : 'en-US', {
    dateStyle: 'medium', timeZone: 'UTC',
  }).format(new Date(day));
}

export function BenefitTable({ offers, locale }: { offers: Benefit[]; locale: SiteLocale }) {
  const copy = COPY[locale];
  const [visible, setVisible] = useState(offers);

  // The static export may stay online past an offer’s deadline.
  useEffect(() => {
    if (!offers.some(offer => offer.expiresOn)) return;
    const refresh = () => setVisible(activeBenefits(offers, Date.now()));
    refresh();
    const timer = window.setInterval(refresh, 60_000);
    return () => window.clearInterval(timer);
  }, [offers]);

  return (
    <div className="overflow-hidden rounded-3xl border border-border-default bg-bg-secondary shadow-sm shadow-accent-blue/5">
      <table className="w-full table-fixed text-left text-sm [overflow-wrap:anywhere] max-md:block">
        <caption className="sr-only">{copy.offer}</caption>
        <thead className="border-b border-border-muted bg-bg-tertiary text-text-secondary max-md:sr-only">
          <tr>
            <th scope="col" className="w-1/4 px-5 py-3.5 font-semibold">{copy.partner}</th>
            <th scope="col" className="px-3 py-3.5 font-semibold">{copy.offer}</th>
            <th scope="col" className="w-[21%] px-3 py-3.5 font-semibold">{copy.code}</th>
            <th scope="col" className="w-36 px-5 py-3.5 text-right font-semibold">{copy.link}</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-border-muted max-md:block">
          {visible.length === 0 && (
            <tr className="max-md:block">
              <td colSpan={4} className="max-md:block"><ComingSoon locale={locale} /></td>
            </tr>
          )}
          {visible.map(item => (
            <tr key={item.id} className="transition-colors hover:bg-bg-primary/60 max-md:grid max-md:grid-cols-[minmax(0,1fr)_auto] max-md:items-center max-md:gap-3 max-md:p-5 md:h-[68px]">
              <th scope="row" className="col-span-2 text-left font-semibold md:px-5 md:py-4">
                <div className="flex items-center gap-3">
                  {item.logo && (
                    <Image
                      src={assetPath(item.logo)}
                      alt=""
                      width={36}
                      height={36}
                      className="h-9 w-9 shrink-0 rounded-xl object-contain"
                    />
                  )}
                  {item.partner}
                </div>
              </th>
              <td className="col-span-2 leading-6 text-text-secondary md:px-3 md:py-3">
                {item.offer[locale]}
                {item.terms && <p className="text-xs leading-5 text-text-muted">{item.terms[locale]}</p>}
                {item.expiresOn && (
                  <p className="text-xs leading-5 text-text-muted">
                    {copy.until} <time dateTime={item.expiresOn}>{deadline(item.expiresOn, locale)}</time> (UTC+8)
                  </p>
                )}
              </td>
              <td className="min-w-0 md:px-3 md:py-3">
                {item.code
                  ? <PromoCode code={item.code} locale={locale} />
                  : <span className="text-text-muted max-md:hidden">—</span>}
              </td>
              <td className="text-right md:px-5">
                <a
                  href={item.url}
                  target="_blank"
                  rel="noopener noreferrer sponsored"
                  className="inline-flex min-h-11 items-center gap-1 whitespace-nowrap font-medium text-accent-blue hover:text-accent-blue-hover hover:underline"
                >
                  {copy.visit}<span className="sr-only"> {item.partner}</span>
                  <ArrowUpRight size={15} aria-hidden="true" />
                </a>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
