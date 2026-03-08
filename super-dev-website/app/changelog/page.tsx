import type { Metadata } from 'next';
import { ChangelogPageContent } from '@/components/pages/ChangelogPageContent';

export const metadata: Metadata = {
  title: '更新日志',
  description: 'Super Dev 版本更新历史',
};

export default function ChangelogPage() {
  return <ChangelogPageContent locale="zh" />;
}
