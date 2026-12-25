import { useEffect, useState } from 'react';
import { SegmentedControl, SegmentedControlItem } from '@astryxdesign/core/SegmentedControl';
import { TextInput } from '@astryxdesign/core/TextInput';
import { Button } from '@astryxdesign/core/Button';
import { AlertDialog } from '@astryxdesign/core/AlertDialog';
import { Copy, Monitor, Sun, Moon, KeyRound, SlidersHorizontal } from 'lucide-react';
import { clearSession, getApiKey, sessionKey } from '../api';
import { Modal, LoadState } from '../common';
import type { Mode } from '../main';
import type { Page } from './navigation';

const themes = [
  ['system', '跟随系统', Monitor],
  ['light', '浅色', Sun],
  ['dark', '深色', Moon],
] as const;

export function ApiKey({ close }: { close: () => void }) {
  const [original] = useState(getApiKey);
  const [key, setKey] = useState(original);
  const [clear, setClear] = useState(false);
  const [error, setError] = useState('');
  function save(value: string) {
    try {
      if (value) localStorage.setItem('fundevApiKey', value);
      else localStorage.removeItem('fundevApiKey');
      clearSession();
      window.dispatchEvent(new Event('fundev-key'));
      close();
    } catch {
      setError('浏览器存储不可用，密钥没有更新。');
    }
  }
  return (
    <Modal title="API 密钥" onClose={close} dirty={key !== original}>
      <p>
        本机使用时，打开启动终端给出的一次性链接即可授权。只有启动前设置了
        FUNDEV_API_KEY，才需要在这里填写同一密钥。
      </p>
      <p className="muted">
        这是控制台写入权限，与模型服务无关。手动填写的密钥保存在当前浏览器，保存后不会重新提交之前的操作。
      </p>
      <TextInput type="password" label="Fundev API 密钥" autoComplete="off" value={key} onChange={setKey} />
      <LoadState error={error} />
      <div className="row between">
        <Button
          label="清除本机密钥"
          isDisabled={!original && !sessionKey()}
          onClick={() => setClear(true)}
        />
        <Button
          variant="primary"
          label="保存密钥"
          onClick={() => (key.trim() ? save(key.trim()) : setClear(true))}
        />
      </div>
      {clear && (
        <AlertDialog
          isOpen
          title="清除本机密钥？"
          description="后续授权操作需要重新输入密钥。"
          onOpenChange={setClear}
          actionLabel="确认清除"
          actionVariant="destructive"
          onAction={() => save('')}
        />
      )}
    </Modal>
  );
}

export default function Preferences({
  mode,
  setMode,
  close,
  go,
  openKey,
  runId,
  setCopyError,
  setNotice,
}: {
  mode: Mode;
  setMode: (mode: Mode) => void;
  close: () => void;
  go: (p: Page) => void;
  openKey: () => void;
  runId?: string;
  setCopyError: (v: boolean) => void;
  setNotice: (v: string) => void;
}) {
  const [dark, setDark] = useState(() => matchMedia('(prefers-color-scheme: dark)').matches);
  useEffect(() => {
    const media = matchMedia('(prefers-color-scheme: dark)');
    const handle = () => setDark(media.matches);
    media.addEventListener('change', handle);
    return () => media.removeEventListener('change', handle);
  }, []);
  return (
    <Modal title="控制台设置" onClose={close}>
      <h3>主题模式</h3>
      <SegmentedControl label="主题模式" value={mode} onChange={(value) => setMode(value as Mode)}>
        {themes.map(([value, label, Icon]) => (
          <SegmentedControlItem key={value} value={value} label={label} icon={<Icon size={16} />} />
        ))}
      </SegmentedControl>
      <p className="muted">当前外观 · {(mode === 'system' ? dark : mode === 'dark') ? '深色' : '浅色'}</p>
      <Button label="项目配置" icon={<SlidersHorizontal />} onClick={() => go('settings')} />
      <Button label="API 密钥" icon={<KeyRound />} onClick={openKey} />
      {runId && (
        <button
          className="scope"
          onClick={async () => {
            try {
              await navigator.clipboard.writeText(runId);
              setCopyError(false);
              setNotice('已复制运行编号');
            } catch {
              setCopyError(true);
              setNotice('请手动复制运行编号');
            }
            close();
          }}
        >
          <Copy size={16} />
          <code>{runId}</code>
        </button>
      )}
    </Modal>
  );
}
