import { useEffect, useRef, useState } from 'react';
import { ChevronRight } from 'lucide-react';
import { Button } from '@astryxdesign/core/Button';
import { api, errorText } from '../api';
import { LoadState } from '../common';
import { timeLabel } from '../workflow';

interface Measurement {
  at: string;
  score: number;
  threshold: number;
  status: string;
}
interface Check {
  name: string;
  description: string;
  status: string;
  status_label: string;
  details: string;
  evidence: string;
  action: string;
  lost_points: number | null;
}
interface RecordData extends Measurement {
  project: string;
  work_item: string;
  method: string;
  file: string;
  candidate: string;
  critical_failures?: string[];
  checks: Check[];
  history: Measurement[];
  surfaces: Record<string, string>;
  state: 'current' | 'stale';
}
type Result = RecordData | { state: 'missing' | 'legacy' | 'invalid'; message: string };

function outcome(value: string) {
  return ({ PASS: '通过', FAIL: '未通过', BLOCKED: '受阻' } as Record<string, string>)[value] || '未验证';
}

export function orderedChecks(checks: Check[]) {
  const rank = (c: Check) => ['failed', 'blocked', 'unverified', 'warning', 'passed'].indexOf(c.status);
  const group = (c: Check) => (rank(c) < 0 ? 5 : rank(c));
  return [...checks].sort((a, b) =>
    group(a) - group(b) || (b.lost_points || 0) - (a.lost_points || 0));
}

function gateReason(data: RecordData) {
  if (data.state !== 'current' || data.status === 'PASS') return '';
  const reasons = data.critical_failures || [];
  const first = reasons[0]?.replace(/^\[[^\]]+\]\s*/, '') ||
    data.checks.find(c => c.status === 'blocked')?.description;
  const score = data.score >= data.threshold ? '分数已达标' : '分数未达标';
  if (!first) return data.score < data.threshold ? '分数低于要求，请查看扣分明细。' : '请核对下方未通过的必检项。';
  return score + '，' + (reasons.length > 1 ? reasons.length + ' 项必检未通过。' : '') + first;
}

function checkTitle(name: string) {
  if (name === 'External Review: required for high-risk change') return '独立复审要求';
  if (name === 'High-Risk Scope: undetermined') return '变更风险范围尚未核实';
  return name.replace(/^External Review: /, '复审记录 · ')
    .replace(/^Expert Rule Gap: /, '专家规则缺失 · ')
    .replace(/^Cross-Review: /, '交叉审查 · ');
}

function Results({ data }: { data: RecordData }) {
  const [issuesOnly, setIssuesOnly] = useState(true);
  const reason = gateReason(data);
  const checks = orderedChecks(data.checks);
  const issues = checks.filter((c) => ['failed', 'blocked', 'unverified', 'warning'].includes(c.status));
  const visible = issuesOnly ? issues : checks;
  const stale = data.state === 'stale';
  return (
    <>
      {stale && <p className="quality-alert" role="status">代码或证据已变化，以下为历史结果。请在当前项目重新运行 fundev quality。</p>}
      <div className="quality-summary">
        <div>
          <strong>{data.project}</strong>
          <span className="muted"> · {data.work_item || '项目级检查'}</span>
          <div className="quality-result">
            <strong>{data.score.toFixed(1)}</strong>
            <span> / 100　要求 {data.threshold} 分</span>
            <b className={!stale && data.status === 'PASS' ? 'quality-pass' : 'quality-warn'}>
              {stale ? '历史结果' : outcome(data.status)}
            </b>
          </div>
          {reason && <p className="quality-reason" role="status">{reason}</p>}
          <small className="muted">检查于 {timeLabel(data.at)} · {data.method} · {data.candidate.slice(-12)}</small>
        </div>
        <div>
          <strong>最近 {data.history.length} 次检查</strong>
          {data.history.length > 1 ? (
            <div className="quality-bars" aria-label="历史分数，从早到晚">
              {data.history.map((m, i) => (
                <span key={m.at + i} style={{ height: Math.max(m.score, 3) + '%' }}
                  title={timeLabel(m.at) + ' · ' + m.score.toFixed(1) + ' 分 · ' + outcome(m.status)} />
              ))}
            </div>
          ) : <p className="muted">至少需要两次检查才能比较趋势。</p>}
          {!!data.history.length && <details>
            <summary>查看历史明细</summary>
            {data.history.slice().reverse().map((m, i) => (
              <p key={m.at + i}>{timeLabel(m.at)} · {m.score.toFixed(1)} 分 · 要求 {m.threshold} 分 · {outcome(m.status)}</p>
            ))}
          </details>}
        </div>
      </div>
      <p>得分达到要求且所有必检项通过，才能通过质量检查。未验证和不适用项不计分。</p>
      {Object.keys(data.surfaces).length > 0 && <details>
        <summary>检查范围与报告位置</summary>
        {Object.entries(data.surfaces).map(([key, source]) => <p key={key}><code>{source}</code></p>)}
        <code>{data.file}</code>
      </details>}
      <div className="row between">
        <strong>{issuesOnly ? '需要处理或核对' : '全部检查'} · {visible.length} 项</strong>
        <Button label={issuesOnly ? '查看全部检查' : '只看待处理'} onClick={() => setIssuesOnly(!issuesOnly)} />
      </div>
      <div className="quality-rows">
        {visible.map((c, i) => (
          <details key={c.name + i}>
            <summary>
              <ChevronRight size={16} aria-hidden="true" />
              <span>{checkTitle(c.name)} · {c.status_label}</span>
              <span>{c.lost_points === null ? '不计分' : '扣 ' + c.lost_points.toFixed(2) + ' 分'}</span>
            </summary>
            <p>{c.details || c.description}</p>
            {c.evidence && <p>依据 <code>{c.evidence}</code></p>}
            {c.action && <p><strong>建议操作</strong>　{c.action}</p>}
          </details>
        ))}
      </div>
    </>
  );
}

export function QualityReport({ projectDir, readOnly }: { projectDir: string; readOnly: boolean }) {
  const [report, setReport] = useState<Result>();
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const request = useRef<AbortController | null>(null);
  useEffect(() => {
    setReport(undefined);
    setError('');
    setBusy(false);
    return () => {
      request.current?.abort();
      request.current = null;
    };
  }, [projectDir, readOnly]);

  async function inspect() {
    if (request.current || readOnly) return;
    const controller = new AbortController();
    request.current = controller;
    setError('');
    setReport(undefined);
    setBusy(true);
    try {
      const data = await api<Result>('/api/quality/report', {
        query: { project_dir: projectDir }, signal: controller.signal,
      });
      if (!controller.signal.aborted) setReport(data);
    } catch (cause) {
      if (!controller.signal.aborted) setError(errorText(cause));
    } finally {
      if (request.current === controller) {
        setBusy(false);
        request.current = null;
      }
    }
  }
  return (
    <section className="panel" aria-label="项目质量评分">
      <header className="panel-header">
        <h2>项目质量评分</h2>
        <Button label={report ? '刷新质量报告' : '查看质量报告'} isLoading={busy} isDisabled={busy || readOnly} onClick={() => void inspect()} />
      </header>
      <div className="panel-body stack">
        <p className="muted">查看加权分、扣分原因、整改建议及历史记录。只读取本地报告，不运行测试或发布。</p>
        <LoadState loading={busy} error={error} />
        {readOnly && <p>请先获得本机授权。</p>}
        {!readOnly && report && ('message' in report
          ? <p role="status">{report.message}</p>
          : <Results data={report} />)}
      </div>
    </section>
  );
}
