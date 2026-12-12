import type { ReactNode } from 'react';
import { SiteDocument } from '@/components/layout/SiteDocument';
import { getLayoutMetadata } from '@/lib/site-metadata';

export const metadata = getLayoutMetadata('en');

export default function RootLayout({ children }: { children: ReactNode }) {
  return <SiteDocument locale="en">{children}</SiteDocument>;
}
