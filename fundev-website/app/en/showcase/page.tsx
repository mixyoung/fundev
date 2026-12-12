import { ShowcasePageContent } from '@/components/pages/ShowcasePageContent';
import { getPageMetadata } from '@/lib/site-metadata';

export const metadata = getPageMetadata('en', 'showcase');

export default function ShowcasePage() {
  return <ShowcasePageContent locale="en" />;
}
