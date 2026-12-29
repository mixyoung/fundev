import { ChevronRight, CircleCheck, CircleAlert } from 'lucide-react';
import { statusLabels, toolTypes } from '../catalogView';
import { hostUsageLabels, type Host } from './HostDetails';

export type ProjectHost = {
  id: string;
  ready: boolean | null;
  missing: string[];
  skill_versions: string[];
  expected_version?: string;
};

const missingReason: Record<string, string> = {
  contract: '接入文件内容不符合要求',
  integrate: '缺少接入文件',
  skill: '缺少项目技能',
  slash: '缺少命令映射',
  dsh_skill_content: '项目技能内容与当前模板不一致',
};
function hostIssue(row: ProjectHost) {
  if (row.ready === true) return '接入文件检查通过';
  if (row.ready == null) return '未取得检查结果';
  return (
    row.missing
      .map((reason) => {
        const mismatch = row.skill_versions.filter((v) => v !== row.expected_version);
        if (reason === 'dsh_skill_content' && mismatch.length && row.expected_version)
          return '项目技能 ' + mismatch.join('、') + '，当前 Fundev ' + row.expected_version;
        return missingReason[reason] ?? reason;
      })
      .join('，') || '请查看详细诊断'
  );
}

export function HostRow({
  id,
  host,
  entry,
  state,
  open,
  detailId,
  busy,
  onChoose,
}: {
  id: string;
  host?: Host;
  entry?: ProjectHost;
  state: keyof typeof statusLabels;
  open: boolean;
  detailId: string;
  busy: boolean;
  onChoose: () => void;
}) {
  return (
    <button
      type="button"
      className="host-row"
      disabled={!host || busy}
      aria-expanded={open}
      aria-controls={open ? detailId : undefined}
      onClick={onChoose}
    >
      <span className="directory-name">
        <strong>{host?.name || id}</strong>
        {host && <small>{id}</small>}
      </span>
      <span className="directory-type">
        {host ? toolTypes[host.category] || host.category : '仅项目清单'}
      </span>
      <span className={'directory-state state-' + state}>
        {state === 'ready' && <CircleCheck size={15} aria-hidden="true" />}
        {state === 'issue' && <CircleAlert size={15} aria-hidden="true" />}
        {statusLabels[state]}
      </span>
      <span className="directory-hint">
        {entry ? hostIssue(entry) : state === 'absent' ? '查看接入步骤' : '等待项目检查'}
      </span>
      {host && <ChevronRight size={16} aria-hidden="true" />}
    </button>
  );
}

export function HostComparison({
  filtered,
  selected,
  choose,
  busy,
}: {
  filtered: Host[];
  selected?: Host;
  choose: (id: string) => void;
  busy: boolean;
}) {
  return (
    <details className="tool-details">
      <summary>比较宿主</summary>
      <div className="fields tool-inset">
        {filtered.map((host) => (
          <button
            key={host.id}
            className="tool-host-card"
            disabled={busy}
            aria-pressed={selected?.id === host.id}
            onClick={() => choose(host.id)}
          >
            <strong>{host.name}</strong>
            <span className="muted">
              {host.category === 'cli' ? 'CLI' : host.category === 'assistant' ? '桌面助手' : 'IDE / 扩展'} ·
              适配等级 {host.certification_label} · {hostUsageLabels[host.usage_mode] ?? host.usage_mode}
            </span>
            <code>{host.final_trigger || host.commands.trigger || host.primary_entry}</code>
            {host.integration_files?.length > 0 && (
              <small className="muted">{host.integration_files[0]}</small>
            )}
          </button>
        ))}
      </div>
    </details>
  );
}
