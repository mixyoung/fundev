import { Nav } from '@/components/layout/Nav';
import { Footer } from '@/components/layout/Footer';
import { DocsPageContent } from '@/components/pages/DocsPageContent';
import { getPageMetadata } from '@/lib/site-metadata';

export const metadata = getPageMetadata('zh', 'docs');

export default function DocsPage() {
  return (
    <>
      <Nav locale="zh" />
      <DocsPageContent locale="zh" />
      <Footer locale="zh" />
    </>
  );
}
