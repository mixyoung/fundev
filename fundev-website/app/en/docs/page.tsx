import { Nav } from '@/components/layout/Nav';
import { Footer } from '@/components/layout/Footer';
import { DocsPageContent } from '@/components/pages/DocsPageContent';
import { getPageMetadata } from '@/lib/site-metadata';

export const metadata = getPageMetadata('en', 'docs');

export default function DocsPageEn() {
  return (
    <>
      <Nav locale="en" />
      <DocsPageContent locale="en" />
      <Footer locale="en" />
    </>
  );
}
