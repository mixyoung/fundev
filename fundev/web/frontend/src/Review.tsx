import { FileText, X } from 'lucide-react';
import { type ReactNode, useEffect, useRef, useState } from 'react';
import { api, archiveBytes, errorText } from './api';
import { DocumentContent, readDocument } from './document';
import { useApi } from './resources';
import { type Artifact, type Review, statusLabel, timeLabel } from './workflow';

export function Modal({ title, onClose, children }: { title: string; onClose: () => void; children: ReactNode }) {
  const dialog = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    const previouslyFocused = document.activeElement;
    dialog.current?.showModal();
    return () => {
      if (previouslyFocused instanceof HTMLElement && document.contains(previouslyFocused)) {
        previouslyFocused.focus();
      }
    };
  }, []);
  return <dialog ref={dialog} aria-labelledby="modal-title"
    onCancel={(event) => { event.preventDefault(); onClose(); }}>
    <div className="modal-header">
      <h2 id="modal-title">{title}</h2>
      <button className="button icon-button" type="button" aria-label="关闭" onClick={onClose}><X /></button>
    </div>
    <div className="modal-body">{children}</div>
  </dialog>;
}

export function LoadState({ loading, error, retry }: { loading: boolean; error?: string; retry: () => void }) {
  if (error) return <div className="notice error" role="alert">
    <span>{error}</span> <button type="button" className="button button-small" onClick={retry}>重试</button>
  </div>;
  return loading ? <p className="empty" role="status">正在加载…</p> : null;
}

export const gateSettings = {
  docs: ['docs-confirmation', '三文档确认', '确认三文档', '要求修改文档'],
  preview: ['preview-confirmation', '前端预览确认', '确认前端预览', '要求修改预览'],
  ui: ['ui-revision', 'UI 改版', '确认 UI 通过', '发起 UI 改版'],
  architecture: ['architecture-revision', '架构返工', '确认架构通过', '发起架构返工'],
  quality: ['quality-revision', '质量返工', '确认质量通过', '发起质量返工'],
} as const;

export type Gate = keyof typeof gateSettings;

export function GateReview({ gate, projectDir, runId, onSaved }: {
  gate: Gate; projectDir: string; runId: string; onSaved: () => void;
}) {
  const [path, , confirmLabel, reviseLabel] = gateSettings[gate];
  const endpoint = `/api/workflow/${path}`;
  const query = { project_dir: projectDir };
  const review = useApi<Review>(endpoint, query);
  const [result, setResult] = useState<Review>();
  const [draft, setDraft] = useState<string>();
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState('');
  const displayed = result ?? review.data;

  async function save(status: 'confirmed' | 'revision_requested') {
    const comment = (draft ?? displayed?.comment ?? '').trim();
    setSaving(true);
    setError('');
    try {
      await api<Review>(endpoint, { method: 'POST', query: { ...query, run_id: runId },
        body: { status, comment, actor: 'user' } });
    } catch (failure) {
      setError(`提交失败：${errorText(failure)}`);
      setSaving(false);
      return;
    }
    try {
      setResult(await api<Review>(endpoint, { query }));
      setDraft(undefined);
    } catch (failure) {
      setError(`已提交，暂时无法核对后端状态：${errorText(failure)}`);
      review.refresh();
    } finally {
      onSaved();
      setSaving(false);
    }
  }

  const stale = displayed?.binding_matches_current === false && displayed?.status === 'confirmed';
  return <div className="stack">
    <LoadState {...review} retry={() => { setResult(undefined); review.refresh(); }} />
    {displayed && <p role="status">
      状态 <strong>{stale ? '产物已更新，需要重新确认' : statusLabel[displayed.status] ?? displayed.status}</strong>
      {displayed.updated_at && <span className="muted"> · {timeLabel(displayed.updated_at)}</span>}
    </p>}
    <p className="muted">当前选择的运行 <code>{runId}</code>。确认作用于项目当前的产物。</p>
    {gate === 'preview' && <p className="muted">请在宿主中体验实际前端预览，再记录你的结论。</p>}
    {error && <p className="notice error" role="alert">{error}</p>}
    <label className="field">确认意见
      <textarea rows={3} value={draft ?? displayed?.comment ?? ''} onChange={(event) => setDraft(event.target.value)} />
    </label>
    <div className="actions">
      <button type="button" className="button button-primary" disabled={saving || !displayed || Boolean(review.error)}
        onClick={() => void save('confirmed')}>{confirmLabel}</button>
      <button type="button" className="button" disabled={saving || !displayed || Boolean(review.error)}
        onClick={() => void save('revision_requested')}>{reviseLabel}</button>
      <button type="button" className="button" disabled={saving}
        onClick={() => { setResult(undefined); review.refresh(); }}>刷新确认状态</button>
    </div>
  </div>;
}

export function DocumentReview({ item, projectDir, runId }: { item: Artifact; projectDir: string; runId: string }) {
  const [data, setData] = useState<{ body?: string; error?: string }>({});
  const [retry, setRetry] = useState(0);
  const path = item.relative_path;

  useEffect(() => {
    const controller = new AbortController();
    const archive = `/api/workflow/artifacts/${encodeURIComponent(runId)}/archive`;
    setData({});
    void archiveBytes(archive, { project_dir: projectDir }, controller.signal).then((bytes) => {
      if (!controller.signal.aborted) setData({ body: readDocument(bytes, path) });
    }).catch((error) => {
      if (!controller.signal.aborted) setData({ error: errorText(error) });
    });
    return () => controller.abort();
  }, [path, projectDir, runId, retry]);

  return <div className="stack">
    <div className="document-path"><FileText aria-hidden="true" /> <code>{path}</code></div>
    <LoadState loading={data.body === undefined && !data.error} error={data.error} retry={() => setRetry(retry + 1)} />
    {data.body !== undefined && <DocumentContent text={data.body} />}
  </div>;
}
