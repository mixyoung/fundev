import { useRef, useState } from 'react';
import { Button } from '@astryxdesign/core/Button';
import { Download, FileInput, Undo2 } from 'lucide-react';
import { Modal, Feedback, type Notice } from '../common';
import { api, errorText, writeError } from '../api';
import { timeLabel } from '../workflow';
import { resolveColors, products, purposes, styles, type DesignData, type Selection } from './model';

const colorNames = {
  primary: '主色',
  secondary: '辅助色',
  accent: '强调色',
  background: '背景',
  surface: '表面',
  text: '正文',
  border: '边框',
};
type Plan = {
  id: string;
  files: Record<string, string>;
  brief: string;
  rules: string[];
  conflicts: string[];
  previous: Partial<Selection>;
  reference: string;
};
type Mapped = { format: string; selection: Selection; warnings: string[]; mapped: string[] };
type Props = {
  dir: string;
  data: DesignData;
  value: Selection;
  change: (s: Partial<Selection>) => void;
  disabled: boolean;
  done: () => void;
};

export function tokenFile(c: DesignData, s: Selection) {
  const palette = resolveColors(c, s);
  const font = c.library.typography.find((x) => x.name === s.font);
  return {
    $extensions: { 'fundev.design': s },
    color: Object.fromEntries(
      (Object.keys(colorNames) as (keyof typeof colorNames)[]).map((key) => [
        key,
        {
          $type: 'color',
          $value: {
            colorSpace: 'srgb',
            components: [1, 3, 5].map((i) => parseInt(palette[key].slice(i, i + 2), 16) / 255),
            alpha: 1,
          },
        },
      ]),
    ),
    spacing: {
      row: { $type: 'dimension', $value: { value: s.density === 'compact' ? 8 : 16, unit: 'px' } },
    },
    radius: { element: { $type: 'dimension', $value: { value: s.radius, unit: 'px' } } },
    type: {
      heading: { $type: 'fontFamily', $value: font?.heading_font },
      body: { $type: 'fontFamily', $value: font?.body_font },
    },
  };
}
function download(filename: string, content: string) {
  const a = document.createElement('a');
  const url = URL.createObjectURL(new Blob([content], { type: 'text/plain;charset=utf-8' }));
  a.href = url;
  a.download = filename;
  a.click();
  window.setTimeout(() => URL.revokeObjectURL(url), 10000);
}
export function Customize({ data: c, value: s, change }: Pick<Props, 'data' | 'value' | 'change'>) {
  const colors = resolveColors(c, s);
  return (
    <details className="ds-notes">
      <summary>微调语义颜色 · {Object.keys(s.overrides).length} 项覆盖</summary>
      <div className="ds-fields">
        {(Object.keys(colorNames) as (keyof typeof colorNames)[]).map((k) => (
          <label className="ds-field" key={k}>
            {colorNames[k]} · {colors[k]}
            <input
              type="color"
              value={colors[k]}
              onChange={(e) => change({ overrides: { ...s.overrides, [k]: e.target.value } })}
            />
          </label>
        ))}
      </div>
      <Button label="清除自定义色" size="sm" onClick={() => change({ overrides: {} })} />
    </details>
  );
}

export function Exchange({ dir, data: c, value: s, change, disabled, done }: Props) {
  const [busy, setBusy] = useState(false);
  const [notice, setNotice] = useState<Notice>();
  const [plan, setPlan] = useState<Plan>();
  const [ack, setAck] = useState(false);
  const [restore, setRestore] = useState<string>();
  const [imported, setImported] = useState<Mapped>();
  const file = useRef<HTMLInputElement>(null);
  const lock = useRef(false);
  const latest = c.history?.find((x) => x.status === 'applied' || x.status === 'pending');
  const spec = JSON.stringify(tokenFile(c, s), null, 2);
  const md = [
    '---',
    spec,
    '---',
    '# ' + s.screen,
    '',
    '目标用户 · ' + s.audience,
    '产品类型 · ' + products[s.product] + ' / ' + purposes[s.intent],
    '参考方向 · ' + s.reference,
    '组件 · ' + (s.component || '未关联'),
    '设计来源 · ' + (s.figma || '未关联'),
    '视觉风格 · ' + styles[s.style],
    '布局 · ' + s.layout,
    s.notes,
    '沿用已确认的项目组件、图标库和运行验收要求。',
  ].join('\n');
  const colors = resolveColors(c, s);
  const css =
    ':root {\n' +
    (Object.keys(colorNames) as (keyof typeof colorNames)[])
      .map((k) => '  --color-' + k + ': ' + colors[k] + ';')
      .join('\n') +
    '\n  --radius-element: ' +
    s.radius +
    'px;\n  --space-row: ' +
    (s.density === 'compact' ? 8 : 16) +
    'px;\n}';
  async function request(action: 'preview' | 'apply' | 'restore' | 'import', input?: File) {
    if (disabled || lock.current) return;
    lock.current = true;
    setBusy(true);
    setNotice(undefined);
    try {
      if (input && input.size > 131072) throw new Error('导入文件请控制在 128 KiB 内。');
      const body =
        action === 'restore'
          ? { revision: c.revision, change_id: restore }
          : input
            ? { base: s, text: await input.text() }
            : { revision: c.revision, selection: s, acknowledged: ack, plan_id: plan?.id || '' };
      const result = await api<Plan & Mapped & { status: string }>('/api/design/' + action, {
        query: { project_dir: dir },
        method: 'POST',
        body,
      });
      if (action === 'preview') {
        setAck(false);
        setPlan(result);
      } else if (action === 'import') setImported(result);
      else {
        if (result.status !== (action === 'restore' ? 'restored' : 'applied'))
          throw new Error('请重新核对应用记录。');
        setPlan(undefined);
        setRestore(undefined);
        setNotice({
          text:
            (action === 'restore' ? '已恢复原文件。' : '已应用设计修订。') +
            '请到文档审阅页面核对确认状态。',
        });
        done();
      }
    } catch (e) {
      setNotice({
        error: true,
        text: action === 'apply' || action === 'restore' ? writeError(e) : errorText(e),
      });
    } finally {
      lock.current = false;
      setBusy(false);
    }
  }
  const labels = {
    component: '项目组件',
    figma: '设计来源',
    reference: '参考方向',
    palette: '色板',
    font: '字体组合',
    style: '风格',
    layout: '布局',
    density: '密度',
    radius: '圆角',
    screen: '页面',
    audience: '用户',
    notes: '目标与限制',
  };
  return (
    <div className="stack ds-exchange">
      <div className="row between">
        <div>
          <h3>设计简报与交接</h3>
          <p className="muted">导入只更新草稿。应用需先核对文件与差异。</p>
        </div>
        <Button
          label="生成简报并核对差异"
          variant="primary"
          isLoading={busy}
          isDisabled={disabled || busy}
          onClick={() => void request('preview')}
        />
      </div>
      <div className="row">
        <Button icon={<Download size={15} />} label="DESIGN.md" onClick={() => download('DESIGN.md', md)} />
        <Button label="令牌 JSON" onClick={() => download('tokens.json', spec)} />
        <Button label="CSS 变量" onClick={() => download('tokens.css', css)} />
        <Button
          icon={<FileInput size={15} />}
          label="导入设计"
          isDisabled={busy || disabled}
          onClick={() => file.current?.click()}
        />
        <input
          type="file"
          ref={file}
          hidden
          accept=".md,.json,.css"
          aria-label="导入设计文件"
          onChange={(e) => {
            const f = e.target.files?.[0];
            e.target.value = '';
            if (f) void request('import', f);
          }}
        />
      </div>
      <small>
        支持带结构化头部的 DESIGN.md、DTCG 语义令牌子集和 CSS
        颜色变量。未映射项仅列出，不会运行外部脚本或加载依赖。
      </small>
      {!plan && !restore && <Feedback notice={notice} />}
      {!!c.history?.length && (
        <details className="ds-notes">
          <summary>应用和回退记录 · {c.history.length}</summary>
          {c.history.map((item) => (
            <div className="row between ds-log" key={item.id}>
              <span>
                {timeLabel(item.created)} · {item.screen} · {item.reference}
              </span>
              <span>
                {item.status === 'pending' ? '待恢复' : item.status === 'restored' ? '已回退' : '已应用'}
              </span>
              {item.id === latest?.id && (
                <Button
                  label="回退本次变更"
                  icon={<Undo2 size={16} />}
                  isDisabled={disabled || busy}
                  onClick={() => {
                    setRestore(item.id);
                    setNotice(undefined);
                  }}
                />
              )}
            </div>
          ))}
        </details>
      )}
      {imported && (
        <Modal title="核对导入内容" onClose={() => setImported(undefined)}>
          <strong>
            {imported.format} · 已映射 {imported.mapped.length} 项
          </strong>
          <p>{imported.mapped.join('、')}</p>
          <p>未映射与提示 · {imported.warnings.join('、') || '无'}</p>
          <p>将替换当前方案的草稿。页面场景与另一方案共享，未映射的字段保留在原始文件中。</p>
          <Button
            label="载入当前草稿"
            onClick={() => {
              change(imported.selection);
              setImported(undefined);
            }}
          />
        </Modal>
      )}
      {plan && (
        <Modal title="核对设计修订" wide busy={busy} onClose={() => setPlan(undefined)}>
          <pre className="ds-brief">{plan.brief}</pre>
          <strong>变更文件</strong>
          {Object.values(plan.files).map((f) => (
            <code key={f}>{f}</code>
          ))}
          <p className="muted">仅更新设计参考字段、界面设计区段和界面约束。已有源码与审批记录不改动。</p>
          <div className="ds-change-grid">
            {Object.entries(labels).map(([field, label]) => {
              const k = field as keyof typeof labels;
              const prev =
                plan.previous[k] ??
                (k === 'reference' ? plan.reference : k === 'font' ? c.locks.typography_preset?.body : '');
              return (
                (prev || '') !== (s[k] || '') && (
                  <div key={k}>
                    <b>{label}</b>
                    <span>
                      {prev || '未指定'} → {String(s[k] || '无')}
                    </span>
                  </div>
                )
              );
            })}
            {(Object.keys(colorNames) as (keyof typeof colorNames)[]).map((k) => (
              <div key={k}>
                <b>{colorNames[k]}</b>
                <span>
                  {(c.locks.color_palette as Record<string, string> | undefined)?.[k] || '未指定'} →{' '}
                  {colors[k]}
                </span>
              </div>
            ))}
          </div>
          {plan.conflicts.map((m) => (
            <p key={m} className="ds-warning">
              {m}
            </p>
          ))}
          {plan.rules.map((r, i) => (
            <p key={i}>{r}</p>
          ))}
          <label className="row">
            <input type="checkbox" checked={ack} onChange={(e) => setAck(e.target.checked)} />
            已核对原约束和影响范围，提交为待审设计修订
          </label>
          <Feedback notice={notice} />
          <div className="row end">
            <Button label="取消" isDisabled={busy} onClick={() => setPlan(undefined)} />
            <Button
              label="确认应用"
              variant="primary"
              isDisabled={!ack || busy || disabled}
              onClick={() => void request('apply')}
            />
          </div>
        </Modal>
      )}
      {restore && (
        <Modal title="回退设计修订" busy={busy} onClose={() => setRestore(undefined)}>
          <p>仅恢复这些文件的应用前版本。本次新建的文件会移除。如文件已有其他改动，操作会停止。</p>
          {Object.values(c.files).map((f) => (
            <code key={f}>{f}</code>
          ))}
          <Feedback notice={notice} />
          <Button
            label="确认回退"
            variant="destructive"
            isDisabled={disabled || busy}
            onClick={() => void request('restore')}
          />
        </Modal>
      )}
    </div>
  );
}
