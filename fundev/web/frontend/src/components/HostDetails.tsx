import { Button } from '@astryxdesign/core/Button';
import { Fact } from '../common';
const commandLabels = {
  setup: '一步接入',
  onboard: '安装集成',
  doctor: '修复诊断',
  resume: '恢复入口',
  smoke: 'Smoke 验收',
  bugfix: 'Bugfix 模式',
  trigger: '宿主主入口',
  slash: 'Slash 命令',
  skill: 'Skill 名称',
  run: '终端安装入口',
};
export type Host = { id: string; name: string } & {
  category: string;
  certification_label: string;
  certification_reason: string;
  certification_evidence: string[];
  official_docs_url: string;
  final_trigger: string;
  primary_entry: string;
  trigger_context: string;
  usage_location: string;
  usage_mode: string;
  host_protocol_mode: string;
  host_protocol_summary: string;
  requires_restart_after_onboard: boolean;
  integration_files: string[];
  slash_command_file: string;
  post_onboard_steps: string[];
  usage_notes: string[];
  smoke_test_prompt: string;
  smoke_test_steps: string[];
  smoke_success_signal: string;
  notes: string;
  supports_slash: boolean;
  commands: Partial<Record<keyof typeof commandLabels, string>>;
};
export type ContractAudit = {
  ok: boolean;
  surfaces: Record<string, unknown>;
  invalid_surfaces: Record<string, { path: string; missing_markers: string[] }>;
};
export const hostUsageLabels: Record<string, string> = {
  'native-slash': '原生 Slash',
  'agents-and-skill': 'AGENTS + Skill',
  'rules-and-skill': 'Rules + Skill',
  'skill-only': 'Skill Only',
  'rules-only': 'Rules Only',
};
const standardHostSteps = [
  '在宿主中触发 Fundev，首轮先说明已进入 Fundev 流水线。',
  '新项目从 research 开始，先读取 knowledge/ 和已有知识缓存，再调研同类产品。',
  '完成 PRD、架构和 UIUX 三份文档后停下来等待用户确认。',
  '确认后创建 Spec 和任务。有界面的项目先实现并运行前端，等待用户确认预览，再继续后端、测试和交付。',
];

export function TextList({ lines = [], ordered = false }: { lines?: string[]; ordered?: boolean }) {
  if (!lines.length) return null;
  const Tag = ordered ? 'ol' : 'ul';
  return (
    <Tag className="tool-list">
      {lines.map((line, index) => (
        <li key={index}>{line}</li>
      ))}
    </Tag>
  );
}

function validExternalLink(value: string) {
  try {
    const url = new URL(value);
    return url.protocol === 'https:' || url.protocol === 'http:';
  } catch {
    return false;
  }
}

export function HostDetails({
  host,
  contract,
  copy,
}: {
  host: Host;
  contract?: ContractAudit;
  copy: (text: string) => void;
}) {
  const trigger = host.final_trigger || host.commands.trigger || host.primary_entry;
  const projectStep = host.commands.setup || host.commands.onboard || '';
  const quickStart = [
    host.name,
    projectStep,
    ...(host.post_onboard_steps ?? []),
    host.requires_restart_after_onboard ? `重启 ${host.name}，使规则与 Skill 生效。` : '',
    trigger,
    host.usage_location,
    ...standardHostSteps,
    ...(host.usage_notes ?? []),
  ]
    .filter(Boolean)
    .join('\n');
  return (
    <div className="tool-entry stack">
      <div className="tool-section-head">
        <h3>{host.name} 接入命令</h3>
        <div className="actions">
          <Button label="复制最终输入" onClick={() => copy(trigger)} isDisabled={!trigger} />
          <Button label="复制完整试用步骤" onClick={() => copy(quickStart)} />
        </div>
      </div>
      <dl className="fields tool-facts">
        <Fact label="适配等级" value={host.certification_label} />
        <Fact label="主入口" value={host.primary_entry} />
        <Fact label="最终输入" value={trigger} />
        <Fact label="触发上下文" value={host.trigger_context} />
        <Fact label="使用模式" value={hostUsageLabels[host.usage_mode] ?? host.usage_mode} />
        <Fact label="宿主协议" value={host.host_protocol_summary || host.host_protocol_mode} />
        <Fact label="触发位置" value={host.usage_location || host.trigger_context} />
        <Fact label="接入后重启" value={host.requires_restart_after_onboard ? '需要' : '无需'} />
      </dl>
      {(host.certification_reason || host.certification_evidence?.length > 0) && (
        <div>
          <p>{host.certification_reason}</p>
          <TextList lines={host.certification_evidence} />
        </div>
      )}
      {validExternalLink(host.official_docs_url) && (
        <p>
          <a href={host.official_docs_url} target="_blank" rel="noreferrer">
            查看宿主官方文档
          </a>
        </p>
      )}
      <details className="tool-details" open>
        <summary>接入与恢复命令</summary>
        <div className="stack tool-inset">
          {(Object.keys(commandLabels) as (keyof typeof commandLabels)[]).map((key) => {
            if (key === 'slash' && !host.supports_slash) return null;
            if (key === 'skill' && !host.usage_mode.endsWith('skill') && host.usage_mode !== 'skill-only')
              return null;
            const command = host.commands[key];
            return (
              command && (
                <div className="tool-section-head" key={key}>
                  <div>
                    <strong>{commandLabels[key]}</strong>
                    <div>
                      <code>{command}</code>
                    </div>
                  </div>
                  <Button
                    label="复制"
                    aria-label={'复制' + commandLabels[key]}
                    size="sm"
                    onClick={() => copy(command)}
                  />
                </div>
              )
            );
          })}
          {host.slash_command_file && (
            <p>
              Slash 命令文件 <code>{host.slash_command_file}</code>
            </p>
          )}
          {!!host.integration_files?.length && (
            <div>
              <strong>集成规则文件</strong>
              <TextList lines={host.integration_files} />
            </div>
          )}
        </div>
      </details>
      <details className="tool-details">
        <summary>触发与验收说明</summary>
        <div className="stack tool-inset">
          {!!host.post_onboard_steps?.length && (
            <div>
              <strong>接入后步骤</strong>
              <TextList lines={host.post_onboard_steps} ordered />
            </div>
          )}
          <div>
            <strong>标准流程首轮响应</strong>
            <TextList lines={standardHostSteps} ordered />
          </div>
          {!!host.usage_notes?.length && (
            <div>
              <strong>使用提示</strong>
              <TextList lines={host.usage_notes} />
            </div>
          )}
          {host.smoke_test_prompt && (
            <div className="tool-section-head">
              <div>
                <strong>验收触发语句</strong>
                <div>
                  <code>{host.smoke_test_prompt}</code>
                </div>
              </div>
              <Button size="sm" label="复制" onClick={() => copy(host.smoke_test_prompt)} />
            </div>
          )}
          <TextList lines={host.smoke_test_steps} ordered />
          {host.smoke_success_signal && (
            <p>
              <strong>通过标准</strong> {host.smoke_success_signal}
            </p>
          )}
          {host.notes && <p>{host.notes}</p>}
        </div>
      </details>
      {contract && (
        <div className="stack">
          <strong>{contract.ok ? '接入面完整' : '接入面存在问题'}</strong>
          <p>
            已发现 {Object.keys(contract.surfaces ?? {}).length} 个受管接入面，失效{' '}
            {Object.keys(contract.invalid_surfaces ?? {}).length} 个。
          </p>
          {!!Object.keys(contract.invalid_surfaces ?? {}).length && (
            <ul className="tool-list">
              {Object.entries(contract.invalid_surfaces ?? {}).map(([name, item]) => (
                <li key={name}>
                  {name} <code>{item.path}</code>
                  {item.missing_markers?.length ? ` · 缺失标记 ${item.missing_markers.join('、')}` : ''}
                </li>
              ))}
            </ul>
          )}
        </div>
      )}
    </div>
  );
}
