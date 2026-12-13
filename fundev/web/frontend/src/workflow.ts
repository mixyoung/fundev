export interface Stage {
  id: string;
  canonical_id?: string;
  name: string;
  status: string;
  description?: string;
}

export interface Binding {
  files?: string[];
  digest?: string;
  core_complete?: boolean;
}

export interface Review {
  status: string;
  comment?: string;
  run_id?: string;
  updated_at?: string;
  binding_matches_current?: boolean;
  current_artifact_binding?: Binding;
}

export interface PipelineSummary {
  stages: Stage[];
  current_stage_id: string;
  current_stage_canonical_id?: string;
  current_stage_name: string;
  workflow_status: string;
  blocker?: string;
  recommended_command?: string;
  evidence?: string;
  docs_gate?: { artifact_binding?: Binding };
  preview_gate?: { runtime_ready?: boolean };
  docs_confirmation?: Review;
  preview_confirmation?: Review;
  ui_revision?: Review;
  architecture_revision?: Review;
  quality_revision?: Review;
}

export interface HostWorkflow {
  current_stage_canonical_id: string;
  current_stage_name: string;
  blocking_gate?: string;
  blocking_reason?: string;
  recommended_workflow_command?: string;
}

export interface Finding {
  title?: string;
  level?: string;
  severity?: string;
  description?: string;
  recommendation?: string;
  location?: string;
  fix?: string;
}

export interface Run {
  run_id: string;
  project_dir?: string;
  status: string;
  message?: string;
  created_at?: string;
  started_at?: string;
  finished_at?: string;
  updated_at?: string;
  progress?: number;
  requested_phases?: string[];
  completed_phases?: string[];
  results?: { phase: string; quality_score?: number; output?: {
    issues?: Record<string, Finding[]>;
    score?: number; critical_count?: number; high_count?: number; report_path?: string;
  } }[];
  pipeline_summary?: PipelineSummary;
}

export interface Artifact {
  name: string;
  path: string;
  relative_path: string;
  size_bytes: number;
}

export const stageGroups = [
  { name: '方案准备', stages: [
    ['research', '需求研究'], ['docs', '核心文档'], ['docs_confirm', '核心文档确认'],
  ] },
  { name: '宿主实施', stages: [
    ['spec', '开发规格与任务拆解'], ['frontend', '前端实现与运行验证'], ['preview_confirm', '预览确认'], ['backend', '后端实现与联调'],
  ] },
  { name: '验证交付', stages: [['quality', '质量验证'], ['delivery', '交付与发布']] },
] as const;

export const phases = stageGroups.flatMap<readonly [string, string]>(({ stages }) => stages);

export const activeRuns = new Set(['queued', 'running', 'cancelling']);

export const statusLabel: Record<string, string> = {
  completed: '已完成', failed: '失败', error: '失败', cancelled: '已取消', cancelling: '正在取消',
  queued: '排队中', running: '进行中', pending: '未开始', unknown: '未读取',
  waiting: '待确认', waiting_confirmation: '等待人工确认', not_applicable: '不适用', blocked: '有阻塞',
  waiting_docs_confirmation: '待文档确认', waiting_preview_confirmation: '待预览确认',
  waiting_baseline_confirmation: '待基线确认', waiting_resume_gate: '待恢复确认',
  waiting_ui_revision: '待 UI 改版', waiting_parking_lot_closure: '待处理未决事项',
  pending_review: '待确认', revision_requested: '需修改', confirmed: '已确认',
};

export function timeLabel(value?: string) {
  if (!value) return '';
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? value : date.toLocaleString('zh-CN', { hour12: false });
}

export const docTypes = [
  ['prd', '产品需求'], ['architecture', '技术架构'], ['uiux', '界面设计'],
] as const;

const normalizedPath = (path: string) => path.replaceAll('\\', '/');

export function coreDocuments(binding?: Binding, artifacts: Artifact[] = []) {
  const boundPaths = new Set(binding?.files?.map(normalizedPath));
  return docTypes.map(([id, title]) => ({
    id, title,
    artifact: artifacts.find((item) =>
      boundPaths.has(normalizedPath(item.path)) && item.name.endsWith(`-${id}.md`)),
  }));
}

export function pendingGate(summary?: PipelineSummary) {
  if (!summary) return;
  if (summary.workflow_status === 'waiting_docs_confirmation') return 'docs';
  if (summary.workflow_status === 'waiting_confirmation' && summary.stages.some((stage) =>
    (stage.canonical_id === 'docs_confirm' || stage.id === 'confirmation_gate') && stage.status === 'waiting',
  )) return 'docs';
  if (summary.workflow_status === 'waiting_preview_confirmation') return 'preview';
}

export function boundScreenshot(endpoint: string, query: string | undefined) {
  if (!query || !query.startsWith(`${endpoint}?`)) return undefined;
  return query;
}
