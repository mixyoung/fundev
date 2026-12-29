export interface Stage {
  id: string;
  canonical_id?: string;
  name: string;
  status: string;
  description?: string;
  guidance?: string;
  evidence?: string;
  files?: string[];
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
  active_change_id?: string;
  baseline_governance?: { audit_exists?: boolean };
  artifacts?: { frontend_runtime_report?: string; delivery_manifest_path?: string };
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

export type Run = {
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
  results?: {
    phase: string;
    quality_score?: number;
    output?: {
      issues?: Record<string, Finding[]>;
      score?: number;
      critical_count?: number;
      high_count?: number;
      report_path?: string;
    };
  }[];
  pipeline_summary?: PipelineSummary;
};

export interface Artifact {
  name: string;
  path: string;
  relative_path: string;
  size_bytes: number;
}

export const stageGroups = [
  {
    name: '方案准备',
    stages: [
      ['research', '需求研究'],
      ['docs', '核心文档'],
      ['docs_confirm', '核心文档确认'],
    ],
  },
  {
    name: '宿主实施',
    stages: [
      ['spec', '开发规格与任务拆解'],
      ['frontend', '前端实现与运行验证'],
      ['preview_confirm', '预览确认'],
      ['backend', '后端实现与联调'],
    ],
  },
  {
    name: '验证交付',
    stages: [
      ['quality', '质量验证'],
      ['delivery', '交付与发布'],
    ],
  },
] as const;

export const phases = stageGroups.flatMap<readonly [string, string]>(({ stages }) => stages);

export const activeRuns = new Set(['queued', 'running', 'cancelling']);

export const statusLabel: Record<string, string> = {
  started: '已受理',
  ready: '已就绪',
  incomplete: '不完整',
  passed: '已通过',
  resolved: '已解除',
  superseded: '已替代',
  waiting_architecture_revision: '待架构返工',
  waiting_quality_revision: '待质量返工',
  completed: '已完成',
  failed: '失败',
  error: '失败',
  cancelled: '已取消',
  cancelling: '正在取消',
  queued: '排队中',
  running: '进行中',
  current: '当前待办',
  pending: '未开始',
  unknown: '未读取',
  waiting: '待确认',
  waiting_confirmation: '等待人工确认',
  not_applicable: '不适用',
  blocked: '有阻塞',
  waiting_docs_confirmation: '待文档确认',
  waiting_preview_confirmation: '待预览确认',
  waiting_baseline_confirmation: '待基线确认',
  waiting_resume_gate: '待恢复确认',
  waiting_ui_revision: '待 UI 改版',
  waiting_parking_lot_closure: '待处理未决事项',
  pending_review: '待确认',
  revision_requested: '需修改',
  confirmed: '已确认',
};

export function runDuration(run: Run) {
  const elapsed = Date.parse(run.finished_at || '') - Date.parse(run.started_at || '');
  if (!Number.isFinite(elapsed) || elapsed < 0) return '';
  if (elapsed < 1000) return '不足 1 秒';
  const seconds = Math.floor(elapsed / 1000);
  return seconds < 60 ? seconds + ' 秒' : Math.floor(seconds / 60) + ' 分 ' + (seconds % 60) + ' 秒';
}

export function timeLabel(value?: string) {
  if (!value) return '';
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? value : date.toLocaleString('zh-CN', { hour12: false });
}

export const docTypes = [
  ['prd', '产品需求'],
  ['architecture', '技术架构'],
  ['uiux', '界面设计'],
] as const;

const normalizedPath = (path: string) => path.replaceAll('\\', '/');

const unique = (items: Artifact[]) => (items.length === 1 ? items[0] : undefined);

export function coreDocuments(binding?: Binding, artifacts: Artifact[] = []) {
  const boundPaths = new Set(binding?.files?.map(normalizedPath));
  return docTypes.map(([id, title]) => ({
    id,
    title,
    artifact: unique(
      artifacts.filter(
        (item) => boundPaths.has(normalizedPath(item.path)) && item.name.endsWith(`-${id}.md`),
      ),
    ),
  }));
}

// When the host owns the work there may be no Web run or run archive.
export function projectDocuments(binding?: Binding): Artifact[] {
  return (binding?.files ?? []).flatMap((path) => {
    const name = normalizedPath(path).split('/').at(-1);
    if (!name || !docTypes.some(([id]) => name.endsWith('-' + id + '.md'))) return [];
    return [{ name, path, relative_path: 'output/' + name, size_bytes: 0 }];
  });
}

export const stageHelp: Record<string, string> = {
  research: '梳理用户需求、同类产品和项目约束，把调研结论写入研究报告。',
  docs: '根据调研起草产品需求、技术架构和界面设计三份文档，在待审文档中逐份核对。',
  docs_confirm: '由你审阅三份文档。通过后才能拆解任务，有异议时提交修改意见。',
  spec: '把确认的方案拆成开发任务和验收条件，核对本次变更的范围。',
  frontend: '在 Codex 等开发工具中实现主要界面，启动项目，验证关键操作并保存运行证据。',
  preview_confirm: '亲自预览主要页面和操作。需要改动时反馈给开发工具，满意后再确认。',
  backend: '完成接口和数据存储，验证前后端联调及异常处理。',
  quality: '运行测试和质量检查，修复未通过的项目并重新验证。',
  delivery: '核对交付材料、测试结果和发布条件。查看证据不会自动发布。',
};

export function pendingGate(summary?: PipelineSummary) {
  if (!summary) return;
  if (summary.workflow_status === 'waiting_docs_confirmation') return 'docs';
  if (
    summary.workflow_status === 'waiting_confirmation' &&
    summary.stages.some(
      (stage) =>
        (stage.canonical_id === 'docs_confirm' || stage.id === 'confirmation_gate') &&
        stage.status === 'waiting',
    )
  )
    return 'docs';
  if (summary.workflow_status === 'waiting_preview_confirmation') return 'preview';
}

export function boundScreenshot(endpoint: string, query: string | undefined, project?: string) {
  if (!query || !query.startsWith(`${endpoint}?`)) return undefined;
  const params = new URLSearchParams(query.slice(endpoint.length + 1));
  if (!project || params.getAll('project_dir').length !== 1 || params.get('project_dir') !== project)
    return undefined;
  return query;
}
export function filterRuns(runs: Run[], query: string, status: string, order: string) {
  const filtered = runs.filter(
    (r) => (!status || r.status === status) && r.run_id.toLowerCase().includes(query.trim().toLowerCase()),
  );
  if (order === 'server') return filtered;
  return filtered.sort((a, b) => {
    const x = Date.parse(a.updated_at || ''),
      y = Date.parse(b.updated_at || '');
    if (!Number.isFinite(x)) return Number.isFinite(y) ? 1 : 0;
    if (!Number.isFinite(y)) return -1;
    return order === 'latest' ? y - x : x - y;
  });
}

export function uninitialized(error?: string) {
  return error === '项目未初始化' || error === '404: 项目未初始化';
}
export type Settings = {
  quality_gate: number;
  host_compatibility_min_score: number;
  host_compatibility_min_ready_hosts: number;
  language_preferences: string[];
};
export const limits = [
  ['quality_gate', '质量门禁阈值', 100],
  ['host_compatibility_min_score', '宿主兼容评分阈值', 100],
  ['host_compatibility_min_ready_hosts', '最少就绪宿主数', 50],
] as const;
export const settingKeys = [...limits.map((row) => row[0]), 'language_preferences'] as const;
export const validSettings = (s: Settings) =>
  limits.every(([key, , max]) => Number.isInteger(s[key]) && s[key] >= 0 && s[key] <= max);
export function changedFields<T extends object>(base: T, next: T, keys: readonly (keyof T)[]) {
  return Object.fromEntries(
    keys.filter((k) => JSON.stringify(base[k]) !== JSON.stringify(next[k])).map((k) => [k, next[k]]),
  );
}
export const safeSettings = (s: Settings): Settings => ({
  quality_gate: s.quality_gate,
  host_compatibility_min_score: s.host_compatibility_min_score,
  host_compatibility_min_ready_hosts: s.host_compatibility_min_ready_hosts,
  language_preferences: s.language_preferences,
});
export function suggestedLanguages(frontend = '', backend = '') {
  const ids: string[] = [];
  const backends: Record<string, string> = {
    node: 'javascript',
    python: 'python',
    java: 'java',
    go: 'go',
    rust: 'rust',
    csharp: 'csharp',
    php: 'php',
    ruby: 'ruby',
    dart: 'dart',
    kotlin: 'kotlin',
    swift: 'swift',
  };
  if (backends[backend]) ids.push(backends[backend]);
  if (/^(react|next|vue|nuxt|angular|svelte)/i.test(frontend)) ids.push('typescript');
  if (frontend === 'flutter') ids.push('dart');
  return [...new Set(ids)];
}

export function describeChanges(
  old: Settings & { description?: string; domain?: string; industry?: string },
  next: Settings & { description?: string; domain?: string; industry?: string },
  domains: { id: string; name: string }[] = [],
  languages: { id: string; name: string }[] = [],
  industries: { id: string; name: string }[] = [],
) {
  const labels = [
    ['industry', '所属行业'],
    ['domain', '业务领域'],
    ...limits.map(([key, label]) => [key, label] as const),
    ['language_preferences', '语言偏好'],
    ['description', '项目描述'],
  ] as const;
  return labels
    .filter(([k]) =>
      k === 'industry'
        ? (old[k] ?? '') !== (next[k] ?? '')
        : JSON.stringify(old[k]) !== JSON.stringify(next[k]),
    )
    .map(([k, label]) => {
      const show = (v: (typeof old)[typeof k]) =>
        k === 'industry'
          ? industries.find((item) => item.id === v)?.name || v || '不限行业'
          : k === 'domain'
            ? domains.find((d) => d.id === v)?.name || v || '通用'
            : Array.isArray(v)
              ? v.map((code) => languages.find((item) => item.id === code)?.name || code).join('、') || '无'
              : v === ''
                ? '空'
                : String(v);
      return label + ' · ' + show(old[k]) + ' → ' + show(next[k]);
    });
}
export function matchingRun<T extends { run_id?: string; project_dir?: string }>(
  run: Run | undefined,
  payload: T | undefined,
) {
  return run &&
    payload &&
    run.run_id === payload.run_id &&
    !!run.project_dir &&
    !!payload.project_dir &&
    normalizedPath(run.project_dir) === normalizedPath(payload.project_dir)
    ? payload
    : undefined;
}

export type Target = { project_name?: string; target_version?: string };
export type Readiness = Target & {
  passed?: boolean;
  generated_at?: string;
  score?: number;
  threshold?: number;
  failed_checks?: string[];
  blocked_unknowns?: unknown[];
  summary?: { executive_summary?: string };
};
export function readinessLabel(data?: Readiness, proof?: Target) {
  if (!data?.project_name || !data.target_version) return '尚无可核对的项目结论';
  if (proof && (proof.project_name !== data.project_name || proof.target_version !== data.target_version))
    return '评估目标不一致，请重新核对';
  if (data.passed === false) return '项目未达到交付条件';
  if (data.passed !== true || data.blocked_unknowns?.length || data.failed_checks?.length)
    return '项目交付条件待核对';
  return '项目就绪评估已通过';
}
