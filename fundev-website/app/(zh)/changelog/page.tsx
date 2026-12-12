import { ChangelogPageContent } from '@/components/pages/ChangelogPageContent';
import { getPageMetadata } from '@/lib/site-metadata';

export const metadata = getPageMetadata('zh', 'changelog');

export default function ChangelogPage() {
  return <ChangelogPageContent locale="zh" />;
}
