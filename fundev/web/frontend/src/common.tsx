import { useEffect, useRef, useState, type ReactNode } from 'react';
import { Badge, type BadgeVariant } from '@astryxdesign/core/Badge';
import { Banner } from '@astryxdesign/core/Banner';
import { Button } from '@astryxdesign/core/Button';
import { Dialog, DialogHeader } from '@astryxdesign/core/Dialog';
import { Spinner } from '@astryxdesign/core/Spinner';
import { statusLabel } from './workflow';

export function tone(status: string): BadgeVariant {
  if (['completed', 'success', 'passed', 'ready', 'confirmed', 'resolved'].includes(status))
    return 'success';
  if (['error', 'failed', 'blocked', 'revision_requested', 'incomplete'].includes(status)) return 'error';
  if (status.startsWith('waiting') || ['pending_review', 'cancelling', 'warning'].includes(status))
    return 'warning';
  if (['running', 'started', 'queued', 'current'].includes(status)) return 'info';
  return 'neutral';
}

export function Pill({ status = 'unknown' }: { status?: string }) {
  return (
    <Badge
      className={'state-' + tone(status)}
      variant={tone(status)}
      label={statusLabel[status] ?? status}
    />
  );
}

export function LoadState({
  loading,
  error,
  retry,
}: {
  loading?: boolean;
  error?: string;
  retry?: () => void;
}) {
  if (error)
    return (
      <Banner
        status="error"
        title={error}
        endContent={
          <div className="row">
            {error.includes('API 密钥') && (
              <Button
                label="设置密钥"
                size="sm"
                onClick={() => window.dispatchEvent(new Event('fundev-open-key'))}
              />
            )}
            {retry && <Button label="重试" size="sm" onClick={retry} />}
          </div>
        }
      />
    );
  return loading ? (
    <div className="row muted loading" role="status">
      <Spinner label="正在加载" />
      正在读取…
    </div>
  ) : null;
}

export type Notice = { text: string; error?: boolean; warning?: boolean };
export function Feedback({ notice }: { notice?: Notice }) {
  return (
    notice && (
      <Banner
        status={notice.error ? 'error' : notice.warning ? 'warning' : 'success'}
        title={notice.text}
      />
    )
  );
}

export function Modal({
  title,
  onClose,
  children,
  wide,
  busy,
  dirty,
}: {
  title: string;
  onClose: () => void;
  children: ReactNode;
  wide?: boolean;
  busy?: boolean;
  dirty?: boolean;
}) {
  const [discard, setDiscard] = useState(false);
  useGuardedDraft(!!dirty, !!busy, true);
  const origin = useRef<HTMLElement | null>(null);
  useEffect(() => {
    const active = document.activeElement;
    if (active instanceof HTMLElement && !active.closest('dialog')) origin.current = active;
    return () => {
      const saved = origin.current;
      requestAnimationFrame(() => {
        if (!document.querySelector('dialog[open]') && document.activeElement === document.body)
          (saved?.isConnected ? saved : document.getElementById('main'))?.focus();
      });
    };
  }, []);
  function close(open: boolean) {
    if (open || busy) return;
    if (discard) setDiscard(false);
    else if (dirty) setDiscard(true);
    else onClose();
  }
  return (
    <Dialog isOpen purpose="form" width={wide ? 1040 : 540} maxHeight="92dvh" onOpenChange={close}>
      <DialogHeader title={title} onOpenChange={close} hasDivider />
      <div className="modal-body">
        {discard && (
          <Banner
            status="warning"
            title="放弃尚未提交的内容？"
            endContent={
              <div className="row">
                <Button label="留下编辑" onClick={() => setDiscard(false)} />
                <Button label="放弃并关闭" variant="destructive" onClick={onClose} />
              </div>
            }
          />
        )}
        <div inert={discard} className="stack">
          {children}
        </div>
      </div>
    </Dialog>
  );
}

export function Fact({ label, value }: { label: string; value?: ReactNode }) {
  return (
    <div>
      <dt>{label}</dt>
      <dd>{value === '' || value == null ? '未提供' : value}</dd>
    </div>
  );
}

export function useGuardedDraft(dirty: boolean, busy = false, modal = false) {
  useEffect(() => {
    if (!dirty && !busy) return;
    const warn = (e: BeforeUnloadEvent) => {
      e.preventDefault();
      e.returnValue = true;
    };
    const guard = (e: Event) => {
      if (busy || !window.confirm('有尚未保存的内容，确定放弃并切换？')) e.preventDefault();
    };
    window.addEventListener('beforeunload', warn);
    // Modal dismissals already have their own discard decision. Only underlying pages can veto a switch.
    if (!modal) window.addEventListener('fundev-leave', guard);
    return () => {
      window.removeEventListener('beforeunload', warn);
      window.removeEventListener('fundev-leave', guard);
    };
  }, [dirty, busy, modal]);
}

export const mayLeave = () => window.dispatchEvent(new Event('fundev-leave', { cancelable: true }));
