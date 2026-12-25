import { useState } from 'react';
import { Button } from '@astryxdesign/core/Button';
import { Selector } from '@astryxdesign/core/Selector';
import { TextInput } from '@astryxdesign/core/TextInput';
import { Table, type TableColumn } from '@astryxdesign/core/Table';
import { EmptyState } from '@astryxdesign/core/EmptyState';
import { LoadState, Pill } from '../common';
import { filterRuns, type Run, statusLabel, timeLabel } from '../workflow';

export default function HistoryPage({
  runs = [],
  active,
  onSelect,
  loading,
  project,
  limit,
  setLimit,
}: {
  runs?: Run[];
  active?: string;
  onSelect: (id: string) => void;
  loading: boolean;
  project: string;
  limit: number;
  setLimit: (limit: number) => void;
}) {
  const [search, setSearch] = useState('');
  const [status, setStatus] = useState('');
  const [order, setOrder] = useState('server');
  const filtered = filterRuns(runs, search, status, order);
  // Keep multi-line cells accessible. Astryx cannot window custom renderers.
  // This is a local slice of the loaded records, never a server page count.
  const batch = 40;
  const [offset, setOffset] = useState(0);
  const start = offset < filtered.length ? offset : 0;
  const visible = filtered.slice(start, start + batch);
  function moveTo(value: number) {
    setOffset(value);
    requestAnimationFrame(() => document.getElementById('history-rows')?.focus());
  }
  const columns: TableColumn<Run>[] = [
    {
      key: 'run_id',
      header: '运行编号',
      renderCell: (r) => (
        <button
          className="run-link"
          title={r.run_id}
          aria-current={active === r.run_id ? 'true' : undefined}
          onClick={() => onSelect(r.run_id)}
        >
          <code>{r.run_id}</code>
          {active === r.run_id && <small>当前选择</small>}
        </button>
      ),
    },
    { key: 'status', header: '运行结果', renderCell: (r) => <Pill status={r.status} /> },
    {
      key: 'stage',
      header: '运行记录中的阶段',
      renderCell: (r) => r.pipeline_summary?.current_stage_name || '未提供',
    },
    {
      key: 'progress',
      header: '进度 / 执行阶段',
      renderCell: (r) => (
        <>
          {typeof r.progress === 'number' ? r.progress + '%' : '—'}
          <small>
            {r.completed_phases?.length ?? '—'} / {r.requested_phases?.length ?? '—'}
          </small>
        </>
      ),
    },
    {
      key: 'time',
      header: '开始 / 完成',
      renderCell: (r) => (
        <>
          {timeLabel(r.started_at) || '未提供'}
          <small>{timeLabel(r.finished_at) || '未提供'}</small>
        </>
      ),
    },
    { key: 'updated_at', header: '更新时间', renderCell: (r) => timeLabel(r.updated_at) || '未提供' },
  ];
  return (
    <section className="panel">
      <header className="panel-header">
        <h2>{project}</h2>
        <span>
          匹配 {filtered.length} 条 · 已加载 {runs.length} 条
        </span>
      </header>
      <div className="panel-body fields three">
        <TextInput
          label="查找运行编号"
          type="search"
          value={search}
          onChange={(v) => {
            setOffset(0);
            setSearch(v);
          }}
          placeholder="在已加载记录中搜索"
        />
        <Selector
          label="运行状态"
          value={status}
          onChange={(v) => {
            setOffset(0);
            setStatus(v);
          }}
          options={[
            { value: '', label: '全部状态' },
            ...Array.from(new Set(runs.map((r) => r.status)), (value) => ({
              value,
              label: statusLabel[value] ?? value,
            })),
          ]}
        />
        <Selector
          label="排列顺序"
          value={order}
          onChange={(v) => {
            setOffset(0);
            setOrder(v);
          }}
          options={[
            { value: 'server', label: '服务返回顺序' },
            { value: 'latest', label: '最近更新优先' },
            { value: 'oldest', label: '较早更新优先' },
          ]}
        />
      </div>
      <LoadState loading={loading} />
      {filtered.length ? (
        <div id="history-rows" className="table-scroll" tabIndex={0} role="region" aria-label="运行记录">
          <div className="history-data">
            <Table
              data={visible}
              columns={columns}
              idKey="run_id"
              density="balanced"

              textOverflow="wrap"
              hasHover
            />
          </div>
        </div>
      ) : (
        !loading && <EmptyState title={runs.length ? '没有匹配的记录' : '此项目没有运行记录'} isCompact />
      )}
      <footer className="row between">
        <span className="muted">{limit === 500 ? '已到查询上限 500 条' : '仅筛选当前已加载的记录'}</span>
        {filtered.length > batch && (
          <div className="row">
            <Button label="上一组" isDisabled={start === 0} onClick={() => moveTo(start - batch)} />
            <span aria-live="polite">
              {start + 1}–{start + visible.length} / {filtered.length} 条匹配
            </span>
            <Button
              label="下一组"
              isDisabled={start + batch >= filtered.length}
              onClick={() => moveTo(start + batch)}
            />
          </div>
        )}
        {limit < 500 && runs.length >= limit && (
          <Button
            label="加载更多"
            isDisabled={loading}
            onClick={() => setLimit(Math.min(500, limit * 2))}
          />
        )}
      </footer>
    </section>
  );
}
