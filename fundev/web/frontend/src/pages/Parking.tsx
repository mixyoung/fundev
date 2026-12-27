type ParkingItem = {
  id: string;
  title: string;
  status: string;
  resolution_valid: boolean;
  blocks_delivery: boolean;
  reason_for_deferral: string;
  revisit_trigger: string;
  current_compromise: string;
  affected_components: string[];
  resolved_target: string;
  resolution_notes: string;
};
type ParkingData = {
  passed: boolean;
  open_count: number;
  total_count: number;
  blocking_open_count: number;
  integrity_error: string | null;
  items: ParkingItem[];
  core_doc_leaks: { file: string; line: number; snippet: string; section?: string }[];
};
type CloseStatus = 'resolved' | 'superseded';
const parkingFields = {
  title: '决策主题',
  reason_for_deferral: '暂缓原因',
  revisit_trigger: '重开触发条件',
  current_compromise: '当前临时方案',
  affected_components_text: '受影响模块（逗号分隔）',
};
import { useRef, useState } from 'react';
import { Button } from '@astryxdesign/core/Button';
import { TextInput } from '@astryxdesign/core/TextInput';
import { TextArea } from '@astryxdesign/core/TextArea';
import { CheckboxInput } from '@astryxdesign/core/CheckboxInput';
import { Table } from '@astryxdesign/core/Table';
import { EmptyState } from '@astryxdesign/core/EmptyState';
import { api, writeError } from '../api';
import { Fact, Feedback, type Notice, LoadState, Modal } from '../common';
import { useApi } from '../resources';

export default function Parking({ projectDir }: { projectDir: string }) {
  const endpoint = '/api/parking-lot';
  const query = { project_dir: projectDir };
  const ledger = useApi<ParkingData>(endpoint, query);
  const [entry, setEntry] = useState<ParkingItem | 'new'>();
  const [draft, setDraft] = useState<Record<string, string>>({});
  const [blocks, setBlocks] = useState(false);
  const [saving, setSaving] = useState(false);
  const [notice, setNotice] = useState<Notice>();
  const [feedback, setFeedback] = useState<Notice>();
  const lock = useRef(false);
  const data = ledger.data;
  const item = entry === 'new' ? undefined : entry;
  const disabled = saving || !data || !!(ledger.error || data.integrity_error);
  const editable = item && (item.status === 'pending' || item.resolution_valid === false);
  const edit = (key: string, value: string) => setDraft({ ...draft, [key]: value });
  function open(value: typeof entry) {
    setDraft({});
    setBlocks(false);
    setEntry(value);
    setFeedback(undefined);
  }
  async function save(status?: CloseStatus) {
    if (lock.current || disabled || !entry) return;
    const val = (key: string) => draft[key]?.trim() || '';
    const missing =
      entry === 'new'
        ? Object.keys(parkingFields).filter((k) => k !== 'affected_components_text' && !val(k))
        : ['target', 'notes'].filter((k) => !val(k));
    if (missing.length) {
      setFeedback({ error: true, text: '请补全必填内容。' });
      return;
    }
    lock.current = true;
    setSaving(true);
    setFeedback(undefined);
    const path = item ? endpoint + '/' + encodeURIComponent(item.id) + '/resolve' : endpoint;
    const body = item
      ? { status, resolution_notes: val('notes'), resolved_target: val('target') }
      : {
          title: val('title'),
          reason_for_deferral: val('reason_for_deferral'),
          revisit_trigger: val('revisit_trigger'),
          current_compromise: val('current_compromise'),
          affected_components: val('affected_components_text')
            .split(/[,，]/)
            .map((v) => v.trim())
            .filter(Boolean),
          blocks_delivery: blocks,
        };
    try {
      const result = await api<ParkingData & { created_item?: ParkingItem; resolved_item?: ParkingItem }>(
        path,
        { query, method: 'POST', body },
      );
      if (
        item
          ? result.resolved_item?.id !== item.id || result.resolved_item?.status !== status
          : !result.created_item?.id
      )
        throw new Error('未收到匹配的事项回执。');
      ledger.setData(result);
      open(undefined);
      setNotice({
        text: !item ? '已登记未决事项。' : status === 'resolved' ? '已核验定论并解除。' : '已替代关闭。',
      });
    } catch (e) {
      setFeedback({ error: true, text: writeError(e) });
    } finally {
      lock.current = false;
      setSaving(false);
    }
  }
  return (
    <section className="panel">
      <header className="panel-header">
        <h2>决策账本</h2>
        <div className="row">
          <Button label="刷新账本" isDisabled={saving} onClick={ledger.refresh} />
          <Button
            label="新增未决事项"
            variant="primary"
            isDisabled={disabled}
            onClick={() => open('new')}
          />
        </div>
      </header>
      <div className="panel-body stack">
        <LoadState {...ledger} retry={ledger.refresh} />
        <Feedback notice={notice} />
        {data && (
          <>
            <div className="row between">
              <strong>
                {data.passed === true
                  ? '文档检查通过'
                  : data.passed === false
                    ? '文档检查未通过'
                    : '尚未核对'}
              </strong>
              <span>
                未决 {data.open_count} / {data.total_count} · 阻塞交付 {data.blocking_open_count}
              </span>
            </div>
            {data.integrity_error && <LoadState error={data.integrity_error} />}
            {data.core_doc_leaks.map((l) => (
              <LoadState
                key={l.file + l.line}
                error={l.file + ' · ' + l.line + ' ' + (l.section || '') + ' ' + l.snippet}
              />
            ))}
            {!data.items.length ? (
              <EmptyState
                title="当前项目暂无未决事项"
                description="需要以后决策的内容可登记在这里，解除时请引用正式文档。"
              />
            ) : (
              <div className="table-scroll">
                <Table
                  data={data.items}
                  idKey="id"
                  columns={[
                    {
                      key: 'title',
                      header: '事项',
                      renderCell: (r) => (
                        <button className="run-link" onClick={() => open(r)}>
                          {r.title}
                          <small>{r.id}</small>
                        </button>
                      ),
                    },
                    {
                      key: 'status',
                      header: '状态',
                      renderCell: (r) =>
                        r.resolution_valid === false
                          ? '定论需复核'
                          : ((
                              { pending: '待处理', resolved: '已解除', superseded: '已替代' } as Record<
                                string,
                                string
                              >
                            )[r.status] ?? r.status),
                    },
                    {
                      key: 'blocks_delivery',
                      header: '阻塞交付',
                      renderCell: (r) => (r.blocks_delivery ? '是' : '否'),
                    },
                    { key: 'reason_for_deferral', header: '原因' },
                  ]}
                />
              </div>
            )}
          </>
        )}
      </div>
      {entry && (
        <Modal
          wide={!!item}
          title={item?.title || '新增未决事项'}
          busy={saving}
          dirty={blocks || !!Object.keys(draft).length}
          onClose={() => open(undefined)}
        >
          {item ? (
            <>
              <dl className="decision-facts">
                <Fact label="事项编号" value={item.id} />
                <Fact label="交付影响" value={item.blocks_delivery ? '未解决时阻塞交付' : '不阻塞交付'} />
                <Fact label="暂缓原因" value={item.reason_for_deferral} />
                <Fact label="重开条件" value={item.revisit_trigger} />
                <Fact label="临时方案" value={item.current_compromise} />
                <Fact label="影响范围" value={item.affected_components?.join('、')} />
                {item.resolved_target && <Fact label="关联文档" value={item.resolved_target} />}
                {item.resolution_notes && <Fact label="已有说明" value={item.resolution_notes} />}
              </dl>
              {editable && (
                <>
                  <TextInput
                    label="核心文档回写锚点"
                    placeholder="文件路径#章节标题"
                    value={draft.target || ''}
                    isRequired
                    onChange={(v) => edit('target', v)}
                  />
                  <TextArea
                    label="解决说明"
                    description="引用已写入核心文档的实际定论。"
                    value={draft.notes || ''}
                    isRequired
                    onChange={(v) => edit('notes', v)}
                  />
                  <div className="actions">
                    <Button
                      label="标记替代关闭"
                      isDisabled={disabled}
                      onClick={() => void save('superseded')}
                    />
                    <Button
                      label="核验核心文档并解除"
                      variant="primary"
                      isDisabled={disabled}
                      onClick={() => void save('resolved')}
                    />
                  </div>
                </>
              )}
            </>
          ) : (
            <>
              {Object.entries(parkingFields).map(([key, label]) => (
                <TextInput
                  key={key}
                  label={label}
                  value={draft[key] || ''}
                  onChange={(v) => edit(key, v)}
                  isRequired={key !== 'affected_components_text'}
                  isDisabled={saving}
                />
              ))}
              <CheckboxInput label="阻塞交付" value={blocks} onChange={setBlocks} />
              <Button
                label="登记事项"
                variant="primary"
                isDisabled={disabled}
                onClick={() => void save()}
              />
            </>
          )}
          <Feedback notice={feedback} />
        </Modal>
      )}
    </section>
  );
}
