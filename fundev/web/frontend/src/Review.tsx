import { useRef, useState } from 'react';
import { Button } from '@astryxdesign/core/Button';
import { TextArea } from '@astryxdesign/core/TextArea';
import { api, errorText, writeError, uncertain } from './api';
import { Modal, Feedback, type Notice, Pill, LoadState } from './common';
import { useApi } from './resources';
import { type Review, timeLabel } from './workflow';
import { gateSettings, type Gate } from './gates';

type State = Review & {
  baseline_governance?: { required: boolean; audit_exists: boolean; audit_path?: string };
};
function identity(s: State) {
  return JSON.stringify([
    s.status,
    s.updated_at,
    s.current_artifact_binding?.digest,
    s.baseline_governance?.audit_path,
  ]);
}

export default function GateReview({
  gate,
  projectDir,
  project,
  runId,
  readOnly,
  onSaved,
  onClose,
}: {
  gate: Gate;
  projectDir: string;
  project: string;
  runId?: string;
  readOnly: boolean;
  onSaved: () => void;
  onClose: () => void;
}) {
  const [path, title, approve, revise] = gateSettings[gate];
  const endpoint = '/api/workflow/' + path;
  const query = { project_dir: projectDir };
  const review = useApi<State>(endpoint, query);
  const [draft, setDraft] = useState<string>();
  const [notice, setNotice] = useState<Notice>();
  const [busy, setBusy] = useState(false);
  const [locked, setLocked] = useState(false);
  const inflight = useRef(false);
  const current = review.data;
  const baseline = current?.baseline_governance;
  const unavailable =
    !!review.error || !current || (gate === 'baseline' && (!baseline?.audit_exists || !baseline.required));
  const disabled = readOnly || unavailable || busy || locked;
  async function save(status: string) {
    if (disabled || inflight.current || !current) return;
    inflight.current = true;
    setBusy(true);
    setNotice(undefined);
    let accepted = false,
      sent = false;
    try {
      const check = await api<State>(endpoint, { query });
      if (identity(check) !== identity(current)) {
        review.setData(check);
        setNotice({ warning: true, text: '操作对象或状态已变化，请重新核对。' });
        return;
      }
      sent = true;
      const result = await api<State>(endpoint, {
        method: 'POST',
        query: { ...query, run_id: runId },
        body: { status, comment: (draft ?? current.comment ?? '').trim(), actor: 'user' },
      });
      if (result.status !== status) throw new Error('服务回执与操作不匹配。');
      accepted = true;
      setLocked(true);
      setDraft(undefined);
      const read = await api<State>(endpoint, { query });
      review.setData(read);
      const matched =
        read.status === status &&
        (!result.updated_at || read.updated_at === result.updated_at) &&
        (!runId || read.run_id === runId) &&
        !(status === 'confirmed' && read.binding_matches_current === false);
      setNotice(
        matched
          ? { text: '决定已保存，已核对当前状态。' }
          : { warning: true, text: '已提交，当前记录有变化，请重新核对。' },
      );
    } catch (error) {
      if (sent && uncertain(error)) setLocked(true);
      setNotice({
        error: !accepted,
        warning: accepted,
        text: accepted
          ? '已提交，暂时无法核对。请重新读取，避免重复提交。'
          : sent
            ? writeError(error)
            : '提交前核对失败。' + errorText(error),
      });
    } finally {
      if (accepted) onSaved();
      setBusy(false);
      inflight.current = false;
    }
  }
  return (
    <Modal title={title} onClose={onClose} busy={busy} dirty={draft !== undefined && !locked}>
      {readOnly && <p className="muted">当前为只读，获得授权后才能提交决定。</p>}
      <dl className="meta">
        <dt>当前项目</dt>
        <dd>
          {project} · {projectDir}
        </dd>
        <dt>所选运行</dt>
        <dd>
          <code>{runId ?? '无运行'}</code>
        </dd>
        <dt>作用对象</dt>
        <dd>当前项目的{gate === 'docs' ? '三份核心文档' : title}</dd>
      </dl>
      {baseline?.audit_path && <code>{baseline.audit_path}</code>}
      {gate === 'preview' && <p>请先在宿主中体验真实前端预览，再记录结论。</p>}
      <LoadState loading={review.loading} error={review.error} retry={review.refresh} />
      {current && (
        <div className="row">
          <Pill status={current.status} />
          <span>{timeLabel(current.updated_at)}</span>
          {current.status === 'confirmed' && current.binding_matches_current === false && (
            <strong>材料已变化，原结论不再适用</strong>
          )}
        </div>
      )}
      {gate === 'docs' && current?.current_artifact_binding?.files?.length ? (
        <details className="tool-details">
          <summary>核对本次文档范围</summary>
          {current.current_artifact_binding.files.map((file) => (
            <p key={file}>
              <code>{file}</code>
            </p>
          ))}
        </details>
      ) : null}
      <TextArea
        label="确认意见"
        rows={4}
        value={draft ?? current?.comment ?? ''}
        onChange={setDraft}
        isDisabled={busy || locked}
      />
      <Feedback notice={notice} />
      <div className="row end">
        <Button
          label="重新核对"
          isDisabled={busy}
          onClick={async () => {
            if (inflight.current) return;
            inflight.current = true;
            setBusy(true);
            try {
              review.setData(await api<State>(endpoint, { query }));
              setLocked(false);
              setNotice({ text: '已重新读取，请核对当前记录。' });
            } catch (error) {
              setNotice({ error: true, text: '未能核对。' + errorText(error) });
            } finally {
              inflight.current = false;
              setBusy(false);
            }
          }}
        />
        <Button label={revise} isDisabled={disabled} onClick={() => void save('revision_requested')} />
        <Button
          label={approve}
          variant="primary"
          isDisabled={disabled || (gate === 'docs' && !current?.current_artifact_binding?.core_complete)}
          onClick={() => void save('confirmed')}
        />
      </div>
    </Modal>
  );
}
