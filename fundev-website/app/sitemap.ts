import type { MetadataRoute } from 'next';
import { SITE_URL } from '@/lib/site-locale';

export const dynamic = 'force-static';

export default function sitemap(): MetadataRoute.Sitemap {
  const paths = ['', 'en/', 'docs/', 'en/docs/', 'changelog/', 'en/changelog/', 'benefits/', 'en/benefits/'];
  return paths.map(path => ({
    url: new URL(path, SITE_URL).href,
  }));
}
