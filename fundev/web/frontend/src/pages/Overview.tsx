import {
  ArrowRight,
  Check,
  ChevronRight,
  CircleAlert,
  FileText,
  GitBranch,
  Layers,
  PanelTop,
  ShieldCheck,
  Timer,
} from 'lucide-react';
import { Button } from '@astryxdesign/core/Button';
import { ProgressBar } from '@astryxdesign/core/ProgressBar';
import { useApi } from '../resources';
import { LoadState, Pill } from '../common';
import {
  uninitialized,
  matchingRun,
  type Artifact,
  type HostWorkflow,
  type Run,
  type Stage,
  coreDocuments,
  pendingGate,
  phases,
  stageGroups,
  statusLabel,
  timeLabel,
} from '../workflow';
import { type Gate } from '../gates';
import type { Page } from '../layouts/navigation';

type Props = {
  dir: string;
  run?: Run;
  runs?: Run[];
  checked?: number;
  loading: boolean;
  failed: boolean;
  configError?: string;
  go: (page: Page) => void;
  openGate: (gate: Gate) => void;
  openStage: (stage: Stage) => void;
  read: (file: Artifact) => void;
  revision: number;
  select: (id: string) => void;
};
export function Overview({
  dir,
  run,
  runs,
  checked,
  loading,
  failed,
  configError,
  go,
  openGate,
  openStage,
  read,
  revision,
  select,
}: Props) {
  const query = { project_dir: dir };
  const host = useApi<{
    workflow_context: HostWorkflow;
    baseline_governance: { required: boolean; audit_exists: boolean; entry_gate: string };
  }>(
    !run && !loading && !failed ? '/api/workflow/baseline-confirmation' : undefined,
    query,
    12000,
    revision,
  );
  const archive = useApi<{ items: Artifact[]; run_id: string; project_dir: string }>(
    run ? '/api/workflow/artifacts/' + encodeURIComponent(run.run_id) : undefined,
    query,
    12000,
    revision,
  );
  const summary = run?.pipeline_summary;
  const context = host.data?.workflow_context;
  const base = host.data?.baseline_governance;
  const stageId = summary?.current_stage_canonical_id || context?.current_stage_canonical_id;
  const stages = new Map(summary?.stages.map((s) => [s.canonical_id || s.id, s]));
  const docs = coreDocuments(summary?.docs_gate?.artifact_binding, matchingRun(run, archive.data)?.items);
  const count = docs.filter((d) => d.artifact).length;
  const gate = !failed && pendingGate(summary);
  const checkpoint =
    summary?.workflow_status || context?.blocking_gate || (base?.required ? base.entry_gate : undefined);
  const blocker = summary?.blocker || context?.blocking_reason;
  const command = summary?.recommended_command || context?.recommended_workflow_command;
  const complete = phases.filter(([id]) => stages.get(id)?.status === 'completed').length;
  const na = phases.filter(([id]) => stages.get(id)?.status === 'not_applicable').length;
  const missing = uninitialized(configError);
  const busy = loading || host.loading;
  const unavailable = failed || !!host.error || !!(configError && !missing);
  const baseline = checkpoint === 'waiting_baseline_confirmation' && (run || base?.audit_exists);
  const stageName = summary?.current_stage_name || context?.current_stage_name;
  const reviewNeeded = checkpoint?.includes('revision') || checkpoint?.includes('quality');
  const heading = unavailable
    ? '暂时无法核对项目状态'
    : busy
      ? '正在核对流程状态'
      : missing
        ? '初始化项目'
        : baseline
          ? '确认项目基线'
          : gate === 'docs'
            ? '审阅三份核心文档'
            : gate === 'preview'
              ? '确认前端预览'
              : (checkpoint && statusLabel[checkpoint]) ||
                stageName ||
                (run ? '查看运行详情' : '暂无运行记录');
  const action = missing
    ? (['初始化项目', () => go('settings')] as const)
    : baseline
      ? (['查看基线', () => openGate('baseline')] as const)
      : gate === 'docs'
        ? (['审阅文档', () => go('documents')] as const)
        : gate === 'preview'
          ? (['查看预览确认', () => openGate('preview')] as const)
          : reviewNeeded
            ? (['查看审查', () => go('delivery')] as const)
            : checkpoint?.includes('parking')
              ? (['查看未决事项', () => go('parking')] as const)
              : ([run ? '运行详情' : '前往执行', () => go('execute')] as const);
  const events = [
    ['三文档确认', summary?.docs_confirmation],
    ['前端预览确认', summary?.preview_confirmation],
  ] as const;
  const docIcons = [FileText, Layers, PanelTop];
  return (
    <div className="stack dashboard">
      <section className="today" aria-labelledby="todo">
        <div className="stack compact">
          <div className="row kicker">
            <span className="todo-label">
              <Timer size={16} />
              当前待办
            </span>
            {run && (
              <code className="truncate" title={run.run_id}>
                {run.run_id}
              </code>
            )}
            {run && (
              <span className="row">
                运行结果 <Pill status={run.status} />
              </span>
            )}
          </div>
          <h2 id="todo">{heading}</h2>
          <p>
            {unavailable
              ? configError || host.error || '请重新读取当前项目。'
              : busy
                ? '正在读取本机项目与阶段信息。'
                : missing
                  ? '完成项目配置后即可开始工作流。'
                  : blocker || command || run?.message || '查看项目配置，或启动一次新的运行。'}
          </p>
          {blocker && command && !busy && !unavailable && <p className="muted">宿主下一步 · {command}</p>}
        </div>
        {!busy && !unavailable && (
          <div className="row actions">
            {gate === 'docs' && <Button label="文档确认" onClick={() => openGate('docs')} />}
            <Button
              variant="primary"
              size="lg"
              label={action[0]}
              endContent={<ArrowRight size={16} />}
              onClick={action[1]}
            />
          </div>
        )}
      </section>
      <div className="overview-grid">
        <section className="panel pipeline">
          <header className="panel-header">
            <h2>工作流阶段</h2>
            <span className="muted">
              {checked
                ? '核对于 ' + new Date(checked).toLocaleTimeString('zh-CN', { hour12: false })
                : '尚未核对'}
            </span>
          </header>
          <div className="progress">
            <div className="row between">
              <span>
                当前阶段 · <b>{stageName || '未读取'}</b>
              </span>
              <span>
                {summary
                  ? '已完成 ' + complete + ' / ' + phases.length + (na ? ' · ' + na + ' 项不适用' : '')
                  : '暂无阶段数据'}
              </span>
            </div>
            {summary && (
              <ProgressBar label="工作流进度" value={complete} max={phases.length} isLabelHidden />
            )}
          </div>
          {stages.has('baseline') && <Button label="查看项目基线" onClick={() => openGate('baseline')} />}
          {stageGroups.map((group) => (
            <div key={group.name} className="phase">
              <h3>{group.name}</h3>
              <ol>
                {group.stages.map(([id, name]) => {
                  const stage = stages.get(id);
                  const status = stage?.status || 'unknown';
                  return (
                    <li key={id}>
                      <button
                        className="stage"
                        disabled={!stage || failed}
                        aria-current={stageId === id ? 'step' : undefined}
                        onClick={() => stage && openStage(stage)}
                      >
                        <span className="number" data-state={status}>
                          {status === 'completed' ? (
                            <Check size={15} />
                          ) : status === 'blocked' || status === 'failed' ? (
                            <CircleAlert size={15} />
                          ) : (
                            String(phases.findIndex(([v]) => v === id) + 1).padStart(2, '0')
                          )}
                        </span>
                        <span className="stage-name">{name}</span>
                        <Pill status={status} />
                        <ChevronRight size={15} />
                      </button>
                    </li>
                  );
                })}
              </ol>
            </div>
          ))}
        </section>
        <div className="stack aside">
          <section className="panel" id="documents" tabIndex={-1} aria-label="待审文档">
            <header className="panel-header">
              <h2>待审文档</h2>
              <span className="muted">{run ? '已绑定 ' + count + ' / 3' : '未选择运行'}</span>
            </header>
            <LoadState loading={archive.loading} error={archive.error} retry={archive.refresh} />
            {docs.map(({ id, title, artifact }, index) => {
              const Icon = docIcons[index];
              return (
                <button
                  key={id}
                  className="file-row"
                  disabled={!artifact || !!archive.error}
                  onClick={() => artifact && read(artifact)}
                >
                  <Icon size={20} />
                  <span>
                    <strong>{title}</strong>
                    <small>{artifact?.name || '暂无已绑定文档'}</small>
                  </span>
                  {artifact && <ChevronRight size={16} />}
                </button>
              );
            })}
            {run && (
              <footer>
                <Button
                  variant="ghost"
                  label="查看三文档确认状态"
                  endContent={<ArrowRight size={15} />}
                  onClick={() => openGate('docs')}
                />
              </footer>
            )}
          </section>
          <section className="panel">
            <header className="panel-header">
              <h2>交付与审查</h2>
              <ShieldCheck size={19} />
            </header>
            <div className="panel-body stack compact">
              <p>
                {gate
                  ? '当前项目仍有待确认事项，请在交付前核对。'
                  : '查看项目交付条件、运行审查与证据缺口。'}
              </p>
              <div>
                <Button
                  label="查看交付证据"
                  endContent={<ArrowRight size={15} />}
                  onClick={() => go('delivery')}
                />
              </div>
            </div>
          </section>
          <section className="panel">
            <header className="panel-header">
              <h2>最近活动</h2>
              <GitBranch size={17} />
            </header>
            {events.map(
              ([name, item]) =>
                item?.updated_at && (
                  <div className="activity" key={name}>
                    <span>
                      {name}
                      <small>{timeLabel(item.updated_at)}</small>
                    </span>
                    <Pill status={item.status} />
                  </div>
                ),
            )}
            {runs?.slice(0, 3).map((item) => (
              <button key={item.run_id} className="activity" onClick={() => select(item.run_id)}>
                <span>
                  <code>{item.run_id}</code>
                  <small>{timeLabel(item.finished_at || item.started_at || item.created_at)}</small>
                </span>
                <Pill status={item.status} />
              </button>
            ))}
            {!runs?.length && <p className="empty">{busy ? '正在读取…' : '暂无活动记录'}</p>}
          </section>
        </div>
      </div>
    </div>
  );
}
