import { Download, FileText } from 'lucide-react';
import { useState } from 'react';
import { apiUrl } from './api';
import { LoadState, type Gate, gateSettings } from './Review';
import { useApi } from './resources';
import { type Artifact, type Finding, type Run, boundScreenshot, statusLabel, timeLabel } from './workflow';

const revisionGates = ['ui', 'architecture', 'quality'] as const;

interface ReviewResult {
  summary?: { status?: string; passed?: boolean; score?: number; findings?: Finding[]; strengths?: string[] };
  screenshot?: { exists?: boolean; url?: string; relative_path?: string };
  report_path?: string;
  frontend_governance_summary?: { message?: string };
}

interface ProofPack {
  status?: string;
  ready_count?: number;
  total_count?: number;
  generated_at?: string;
  report_file?: string;
  summary_file?: string;
  artifacts?: { name: string; status: string; summary?: string; path?: string }[];
}

function Findings({ items }: { items: Finding[] }) {
  return <ul className="result-list">{items.map((finding, index) => <li key={index}>
    <strong>{[finding.level ?? finding.severity, finding.title].filter(Boolean).join(' · ')}</strong>
    {finding.description && <p>{finding.description}</p>}
    {finding.location && <code>{finding.location}</code>}
    {(finding.recommendation || finding.fix) && <p className="muted">{finding.recommendation ?? finding.fix}</p>}
  </li>)}</ul>;
}

export function Evidence({ projectDir, run, artifacts, onDocument, onGate }: {
  projectDir: string; run?: Run; artifacts?: Artifact[];
  onDocument: (item: Artifact) => void; onGate: (gate: Gate) => void;
}) {
  const query = { project_dir: projectDir };
  const runPath = run ? encodeURIComponent(run.run_id) : undefined;
  const uiPath = runPath ? `/api/workflow/ui-review/${runPath}` : undefined;
  const ui = useApi<ReviewResult>(uiPath, query);
  const proof = useApi<ProofPack>('/api/release/proof-pack', query);
  const screenshot = uiPath && ui.data?.screenshot?.exists
    ? boundScreenshot(`${uiPath}/screenshot`, ui.data.screenshot.url) : undefined;
  const redteam = run?.results?.find((result) => result.phase === 'redteam');
  const redteamGroups = [
    ['security', '安全问题'], ['performance', '性能问题'], ['architecture', '架构问题'],
  ];
  const revisions = [run?.pipeline_summary?.ui_revision, run?.pipeline_summary?.architecture_revision,
    run?.pipeline_summary?.quality_revision];

  return <div className="stack">
    <section className="panel">
      <div className="panel-header"><div><h2>运行产物</h2>{run && <p><code>{run.run_id}</code></p>}</div>
        {runPath && <a className="button" href={apiUrl(`/api/workflow/artifacts/${runPath}/archive`, query)} download>
          下载交付物 <Download aria-hidden="true" /></a>}
      </div>
      {artifacts?.length ? <ul className="result-list panel-body">{artifacts.map((item) =>
        <li key={item.relative_path}>{item.name.endsWith('.md')
          ? <button type="button" className="text-button" onClick={() => onDocument(item)}>
            <FileText aria-hidden="true" /> {item.relative_path}
          </button> : <code>{item.relative_path}</code>}
          <span className="muted"> · {Math.ceil(item.size_bytes / 1024)} KiB</span>
        </li>)}</ul> : <p className="empty">暂无可展示的运行产物。</p>}
    </section>
    {run && <>
      <section className="panel">
        <div className="panel-header"><h2>UI 审查与返工</h2></div>
        <div className="panel-body stack">
          <LoadState {...ui} retry={ui.refresh} />
          {ui.data?.summary && <p>
            {ui.data.summary.passed ? '审查通过' : `审查状态 ${ui.data.summary.status ?? '未知'}`}
            {ui.data.summary.score != null && ` · 评分 ${ui.data.summary.score}/100`}
          </p>}
          {ui.data?.frontend_governance_summary?.message && <p>{ui.data.frontend_governance_summary.message}</p>}
          {ui.data?.report_path && <code>{ui.data.report_path}</code>}
          {screenshot && <figure>
            <img className="evidence-image" src={screenshot} alt="本次运行的 UI 审查截图" />
            <figcaption>{ui.data?.screenshot?.relative_path}</figcaption>
          </figure>}
          {ui.data?.summary?.findings?.length ? <Findings items={ui.data.summary.findings} /> : null}
          {ui.data?.summary?.strengths?.length ? <ul className="compact-list">
            {ui.data.summary.strengths.map((item) => <li key={item}>{item}</li>)}</ul> : null}
          <div className="actions">{revisionGates.map((gate, index) => {
            const status = revisions[index]?.status;
            return <button type="button" className="button" key={gate} onClick={() => onGate(gate)}>
              {gateSettings[gate][1]}{status && ` · ${statusLabel[status] ?? status}`}
            </button>;
          })}</div>
        </div>
      </section>
      <section className="panel"><div className="panel-header"><h2>红队审查</h2></div>
        <div className="panel-body stack">{redteam?.output ? <>
          <p>评分 {redteam.output.score ?? redteam.quality_score ?? '—'}/100
            · Critical {redteam.output.critical_count ?? 0} · High {redteam.output.high_count ?? 0}</p>
          {redteam.output.report_path && <code>{redteam.output.report_path}</code>}
          {redteamGroups.map(([id, name]) => {
            const items = redteam.output?.issues?.[id];
            return items?.length ? <div key={id}><h3>{name}</h3><Findings items={items} /></div> : null;
          })}
        </> : <p className="muted">此运行暂无红队审查结果。</p>}</div>
      </section>
    </>}
    <section className="panel">
      <div className="panel-header"><h2>项目交付证据</h2></div>
      <div className="panel-body stack">
        <LoadState {...proof} retry={proof.refresh} />
        {proof.data && <>
          <p>就绪 {proof.data.ready_count ?? '—'}/{proof.data.total_count ?? '—'}
            {proof.data.status && ` · ${proof.data.status}`}
            {proof.data.generated_at && ` · ${timeLabel(proof.data.generated_at)}`}</p>
          {proof.data.report_file && <code>{proof.data.report_file}</code>}
          {proof.data.summary_file && <code>{proof.data.summary_file}</code>}
          <ul className="result-list">{proof.data.artifacts?.map((item) => <li key={item.name}>
            <strong>{item.name}</strong> · {item.status}
            {item.summary && <p>{item.summary}</p>}
            {item.path && <code>{item.path}</code>}
          </li>)}</ul>
        </>}
      </div>
    </section>
  </div>;
}

interface Expert {
  id: string; name: string; description?: string; certification_label?: string;
  primary_entry?: string; trigger_context?: string; notes?: string;
}

export function Experts() {
  const experts = useApi<{ experts: Expert[] }>('/api/experts');
  const [selected, setSelected] = useState('');
  const active = experts.data?.experts.find((expert) => expert.id === selected);
  return <div className="stack">
    <LoadState {...experts} retry={experts.refresh} />
    {experts.data?.experts.length === 0 && <p className="empty">暂无专家。</p>}
    {experts.data && <div className="fields">
      <section className="panel panel-body stack"><h2>专家目录</h2>{experts.data.experts.map((expert) =>
        <button key={expert.id} type="button" className="button" aria-pressed={selected === expert.id}
          onClick={() => setSelected(expert.id)}>{expert.name}</button>)}</section>
      <section className="panel panel-body stack">
        <h2>{active?.name ?? '专家职责'}</h2>
        <p>{active?.description ?? '选择专家查看职责与触发方式。专家在宿主的流水线阶段参与工作。'}</p>
        {active?.certification_label && <p>认证级别 {active.certification_label}</p>}
        {active?.primary_entry && <p>主入口 <code>{active.primary_entry}</code></p>}
        {active?.trigger_context && <p>触发方式 {active.trigger_context}</p>}
        {active?.notes && <p>{active.notes}</p>}
      </section>
    </div>}
  </div>;
}
