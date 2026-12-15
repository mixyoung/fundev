import { useEffect, useRef, useState } from 'react';
import type { FormEvent, KeyboardEvent, PointerEvent } from 'react';
import { api, errorText } from './api';
import './Tools.css';

type ProjectProps = { projectDir?: string };
type Notice = { text: string; error?: boolean };
type Option = { id: string; name: string };
type Catalog = {
  platforms: Option[];
  frontends: Option[];
  backends: Option[];
  domains: Option[];
  languages: Option[];
  host_tools: Host[];
};

function useRead<T>(path: string, projectDir?: string, enabled = true) {
  const [data, setData] = useState<T>();
  const [error, setError] = useState('');
  const [pending, setPending] = useState(enabled);
  const [revision, setRevision] = useState(0);
  useEffect(() => {
    if (!enabled) return;
    const controller = new AbortController();
    setPending(true);
    setError('');
    api<T>(path, { query: { project_dir: projectDir }, signal: controller.signal })
      .then((result) => {
        if (!controller.signal.aborted) setData(result);
      })
      .catch((cause: unknown) => {
        if (!controller.signal.aborted) setError(errorText(cause));
      })
      .finally(() => {
        if (!controller.signal.aborted) setPending(false);
      });
    return () => controller.abort();
  }, [enabled, path, projectDir, revision]);
  return { data, error, pending, setData, retry: () => setRevision((count) => count + 1) };
}

function Feedback({ notice }: { notice?: Notice }) {
  if (!notice?.text) return null;
  return <p className={`notice${notice.error ? ' error' : ''}`} role={notice.error ? 'alert' : 'status'}>{notice.text}</p>;
}

function ReadProblem({ error, retry }: { error: string; retry: () => void }) {
  return <div className="actions"><Feedback notice={{ text: error, error: true }} /><button className="button button-small" onClick={retry}>重试</button></div>;
}

const projectDefaults = {
  name: '', description: '', platform: 'web', frontend: 'react', backend: 'node', domain: '',
  language_preferences: ['python', 'typescript'], quality_gate: 80,
  host_compatibility_min_score: 80, host_compatibility_min_ready_hosts: 1,
};

type ProjectFields = typeof projectDefaults;
type ProjectConfig = ProjectFields & { version: string };

const projectChoices = [
  ['platform', '目标平台', 'platforms'], ['frontend', '前端框架', 'frontends'],
  ['backend', '后端脚手架模板', 'backends'], ['domain', '业务领域', 'domains'],
] as const;

export function SetupPanel({ projectDir, onProjectChanged }: ProjectProps & { onProjectChanged: () => void }) {
  const catalog = useRead<Catalog>('/api/catalogs');
  const config = useRead<ProjectConfig>('/api/config', projectDir ?? '.');
  const [draft, setDraft] = useState(projectDefaults);
  const [notice, setNotice] = useState<Notice>();
  const [saving, setSaving] = useState(false);
  const uninitialized = config.error.includes('项目未初始化');

  function update<K extends keyof ProjectFields>(field: K, value: ProjectFields[K]) {
    setDraft((current) => ({ ...current, [field]: value }));
  }

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setSaving(true);
    setNotice(undefined);
    try {
      const result = await api<{ message: string }>('/api/init', {
        method: 'POST', query: { project_dir: projectDir ?? '.' }, body: { ...draft, name: draft.name.trim() },
      });
      setNotice({ text: result.message });
      config.retry();
      onProjectChanged();
    } catch (cause) {
      setNotice({ text: errorText(cause), error: true });
    } finally {
      setSaving(false);
    }
  }

  return <section className="panel">
    <div className="panel-header"><h2>项目配置</h2></div>
    <div className="panel-body stack">
      <Feedback notice={notice} />
      {config.pending && <p className="muted" role="status">正在读取项目配置…</p>}
      {config.error && !uninitialized && <ReadProblem error={config.error} retry={config.retry} />}
      {catalog.error && <ReadProblem error={catalog.error} retry={catalog.retry} />}
      {config.data && <>
        <h3>{config.data.name}</h3>
        {config.data.description && <p>{config.data.description}</p>}
        <dl className="fields tool-facts">
          <Fact label="版本" value={config.data.version} />
          {projectChoices.map(([field, label, options]) => {
            const id = config.data?.[field];
            return <Fact key={field} label={label} value={catalog.data?.[options].find((item) => item.id === id)?.name ?? id} />;
          })}
          <Fact label="语言偏好" value={config.data.language_preferences.join('、')} />
          <Fact label="质量门禁" value={`${config.data.quality_gate}%`} />
          <Fact label="宿主兼容评分阈值" value={config.data.host_compatibility_min_score} />
          <Fact label="最少就绪宿主数" value={config.data.host_compatibility_min_ready_hosts} />
        </dl>
      </>}
      {uninitialized && catalog.pending && <p className="muted" role="status">正在读取技术选项…</p>}
      {uninitialized && catalog.data && <form className="stack" onSubmit={submit}>
        <h3>初始化新项目</h3>
        <label className="field">项目名称<input required maxLength={200} value={draft.name} onChange={(event) => update('name', event.target.value)} /></label>
        <label className="field">项目描述<textarea rows={3} maxLength={5000} value={draft.description} onChange={(event) => update('description', event.target.value)} /></label>
        <div className="fields">
          {projectChoices.map(([field, label, options]) => <label className="field" key={field}>{label}
            <select value={draft[field]} onChange={(event) => update(field, event.target.value)}>
              {catalog.data?.[options].map((item) => <option value={item.id} key={item.id}>{item.name}</option>)}
            </select>
          </label>)}
        </div>
        <label className="field">语言偏好（可多选）
          <select multiple size={6} value={draft.language_preferences} onChange={(event) => update('language_preferences', Array.from(event.currentTarget.selectedOptions, (item) => item.value))}>
            {catalog.data.languages.map((item) => <option value={item.id} key={item.id}>{item.name}</option>)}
          </select>
          <small className="muted">用于文档、实现建议与专家输出。</small>
        </label>
        <details className="tool-details">
          <summary>高级设置</summary>
          <div className="fields tool-inset">
            <label className="field">质量门禁（{draft.quality_gate}%）<input type="range" min={0} max={100} step={5} value={draft.quality_gate} onChange={(event) => update('quality_gate', event.target.valueAsNumber)} /></label>
            <label className="field">宿主兼容评分阈值<input type="number" required min={0} max={100} value={draft.host_compatibility_min_score} onChange={(event) => update('host_compatibility_min_score', event.target.valueAsNumber)} /></label>
            <label className="field">最少就绪宿主数<input type="number" required min={0} max={50} value={draft.host_compatibility_min_ready_hosts} onChange={(event) => update('host_compatibility_min_ready_hosts', event.target.valueAsNumber)} /></label>
          </div>
        </details>
        <div className="actions"><button className="button button-primary" disabled={saving || !draft.name.trim()}>{saving ? '正在初始化…' : '初始化项目'}</button></div>
      </form>}
    </div>
  </section>;
}

function Fact({ label, value }: { label: string; value?: string | number }) {
  return <div><dt className="muted">{label}</dt><dd>{value === '' || value == null ? '—' : value}</dd></div>;
}

type ParkingItem = {
  id: string; title: string; status: string; resolution_valid: boolean; blocks_delivery: boolean;
  reason_for_deferral: string; revisit_trigger: string; current_compromise: string;
  affected_components: string[]; resolved_target: string; resolution_notes: string;
};
type ParkingData = {
  passed: boolean; open_count: number; total_count: number; blocking_open_count: number;
  integrity_error: string | null; items: ParkingItem[];
  core_doc_leaks: { file: string; line: number; snippet: string; section?: string }[];
};
type CloseStatus = 'resolved' | 'superseded';
const parkingFields = {
  title: '决策主题', reason_for_deferral: '暂缓原因', revisit_trigger: '重开触发条件',
  current_compromise: '当前临时方案', affected_components_text: '受影响模块（逗号分隔）',
};

function ParkingEntry({ item, saving, resolve }: {
  item: ParkingItem; saving: boolean;
  resolve: (status: CloseStatus, target: string, notes: string) => void;
}) {
  const [target, setTarget] = useState('');
  const [notes, setNotes] = useState('');
  const states: Record<string, string> = { pending: '待处理', resolved: '已解除', superseded: '已替代' };
  const canResolve = item.status === 'pending' || item.resolution_valid === false;
  function close(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const submitter = (event.nativeEvent as SubmitEvent).submitter as HTMLButtonElement | null;
    resolve(submitter?.value === 'superseded' ? 'superseded' : 'resolved', target.trim(), notes.trim());
  }
  return <article className="tool-entry stack">
    <div className="tool-section-head">
      <h3>{item.title} <small className="muted">{item.id}</small></h3>
      <span>{item.resolution_valid === false ? '定论需复核' : states[item.status] ?? item.status}{item.blocks_delivery ? ' · 阻塞交付' : ''}</span>
    </div>
    <dl className="fields tool-facts">
      <Fact label="暂缓原因" value={item.reason_for_deferral} />
      <Fact label="重开触发条件" value={item.revisit_trigger} />
      <Fact label="当前临时方案" value={item.current_compromise} />
      {!!item.affected_components?.length && <Fact label="受影响模块" value={item.affected_components.join('、')} />}
    </dl>
    {canResolve ? <form className="stack" onSubmit={close}>
      <div className="fields">
        <label className="field">核心文档回写锚点<input required disabled={saving} placeholder="文件路径#章节标题" value={target} onChange={(event) => setTarget(event.target.value)} /></label>
        <label className="field">解决说明<input required disabled={saving} value={notes} onChange={(event) => setNotes(event.target.value)} /></label>
      </div>
      <div className="actions">
        <button className="button button-primary" value="resolved" disabled={saving}>核验核心文档并解除</button>
        <button className="button" value="superseded" disabled={saving}>标记替代关闭</button>
      </div>
    </form> : item.resolved_target && <p className="muted">已回写 <code>{item.resolved_target}</code> {item.resolution_notes}</p>}
  </article>;
}

export function ParkingPanel({ projectDir = '.' }: ProjectProps) {
  const ledger = useRead<ParkingData>('/api/parking-lot', projectDir);
  const [notice, setNotice] = useState<Notice>();
  const [saving, setSaving] = useState(false);
  async function change(path: string, body: unknown, success: string) {
    setSaving(true);
    setNotice(undefined);
    try {
      const response = await api<ParkingData>(path, { method: 'POST', query: { project_dir: projectDir }, body });
      ledger.setData(response);
      setNotice({ text: success });
      return true;
    } catch (cause) {
      setNotice({ text: errorText(cause), error: true });
      return false;
    } finally {
      setSaving(false);
    }
  }
  async function add(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const target = event.currentTarget;
    const form = new FormData(target);
    const value = (key: string) => String(form.get(key) ?? '').trim();
    const saved = await change('/api/parking-lot', {
      title: value('title'), reason_for_deferral: value('reason_for_deferral'),
      revisit_trigger: value('revisit_trigger'), current_compromise: value('current_compromise'),
      affected_components: value('affected_components_text').split(/[,，]/).map((item) => item.trim()).filter(Boolean),
      blocks_delivery: form.has('blocks_delivery'),
    }, '已登记未决事项。');
    if (saved) target.reset();
  }
  const disabled = saving || ledger.pending || Boolean(ledger.error || ledger.data?.integrity_error);

  return <section className="panel">
    <div className="panel-header"><h2>未决事项</h2><button className="button button-small" onClick={ledger.retry} disabled={saving || ledger.pending}>刷新账本</button></div>
    <div className="panel-body stack">
      <p className="muted">解除事项前，先在核心文档写下最终决定，并提供对应章节。</p>
      <Feedback notice={notice} />
      {ledger.pending && <p className="muted" role="status">正在读取账本…</p>}
      {ledger.error && <ReadProblem error={ledger.error} retry={ledger.retry} />}
      {ledger.data && <>
        <div className="actions"><strong>{ledger.data.passed ? '门禁通过' : '门禁阻断'}</strong><span>未决 {ledger.data.open_count} / 总计 {ledger.data.total_count}</span><span>阻塞交付 {ledger.data.blocking_open_count}</span></div>
        {!!ledger.data.integrity_error && <Feedback notice={{ text: `账本完整性校验失败：${ledger.data.integrity_error}`, error: true }} />}
        {!!ledger.data.core_doc_leaks.length && <div className="notice error">
          <strong>核心文档中有 {ledger.data.core_doc_leaks.length} 处待确认内容</strong>
          <ul className="tool-list">{ledger.data.core_doc_leaks.map((leak) => <li key={`${leak.file}:${leak.line}`}><code>{leak.file}:{leak.line}</code> {leak.section} {leak.snippet}</li>)}</ul>
        </div>}
        <form className="stack tool-entry" onSubmit={add}>
          <h3>登记新未决事项</h3>
          <div className="fields">
            {Object.entries(parkingFields).map(([key, label]) => <label className="field" key={key}>{label}<input name={key} disabled={disabled} required={key !== 'affected_components_text'} /></label>)}
            <label className="tool-check"><input type="checkbox" name="blocks_delivery" disabled={disabled} />阻塞交付</label>
          </div>
          <div className="actions"><button className="button button-primary" disabled={disabled}>新增未决事项</button></div>
        </form>
        {ledger.data.items.length === 0 && <p className="empty">当前项目暂无登记的未决事项。</p>}
        {ledger.data.items.map((item) => <ParkingEntry key={item.id} item={item} saving={disabled} resolve={(status, resolved_target, resolution_notes) => {
          void change(`/api/parking-lot/${encodeURIComponent(item.id)}/resolve`, { status, resolved_target, resolution_notes }, status === 'resolved' ? '已核验核心文档并解除事项。' : '已标记替代关闭。');
        }} />)}
      </>}
    </div>
  </section>;
}

const commandLabels = {
  setup: '一步接入', onboard: '安装集成', doctor: '修复诊断', resume: '恢复入口', smoke: 'Smoke 验收',
  bugfix: 'Bugfix 模式', trigger: '宿主主入口', slash: 'Slash 命令', skill: 'Skill 名称', run: '终端安装入口',
};
type Host = Option & {
  category: string; certification_label: string; runtime_label: string; certification_reason: string; certification_evidence: string[];
  official_docs_url: string; final_trigger: string; primary_entry: string; trigger_context: string;
  usage_location: string; usage_mode: string; host_protocol_mode: string; host_protocol_summary: string;
  requires_restart_after_onboard: boolean; integration_files: string[]; slash_command_file: string;
  post_onboard_steps: string[]; usage_notes: string[]; smoke_test_prompt: string; smoke_test_steps: string[];
  smoke_success_signal: string; notes: string; supports_slash: boolean;
  commands: Partial<Record<keyof typeof commandLabels, string>>;
};
type ContractAudit = {
  ok: boolean; surfaces: Record<string, unknown>;
  invalid_surfaces: Record<string, { path: string; missing_markers: string[] }>;
};
type HostDoctor = {
  report: { overall_ready: boolean; hosts: Record<string, { ready: boolean; missing: string[]; checks?: { contract?: ContractAudit } }> };
  compatibility: { overall_score: number; ready_hosts: number; total_hosts: number; hosts: Record<string, { score: number }> };
  selected_targets: string[]; detected_targets: string[];
};
type RuntimeStatus = 'pending' | 'passed' | 'failed';
type HostRuntime = {
  host: string; manual_runtime_status_label: string; manual_runtime_comment: string;
  manual_runtime_updated_at: string; final_trigger: string; precondition_label: string;
  precondition_guidance: string[]; runtime_checklist: string[];
};
type HostValidation = {
  report: {
    hosts: HostRuntime[];
    summary: {
      fully_ready_count: number; total_hosts: number; surface_ready_count: number;
      runtime_passed_count: number; runtime_pending_count: number; runtime_failed_count: number;
      next_actions: string[];
    };
    blockers: { host: string; type: string; summary: string; next_action: string }[];
  };
};

const hostUsageLabels: Record<string, string> = {
  'native-slash': '原生 Slash', 'agents-and-skill': 'AGENTS + Skill', 'rules-and-skill': 'Rules + Skill',
  'skill-only': 'Skill Only', 'rules-only': 'Rules Only',
};
const standardHostSteps = [
  '在宿主中触发 Fundev，首轮先说明已进入 Fundev 流水线。',
  '新项目从 research 开始，先读取 knowledge/ 和已有知识缓存，再调研同类产品。',
  '完成 PRD、架构和 UIUX 三份文档后停下来等待用户确认。',
  '确认后创建 Spec 和任务。有界面的项目先实现并运行前端，等待用户确认预览，再继续后端、测试和交付。',
];

function TextList({ lines = [], ordered = false }: { lines?: string[]; ordered?: boolean }) {
  if (!lines.length) return null;
  const Tag = ordered ? 'ol' : 'ul';
  return <Tag className="tool-list">{lines.map((line, index) => <li key={index}>{line}</li>)}</Tag>;
}

function validExternalLink(value: string) {
  try {
    const url = new URL(value);
    return url.protocol === 'https:' || url.protocol === 'http:';
  } catch {
    return false;
  }
}

function HostDetails({ host, contract, copy }: { host: Host; contract?: ContractAudit; copy: (text: string) => void }) {
  const trigger = host.final_trigger || host.commands.trigger || host.primary_entry;
  const projectStep = host.commands.setup || host.commands.onboard || '';
  const quickStart = [host.name, projectStep, ...(host.post_onboard_steps ?? []),
    host.requires_restart_after_onboard ? `重启 ${host.name}，使规则与 Skill 生效。` : '',
    trigger, host.usage_location, ...standardHostSteps, ...(host.usage_notes ?? []),
  ].filter(Boolean).join('\n');
  return <div className="tool-entry stack">
    <div className="tool-section-head"><h3>{host.name} 接入命令</h3><div className="actions">
      <button className="button button-small" onClick={() => copy(trigger)} disabled={!trigger}>复制最终输入</button>
      <button className="button button-small" onClick={() => copy(quickStart)}>复制完整试用步骤</button>
    </div></div>
    <dl className="fields tool-facts">
      <Fact label="接入等级" value={host.certification_label} /><Fact label="运行等级" value={host.runtime_label} />
      <Fact label="主入口" value={host.primary_entry} />
      <Fact label="最终输入" value={trigger} /><Fact label="触发上下文" value={host.trigger_context} />
      <Fact label="使用模式" value={hostUsageLabels[host.usage_mode] ?? host.usage_mode} />
      <Fact label="宿主协议" value={host.host_protocol_summary || host.host_protocol_mode} />
      <Fact label="触发位置" value={host.usage_location || host.trigger_context} />
      <Fact label="接入后重启" value={host.requires_restart_after_onboard ? '需要' : '无需'} />
    </dl>
    {(host.certification_reason || host.certification_evidence?.length > 0) && <div>
      <p>{host.certification_reason}</p><TextList lines={host.certification_evidence} />
    </div>}
    {validExternalLink(host.official_docs_url) && <p><a href={host.official_docs_url} target="_blank" rel="noreferrer">查看宿主官方文档</a></p>}
    <details className="tool-details" open>
      <summary>接入与恢复命令</summary>
      <div className="stack tool-inset">
        {(Object.keys(commandLabels) as (keyof typeof commandLabels)[]).map((key) => {
          if (key === 'slash' && !host.supports_slash) return null;
          if (key === 'skill' && !host.usage_mode.endsWith('skill') && host.usage_mode !== 'skill-only') return null;
          const command = host.commands[key];
          return command && <div className="tool-section-head" key={key}>
            <div><strong>{commandLabels[key]}</strong><div><code>{command}</code></div></div>
            <button className="button button-small" aria-label={`复制${commandLabels[key]}`} onClick={() => copy(command)}>复制</button>
          </div>;
        })}
        {host.slash_command_file && <p>Slash 命令文件 <code>{host.slash_command_file}</code></p>}
        {!!host.integration_files?.length && <div><strong>集成规则文件</strong><TextList lines={host.integration_files} /></div>}
      </div>
    </details>
    <details className="tool-details">
      <summary>触发与验收说明</summary>
      <div className="stack tool-inset">
        {!!host.post_onboard_steps?.length && <div><strong>接入后步骤</strong><TextList lines={host.post_onboard_steps} ordered /></div>}
        <div><strong>标准流程首轮响应</strong><TextList lines={standardHostSteps} ordered /></div>
        {!!host.usage_notes?.length && <div><strong>使用提示</strong><TextList lines={host.usage_notes} /></div>}
        {host.smoke_test_prompt && <div className="tool-section-head"><div><strong>验收触发语句</strong><div><code>{host.smoke_test_prompt}</code></div></div><button className="button button-small" onClick={() => copy(host.smoke_test_prompt)}>复制</button></div>}
        <TextList lines={host.smoke_test_steps} ordered />
        {host.smoke_success_signal && <p><strong>通过标准</strong> {host.smoke_success_signal}</p>}
        {host.notes && <p>{host.notes}</p>}
      </div>
    </details>
    {contract && <div className="stack">
      <strong>{contract.ok ? '接入面完整' : '接入面存在问题'}</strong>
      <p>已发现 {Object.keys(contract.surfaces ?? {}).length} 个受管接入面，失效 {Object.keys(contract.invalid_surfaces ?? {}).length} 个。</p>
      {!!Object.keys(contract.invalid_surfaces ?? {}).length && <ul className="tool-list">{Object.entries(contract.invalid_surfaces ?? {}).map(([name, item]) => <li key={name}>
        {name} <code>{item.path}</code>{item.missing_markers?.length ? ` · 缺失标记 ${item.missing_markers.join('、')}` : ''}
      </li>)}</ul>}
    </div>}
  </div>;
}

const runtimeLabels = { pending: '标记待验收', passed: '标记通过', failed: '标记失败' };

function RuntimeEvidence({ host, report, busy, save }: {
  host: HostRuntime; report: HostValidation['report']; busy: boolean;
  save: (status: RuntimeStatus, comment: string) => void;
}) {
  const [comment, setComment] = useState(host.manual_runtime_comment ?? '');
  const summary = report.summary;
  return <div className="tool-entry stack">
    <div className="tool-section-head"><h3>运行时验收</h3><span>{host.host} · {host.manual_runtime_status_label}</span></div>
    {summary && <p className="muted">完全就绪 {summary.fully_ready_count}/{summary.total_hosts} · 接入面就绪 {summary.surface_ready_count}/{summary.total_hosts} · 通过 {summary.runtime_passed_count} · 待验收 {summary.runtime_pending_count} · 失败 {summary.runtime_failed_count}</p>}
    {!!report.blockers?.length && <ul className="tool-list">{report.blockers.map((item, index) => <li key={`${item.host}-${item.type}-${index}`}><strong>{item.host}</strong> · {item.summary}{item.next_action && <p className="muted">{item.next_action}</p>}</li>)}</ul>}
    <p>触发方式 <code>{host.final_trigger}</code></p>
    <p>宿主前置条件 {host.precondition_label}</p>
    <TextList lines={host.precondition_guidance} /><TextList lines={host.runtime_checklist} />
    {host.manual_runtime_updated_at && <p className="muted">最近更新 <time dateTime={host.manual_runtime_updated_at}>{host.manual_runtime_updated_at}</time></p>}
    <label className="field">验收备注<textarea rows={3} value={comment} disabled={busy} onChange={(event) => setComment(event.target.value)} /></label>
    <div className="actions">{(Object.keys(runtimeLabels) as RuntimeStatus[]).map((status) => <button className={`button${status === 'passed' ? ' button-primary' : ''}`} key={status} disabled={busy} onClick={() => save(status, comment)}>{runtimeLabels[status]}</button>)}</div>
    {!!summary?.next_actions?.length && <div><strong>推荐动作</strong><TextList lines={summary.next_actions} /></div>}
  </div>;
}

export function HostsPanel({ projectDir = '.' }: ProjectProps) {
  const catalog = useRead<Catalog>('/api/catalogs');
  const [filter, setFilter] = useState('all');
  const [hostId, setHostId] = useState('');
  const [auto, setAuto] = useState(false);
  const [doctor, setDoctor] = useState<HostDoctor>();
  const [validation, setValidation] = useState<HostValidation>();
  const [notice, setNotice] = useState<Notice>();
  const [busy, setBusy] = useState(false);
  const hosts = catalog.data?.host_tools ?? [];
  const filtered = hosts.filter((host) => filter === 'all' || (host.category === 'cli' ? 'cli' : 'ide') === filter);
  const selected = filtered.find((host) => host.id === hostId) ?? filtered[0];
  const runtime = validation?.report?.hosts?.find((host) => host.host === selected?.id);
  const hostQuery = { project_dir: projectDir, auto, host: auto ? undefined : selected?.id };

  async function copy(text: string) {
    try {
      await navigator.clipboard.writeText(text);
      setNotice({ text: '已复制到剪贴板。' });
    } catch {
      setNotice({ text: '复制失败，请选中页面上的命令手动复制。', error: true });
    }
  }

  async function diagnose(repair: boolean) {
    setBusy(true);
    setNotice(undefined);
    try {
      const result = repair
        ? await api<HostDoctor>('/api/hosts/doctor/repair', { method: 'POST', query: { project_dir: projectDir }, body: { auto, host: hostQuery.host ?? null, force: true } })
        : await api<HostDoctor>('/api/hosts/doctor', { query: hostQuery });
      setDoctor(result);
      if (repair) setNotice({ text: '已运行宿主接入修复。' });
      const runtimeReport = await api<HostValidation>('/api/hosts/validate', { query: hostQuery });
      setValidation(runtimeReport);
      const inspectedHosts = runtimeReport.report.hosts;
      if (inspectedHosts.length && !inspectedHosts.some((host) => host.host === selected?.id)) {
        setFilter('all');
        setHostId(inspectedHosts[0].host);
      }
      setNotice({ text: result.report.overall_ready ? '宿主诊断通过，当前目标均已就绪。' : '宿主诊断完成，存在未就绪项。' });
    } catch (cause) {
      setNotice({ text: errorText(cause), error: true });
    } finally {
      setBusy(false);
    }
  }

  async function saveRuntime(status: RuntimeStatus, comment: string) {
    if (!selected) return;
    setBusy(true);
    setNotice(undefined);
    try {
      await api('/api/hosts/runtime-validation', { method: 'POST', query: { project_dir: projectDir }, body: { host: selected.id, status, comment, actor: 'user' } });
      try {
        setValidation(await api<HostValidation>('/api/hosts/runtime-validation', { query: hostQuery }));
        setNotice({ text: '已记录宿主真人验收状态。' });
      } catch (cause) {
        setNotice({ text: `验收已记录，刷新结果失败：${errorText(cause)}`, error: true });
      }
    } catch (cause) {
      setNotice({ text: errorText(cause), error: true });
    } finally {
      setBusy(false);
    }
  }

  return <section className="panel">
    <div className="panel-header"><h2>宿主工具</h2></div>
    <div className="panel-body stack">
      <Feedback notice={notice} />
      {catalog.pending && <p className="muted" role="status">正在读取宿主目录…</p>}
      {catalog.error && <ReadProblem error={catalog.error} retry={catalog.retry} />}
      {catalog.data && <>
        <p className="muted">共 {hosts.length} 个宿主 · CLI {hosts.filter((host) => host.category === 'cli').length} · 当前筛选 {filtered.length} 个</p>
        <div className="fields">
          <label className="field">宿主类型<select value={filter} disabled={busy} onChange={(event) => setFilter(event.target.value)}>
            <option value="all">全部</option><option value="cli">CLI</option><option value="ide">IDE / 扩展</option>
          </select></label>
          <label className="field">当前宿主<select value={selected?.id ?? ''} disabled={busy || !selected} onChange={(event) => setHostId(event.target.value)}>
            {filtered.map((host) => <option value={host.id} key={host.id}>{host.name} ({host.id})</option>)}
          </select></label>
        </div>
        {!selected && <p className="empty">当前筛选没有匹配宿主。</p>}
        {!!filtered.length && <details className="tool-details">
          <summary>比较宿主</summary>
          <div className="fields tool-inset">{filtered.map((host) => <button key={host.id} className="button tool-host-card" disabled={busy} aria-pressed={selected?.id === host.id} onClick={() => setHostId(host.id)}>
            <strong>{host.name}</strong>
            <span className="muted">{host.category === 'cli' ? 'CLI' : host.category === 'assistant' ? '桌面助手' : 'IDE / 扩展'} · 接入 {host.certification_label} · 运行 {host.runtime_label}</span>
            <code>{host.final_trigger || host.commands.trigger || host.primary_entry}</code>
            {host.integration_files?.length > 0 && <small className="muted">{host.integration_files[0]}</small>}
          </button>)}</div>
        </details>}
        <div className="actions">
          <label className="tool-check"><input type="checkbox" checked={auto} disabled={busy} onChange={(event) => setAuto(event.target.checked)} />自动检测宿主</label>
          <button className="button" disabled={busy || (!selected && !auto)} onClick={() => void diagnose(false)}>诊断接入状态</button>
          <button className="button" title="可写入项目和宿主配置" disabled={busy || (!selected && !auto)} onClick={() => void diagnose(true)}>诊断并修复</button>
        </div>
        {busy && <p className="muted" role="status">正在检查宿主状态…</p>}
        {doctor?.compatibility && <div className="tool-entry stack">
          <h3>诊断结果</h3>
          <p>兼容性评分 {doctor.compatibility.overall_score}/100 · 就绪 {doctor.compatibility.ready_hosts}/{doctor.compatibility.total_hosts} · 检测到 {doctor.detected_targets?.length ?? 0} 个宿主</p>
          <ul className="tool-list">{doctor.selected_targets.map((target) => {
            const entry = doctor.report.hosts[target];
            return <li key={target}><strong>{target}</strong> · {entry?.ready ? '已就绪' : '未就绪'} · {doctor.compatibility.hosts?.[target]?.score ?? 0} 分
              {!!entry?.missing?.length && <p className="muted">缺失项 {entry.missing.join('、')}</p>}
            </li>;
          })}</ul>
        </div>}
        {runtime && validation && <RuntimeEvidence key={`${runtime.host}-${runtime.manual_runtime_updated_at}`} host={runtime} report={validation.report} busy={busy} save={(status, comment) => void saveRuntime(status, comment)} />}
        {selected && <HostDetails host={selected} contract={doctor?.report?.hosts?.[selected.id]?.checks?.contract} copy={(value) => void copy(value)} />}
      </>}
    </div>
  </section>;
}

type Point = { x: number; y: number };
type Tool = 'rect' | 'arrow' | 'brush' | 'text';
type Shape = { color: string } & (
  | ({ tool: 'rect'; w: number; h: number } & Point)
  | { tool: 'arrow'; x1: number; y1: number; x2: number; y2: number }
  | { tool: 'brush'; points: Point[] }
  | ({ tool: 'text'; text: string } & Point)
);
type Trace = { tool: Exclude<Tool, 'text'>; start: Point; points: Point[]; color: string };
type Annotation = { id: string; run_id: string; surface_intent: string; note: string; image_path: string; created_at: string };
type AnnotationList = { items: Annotation[]; count: number };
type ReviewScreenshot = { screenshot?: { exists: boolean; url: string; relative_path: string } };
type Backdrop = { bitmap: ImageBitmap; path: string };
const annotationTools: Record<Tool, string> = { rect: '框选', arrow: '箭头', brush: '画笔', text: '文字' };

function strokeFrom(trace: Trace, end: Point): Shape {
  const { start, color } = trace;
  if (trace.tool === 'rect') return { tool: 'rect', color, ...start, w: end.x - start.x, h: end.y - start.y };
  if (trace.tool === 'arrow') return { tool: 'arrow', color, x1: start.x, y1: start.y, x2: end.x, y2: end.y };
  return { tool: 'brush', color, points: [...trace.points, end] };
}

function paintShape(context: CanvasRenderingContext2D, shape: Shape) {
  context.strokeStyle = shape.color;
  context.fillStyle = shape.color;
  context.lineWidth = 3;
  context.lineCap = 'round';
  context.lineJoin = 'round';
  if (shape.tool === 'rect') {
    context.strokeRect(shape.x, shape.y, shape.w, shape.h);
  } else if (shape.tool === 'text') {
    context.font = 'bold 16px system-ui, sans-serif';
    context.fillText(shape.text, shape.x, shape.y);
  } else if (shape.tool === 'brush') {
    context.beginPath();
    context.moveTo(shape.points[0].x, shape.points[0].y);
    for (const point of shape.points.slice(1)) context.lineTo(point.x, point.y);
    context.stroke();
  } else {
    context.beginPath();
    context.moveTo(shape.x1, shape.y1);
    context.lineTo(shape.x2, shape.y2);
    context.stroke();
    const angle = Math.atan2(shape.y2 - shape.y1, shape.x2 - shape.x1);
    const head = 12;
    context.beginPath();
    context.moveTo(shape.x2, shape.y2);
    for (const headAngle of [angle - Math.PI / 6, angle + Math.PI / 6]) {
      context.lineTo(shape.x2 - head * Math.cos(headAngle), shape.y2 - head * Math.sin(headAngle));
    }
    context.closePath();
    context.fill();
  }
}

const annotationPath = '/api/ui-feedback/annotations';
const permittedImage = /^image\/(png|jpeg|webp|gif|bmp|avif|x-icon|vnd\.microsoft\.icon)(?:;|$)/i;

export function AnnotationsPanel({ projectDir = '.', runId }: ProjectProps & { runId?: string }) {
  const annotations = useRead<AnnotationList>(annotationPath, projectDir);
  const review = useRead<ReviewScreenshot>(`/api/workflow/ui-review/${encodeURIComponent(runId ?? '')}`, projectDir, Boolean(runId));
  const canvas = useRef<HTMLCanvasElement>(null);
  const trace = useRef<Trace>();
  const imageRequest = useRef<AbortController>();
  const [background, setBackground] = useState<Backdrop>();
  const [shapes, setShapes] = useState<Shape[]>([]);
  const [preview, setPreview] = useState<Shape>();
  const [tool, setTool] = useState<Tool>('rect');
  const [color, setColor] = useState(() =>
    getComputedStyle(document.documentElement).getPropertyValue('--annotation-color').trim());
  const [caption, setCaption] = useState('');
  const [surface, setSurface] = useState('operate');
  const [note, setNote] = useState('');
  const [notice, setNotice] = useState<Notice>();
  const [saving, setSaving] = useState(false);
  const [loadingImage, setLoadingImage] = useState(false);
  const [cursor, setCursor] = useState<Point>();
  const scale = background ? Math.min(1, 1120 / Math.max(background.bitmap.width, background.bitmap.height)) : 1;
  const width = background ? Math.max(1, Math.round(background.bitmap.width * scale)) : 760;
  const height = background ? Math.max(1, Math.round(background.bitmap.height * scale)) : 420;
  const screenshot = review.data?.screenshot;

  useEffect(() => () => imageRequest.current?.abort(), []);
  useEffect(() => () => background?.bitmap.close(), [background]);

  function renderCanvas(showCursor: boolean) {
    const context = canvas.current?.getContext('2d');
    if (!context) return;
    const palette = getComputedStyle(context.canvas);
    const paper = palette.getPropertyValue('--paper').trim();
    context.fillStyle = paper;
    context.fillRect(0, 0, width, height);
    if (background) context.drawImage(background.bitmap, 0, 0, width, height);
    for (const shape of shapes) paintShape(context, shape);
    if (showCursor && preview) paintShape(context, preview);
    if (showCursor && cursor) {
      context.beginPath();
      context.arc(cursor.x, cursor.y, 6, 0, 2 * Math.PI);
      context.strokeStyle = palette.getPropertyValue('--annotation-cursor-dark').trim();
      context.lineWidth = 3;
      context.stroke();
      context.strokeStyle = paper;
      context.lineWidth = 1;
      context.stroke();
    }
  }

  useEffect(() => { renderCanvas(true); });

  async function loadImage(source: (signal: AbortSignal) => Promise<Blob>, path = '') {
    imageRequest.current?.abort();
    const controller = new AbortController();
    imageRequest.current = controller;
    setLoadingImage(true);
    setNotice(undefined);
    try {
      const blob = await source(controller.signal);
      if (!permittedImage.test(blob.type)) throw new Error('请选择 PNG、JPEG、WebP 或其他受支持的位图。');
      const bitmap = await createImageBitmap(blob);
      if (controller.signal.aborted) {
        bitmap.close();
        return;
      }
      setBackground({ bitmap, path });
      setShapes([]);
      setCursor(undefined);
      cancelTrace();
    } catch (cause) {
      if (!controller.signal.aborted) setNotice({ text: errorText(cause), error: true });
    } finally {
      if (!controller.signal.aborted) setLoadingImage(false);
    }
  }

  function loadScreenshot() {
    if (!screenshot?.exists || !screenshot.url || !runId) return;
    void loadImage(async (signal) => {
      const url = new URL(screenshot.url, window.location.origin);
      const path = `/api/workflow/ui-review/${encodeURIComponent(runId)}/screenshot`;
      if (url.origin !== window.location.origin || url.pathname !== path) throw new Error('截图地址不属于当前运行。');
      const response = await fetch(url.href, { signal, redirect: 'error', cache: 'no-store' });
      if (!response.ok) throw new Error(`截图加载失败（HTTP ${response.status}）。`);
      return response.blob();
    }, screenshot.relative_path);
  }

  function cancelTrace() {
    trace.current = undefined;
    setPreview(undefined);
  }

  function start(point: Point) {
    if (shapes.length >= 50) {
      setNotice({ text: '每条批注最多包含 50 个图形。', error: true });
      return;
    }
    if (tool === 'text') {
      const text = (caption || note || '批注').trim().slice(0, 2000);
      if (text) setShapes((current) => [...current, { tool: 'text', color, ...point, text }]);
      return;
    }
    trace.current = { start: point, tool, color, points: [point] };
  }

  function move(point: Point) {
    const active = trace.current;
    if (!active) return;
    if (active.tool === 'brush' && active.points.length < 1999) active.points.push(point);
    setPreview(strokeFrom(active, point));
  }

  function finish(point: Point) {
    const active = trace.current;
    if (!active) return;
    if (active.points.length > 1 || active.start.x !== point.x || active.start.y !== point.y) {
      setShapes((current) => [...current, strokeFrom(active, point)]);
    }
    cancelTrace();
  }

  function contain(point: Point) {
    return { x: Math.round(Math.max(0, Math.min(width, point.x))), y: Math.round(Math.max(0, Math.min(height, point.y))) };
  }

  function pointerPoint(event: PointerEvent<HTMLCanvasElement>) {
    const rectangle = event.currentTarget.getBoundingClientRect();
    return contain({ x: (event.clientX - rectangle.left) * width / rectangle.width, y: (event.clientY - rectangle.top) * height / rectangle.height });
  }

  function keyboard(event: KeyboardEvent<HTMLCanvasElement>) {
    if (loadingImage || saving) return;
    const position = cursor ?? { x: Math.round(width / 2), y: Math.round(height / 2) };
    if (event.key === 'Escape') { cancelTrace(); return; }
    if (event.key === 'Enter' || event.key === ' ') {
      event.preventDefault();
      if (event.repeat) return;
      setCursor(position);
      if (trace.current) finish(position);
      else start(position);
      return;
    }
    const direction = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[event.key];
    if (!direction) return;
    event.preventDefault();
    const step = event.shiftKey ? 20 : 4;
    const next = contain({ x: position.x + direction[0] * step, y: position.y + direction[1] * step });
    setCursor(next);
    move(next);
  }

  async function save() {
    setSaving(true);
    setNotice(undefined);
    try {
      renderCanvas(false);
      const image = canvas.current?.toDataURL('image/png') ?? '';
      renderCanvas(true);
      const response = await api<AnnotationList>(annotationPath, {
        method: 'POST', query: { project_dir: projectDir }, body: {
          run_id: runId ?? '', page_url: background?.path ?? '', surface_intent: surface,
          note: note.trim(), image_data_url: image, shapes,
        },
      });
      annotations.setData(response);
      if (annotations.error) annotations.retry();
      setNote('');
      setNotice({ text: '已保存截图批注。' });
    } catch (cause) {
      setNotice({ text: errorText(cause), error: true });
    } finally {
      setSaving(false);
    }
  }

  return <section className="panel">
    <div className="panel-header"><h2>截图批注</h2><button className="button button-small" disabled={annotations.pending || saving} onClick={annotations.retry}>刷新批注</button></div>
    <div className="panel-body stack">
      <Feedback notice={notice} />
      <div className="actions">
        {screenshot?.exists && <button className="button" disabled={loadingImage || saving} onClick={loadScreenshot}>载入当前运行截图</button>}
        <label className="field tool-file">上传截图<input type="file" accept="image/*" disabled={loadingImage || saving} onChange={(event) => {
          const file = event.currentTarget.files?.[0];
          if (file) void loadImage(async () => file);
          event.currentTarget.value = '';
        }} /></label>
      </div>
      {review.error && <ReadProblem error={review.error} retry={review.retry} />}
      {loadingImage && <p className="muted" role="status">正在载入截图…</p>}
      <div className="actions" aria-label="批注工具" role="group">
        {(Object.keys(annotationTools) as Tool[]).map((kind) => <button className={`button button-small${tool === kind ? ' button-primary' : ''}`} key={kind} aria-pressed={tool === kind} disabled={saving} onClick={() => { cancelTrace(); setTool(kind); }}>{annotationTools[kind]}</button>)}
        <label className="tool-check">批注颜色<input type="color" value={color} disabled={saving} onChange={(event) => setColor(event.target.value)} /></label>
        <button className="button button-small" disabled={!shapes.length || saving} onClick={() => { cancelTrace(); setShapes((current) => current.slice(0, -1)); }}>撤销</button>
        <button className="button button-small" disabled={(!background && !shapes.length) || saving || loadingImage} onClick={() => { cancelTrace(); setShapes([]); setBackground(undefined); }}>清空</button>
      </div>
      {tool === 'text' && <label className="field">批注文字<input maxLength={2000} value={caption} disabled={saving} onChange={(event) => setCaption(event.target.value)} /></label>}
      <p className="muted" id="annotation-key-controls">用方向键定位，按回车开始或完成标记，按 Esc 取消。</p>
      <div className="tool-canvas-shell"><canvas ref={canvas} className="tool-canvas" width={width} height={height} tabIndex={0} aria-label="截图批注画布" aria-describedby="annotation-key-controls"
        onPointerDown={(event) => {
          if (event.button !== 0 || !event.isPrimary || saving || loadingImage) return;
          setCursor(undefined);
          start(pointerPoint(event));
          if (trace.current) event.currentTarget.setPointerCapture(event.pointerId);
        }}
        onPointerMove={(event) => { if (event.currentTarget.hasPointerCapture(event.pointerId)) move(pointerPoint(event)); }}
        onPointerUp={(event) => { if (event.currentTarget.hasPointerCapture(event.pointerId)) finish(pointerPoint(event)); }}
        onPointerCancel={cancelTrace} onKeyDown={keyboard} onBlur={() => { setCursor(undefined); if (cursor) cancelTrace(); }} /></div>
      <div className="fields">
        <label className="field">界面用途<select value={surface} disabled={saving} onChange={(event) => setSurface(event.target.value)}><option value="operate">工作台 / 后台</option><option value="persuade">落地页 / 营销</option><option value="read">文档 / 阅读</option><option value="experience">画布 / 交互体验</option></select></label>
        <label className="field">批注说明<input maxLength={4000} value={note} disabled={saving} onChange={(event) => setNote(event.target.value)} /></label>
      </div>
      <div className="actions"><button className="button button-primary" disabled={saving || loadingImage || annotations.pending || (!background && !shapes.length && !note.trim())} onClick={() => void save()}>{saving ? '正在保存…' : '保存批注'}</button></div>
      <div className="tool-entry stack">
        <h3>已保存批注{annotations.data ? `（${annotations.data.count}）` : ''}</h3>
        {annotations.pending && <p className="muted" role="status">正在读取批注…</p>}
        {annotations.error && <ReadProblem error={annotations.error} retry={annotations.retry} />}
        {!annotations.pending && !annotations.error && annotations.data?.items.length === 0 && <p className="empty">当前项目暂无已保存批注。</p>}
        {!!annotations.data?.items.length && <ul className="tool-list">{annotations.data.items.slice(0, 5).map((item) => <li key={item.id}>
          <strong>{item.note || '矢量批注'}</strong> · {item.surface_intent}{item.run_id && ` · ${item.run_id}`}<div className="muted"><code>{item.image_path}</code></div>
        </li>)}</ul>}
      </div>
    </div>
  </section>;
}
