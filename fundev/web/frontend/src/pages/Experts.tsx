import { useState } from 'react';
import { Button } from '@astryxdesign/core/Button';
import { Drawer } from '@astryxdesign/core/Drawer';
import { TextInput } from '@astryxdesign/core/TextInput';
import { EmptyState } from '@astryxdesign/core/EmptyState';
import { phases } from '../workflow';
import { LoadState } from '../common';
import { useApi } from '../resources';

interface Expert {
  id: string;
  name: string;
  description?: string;
  goal: string;
  stages: string[];
  focus: string[];
  criteria: string[];
  handoff: string[];
  prompt: string;
}
const stages = new Map<string, string>(phases);
stages.set('baseline', '项目基线');
stages.set('build_fullstack', '全栈冲刺');
stages.set('polish', '冲刺打磨');
function Profile({ expert }: { expert: Expert }) {
  const [copied, setCopied] = useState('');
  return (
    <div className="panel-body stack expert-profile">
      <h2>{expert.name}</h2>
      <p>{expert.goal}</p>
      <div className="row">
        {expert.stages.map((stage) => (
          <span key={stage} className="tag">
            {stages.get(stage) || stage}
          </span>
        ))}
      </div>
      {(
        [
          ['重点检查', expert.focus],
          ['质量标准', expert.criteria],
          ['交接检查清单', expert.handoff],
        ] as const
      ).map(
        ([title, items]) =>
          items.length > 0 && (
            <div key={title}>
              <h3>{title}</h3>
              <ul className="expert-points">
                {items.map((point) => (
                  <li key={point}>{point}</li>
                ))}
              </ul>
            </div>
          ),
      )}
      <details className="advanced">
        <summary>查看内置角色提示词</summary>
        <div className="row">
          <Button
            label="复制角色提示词"
            size="sm"
            onClick={async () => {
              try {
                await navigator.clipboard.writeText(expert.prompt);
                setCopied('已复制，请结合当前项目和任务使用。');
              } catch {
                setCopied('浏览器未允许复制，请手动选择下方文字。');
              }
            }}
          />
          <span role="status">{copied}</span>
        </div>
        <pre>{expert.prompt}</pre>
      </details>
    </div>
  );
}
export default function Experts() {
  const experts = useApi<{ experts: Expert[] }>('/api/experts');
  const [id, setId] = useState('');
  const [open, setOpen] = useState(false);
  const [filter, setFilter] = useState('');
  const items =
    experts.data?.experts.filter((item) =>
      [item.name, item.description, item.id].join(' ').toLowerCase().includes(filter.trim().toLowerCase()),
    ) || [];
  const active = items.find((item) => item.id === id) || items[0];
  return (
    <section className="panel">
      <header className="panel-header">
        <h2>专家目录 · {items.length}</h2>
        <TextInput
          type="search"
          label="筛选专家"
          isLabelHidden
          placeholder="搜索专家与职责"
          value={filter}
          onChange={setFilter}
        />
      </header>
      <p className="panel-body muted">
        这是 Fundev
        内置的专业分工。选中角色可查看检查重点、交接内容和提示词。这里展示适用阶段，实际参与情况以项目记录为准。
      </p>
      <LoadState {...experts} retry={experts.refresh} />
      {active ? (
        <div className="experts">
          <div className="expert-list">
            {items.map((item) => (
              <button
                className="expert"
                key={item.id}
                aria-pressed={active.id === item.id}
                onClick={() => {
                  setId(item.id);
                  if (innerWidth < 900) setOpen(true);
                }}
              >
                <strong>{item.name}</strong>
                <small>{item.description}</small>
              </button>
            ))}
          </div>
          <div className="expert-details">
            <Profile key={active.id} expert={active} />
          </div>
          {open && (
            <Drawer label="专家详情" isOpen onOpenChange={setOpen}>
              <Profile key={active.id} expert={active} />
              <Button label="返回目录" onClick={() => setOpen(false)} />
            </Drawer>
          )}
        </div>
      ) : (
        !experts.loading &&
        !experts.error && <EmptyState title={filter ? '没有匹配的专家' : '当前目录为空'} />
      )}
    </section>
  );
}
