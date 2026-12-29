import { useState } from 'react';
import { HostComparison, HostRow, type ProjectHost } from './components/HostRow';
import { AlertDialog } from '@astryxdesign/core/AlertDialog';
import { Button } from '@astryxdesign/core/Button';
import { Switch } from '@astryxdesign/core/Switch';
import { TextInput } from '@astryxdesign/core/TextInput';
import { combineHosts, findHosts, rowsForStatus, statusLabels, toolTypes } from './catalogView';
import { Selector } from '@astryxdesign/core/Selector';
import { TextArea } from '@astryxdesign/core/TextArea';
import { useToast } from '@astryxdesign/core/Toast';
import { api, errorText, writeError } from './api';
import { useApi } from './resources';
import { Feedback, LoadState, mayLeave, type Notice, useGuardedDraft } from './common';

type ProjectProps = { projectDir: string; readOnly: boolean };
type ProjectHosts = { scope: 'manifest' | 'profile' | 'unconfigured'; hosts: ProjectHost[] };
import { HostDetails, TextList, type Host, type ContractAudit } from './components/HostDetails';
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
  readOnly,
  save,
}: {
  host: HostRuntime;
  report: HostValidation['report'];
  busy: boolean;
  readOnly: boolean;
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
      <TextArea
        label="验收备注"
        rows={3}
        value={comment}
        isDisabled={busy || readOnly}
        onChange={setComment}
      />
      <div className="actions">
        {(Object.keys(runtimeLabels) as RuntimeStatus[]).map((status) => (
          <Button
            key={status}
            label={runtimeLabels[status]}
            isDisabled={busy || readOnly}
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
  const [search, setSearch] = useState('');
  const [status, setStatus] = useState('all');
  const rows = project.error ? undefined : project.data?.hosts;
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
    if (busy || !mayLeave()) return;
    setAuto(false);
    setHostId(id === hostId ? '' : id);
    reset();
    if (id !== hostId)
      requestAnimationFrame(() => {
        document
          .getElementById('host-details-' + id)
          ?.previousElementSibling?.scrollIntoView({ block: 'nearest' });
      });
  }
  function narrow(text: string, category: string, state: string) {
    if (busy || !mayLeave()) return;
    setSearch(text);
    setFilter(category);
    setStatus(state);
    setHostId('');
    reset();
  }
  const hosts = catalog.data?.host_tools ?? [];
  const directory = combineHosts(hosts, rows);
  const matches = findHosts(directory, search, filter, 'all');
  const { visible, retained } = rowsForStatus(matches, status, hostId);
  const filtered = visible.flatMap((row) => (row.host ? [row.host] : []));
  const selected = filtered.find((host) => host.id === hostId);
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
    if (busy || (!auto && !selected) || (repair && readOnly) || !mayLeave()) return;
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
      setNotice({
        text: result.report.overall_ready
          ? '诊断已完成。接入面就绪，运行验收单独核对。'
          : '宿主诊断完成，存在未就绪项。',
        warning: !result.report.overall_ready,
      });
    } catch (cause) {
      setNotice({
        text: accepted ? '已执行修复，暂时无法核对接入状态。' : repair ? writeError(cause) : errorText(cause),
        error: true,
      });
    } finally {
      setBusy(false);
    }
  }

  async function saveRuntime(status: RuntimeStatus, comment: string) {
    if (!selected || readOnly || busy) return;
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

  const diagnostics = (
    <div className="stack compact host-diagnostics">
      <Feedback notice={notice} />
      <div className="actions">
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
              '将写入项目及宿主配置 · ' + projectDir + ' · ' + (auto ? '自动检测的目标' : selected?.name)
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
            兼容性评分 {doctor.compatibility.overall_score}/100 · 就绪 {doctor.compatibility.ready_hosts}/
            {doctor.compatibility.total_hosts} · 检测到 {doctor.detected_targets?.length ?? 0} 个宿主
          </p>
          <ul className="tool-list">
            {doctor.selected_targets.map((target) => {
              const entry = doctor.report.hosts[target];
              return (
                <li key={target}>
                  <strong>{target}</strong> ·{' '}
                  {entry?.ready === true ? '已就绪' : entry?.ready === false ? '未就绪' : '未知'} ·{' '}
                  {doctor.compatibility.hosts?.[target]?.score ?? '—'} 分
                  {!!entry?.missing?.length && <p className="muted">缺失项 {entry.missing.join('、')}</p>}
                </li>
              );
            })}
          </ul>
        </div>
      )}
      {auto && validation && <p className="muted">如需记录运行验收，请展开对应宿主并单独诊断。</p>}
      {runtime && validation && (
        <RuntimeEvidence
          key={`${runtime.host}-${runtime.manual_runtime_updated_at}`}
          host={runtime}
          readOnly={readOnly}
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
    </div>
  );
  const labels = { all: '全部', ...statusLabels };
  return (
    <section className="panel host-directory">
      <header className="panel-header">
        <h2>本项目的宿主接入</h2>
        <Button
          size="sm"
          label="重新检查"
          isDisabled={busy || project.loading}
          onClick={() => {
            if (mayLeave()) {
              reset();
              project.refresh();
            }
          }}
        />
      </header>
      <div className="panel-body stack">
        <div className="stack compact">
          <div className="directory-summary">
            {catalog.data && (
              <span>
                支持 <strong>{hosts.length}</strong> 个宿主
              </span>
            )}
            {rows && (
              <>
                <span>
                  本项目登记 <strong>{rows.length}</strong> 个
                </span>
                <span>
                  已就绪 <strong>{rows.filter((row) => row.ready === true).length}</strong> 个
                </span>
              </>
            )}
          </div>
          <LoadState {...project} retry={project.refresh} />
          <LoadState {...catalog} retry={catalog.refresh} />
          <p className="muted">
            {project.error ? (
              '暂时无法核对本项目的接入状态。请重试，或先浏览支持的工具。'
            ) : rows?.length === 0 ? (
              <>
                当前项目还没有登记宿主。在项目根目录运行 <code>fundev</code>，选择要接入的开发工具。
              </>
            ) : (
              '这里检查项目接入文件。能否运行，请在对应开发工具中验证。'
            )}
          </p>
        </div>
        <div className="directory-filters">
          <TextInput
            label="搜索宿主"
            placeholder="输入名称或标识，如 Codex"
            value={search}
            isDisabled={busy}
            onChange={(v) => narrow(v, filter, status)}
          />
          <Selector
            label="工具类型"
            value={filter}
            isDisabled={busy}
            options={Object.entries({ all: '全部类型', ...toolTypes }).map(([value, label]) => ({
              value,
              label,
            }))}
            onChange={(v) => narrow(search, v, status)}
          />
          <Button
            label="清除筛选"
            isDisabled={busy || (!search && filter === 'all' && status === 'all')}
            onClick={() => narrow('', 'all', 'all')}
          />
        </div>
        <div className="row between">
          <div className="catalog-tabs" role="group" aria-label="接入状态">
            {Object.entries(labels).map(([id, label]) => (
              <button
                key={id}
                type="button"
                aria-pressed={id === status}
                disabled={busy}
                onClick={() => narrow(search, filter, id)}
              >
                {label}{' '}
                <span>{id === 'all' ? matches.length : matches.filter((r) => r.status === id).length}</span>
              </button>
            ))}
          </div>
          <span className="muted" role="status">
            显示 {visible.length} 项{retained && '（含已展开的筛选外宿主，收起后隐藏）'}
          </span>
        </div>
        <div className="row between directory-actions">
          <Switch
            label="自动检测宿主"
            value={auto}
            isDisabled={busy}
            onChange={(v) => {
              if (!mayLeave()) return;
              setAuto(v);
              setHostId('');
              reset();
            }}
          />
          {!!filtered.length && (
            <HostComparison filtered={filtered} selected={selected} choose={choose} busy={busy} />
          )}
        </div>
        {auto && diagnostics}
        {!visible.length && !catalog.loading && !!directory.length && (
          <p className="empty">没有匹配的宿主。请修改关键词或清除筛选。</p>
        )}
        <ul className="host-rows" aria-label="支持的宿主和项目接入状态">
          {visible.map(({ id, host, entry, status: state }) => {
            const open = !!host && selected?.id === id && !auto;
            const detailId = 'host-details-' + id;
            return (
              <li key={id}>
                <HostRow
                  id={id}
                  host={host}
                  entry={entry}
                  state={state}
                  open={open}
                  detailId={detailId}
                  busy={busy}
                  onChoose={() => choose(id)}
                />
                {open && <div id={detailId}>{diagnostics}</div>}
              </li>
            );
          })}
        </ul>
      </div>
    </section>
  );
}
