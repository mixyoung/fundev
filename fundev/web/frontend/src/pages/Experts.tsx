import { useState } from 'react';
import { Button } from '@astryxdesign/core/Button';
import { Drawer } from '@astryxdesign/core/Drawer';
import { TextInput } from '@astryxdesign/core/TextInput';
import { EmptyState } from '@astryxdesign/core/EmptyState';
import { LoadState, Fact } from '../common';
import { useApi } from '../resources';

interface Expert {
  id: string;
  name: string;
  description?: string;
  certification_label?: string;
  primary_entry?: string;
  trigger_context?: string;
  notes?: string;
}
function Profile({ expert }: { expert: Expert }) {
  return (
    <div className="panel-body stack">
      <h2>{expert.name}</h2>
      <p>{expert.description}</p>
      <dl className="meta">
        <Fact label="认证级别" value={expert.certification_label} />
        <Fact label="主要入口" value={<code>{expert.primary_entry || '未提供'}</code>} />
        <Fact label="适用场景" value={expert.trigger_context} />
      </dl>
      {expert.notes && <p>{expert.notes}</p>}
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
            <Profile expert={active} />
          </div>
          {open && (
            <Drawer label="专家详情" isOpen onOpenChange={setOpen}>
              <Profile expert={active} />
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
