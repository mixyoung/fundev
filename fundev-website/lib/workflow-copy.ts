import type { SiteLocale } from './site-locale';

export const WORKFLOW_STAGE_IDS = [
  'research', 'docs', 'docs_confirm', 'spec', 'frontend', 'preview_confirm', 'backend', 'quality', 'delivery',
] as const;

export type WorkflowStageId = (typeof WORKFLOW_STAGE_IDS)[number];

const STAGE_LABELS = {
  zh: {
    research: '需求研究',
    docs: '文档生成',
    docs_confirm: '核心文档确认',
    spec: '规范生成',
    frontend: '前端实现',
    preview_confirm: '预览确认',
    backend: '后端实现',
    quality: '质量门禁',
    delivery: '交付',
  },
  en: {
    research: 'Research',
    docs: 'Core documents',
    docs_confirm: 'Core document approval',
    spec: 'Specification creation',
    frontend: 'Frontend',
    preview_confirm: 'Preview approval',
    backend: 'Backend',
    quality: 'Quality gate',
    delivery: 'Delivery',
  },
} as const satisfies Record<SiteLocale, Record<WorkflowStageId, string>>;

export function getWorkflowStages(locale: SiteLocale) {
  return WORKFLOW_STAGE_IDS.map((id) => ({
    id,
    label: STAGE_LABELS[locale][id],
    requiresApproval: id === 'docs_confirm' || id === 'preview_confirm',
  }));
}
