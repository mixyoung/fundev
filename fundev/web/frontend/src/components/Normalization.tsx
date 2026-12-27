import { useEffect, useRef, useState } from 'react';
import { Button } from '@astryxdesign/core/Button';
import { LoadState } from '../common';
import { api, errorText } from '../api';
import { timeLabel } from '../workflow';

interface Check {
  rule: string;
  kind: string;
  source: string;
  requirement?: string;
  architecture?: string;
  design?: string;
  targets?: string[];
  tests?: string[];
}
interface Report {
  register: string;
  command: string;
  status: 'checked' | 'failed' | 'blocked' | 'unregistered';
  summary: string;
  review: string;
  checks: Check[];
  stages: { id: string; name: string; guidance: string }[];
  findings: { rule: string; path: string; message: string }[];
  exceptions: { rule: string; target: string; reason: string }[];
}
const kinds: Record<string, string> = {
  term: '术语',
  fact: '事实',
  template: '模板',
  behavior: '行为',
  design: '设计令牌',
};
export function Normalization({ projectDir, readOnly }: { projectDir: string; readOnly: boolean }) {
  const [report, setReport] = useState<Report>();
  const [at, setAt] = useState('');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const inflight = useRef<AbortController | null>(null);
  useEffect(() => () => inflight.current?.abort(), [projectDir]);
  async function inspect() {
    if (readOnly || inflight.current) return;
    const controller = new AbortController();
    inflight.current = controller;
    setBusy(true);
    setError('');
    setReport(undefined);
    try {
      const result = await api<Report>('/api/normalization', {
        query: { project_dir: projectDir },
        signal: controller.signal,
      });
      if (!controller.signal.aborted) {
        setReport(result);
        setAt(new Date().toISOString());
      }
    } catch (cause) {
      if (!controller.signal.aborted) setError(errorText(cause));
    } finally {
      inflight.current = null;
      setBusy(false);
    }
  }
  return (
    <section className="panel" aria-label="归一性核对">
      <header className="panel-header">
        <h2>归一性核对</h2>
        <Button
          label={report ? '重新核对规范来源' : '核对规范来源'}
          isLoading={busy}
          isDisabled={busy || readOnly}
          onClick={() => void inspect()}
        />
      </header>
      <div className="panel-body stack">
        <p>对照项目的术语、配置、实现与测试位置、模板副本及已应用的设计令牌。检查只读，不会改写项目。</p>
        {readOnly && <p className="muted">请先获得本机授权。</p>}
        <LoadState error={error} loading={busy} />
        {report && !readOnly && (
          <>
            <div className="row between">
              <strong className={report.findings.length ? 'host-issue' : ''}>{report.summary}</strong>
              <small className="muted">核对时间 · {timeLabel(at)}</small>
            </div>
            {report.status === 'unregistered' && (
              <p>
                请先在需求和架构文档中标明规范来源。可将需要自动检查的关系登记到{' '}
                <code>{report.register}</code>。在项目根目录运行 <code>{report.command} --example</code>{' '}
                查看示例。
              </p>
            )}
            {report.findings.map((item, i) => (
              <div className="normalization-problem" key={i}>
                <strong>{item.rule}</strong> · <code>{item.path}</code>
                <p>{item.message}</p>
              </div>
            ))}
            {report.checks.map((item, i) => (
              <details key={i} className="tool-details">
                <summary>
                  {kinds[item.kind] || item.kind} · {item.rule}
                </summary>
                {[
                  ['需求', item.requirement],
                  ['架构', item.architecture],
                  ['设计', item.design],
                  ['规范来源', item.source],
                  ...(item.targets || []).map((path) => ['消费方', path]),
                  ...(item.tests || []).map((path) => ['测试', path]),
                ].map(
                  ([name, path], j) =>
                    path && (
                      <p key={j}>
                        {name} · <code>{path}</code>
                      </p>
                    ),
                )}
              </details>
            ))}
            {report.exceptions.map((item, i) => (
              <p key={i}>
                例外 · {item.rule} · {item.target} · {item.reason}
              </p>
            ))}
            <details className="tool-details">
              <summary>各阶段如何落实</summary>
              {report.stages.map((item) => (
                <p key={item.id}>
                  <strong>{item.name}</strong> · {item.guidance}
                </p>
              ))}
            </details>
            <p className="muted">{report.review}</p>
          </>
        )}
      </div>
    </section>
  );
}
