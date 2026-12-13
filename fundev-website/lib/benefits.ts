import type { SiteLocale } from './site-locale';

type Translation = Record<SiteLocale, string>;

export interface Benefit {
  id: string;
  partner: string;
  logo?: `/benefits/${string}`;
  url: `https://${string}`;
  offer: Translation;
  terms?: Translation;
  code?: string;
  /** Last eligible day, YYYY-MM-DD, Beijing time. Omit for an open-ended offer. */
  expiresOn?: string;
  order: number;
  enabled: boolean;
}

// Add confirmed offers here. Place partner logos in public/benefits/.
const benefits: readonly Benefit[] = [];

export function activeBenefits(offers: readonly Benefit[], now: number): Benefit[] {
  return offers.filter(({ enabled, expiresOn }) =>
    enabled && (!expiresOn || Date.parse(`${expiresOn}T23:59:59.999+08:00`) >= now)
  ).sort((a, b) => a.order - b.order);
}

export function publishedBenefits() {
  return activeBenefits(benefits, Date.now());
}
