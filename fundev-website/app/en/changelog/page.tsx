import { ChangelogPageContent } from '@/components/pages/ChangelogPageContent';
import { getPageMetadata } from '@/lib/site-metadata';

export const metadata = getPageMetadata('en', 'changelog');

export default function ChangelogPageEn() {
  return <ChangelogPageContent locale="en" />;
}
