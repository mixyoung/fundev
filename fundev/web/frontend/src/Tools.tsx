import { useRef, useState } from 'react';
import { ChevronRight, CircleCheck, CircleAlert } from 'lucide-react';
import { AlertDialog } from '@astryxdesign/core/AlertDialog';
import { Button } from '@astryxdesign/core/Button';
import { Switch } from '@astryxdesign/core/Switch';
import { Selector } from '@astryxdesign/core/Selector';
import { TextArea } from '@astryxdesign/core/TextArea';
import { useToast } from '@astryxdesign/core/Toast';
import { api, errorText, writeError } from './api';
import { useApi } from './resources';
import { Feedback, LoadState, mayLeave, type Notice, useGuardedDraft } from './common';

type ProjectProps = { projectDir: string; readOnly: boolean };
type ProjectHost = {
  id: string;
  ready: boolean | null;
  missing: string[];
  skill_versions: string[];
  expected_version?: string;
};
type ProjectHosts = { scope: 'manifest' | 'profile' | 'unconfigured'; hosts: ProjectHost[] };
const missingReason: Record<string, string> = {
  contract: '接入文件内容不符合要求',
  integrate: '缺少接入文件',
  skill: '缺少项目技能',
  slash: '缺少命令映射',
  dsh_skill_content: '项目技能内容与当前模板不一致',
};
function hostIssue(row: ProjectHost) {
  if (row.ready === true) return '接入文件检查通过';
  if (row.ready == null) return '未取得检查结果';
  return (
    row.missing
      .map((reason) => {
        const mismatch = row.skill_versions.filter((v) => v !== row.expected_version);
        if (reason === 'dsh_skill_content' && mismatch.length && row.expected_version)
          return '项目技能 ' + mismatch.join('、') + '，当前 Fundev ' + row.expected_version;
        return missingReason[reason] ?? reason;
      })
      .join('，') || '请查看详细诊断'
  );
}
import {
  HostDetails,
  hostUsageLabels,
  TextList,
  type Host,
  type ContractAudit,
} from './components/HostDetails';
type Catalog = { host_tools: Host[] };
type HostDoctor = {
  report: {
    overall_ready: boolean;
    hosts: Record<string, { ready: boolean; missing: string[]; checks?: { contract?: ContractAudit } }>;
  };
  compatibility: {
    overall_score: number;
    ready_hosts: number;
    total_hosts: number;
    hosts: Record<string, { score: number }>;
  };
  selected_targets: string[];
  detected_targets: string[];
};
type RuntimeStatus = 'pending' | 'passed' | 'failed';
type HostRuntime = {
  host: string;
  manual_runtime_status_label: string;
  manual_runtime_comment: string;
  manual_runtime_updated_at: string;
  final_trigger: string;
  precondition_label: string;
  precondition_guidance: string[];
  runtime_checklist: string[];
};
type HostValidation = {
  report: {
    hosts: HostRuntime[];
    summary: {
      fully_ready_count: number;
      total_hosts: number;
      surface_ready_count: number;
      runtime_passed_count: number;
      runtime_pending_count: number;
      runtime_failed_count: number;
      next_actions: string[];
    };
    blockers: { host: string; type: string; summary: string; next_action: string }[];
  };
};

const runtimeLabels = { pending: '标记待验收', passed: '标记通过', failed: '标记失败' };

function RuntimeEvidence({
  host,
  report,
  busy,
  save,
}: {
  host: HostRuntime;
  report: HostValidation['report'];
  busy: boolean;
  save: (status: RuntimeStatus, comment: string) => void;
}) {
  const [comment, setComment] = useState(host.manual_runtime_comment ?? '');
  useGuardedDraft(comment !== (host.manual_runtime_comment ?? ''), busy);
  const summary = report.summary;
  return (
    <div className="tool-entry stack">
      <div className="tool-section-head">
        <h3>运行时验收</h3>
        <span>
          {host.host} · {host.manual_runtime_status_label}
        </span>
      </div>
      {summary && (
        <p className="muted">
          完全就绪 {summary.fully_ready_count}/{summary.total_hosts} · 接入面就绪{' '}
          {summary.surface_ready_count}/{summary.total_hosts} · 通过 {summary.runtime_passed_count} · 待验收{' '}
          {summary.runtime_pending_count} · 失败 {summary.runtime_failed_count}
        </p>
      )}
      {!!report.blockers?.length && (
        <ul className="tool-list">
          {report.blockers.map((item, index) => (
            <li key={`${item.host}-${item.type}-${index}`}>
              <strong>{item.host}</strong> · {item.summary}
              {item.next_action && <p className="muted">{item.next_action}</p>}
            </li>
          ))}
        </ul>
      )}
      <p>
        触发方式 <code>{host.final_trigger}</code>
      </p>
      <p>宿主前置条件 {host.precondition_label}</p>
      <TextList lines={host.precondition_guidance} />
      <TextList lines={host.runtime_checklist} />
      {host.manual_runtime_updated_at && (
        <p className="muted">
          最近更新 <time dateTime={host.manual_runtime_updated_at}>{host.manual_runtime_updated_at}</time>
        </p>
      )}
      <TextArea label="验收备注" rows={3} value={comment} isDisabled={busy} onChange={setComment} />
      <div className="actions">
        {(Object.keys(runtimeLabels) as RuntimeStatus[]).map((status) => (
          <Button
            key={status}
            label={runtimeLabels[status]}
            isDisabled={busy}
            onClick={() => save(status, comment)}
          />
        ))}
      </div>
      {!!summary?.next_actions?.length && (
        <div>
          <strong>推荐动作</strong>
          <TextList lines={summary.next_actions} />
        </div>
      )}
    </div>
  );
}

export function HostsPanel({ projectDir = '.', readOnly }: ProjectProps) {
  const project = useApi<ProjectHosts>('/api/hosts/project', { project_dir: projectDir });
  const details = useRef<HTMLDetailsElement>(null);
  const [problemsOnly, setProblemsOnly] = useState(false);
  const rows = project.data?.hosts ?? [];
  const ready = rows.filter((r) => r.ready === true).length;
  const visible = rows
    .filter((r) => !problemsOnly || !r.ready)
    .sort((a, b) => Number(!!a.ready) - Number(!!b.ready));
  const catalog = useApi<Catalog>('/api/catalogs');
  const [filter, setFilter] = useState('all');
  const [hostId, setHostId] = useState('');
  const [auto, setAuto] = useState(false);
  const [doctor, setDoctor] = useState<HostDoctor>();
  const [validation, setValidation] = useState<HostValidation>();
  const [notice, setNotice] = useState<Notice>();
  const [busy, setBusy] = useState(false);
  const [repair, setRepair] = useState(false);
  const toast = useToast();
  useGuardedDraft(false, busy);
  function reset() {
    setDoctor(undefined);
    setValidation(undefined);
    setNotice(undefined);
  }
  function choose(id: string) {
    if (!mayLeave()) return;
    setHostId(id);
    reset();
  }
  const hosts = catalog.data?.host_tools ?? [];
  const filtered = hosts.filter(
    (host) => filter === 'all' || (host.category === 'cli' ? 'cli' : 'ide') === filter,
  );
  const selected = filtered.find((host) => host.id === hostId) ?? filtered[0];
  const runtime = validation?.report?.hosts?.find((host) => host.host === selected?.id);
  const hostQuery = { project_dir: projectDir, auto, host: auto ? undefined : selected?.id };

  async function copy(text: string) {
    try {
      await navigator.clipboard.writeText(text);
      toast({ body: '已复制到剪贴板。' });
    } catch {
      setNotice({ text: '复制失败，请选中页面上的命令手动复制。', error: true });
    }
  }

  async function diagnose(repair: boolean) {
    if (busy || (repair && readOnly) || !mayLeave()) return;
    let accepted = false;
    reset();
    setBusy(true);
    setNotice(undefined);
    try {
      const result = repair
        ? await api<HostDoctor>('/api/hosts/doctor/repair', {
            method: 'POST',
            query: { project_dir: projectDir },
            body: { auto, host: hostQuery.host ?? null, force: true },
          })
        : await api<HostDoctor>('/api/hosts/doctor', { query: hostQuery });
      setDoctor(result);
      project.refresh();
      accepted = repair;
      if (repair) setNotice({ text: '已运行宿主接入修复。' });
      const runtimeReport = await api<HostValidation>('/api/hosts/validate', { query: hostQuery });
      setValidation(runtimeReport);
      const inspectedHosts = runtimeReport.report.hosts;
      if (inspectedHosts.length && !inspectedHosts.some((host) => host.host === selected?.id)) {
        setFilter('all');
        setHostId(inspectedHosts[0].host);
      }
      setNotice({
        text: result.report.overall_ready
          ? '诊断已完成。接入面就绪，运行验收单独核对。'
          : '宿主诊断完成，存在未就绪项。',
        warning: !result.report.overall_ready,
      });
    } catch (cause) {
      setNotice({
        text: accepted
          ? '已执行修复，暂时无法核对接入状态。'
          : repair
            ? writeError(cause)
            : errorText(cause),
        error: true,
      });
    } finally {
      setBusy(false);
    }
  }

  async function saveRuntime(status: RuntimeStatus, comment: string) {
    if (!selected) return;
    setBusy(true);
    setNotice(undefined);
    try {
      await api('/api/hosts/runtime-validation', {
        method: 'POST',
        query: { project_dir: projectDir },
        body: { host: selected.id, status, comment, actor: 'user' },
      });
      try {
        setValidation(await api<HostValidation>('/api/hosts/runtime-validation', { query: hostQuery }));
        setNotice({ text: '已记录宿主真人验收状态。' });
      } catch (cause) {
        setNotice({ text: `验收已记录，刷新结果失败：${errorText(cause)}`, error: true });
      }
    } catch (cause) {
      setNotice({ text: writeError(cause), error: true });
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="stack">
      <section className="panel">
        <header className="panel-header">
          <h2>本项目的宿主接入</h2>
          <div className="row">
            {rows.length > 0 && (
              <span className="muted">
                {ready} / {rows.length} 就绪
              </span>
            )}
            <Button
              size="sm"
              label="重新检查"
              isDisabled={busy || project.loading}
              onClick={project.refresh}
            />
          </div>
        </header>
        <div className="panel-body stack compact">
          <LoadState {...project} retry={project.refresh} />
          {project.data && !project.error && (
            <>
              {rows.length ? (
                <>
                  <div className="row between">
                    <p className="muted">
                      根据{project.data.scope === 'profile' ? '项目宿主配置' : '项目接入清单'}
                      核对接入文件。实际能否运行，需要在对应开发工具中验收。
                    </p>
                    <Switch label="只看需处理" value={problemsOnly} onChange={setProblemsOnly} />
                  </div>
                  <ul className="host-rows">
                    {visible.map((row) => {
                      const host = hosts.find((h) => h.id === row.id);
                      return (
                        <li key={row.id}>
                          <button
                            type="button"
                            className="host-row"
                            disabled={!host || busy}
                            onClick={() => {
                              if (!mayLeave()) return;
                              setFilter('all');
                              setAuto(false);
                              setHostId(row.id);
                              reset();
                              if (details.current) {
                                details.current.open = true;
                                details.current.querySelector('summary')?.focus();
                                details.current.scrollIntoView({ block: 'start' });
                              }
                            }}
                          >
                            <strong>{host?.name || row.id}</strong>
                            <span className={row.ready ? 'host-ok' : 'host-issue'}>
                              {row.ready ? <CircleCheck size={15} /> : <CircleAlert size={15} />}
                              {row.ready ? '已就绪' : row.ready === false ? '需处理' : '未核对'}
                            </span>
                            <span className="muted">{hostIssue(row)}</span>
                            <ChevronRight size={16} aria-hidden="true" />
                          </button>
                        </li>
                      );
                    })}
                  </ul>
                  {!visible.length && <p>所有登记的宿主均已通过接入文件检查。</p>}
                </>
              ) : (
                <p>
                  此项目未登记可检查的宿主。请先在项目根目录运行 <code>fundev</code> 选择要接入的开发工具。
                </p>
              )}
            </>
          )}
        </div>
      </section>
      <details ref={details} className="panel host-directory">
        <summary>全部支持的宿主与诊断工具</summary>
        <div className="panel-body stack">
          <Feedback notice={notice} />
          {catalog.loading && (
            <p className="muted" role="status">
              正在读取宿主目录…
            </p>
          )}
          {catalog.error && <LoadState error={catalog.error} retry={catalog.refresh} />}
          {catalog.data && (
            <>
              <p className="muted">
                支持 {hosts.length} 个宿主 · CLI {hosts.filter((host) => host.category === 'cli').length} ·
                当前筛选 {filtered.length} 个
              </p>
              <div className="fields">
                <Selector
                  label="宿主类型"
                  value={filter}
                  isDisabled={busy}
                  options={[
                    { value: 'all', label: '全部' },
                    { value: 'cli', label: 'CLI' },
                    { value: 'ide', label: 'IDE / 扩展' },
                  ]}
                  onChange={(value) => {
                    if (!mayLeave()) return;
                    setFilter(value);
                    reset();
                  }}
                />
                <Selector
                  label="当前宿主"
                  value={selected?.id ?? ''}
                  hasSearch
                  isDisabled={busy || !selected}
                  options={filtered.map((h) => ({ value: h.id, label: h.name + ' (' + h.id + ')' }))}
                  onChange={choose}
                />
              </div>
              {!selected && <p className="empty">当前筛选没有匹配宿主。</p>}
              {!!filtered.length && (
                <details className="tool-details">
                  <summary>比较宿主</summary>
                  <div className="fields tool-inset">
                    {filtered.map((host) => (
                      <button
                        key={host.id}
                        className="tool-host-card"
                        disabled={busy}
                        aria-pressed={selected?.id === host.id}
                        onClick={() => choose(host.id)}
                      >
                        <strong>{host.name}</strong>
                        <span className="muted">
                          {host.category === 'cli'
                            ? 'CLI'
                            : host.category === 'assistant'
                              ? '桌面助手'
                              : 'IDE / 扩展'}{' '}
                          · 适配等级 {host.certification_label} ·{' '}
                          {hostUsageLabels[host.usage_mode] ?? host.usage_mode}
                        </span>
                        <code>{host.final_trigger || host.commands.trigger || host.primary_entry}</code>
                        {host.integration_files?.length > 0 && (
                          <small className="muted">{host.integration_files[0]}</small>
                        )}
                      </button>
                    ))}
                  </div>
                </details>
              )}
              <div className="actions">
                <Switch
                  label="自动检测宿主"
                  value={auto}
                  isDisabled={busy}
                  onChange={(v) => {
                    if (!mayLeave()) return;
                    setAuto(v);
                    reset();
                  }}
                />
                <Button
                  label="诊断接入状态"
                  variant="primary"
                  isLoading={busy}
                  isDisabled={busy || (!selected && !auto)}
                  onClick={() => void diagnose(false)}
                />
                <Button
                  label="诊断并修复"
                  isDisabled={readOnly || busy || (!selected && !auto)}
                  onClick={() => setRepair(true)}
                />
                {repair && (
                  <AlertDialog
                    isOpen
                    onOpenChange={setRepair}
                    title="确认修复宿主接入？"
                    description={
                      '将写入项目及宿主配置 · ' +
                      projectDir +
                      ' · ' +
                      (auto ? '自动检测的目标' : selected?.name)
                    }
                    actionLabel="确认修复"
                    actionVariant="destructive"
                    onAction={() => {
                      setRepair(false);
                      void diagnose(true);
                    }}
                  />
                )}
              </div>
              {busy && (
                <p className="muted" role="status">
                  正在检查宿主状态…
                </p>
              )}
              {doctor?.compatibility && (
                <div className="tool-entry stack">
                  <h3>诊断结果</h3>
                  <p>
                    兼容性评分 {doctor.compatibility.overall_score}/100 · 就绪{' '}
                    {doctor.compatibility.ready_hosts}/{doctor.compatibility.total_hosts} · 检测到{' '}
                    {doctor.detected_targets?.length ?? 0} 个宿主
                  </p>
                  <ul className="tool-list">
                    {doctor.selected_targets.map((target) => {
                      const entry = doctor.report.hosts[target];
                      return (
                        <li key={target}>
                          <strong>{target}</strong> ·{' '}
                          {entry?.ready === true ? '已就绪' : entry?.ready === false ? '未就绪' : '未知'} ·{' '}
                          {doctor.compatibility.hosts?.[target]?.score ?? '—'} 分
                          {!!entry?.missing?.length && (
                            <p className="muted">缺失项 {entry.missing.join('、')}</p>
                          )}
                        </li>
                      );
                    })}
                  </ul>
                </div>
              )}
              {runtime && validation && (
                <RuntimeEvidence
                  key={`${runtime.host}-${runtime.manual_runtime_updated_at}`}
                  host={runtime}
                  report={validation.report}
                  busy={busy}
                  save={(status, comment) => void saveRuntime(status, comment)}
                />
              )}
              {selected && (
                <HostDetails
                  host={selected}
                  contract={doctor?.report?.hosts?.[selected.id]?.checks?.contract}
                  copy={(value) => void copy(value)}
                />
              )}
            </>
          )}
        </div>
      </details>
    </div>
  );
}
