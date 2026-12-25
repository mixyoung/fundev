import { useRef, useState } from 'react';
import { AlertDialog } from '@astryxdesign/core/AlertDialog';
import { Button } from '@astryxdesign/core/Button';
import { CheckboxList, CheckboxListItem } from '@astryxdesign/core/CheckboxList';
import { ProgressBar } from '@astryxdesign/core/ProgressBar';
import { api, errorText, writeError, uncertain } from './api';
import { LoadState, Feedback, Modal, Pill, useGuardedDraft, type Notice } from './common';
import { useApi } from './resources';
import {
  activeRuns,
  type Run,
  type Settings,
  changedFields,
  settingKeys,
  validSettings,
  describeChanges,
} from './workflow';
import { type Choice, Parameters } from './pages/Settings';

export function RunControl({
  projectDir,
  run,
  blocked,
  onStarted,
  onChanged,
}: {
  projectDir: string;
  run?: Run;
  blocked?: string;
  onStarted: (id: string) => void;
  onChanged: () => void;
}) {
  const query = { project_dir: projectDir };
  const phases = useApi<{ phases: Choice[] }>('/api/phases');
  const catalog = useApi<{ languages: Choice[] }>('/api/catalogs');
  const config = useApi<Settings>('/api/config', query);
  const [draft, setDraft] = useState<Settings>();
  const [chosen, setChosen] = useState<string[]>();
  const [invalid, setInvalid] = useState(false);
  const [cancelledId, setCancelledId] = useState<string>();
  const [pending, setPending] = useState(false);
  const [verify, setVerify] = useState(false);
  const [dialog, setDialog] = useState<'start' | 'cancel'>();
  const [notice, setNotice] = useState<Notice>();
  const lock = useRef(false);
  const settings = draft || config.data;
  const selected = chosen ?? phases.data?.phases.map((p) => p.id) ?? [];
  const delta = config.data && settings ? describeChanges(config.data, settings) : [];
  const active = !!run && activeRuns.has(run.status);
  const disabled =
    pending ||
    verify ||
    active ||
    !!blocked ||
    !settings ||
    !validSettings(settings) ||
    invalid ||
    !selected.length ||
    !!config.error ||
    !!phases.error ||
    !catalog.data ||
    !!catalog.error;
  useGuardedDraft(!!chosen || !!draft, pending);
  async function submit(cancel: boolean) {
    if (lock.current || verify || (cancel ? !run || !['queued', 'running'].includes(run.status) : disabled))
      return;
    lock.current = true;
    setDialog(undefined);
    setPending(true);
    setNotice(undefined);
    try {
      if (cancel && run) {
        const result = await api<{ run_id: string; message: string; status: string }>(
          '/api/workflow/cancel/' + encodeURIComponent(run.run_id),
          { method: 'POST', query },
        );
        if (result.run_id !== run.run_id || !result.status) throw new Error('需核对取消结果。');
        setCancelledId(run.run_id);
        setNotice({ text: result.message });
        onChanged();
      } else if (settings && config.data) {
        const result = await api<{ run_id?: string; status: string; message: string }>(
          '/api/workflow/run',
          {
            method: 'POST',
            query,
            body: { ...changedFields(config.data, settings, settingKeys), phases: selected },
          },
        );
        if (result.status !== 'started' || !result.run_id) throw new Error('未取得新运行编号。');
        setNotice({ text: result.message });
        setChosen(undefined);
        setDraft(undefined);
        onStarted(result.run_id);
      }
    } catch (e) {
      setNotice({ text: writeError(e), error: true });
      setVerify(uncertain(e));
      onChanged();
    } finally {
      lock.current = false;
      setPending(false);
      config.refresh();
    }
  }
  return (
    <div className="stack">
      <section className="panel">
        <header className="panel-header">
          <h2>运行状态</h2>
          {run && <Pill status={run.status} />}
        </header>
        <div className="panel-body stack">
          {run ? (
            <>
              <div className="row between">
                <code>{run.run_id}</code>
                {['queued', 'running'].includes(run.status) && (
                  <Button
                    label="取消运行"
                    variant="destructive"
                    isDisabled={pending || verify || cancelledId === run.run_id}
                    onClick={() => setDialog('cancel')}
                  />
                )}
              </div>
              {run.message && <p>{run.message}</p>}
              {typeof run.progress === 'number' && (
                <ProgressBar label="执行进度" max={100} value={run.progress} hasValueLabel />
              )}
              <div className="row">
                {run.requested_phases?.map((id) => (
                  <span key={id} className="tag">
                    {phases.data?.phases.find((p) => p.id === id)?.name || id} ·{' '}
                    {run.completed_phases?.includes(id) ? '已完成' : '尚未完成'}
                  </span>
                ))}
              </div>
            </>
          ) : (
            <p>暂无所选运行</p>
          )}
          <Feedback notice={notice} />
          {blocked && <p>{blocked}</p>}
          {verify && (
            <Button
              label="重新核对运行列表"
              onClick={() => {
                onChanged();
                config.refresh();
                setVerify(false);
              }}
            />
          )}
        </div>
      </section>
      <section className="panel">
        <header className="panel-header">
          <h2>启动新的 Web 运行</h2>
          <p>宿主负责模型与开发，Fundev 负责流程治理与证据。</p>
        </header>
        <div className="panel-body stack">
          <p>已有开发进度请回到工作流概览，按当前待办在开发工具中继续。这里会生成新的运行编号。</p>
          <p className="muted">
            下方七项是本次要执行的工作。概览的九个阶段记录整个项目的进度，勾选任务不会代替文档和预览确认。
          </p>
          <LoadState {...phases} retry={phases.refresh} />
          <LoadState {...config} retry={config.refresh} />
          <LoadState {...catalog} retry={catalog.refresh} />
          {phases.data && (
            <CheckboxList label="运行阶段" value={selected} onChange={setChosen} isDisabled={pending}>
              {phases.data.phases.map((p) => (
                <CheckboxListItem key={p.id} label={p.name} value={p.id} description={p.description} />
              ))}
            </CheckboxList>
          )}
          {settings && catalog.data && (
            <Parameters
              value={settings}
              onChange={setDraft}
              busy={pending}
              languages={catalog.data.languages}
              onInvalid={setInvalid}
            />
          )}
          <p className="muted">
            启动前会核对文档和预览确认状态。检查通过后，只写入本次改动的语言偏好和检查要求。
          </p>
          {delta.map((line) => (
            <p key={line}>{line}</p>
          ))}
          <div className="actions">
            <Button
              label="读取项目配置"
              isDisabled={pending}
              onClick={async () => {
                if (draft && !window.confirm('使用项目配置替换当前参数？')) return;
                try {
                  config.setData(await api<Settings>('/api/config', { query }));
                  setDraft(undefined);
                  setInvalid(false);
                  setNotice({ text: '项目配置已重新读取。' });
                } catch (e) {
                  setNotice({ text: errorText(e), error: true });
                }
              }}
            />
            <Button
              variant="primary"
              label="启动新运行"
              isLoading={pending}
              isDisabled={disabled}
              onClick={() => setDialog('start')}
            />
          </div>
        </div>
      </section>
      {dialog === 'start' && (
        <Modal title="确认启动新运行" onClose={() => setDialog(undefined)}>
          <p>项目 · {projectDir}</p>
          <p>{selected.map((id) => phases.data?.phases.find((p) => p.id === id)?.name || id).join('、')}</p>
          <strong>{delta.length ? '以下设置会写回当前项目' : '沿用项目语言和门禁配置'}</strong>
          {delta.map((line) => (
            <p key={line}>{line}</p>
          ))}
          {delta.length > 0 && <p>审批检查未通过时，项目配置保持原样。运行开始后，配置改动会保留。</p>}
          <Button
            label="确认启动"
            variant="primary"
            onClick={() => void submit(false)}
            isDisabled={disabled}
          />
        </Modal>
      )}
      {dialog === 'cancel' && run && (
        <AlertDialog
          isOpen
          title="取消运行？"
          description={projectDir + ' · ' + run.run_id}
          onOpenChange={(open) => {
            if (!open) setDialog(undefined);
          }}
          actionLabel="确认取消运行"
          cancelLabel="继续执行"
          actionVariant="destructive"
          onAction={() => void submit(true)}
        />
      )}
    </div>
  );
}
