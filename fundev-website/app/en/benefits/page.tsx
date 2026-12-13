import { BenefitsPageContent } from '@/components/pages/BenefitsPageContent';
import { getPageMetadata } from '@/lib/site-metadata';

export const metadata = getPageMetadata('en', 'benefits');

export default function BenefitsPage() {
  return <BenefitsPageContent locale="en" />;
}
