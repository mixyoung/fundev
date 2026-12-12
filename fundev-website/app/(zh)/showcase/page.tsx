import { ShowcasePageContent } from '@/components/pages/ShowcasePageContent';
import { getPageMetadata } from '@/lib/site-metadata';

export const metadata = getPageMetadata('zh', 'showcase');

export default function ShowcasePage() {
  return <ShowcasePageContent locale="zh" />;
}
