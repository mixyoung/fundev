import { ComponentMap, DesignReview } from './Review';
import { type ReactNode } from 'react';
import { Button } from '@astryxdesign/core/Button';
import { Check, PanelsTopLeft, Palette, LayoutGrid, Columns2, ArrowRight, BookOpen } from 'lucide-react';
import { LoadState } from '../common';
import { useApi } from '../resources';
import { Customize, Exchange } from './Exchange';
import { Preview } from './Preview';
import {
  products,
  purposes,
  styles,
  states,
  swatchNames,
  densityLabels,
  designRules,
  initialize,
  recommend,
  type DesignData,
  type Props,
  type Drafts,
  type Sample,
  type Selection,
} from './model';
import './design.css';

export function Select({
  label,
  choices,
  value,
  change,
}: {
  label: string;
  choices: Record<string, string>;
  value: string;
  change: (id: string) => void;
}) {
  return (
    <label className="ds-field">
      {label}
      <select value={value} onChange={(e) => change(e.target.value)}>
        {Object.entries(choices).map(([id, name]) => (
          <option value={id} key={id}>
            {name}
          </option>
        ))}
      </select>
    </label>
  );
}
function Switches({
  choices,
  value,
  change,
  label,
}: {
  label: string;
  choices: Record<string, string>;
  value: string;
  change: (id: string) => void;
}) {
  return (
    <div className="ds-switches" role="group" aria-label={label}>
      {Object.entries(choices).map(([id, name]) => (
        <button key={id} type="button" aria-pressed={id === value} onClick={() => change(id)}>
          {name}
        </button>
      ))}
    </div>
  );
}
export function Section({
  title,
  children,
  action,
}: {
  title: string;
  children: ReactNode;
  action?: ReactNode;
}) {
  return (
    <section className="panel ds-section">
      <header className="panel-header">
        <h2>{title}</h2>
        {action}
      </header>
      <div className="panel-body stack">{children}</div>
    </section>
  );
}
export default function Design(props: Props) {
  const catalog = useApi<DesignData>('/api/design/catalog', { project_dir: props.dir });
  return (
    <div className="stack design-room">
      <LoadState {...catalog} retry={catalog.refresh} />
      {props.readOnly && (
        <p className="muted">只读预览 · 授权后可查看项目约束、组件和复查证据，以及导入或应用方案。</p>
      )}
      {catalog.data && !catalog.error && <Editor {...props} data={catalog.data} reload={catalog.refresh} />}
    </div>
  );
}
function Editor(props: Props & { data: DesignData; reload: () => void }) {
  const { data: c, go, page, setDrafts } = props;
  const d = props.drafts ?? initialize(c);
  const lib = c.library,
    s = d[d.active],
    ranked = recommend(c, s.product, s.intent);
  const ref = lib.references.find((x) => x.slug === s.reference);
  const patch = (part: Partial<Selection>) => {
    const shared: Partial<Selection> = {};
    for (const key of ['screen', 'audience', 'notes', 'product', 'intent'] as const)
      if (part[key] !== undefined) Object.assign(shared, { [key]: part[key] });
    setDrafts({ ...d, a: { ...d.a, ...shared }, b: { ...d.b, ...shared }, [d.active]: { ...s, ...part } });
  };
  const pick = (slot: 'a' | 'b') => setDrafts({ ...d, active: slot });
  const name = '方案 ' + d.active.toUpperCase();
  const sample = (
    <Switches
      label="模拟页面状态"
      choices={states}
      value={d.sample}
      change={(id) => setDrafts({ ...d, sample: id as Sample })}
    />
  );
  const exchange = (
    <Exchange
      dir={props.dir}
      data={c}
      value={s}
      change={patch}
      disabled={props.readOnly || c.revision !== d.revision}
      done={() => {
        setDrafts(undefined);
        props.reload();
        props.refresh();
      }}
    />
  );
  const profile = (
    <div className="ds-fields">
      <Select
        label="应用类型"
        value={s.product}
        choices={products}
        change={(v) => patch({ product: v as Selection['product'] })}
      />
      <Select
        label="页面用途"
        value={s.intent}
        choices={purposes}
        change={(v) => patch({ intent: v as Selection['intent'] })}
      />
      <label className="ds-field">
        页面名称
        <input value={s.screen} maxLength={60} onChange={(e) => patch({ screen: e.target.value })} />
      </label>
      <label className="ds-field">
        目标用户
        <input value={s.audience} maxLength={80} onChange={(e) => patch({ audience: e.target.value })} />
      </label>
      <label className="ds-field ds-wide">
        操作目标与限制
        <input
          placeholder="例如先比较两端差异，确认后才能覆盖"
          maxLength={300}
          value={s.notes}
          onChange={(e) => patch({ notes: e.target.value })}
        />
      </label>
    </div>
  );
  const preview = (
    <Section title={name + ' · 即时预览'}>
      {sample}
      <Preview key={d.sample + d.active} data={c} selection={s} sample={d.sample} />
    </Section>
  );
  const list = (full: boolean) => (
    <>
      <div className="ds-refs">
        {ranked.slice(0, full ? undefined : 3).map(({ ref: r, exact, reasons }) => (
          <button
            type="button"
            key={r.slug}
            className="ds-tile"
            aria-pressed={s.reference === r.slug}
            onClick={() => patch({ reference: r.slug })}
          >
            <span className="row between">
              <strong>{r.name}</strong>
              {s.reference === r.slug ? <Check size={18} /> : null}
            </span>
            <small>
              {exact ? '匹配' : '未精确匹配'} · {reasons.join('、') || '仅供参考'}
            </small>
            <span>{r.rationale}</span>
            <small>注意 · {r.cautions[0]}</small>
          </button>
        ))}
      </div>
      {ref && (
        <div className="ds-reference">
          <strong>{ref.name} · 借鉴要点</strong>
          <p>{ref.signals.join('；')}</p>
          <a href={ref.source} target="_blank" rel="noopener noreferrer">
            参考来源
          </a>
        </div>
      )}
      <p className="muted">参考只影响设计简报。配色、字体和布局单独选择，不复刻品牌或更换现有组件库。</p>
    </>
  );
  const display = (target: Selection, slot: 'a' | 'b') => (
    <Section
      title={
        '方案 ' +
        slot.toUpperCase() +
        ' · ' +
        (lib.references.find((x) => x.slug === target.reference)?.name || '自定义')
      }
      action={
        <Button
          label={slot === d.active ? '已选用作草稿' : '选为草稿'}
          isDisabled={slot === d.active}
          onClick={() => pick(slot)}
        />
      }
    >
      <Preview key={d.sample} data={c} selection={target} sample={d.sample} compact />
      <div className="row">
        <Button
          label="调整配色"
          onClick={() => {
            pick(slot);
            go('palette');
          }}
        />
        <Button
          label="调整布局"
          onClick={() => {
            pick(slot);
            go('components');
          }}
        />
      </div>
    </Section>
  );
  if (!c.initialized)
    return (
      <Section title="项目尚未初始化">
        <Button label="打开项目配置" onClick={() => go('settings')} />
      </Section>
    );
  if (!c.enabled)
    return (
      <Section title="当前项目没有界面">
        <p>项目配置未声明前端，无需选择设计系统，不影响其他阶段。</p>
        <Button label="查看项目配置" onClick={() => go('settings')} />
      </Section>
    );
  return (
    <>
      <div className="ds-toolbar">
        <div className="row">
          <strong>{c.name}</strong>
          <span className="muted">
            {c.platform} · {c.frontend}
          </span>
        </div>
        <div className="row">
          <Switches
            choices={{ a: '方案 A', b: '方案 B' }}
            value={d.active}
            change={(v) => pick(v as Drafts['active'])}
            label="编辑草稿"
          />
          <Button
            label="还原草稿"
            size="sm"
            onClick={() => {
              if (window.confirm('清除本次 A、B 草稿并重新读取项目？')) {
                setDrafts(undefined);
                props.reload();
              }
            }}
          />
          {page !== 'compare' && (
            <Button
              label="对比方案"
              variant="primary"
              icon={<Columns2 size={16} />}
              onClick={() => go('compare')}
            />
          )}
        </div>
      </div>
      {d.revision !== c.revision && (
        <p role="alert" className="ds-warning">
          项目资料已变化。请保留需要的草稿内容，再还原草稿、重新核对。
        </p>
      )}
      {page === 'design' && (
        <>
          <Section title="项目设计基线">
            <div className="ds-facts">
              {[
                ['设计文档', c.files.uiux],
                ['当前参考', c.reference || '未指定'],
                ['组件体系', c.locks.primary_library?.name || '沿用项目实现'],
                ['图标', c.locks.icon_system || '参考项目依赖'],
              ].map(([k, v]) => (
                <div key={k}>
                  <small>{k}</small>
                  <strong>{v}</strong>
                </div>
              ))}
            </div>
            {c.stack.map((m) => (
              <div key={m.path}>
                <small>{m.path}</small>
                <div className="row">
                  {Object.entries(m.packages).map(([k, v]) => (
                    <span className="tag" key={k}>
                      {k} {v}
                    </span>
                  ))}
                </div>
              </div>
            ))}
            {c.rules.length > 0 && (
              <details className="ds-notes">
                <summary>查看原设计文档中的约束（{c.rules.length}）</summary>
                {c.rules.map((text, i) => (
                  <p key={i}>{text}</p>
                ))}
              </details>
            )}
            <p className="muted">
              先定义同一任务，再比较两个方案。草稿只保留在当前项目的页面会话，切换项目或刷新页面会清空未导出的选择。
            </p>
          </Section>
          <div className="ds-split">
            <Section title="这次为谁设计">{profile}</Section>
            {preview}
          </div>
          <div className="ds-shortcuts">
            {(
              [
                ['inspiration', '设计灵感', BookOpen],
                ['palette', '配色与字体', Palette],
                ['components', '布局与组件', LayoutGrid],
                ['uiReview', 'UI 设计审查', PanelsTopLeft],
              ] as const
            ).map(([id, label, Icon]) => (
              <button key={id} onClick={() => go(id)}>
                <Icon size={18} />
                {label}
                <ArrowRight size={16} />
              </button>
            ))}
          </div>
          <Section title="简报与版本">{exchange}</Section>
          <Section title="优先参考">{list(false)}</Section>
        </>
      )}
      {page === 'inspiration' && (
        <>
          <Section title="匹配条件">{profile}</Section>
          <Section title={'内置参考 · ' + lib.references.length}>{list(true)}</Section>
        </>
      )}
      {page === 'palette' && (
        <div className="ds-split">
          <Section title="配色与排版">
            <div className="ds-colors">
              {lib.colors.map((p, i) => (
                <button
                  key={p.name}
                  className="ds-tile"
                  aria-pressed={p.name === s.palette}
                  onClick={() => patch({ palette: p.name, overrides: {} })}
                >
                  <span className="ds-swatch">
                    {[p.primary, p.secondary, p.accent, p.background, p.surface, p.text].map((color, j) => (
                      <span key={j} title={color} style={{ background: color }} />
                    ))}
                  </span>
                  <span>
                    {swatchNames[i]} · {p.name}
                  </span>
                </button>
              ))}
            </div>
            <Customize data={c} value={s} change={patch} />
            <Select
              label="字体组合"
              choices={Object.fromEntries(
                lib.typography.map((f) => [f.name, f.name + ' · ' + f.heading_font + ' / ' + f.body_font]),
              )}
              value={s.font}
              change={(font) => patch({ font })}
            />
            <Select
              label="视觉风格"
              choices={Object.fromEntries(lib.styles.map((x) => [x.name, styles[x.name] || x.name]))}
              value={s.style}
              change={(style) => patch({ style })}
            />
          </Section>
          {preview}
        </div>
      )}
      {page === 'components' && (
        <>
          <div className="ds-split">
            <Section title="布局与间距">
              <div className="ds-layouts">
                {lib.layouts.map((l) => (
                  <button
                    key={l.name}
                    className="ds-tile"
                    aria-pressed={l.name === s.layout}
                    onClick={() => patch({ layout: l.name })}
                  >
                    <strong>{l.structure}</strong>
                    <span>{l.description}</span>
                    <small>窄屏 · {l.responsive}</small>
                  </button>
                ))}
              </div>
              <Switches
                label="行距"
                choices={densityLabels}
                value={s.density}
                change={(v) => patch({ density: v as Selection['density'] })}
              />
              <label className="ds-field">
                圆角 · {s.radius} px
                <input
                  type="range"
                  min={designRules.radius.min}
                  max={designRules.radius.max}
                  value={s.radius}
                  onChange={(e) => patch({ radius: Number(e.target.value) })}
                />
              </label>
            </Section>
            {preview}
          </div>
          <ComponentMap data={c} value={s} change={patch} />
          <Section title="组件知识">
            <div className="ds-layouts">
              {lib.components.map((x) => (
                <div key={x.name} className="ds-tile">
                  <strong>{x.name}</strong>
                  <span>{x.description}</span>
                  <small>
                    {x.accessibility} · {x.responsive}
                  </small>
                </div>
              ))}
            </div>
          </Section>
        </>
      )}
      {page === 'compare' && (
        <>
          <div className="row between">
            <span>同一份示例数据 · 只切换展示状态</span>
            {sample}
          </div>
          <div className="ds-split">
            {display(d.a, 'a')}
            {display(d.b, 'b')}
          </div>
          <Section title={name + ' · 应用与回退'}>{exchange}</Section>
        </>
      )}
      {page === 'uiReview' && <DesignReview {...props} data={c} value={s} />}
    </>
  );
}
