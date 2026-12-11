import { type FormEvent, useState } from 'react';
import { api, errorText } from './api';
import { LoadState } from './Review';
import { useApi } from './resources';
import { type Run, activeRuns, statusLabel, timeLabel } from './workflow';

type Choice = { id: string; name: string; description?: string };
type Settings = {
  quality_gate: number;
  host_compatibility_min_score: number;
  host_compatibility_min_ready_hosts: number;
  language_preferences: string[];
};
const defaults: Settings = {
  quality_gate: 80, host_compatibility_min_score: 80,
  host_compatibility_min_ready_hosts: 1, language_preferences: [],
};
const thresholds = [
  ['quality_gate', '质量门禁阈值', 100],
  ['host_compatibility_min_score', '宿主兼容评分阈值', 100],
  ['host_compatibility_min_ready_hosts', '最少 Ready Host 数', undefined],
] as const;

export function RunControl({ projectDir, run, onStarted, onChanged }: {
  projectDir: string; run?: Run; onStarted: (runId: string) => void; onChanged: () => void;
}) {
  const phases = useApi<{ phases: Choice[] }>('/api/phases');
  const languages = useApi<{ languages: Choice[] }>('/api/catalogs');
  const [selected, setSelected] = useState<string[]>();
  const [settings, setSettings] = useState(defaults);
  const [pending, setPending] = useState(false);
  const [notice, setNotice] = useState<{ text: string; error?: boolean }>();
  const query = { project_dir: projectDir };
  const runPhases = selected ?? phases.data?.phases.map((phase) => phase.id) ?? [];
  const running = Boolean(run && activeRuns.has(run.status));

  async function perform(work: () => Promise<string>) {
    setPending(true);
    setNotice(undefined);
    try {
      setNotice({ text: await work() });
    } catch (error) {
      setNotice({ text: errorText(error), error: true });
    } finally {
      setPending(false);
    }
  }

  function start(event: FormEvent) {
    event.preventDefault();
    if (!runPhases.length || running || pending) return;
    void perform(async () => {
      const response = await api<{ run_id: string; message: string }>('/api/workflow/run', {
        method: 'POST', query, body: { ...settings, phases: runPhases },
      });
      onStarted(response.run_id);
      return response.message;
    });
  }

  return <section className="panel">
    <div className="panel-header"><h2>执行工作流</h2><p>宿主负责模型与开发，Fundev 记录流程和门禁。</p></div>
    <form className="panel-body stack" onSubmit={start}>
      <LoadState {...phases} retry={phases.refresh} />
      <LoadState {...languages} retry={languages.refresh} />
      {notice && <p className={`notice ${notice.error ? 'error' : ''}`} role={notice.error ? 'alert' : 'status'}>{notice.text}</p>}
      {run && <p className="muted"><code>{run.run_id}</code> · {statusLabel[run.status] ?? run.status}
        {typeof run.progress === 'number' && ` · ${run.progress}%`}</p>}
      {phases.data && <fieldset className="stack">
        <legend>运行阶段</legend>
        <div className="phase-options">{phases.data.phases.map((phase) =>
          <label key={phase.id} title={phase.description}>
            <input type="checkbox" checked={runPhases.includes(phase.id)} onChange={(event) => setSelected(
              event.target.checked ? [...runPhases, phase.id] : runPhases.filter((id) => id !== phase.id),
            )} /> {phase.name}
          </label>)}
        </div>
        {run?.requested_phases?.length ? <ul className="compact-list">{run.requested_phases.map((id) => {
          const complete = run.completed_phases?.includes(id);
          const name = phases.data?.phases.find((phase) => phase.id === id)?.name ?? id;
          return <li key={id}>{name} · {complete ? '已完成' : '尚未完成'}</li>;
        })}</ul> : null}
      </fieldset>}
      <div className="fields">{thresholds.map(([key, label, maximum]) =>
        <label className="field" key={key}>{label}<input type="number" min={0} max={maximum} required
          value={Number.isNaN(settings[key]) ? '' : settings[key]}
          onChange={(event) => setSettings({ ...settings, [key]: event.currentTarget.valueAsNumber })} />
        </label>)}</div>
      <label className="field">运行语言偏好（可多选，留空沿用项目配置）
        <select multiple size={5} value={settings.language_preferences}
          onChange={(event) => setSettings({ ...settings, language_preferences: Array.from(
            event.currentTarget.selectedOptions, (option) => option.value,
          ) })}>
          {languages.data?.languages.map((choice) => <option value={choice.id} key={choice.id}>{choice.name}</option>)}
        </select>
      </label>
      <p className="muted">运行时会同步项目的门禁阈值。</p>
      <div className="actions">
        <button type="button" className="button" disabled={pending} onClick={() => void perform(async () => {
          const config = await api<Partial<Settings>>('/api/config', { query });
          setSettings({
            quality_gate: config.quality_gate ?? defaults.quality_gate,
            host_compatibility_min_score: config.host_compatibility_min_score ?? defaults.host_compatibility_min_score,
            host_compatibility_min_ready_hosts: config.host_compatibility_min_ready_hosts
              ?? defaults.host_compatibility_min_ready_hosts,
            language_preferences: config.language_preferences ?? [],
          });
          return '已读取项目配置';
        })}>读取项目配置</button>
        <button className="button button-primary" type="submit" disabled={pending || running || !runPhases.length}>
          执行工作流
        </button>
        {run && ['queued', 'running'].includes(run.status) &&
          <button className="button button-danger" type="button" disabled={pending} onClick={() => void perform(async () => {
            const result = await api<{ message: string }>(`/api/workflow/cancel/${encodeURIComponent(run.run_id)}`,
              { method: 'POST', query });
            onChanged();
            return result.message;
          })}>取消运行</button>}
      </div>
    </form>
  </section>;
}

export function RunHistory({ runs, active, onSelect }: {
  runs?: Run[]; active?: string; onSelect: (runId: string) => void;
}) {
  if (!runs) return null;
  if (!runs.length) return <p className="empty">此项目没有运行记录。</p>;
  return <div className="table-scroll"><table>
    <thead><tr><th scope="col">运行编号</th><th scope="col">运行状态</th><th scope="col">进度</th>
      <th scope="col">执行阶段</th><th scope="col">更新时间</th></tr></thead>
    <tbody>{runs.map((run) => <tr key={run.run_id}>
      <td><button type="button" className="button button-small run-id"
        aria-current={run.run_id === active ? 'true' : undefined}
        onClick={() => onSelect(run.run_id)}>{run.run_id}</button></td>
      <td>{statusLabel[run.status] ?? run.status}</td>
      <td>{typeof run.progress === 'number' ? `${run.progress}%` : '—'}</td>
      <td>{run.completed_phases?.length ?? 0}/{run.requested_phases?.length ?? '—'}</td>
      <td>{timeLabel(run.updated_at) || '—'}</td>
    </tr>)}</tbody>
  </table></div>;
}
