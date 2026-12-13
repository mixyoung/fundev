import type { MetadataRoute } from 'next';
import { SITE_URL } from '@/lib/site-locale';

export const dynamic = 'force-static';

export default function sitemap(): MetadataRoute.Sitemap {
  return ['', 'en/', 'docs/', 'en/docs/', 'changelog/', 'en/changelog/'].map(path => ({
    url: new URL(path, SITE_URL).href,
  }));
}
