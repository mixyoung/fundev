import { Download, FileText, RefreshCw } from 'lucide-react';
import { useEffect, useRef, useState } from 'react';
import { Button } from '@astryxdesign/core/Button';
import { Collapsible } from '@astryxdesign/core/Collapsible';
import { Table } from '@astryxdesign/core/Table';
import { Pill } from './common';
import { matchingRun, readinessLabel, type Readiness, type Target } from './workflow';
import { api, archiveBlob, errorText } from './api';
import { type Gate, gateSettings } from './gates';
import { LoadState } from './common';
import { useApi } from './resources';
import { Normalization } from './components/Normalization';
import { QualityReport } from './components/QualityReport';
import { type Artifact, type Finding, type Run, boundScreenshot, statusLabel, timeLabel } from './workflow';

const revisionGates = ['ui', 'architecture', 'quality'] as const;

interface ReviewResult {
  summary?: {
    status?: string;
    passed?: boolean;
    score?: number;
    findings?: Finding[];
    strengths?: string[];
  };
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
  return (
    <ul className="result-list">
      {items.map((finding, index) => (
        <li key={index}>
          <strong>{[finding.level ?? finding.severity, finding.title].filter(Boolean).join(' · ')}</strong>
          {finding.description && <p>{finding.description}</p>}
          {finding.location && <code>{finding.location}</code>}
          {(finding.recommendation || finding.fix) && (
            <p className="muted">{finding.recommendation ?? finding.fix}</p>
          )}
        </li>
      ))}
    </ul>
  );
}

function ArchiveDownload({ path, projectDir, runId }: { path: string; projectDir: string; runId: string }) {
  const current = useRef<AbortController | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  useEffect(() => () => current.current?.abort(), [path, projectDir]);
  async function download() {
    if (current.current) return;
    const controller = new AbortController();
    current.current = controller;
    setError('');
    setBusy(true);
    try {
      const file = await archiveBlob(path, { project_dir: projectDir }, controller.signal);
      if (controller.signal.aborted) return;
      const url = URL.createObjectURL(file);
      const link = document.createElement('a');
      link.href = url;
      link.download = 'workflow-' + runId + '-artifacts.zip';
      document.body.append(link);
      try {
        link.click();
      } finally {
        link.remove();
        // Browsers may not have consumed the object URL when click returns.
        window.setTimeout(() => URL.revokeObjectURL(url), 60000);
      }
    } catch (cause) {
      if (!controller.signal.aborted) setError(errorText(cause));
    } finally {
      current.current = null;
      if (!controller.signal.aborted) setBusy(false);
    }
  }
  return (
    <div className="stack compact">
      <Button
        label="下载项目归档"
        variant="ghost"
        icon={<Download size={16} />}
        isLoading={busy}
        isDisabled={busy}
        onClick={() => void download()}
      />
      <LoadState error={error} />
    </div>
  );
}

export function Evidence({
  readOnly,
  projectDir,
  run,
  onDocument,
  onGate,
}: {
  projectDir: string;
  run?: Run;
  readOnly: boolean;
  onDocument: (a: Artifact) => void;
  onGate: (g: Gate) => void;
}) {
  const query = { project_dir: projectDir };
  const id = run && encodeURIComponent(run.run_id);
  const path = id ? '/api/workflow/artifacts/' + id : undefined;
  const uiPath = id ? '/api/workflow/ui-review/' + id : undefined;
  const files = useApi<{ run_id: string; project_dir: string; items: Artifact[] }>(path, query);
  const ui = useApi<ReviewResult & { run_id: string; project_dir: string }>(uiPath, query);
  const saved = useApi<{ reports: { name: string; generated_at: string }[] }>(
    '/api/release/snapshot',
    query,
  );
  type Proof = ProofPack & Target & { summary?: { next_actions?: string[] } };
  const [result, setResult] = useState<{ assessment: Readiness; proof: Proof }>();
  const { assessment, proof } = result ?? {};
  const [step, setStep] = useState('');
  const [error, setError] = useState('');
  const [elapsed, setElapsed] = useState(0);
  const [cancelled, setCancelled] = useState(false);
  const current = useRef<AbortController | null>(null);
  useEffect(() => () => current.current?.abort(), []);
  async function inspect() {
    if (current.current) return;
    const controller = new AbortController();
    current.current = controller;
    const started = Date.now();
    const timer = window.setInterval(() => setElapsed(Math.floor((Date.now() - started) / 1000)), 1000);
    setResult(undefined);
    setError('');
    setElapsed(0);
    setCancelled(false);
    setStep('第 1 / 2 步 · 检查项目交付条件');
    try {
      const options = { query, signal: controller.signal };
      const assessment = await api<Readiness>('/api/release/readiness', options);
      if (controller.signal.aborted) return;
      setStep('第 2 / 2 步 · 汇总交付证据');
      const proof = await api<Proof>('/api/release/proof-pack', options);
      if (!controller.signal.aborted) {
        setResult({ assessment, proof });
        ui.refresh();
        files.refresh();
      }
    } catch (cause) {
      if (!controller.signal.aborted) setError(errorText(cause));
    } finally {
      clearInterval(timer);
      current.current = null;
      setCancelled(controller.signal.aborted);
      setElapsed(Math.floor((Date.now() - started) / 1000));
      setStep('');
    }
  }
  const artifacts = files.error ? undefined : matchingRun(run, files.data)?.items;
  const review = ui.error ? undefined : matchingRun(run, ui.data);
  const screenshot =
    review?.screenshot?.exists && uiPath
      ? boundScreenshot(uiPath + '/screenshot', review.screenshot.url, review.project_dir)
      : undefined;
  const red = run?.results?.find((r) => r.phase === 'redteam');
  const revisions = [
    run?.pipeline_summary?.ui_revision,
    run?.pipeline_summary?.architecture_revision,
    run?.pipeline_summary?.quality_revision,
  ];
  const [actions, setActions] = useState(false);
  return (
    <div className="stack">
      <section className="panel">
        <header className="panel-header">
          <h2>项目交付条件</h2>
          {step ? (
            <Button label="取消检查" onClick={() => current.current?.abort()} />
          ) : (
            <Button
              label={result ? '重新检查' : '开始检查'}
              icon={<RefreshCw size={16} />}
              onClick={() => void inspect()}
            />
          )}
        </header>
        <div className="panel-body stack">
          <p className="muted">
            手动检查会读取项目文件，耗时取决于项目规模。不会运行测试、写入报告或发布。
          </p>
          {!step && !result && (
            <>
              <LoadState {...saved} retry={saved.refresh} />
              {saved.data?.reports.map((report) => (
                <p key={report.name}>
                  历史报告 · {report.name} · {timeLabel(report.generated_at)}（未重新验证）
                </p>
              ))}
              {saved.data && !saved.data.reports.length && <p>当前版本暂无可读取的历史报告。</p>}
            </>
          )}
          {step && (
            <p role="status">
              {step} · 已用 {elapsed} 秒
            </p>
          )}
          {cancelled && <p role="status">已取消本次检查，结果未采用。</p>}
          <LoadState error={error} />
          {result && <p className="muted">本次检查用时 {elapsed} 秒</p>}
          {assessment && (
            <>
              <div className="row between">
                <h2>{readinessLabel(assessment, proof)}</h2>
                <span>
                  {assessment.project_name} · {assessment.target_version || '未提供版本'} ·{' '}
                  {timeLabel(assessment.generated_at)}
                </span>
              </div>
              <p className="muted">
                服务评估 {assessment.score ?? '—'} / 100 · 阈值 {assessment.threshold ?? '—'} ·
                本次查看未执行测试或发布
              </p>
              {assessment.summary?.executive_summary && (
                <Collapsible trigger="评估依据">
                  <p className="tool-inset">{assessment.summary.executive_summary}</p>
                </Collapsible>
              )}
              {!!assessment.failed_checks?.length && (
                <div className="row">
                  {assessment.failed_checks.map((item, i) => (
                    <span key={i} className="tag warning">
                      {item}
                    </span>
                  ))}
                </div>
              )}
              {!!assessment.blocked_unknowns?.length && (
                <p>仍有 {assessment.blocked_unknowns.length} 项无法核实</p>
              )}
            </>
          )}
          {proof?.summary?.next_actions?.length ? (
            <Collapsible trigger="查看建议的下一步" isOpen={actions} onOpenChange={setActions}>
              <ul className="result-list">
                {proof.summary.next_actions.map((v, i) => (
                  <li key={i}>{v}</li>
                ))}
              </ul>
            </Collapsible>
          ) : null}
        </div>
      </section>
      <QualityReport key={projectDir} projectDir={projectDir} readOnly={readOnly} />
      <Normalization projectDir={projectDir} readOnly={readOnly} />
      <section className="panel">
        <header className="panel-header">
          <h2>所选运行</h2>
          <code>{run?.run_id || '尚未选择'}</code>
        </header>
        {run ? (
          <div className="panel-body stack">
            <div className="row between">
              <h3>UI 审查与返工</h3>
              <Pill status={review?.summary?.status?.toLowerCase()} />
            </div>
            <LoadState {...ui} retry={ui.refresh} />
            {ui.data && !review && <LoadState error="无法核实当前运行的审查目标。" />}
            {review?.frontend_governance_summary?.message && (
              <p>{review.frontend_governance_summary.message}</p>
            )}
            {review?.summary?.score != null && <p>服务评分 {review.summary.score}/100</p>}
            {review?.report_path && <code>{review.report_path}</code>}
            {screenshot && (
              <figure>
                <img className="evidence-image" src={screenshot} alt="本次运行的审查截图" />
                <figcaption>{review?.screenshot?.relative_path}</figcaption>
              </figure>
            )}
            {!!review?.summary?.findings?.length && <Findings items={review.summary.findings} />}
            {!!review?.summary?.strengths?.length && (
              <ul className="tool-list">
                {review.summary.strengths.map((v, i) => (
                  <li key={i}>{v}</li>
                ))}
              </ul>
            )}
            <div className="row">
              {revisionGates.map((g, i) => (
                <Button
                  key={g}
                  label={
                    gateSettings[g][1] +
                    (revisions[i]?.status
                      ? ' · ' + (statusLabel[revisions[i]!.status] ?? revisions[i]!.status)
                      : '')
                  }
                  onClick={() => onGate(g)}
                />
              ))}
            </div>
            <h3>红队审查</h3>
            {red?.output ? (
              <>
                <p>
                  评分 {red.output.score ?? red.quality_score ?? '—'} / 100 · 严重{' '}
                  {red.output.critical_count ?? '—'} · 高风险 {red.output.high_count ?? '—'}
                </p>
                {red.output.report_path && <code>{red.output.report_path}</code>}
                {[
                  ['security', '安全'],
                  ['performance', '性能'],
                  ['architecture', '架构'],
                ].map(([k, label]) => {
                  const group = red.output?.issues?.[k];
                  return group?.length ? (
                    <div key={k}>
                      <h3>{label}</h3>
                      <Findings items={group} />
                    </div>
                  ) : null;
                })}
              </>
            ) : (
              <p className="muted">所选运行暂无红队结果。</p>
            )}
            {run.results
              ?.filter((result) => ['qa', 'quality'].includes(result.phase))
              .map((r, i) => (
                <p key={i}>
                  运行质量评分 · {r.quality_score ?? r.output?.score ?? '未提供'}{' '}
                  <code>{r.output?.report_path}</code>
                </p>
              ))}
          </div>
        ) : (
          <p className="empty">请选择有效运行后核对运行级证据。</p>
        )}
      </section>
      <section className="panel">
        <header className="panel-header">
          <h2>项目交付证据</h2>
          {proof && <Pill status={proof.status} />}
        </header>
        <div className="panel-body stack">
          {!proof && <p className="muted">{step || '在上方完成检查后，这里会列出已就绪和缺失的材料。'}</p>}
          {proof && (
            <>
              <p>
                {proof.project_name} · {proof.target_version} · 材料就绪 {proof.ready_count ?? '—'} /{' '}
                {proof.total_count ?? '—'} · {timeLabel(proof.generated_at)}
              </p>
              {proof.report_file && <code>{proof.report_file}</code>}
              {proof.summary_file && <code>{proof.summary_file}</code>}
              <ul className="result-list">
                {[...(proof.artifacts || [])]
                  .sort((a, b) => Number(a.status === 'ready') - Number(b.status === 'ready'))
                  .map((item, i) => (
                    <li key={i}>
                      <div className="row between">
                        <strong>{item.name}</strong>
                        <Pill status={item.status} />
                      </div>
                      <p>{item.summary}</p>
                      <code>{item.path}</code>
                    </li>
                  ))}
              </ul>
            </>
          )}
        </div>
      </section>
      {run && (
        <section className="panel">
          <header className="panel-header">
            <h2>项目材料</h2>
            {artifacts?.length && path ? (
              <ArchiveDownload
                key={path}
                path={path + '/archive'}
                projectDir={projectDir}
                runId={run.run_id}
              />
            ) : null}
          </header>
          <div className="panel-body stack">
            <p className="muted">
              文件来自项目当前目录，可能包含其他运行的材料。仅凭文件存在无法判断本次运行已通过。
            </p>
            <LoadState {...files} retry={files.refresh} />
            {files.data && !artifacts && <LoadState error="无法核对归档目标" />}
            {artifacts && (
              <div className="table-scroll">
                <Table
                  data={artifacts.map((item) => ({ ...item }))}
                  idKey="relative_path"
                  columns={[
                    {
                      key: 'relative_path',
                      header: '文件路径',
                      renderCell: (item) =>
                        item.name.endsWith('.md') ? (
                          <button className="run-link" onClick={() => onDocument(item)}>
                            <FileText size={15} /> {item.relative_path}
                          </button>
                        ) : (
                          <code>{item.relative_path}</code>
                        ),
                    },
                    {
                      key: 'size_bytes',
                      header: '大小',
                      renderCell: (item) => Math.ceil(item.size_bytes / 1024) + ' KiB',
                    },
                  ]}
                />
              </div>
            )}
          </div>
        </section>
      )}
    </div>
  );
}
