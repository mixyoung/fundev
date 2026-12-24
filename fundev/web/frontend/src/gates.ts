export const gateSettings = {
  baseline: ['baseline-confirmation', '项目基线', '确认项目基线', '要求修改基线'],
  docs: ['docs-confirmation', '三文档确认', '确认三文档', '要求修改文档'],
  preview: ['preview-confirmation', '前端预览确认', '确认前端预览', '要求修改预览'],
  ui: ['ui-revision', 'UI 改版', '确认 UI 通过', '发起 UI 改版'],
  architecture: ['architecture-revision', '架构返工', '确认架构通过', '发起架构返工'],
  quality: ['quality-revision', '质量返工', '确认质量通过', '发起质量返工'],
} as const;
export type Gate = keyof typeof gateSettings;
