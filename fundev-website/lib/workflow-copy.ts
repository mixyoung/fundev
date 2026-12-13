import type { SiteLocale } from './site-locale';

export const WORKFLOW_STAGE_IDS = [
  'research', 'docs', 'docs_confirm', 'spec', 'frontend', 'preview_confirm', 'backend', 'quality', 'delivery',
] as const;

export type WorkflowStageId = (typeof WORKFLOW_STAGE_IDS)[number];

const STAGE_LABELS = {
  zh: {
    research: '需求研究',
    docs: '核心文档',
    docs_confirm: '核心文档确认',
    spec: '开发规格与任务拆解',
    frontend: '前端实现与运行验证',
    preview_confirm: '预览确认',
    backend: '后端实现与联调',
    quality: '质量验证',
    delivery: '交付与发布',
  },
  en: {
    research: 'Requirements research',
    docs: 'Core documents',
    docs_confirm: 'Core document approval',
    spec: 'Specification & tasks',
    frontend: 'Frontend & runtime verification',
    preview_confirm: 'Preview approval',
    backend: 'Backend & integration',
    quality: 'Quality verification',
    delivery: 'Delivery & release',
  },
} as const satisfies Record<SiteLocale, Record<WorkflowStageId, string>>;

export function getWorkflowStages(locale: SiteLocale) {
  return WORKFLOW_STAGE_IDS.map((id) => ({
    id,
    label: STAGE_LABELS[locale][id],
    requiresApproval: id === 'docs_confirm' || id === 'preview_confirm',
  }));
}
