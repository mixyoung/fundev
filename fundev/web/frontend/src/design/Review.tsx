import { useEffect, useState } from 'react';
import { Button } from '@astryxdesign/core/Button';
import { ChevronRight, CircleCheck, CircleAlert } from 'lucide-react';
import { api, annotationBlob, errorText, writeError } from '../api';
import { LoadState, Feedback, type Notice } from '../common';
import { useApi } from '../resources';
import { boundScreenshot, matchingRun, timeLabel } from '../workflow';
import {
  designRules,
  ink,
  ratio,
  resolveColors,
  type DesignData,
  type Props,
  type Selection,
} from './model';
import { Section, Select } from './Design';

type SourceProps = { data: DesignData; value: Selection };
export function ComponentMap({
  data,
  value,
  change,
}: SourceProps & { change: (s: Partial<Selection>) => void }) {
  const [query, setQuery] = useState('');
  const [port, setPort] = useState('6006');
  const matches = data.parts.filter((p) =>
    (p.name + ' ' + p.file).toLowerCase().includes(query.trim().toLowerCase()),
  );
  const picked = data.parts.find((p) => p.key && p.key === value.component);
  return (
    <Section title="项目组件映射">
      <p className="muted">
        读取项目组件声明与本地 Storybook 清单，不运行用户的脚本。映射只在应用方案后写入界面约束。
      </p>
      <div className="ds-fields">
        <label className="ds-field">
          搜索组件 · {matches.length} 项
          <input
            type="search"
            placeholder="名称或相对路径"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
          />
        </label>
        <label className="ds-field">
          Figma 设计链接（可选）
          <input
            type="url"
            maxLength={400}
            placeholder="https://www.figma.com/design/…"
            value={value.figma || ''}
            onChange={(e) => change({ figma: e.target.value })}
          />
        </label>
      </div>
      {value.component && (
        <div className="row between">
          <strong>
            {picked ? '当前映射' : '组件未找到'} · {value.component}
          </strong>
          <Button label="解除草稿映射" onClick={() => change({ component: '', figma: '' })} />
        </div>
      )}
      {picked && Object.keys(picked.stories).length > 0 && (
        <div className="ds-notes">
          <label className="ds-field">
            本机 Storybook 端口
            <input
              type="number"
              min={1}
              max={65535}
              value={port}
              onChange={(e) => setPort(e.target.value)}
            />
          </label>
          <p>启动本项目的 Storybook 后，打开实际组件用例。请核对本机端口与组件归属。</p>
          {/^\d{1,5}$/.test(port) && Number(port) > 0 && Number(port) < 65536 && (
            <div className="row">
              {Object.entries(picked.stories).map(([name, id]) => (
                <a
                  key={id}
                  href={'http://127.0.0.1:' + port + '/?path=/story/' + encodeURIComponent(id)}
                  target="_blank"
                  rel="noreferrer"
                >
                  {name}
                </a>
              ))}
            </div>
          )}
        </div>
      )}
      <div className="ds-parts">
        {matches.map((p, i) => (
          <button
            key={p.key || p.name + i}
            type="button"
            className="ds-tile"
            disabled={!p.key}
            aria-pressed={!!p.key && value.component === p.key}
            onClick={() => change({ component: p.key })}
          >
            <span className="row between">
              <strong>{p.name}</strong>
              {p.key ? <ChevronRight size={15} /> : <small>仅有清单</small>}
            </span>
            <code>{p.file || '未识别对应实现'}</code>
            {!!Object.keys(p.dependencies).length && (
              <small>
                {Object.entries(p.dependencies)
                  .map(([k, v]) => k + ' ' + v)
                  .join(' · ')}
              </small>
            )}
            <small>
              {p.states.length ? '本地示例 · ' + p.states.join('、') : '未发现同名 Storybook 用例'}
            </small>
            {!!p.props.length && <small>属性 · {p.props.join('、')}</small>}
          </button>
        ))}
      </div>
      {!matches.length && (
        <p>未找到匹配的组件。可提供 src/components、src/pages 下的声明或本地 Storybook 清单。</p>
      )}
      <small>同名用例仅供参考，请核对源码路径。Figma 链接只保存为引用，不会连接账户或拉取文件。</small>
    </Section>
  );
}

type Result = { status: string; detail?: string; reason?: string; observed_at?: string; score?: number };
type Evidence = { revision: string; status: string; results: Record<string, Result> };
type FeedbackRow = {
  id: string;
  note: string;
  created_at: string;
  image_digest: string;
  run_id: string;
  prefix: string;
  screen: string;
  component: string;
  viewport: string;
  project_version: string;
  design_revision: string;
  rechecks?: { after: string; reviewer: string; comment: string; status: string; created_at: string }[];
};
type RunReview = {
  run_id: string;
  project_dir: string;
  summary?: { results: Record<string, Result>; historical?: boolean };
  screenshot?: { exists: boolean; url: string };
};
const kinds: Record<string, string> = {
  'ui-source-review': '源码规则',
  'frontend-runtime': '浏览器运行与交互',
  'ui-visual-review': '视觉评审',
};
const results: Record<string, string> = {
  PASS: '通过',
  FAIL: '未通过',
  BLOCKED: '证据不足',
  NOT_APPLICABLE: '不适用',
};
function Capture({ dir, row }: { dir: string; row: FeedbackRow }) {
  const [src, setSrc] = useState('');
  const [error, setError] = useState('');
  useEffect(() => {
    const controller = new AbortController();
    let url = '';
    void annotationBlob(row.id, dir, controller.signal)
      .then((blob) => {
        if (!controller.signal.aborted) {
          url = URL.createObjectURL(blob);
          setSrc(url);
        }
      })
      .catch((e) => {
        if (!controller.signal.aborted) setError(errorText(e));
      });
    return () => {
      controller.abort();
      if (url) URL.revokeObjectURL(url);
    };
  }, [dir, row.id]);
  return (
    <div className="stack compact">
      <LoadState error={error} loading={!src && !error} />
      {src && (
        <a href={src} target="_blank" rel="noopener noreferrer">
          <img className="ds-capture" alt={row.screen + ' · ' + row.note} src={src} />
        </a>
      )}
      <p>{row.note || '图形批注'}</p>
      <small>
        {row.screen} · {row.component || '整页'} · {row.viewport}px · {row.project_version} ·{' '}
        {row.design_revision.slice(0, 8)}
      </small>
      <small>
        {timeLabel(row.created_at)} · {row.run_id || '项目批注'}
      </small>
    </div>
  );
}
function Recheck({ dir, data, readOnly, go }: Props & SourceProps) {
  const notes = useApi<{ items: FeedbackRow[] }>(!readOnly ? '/api/ui-feedback/annotations' : undefined, {
    project_dir: dir,
  });
  const [before, setBefore] = useState(''),
    [after, setAfter] = useState(''),
    [reviewer, setReviewer] = useState(''),
    [comment, setComment] = useState('');
  const [busy, setBusy] = useState(false),
    [notice, setNotice] = useState<Notice>();
  const rows =
    notes.data?.items.filter((x) => x.prefix === data.prefix && x.image_digest && x.screen && x.viewport) ??
    [];
  const current = rows.find((x) => x.id === before) ?? rows.at(-1);
  const candidates = rows.filter(
    (x) =>
      current &&
      x.id > current.id &&
      x.image_digest !== current.image_digest &&
      x.design_revision === data.revision &&
      x.screen === current.screen &&
      x.viewport === current.viewport &&
      x.component === current.component,
  );
  const compare = candidates.find((x) => x.id === after) ?? candidates[0];
  const choices = (list: FeedbackRow[]) =>
    Object.fromEntries(
      list.map((x) => [
        x.id,
        x.screen +
          ' · ' +
          x.viewport +
          'px · ' +
          timeLabel(x.created_at) +
          ' · ' +
          (x.note || x.id).slice(0, 32),
      ]),
    );
  async function save(status: string) {
    if (!current || !compare || !reviewer.trim() || !comment.trim() || busy) return;
    setBusy(true);
    try {
      const result = await api<{ recorded: boolean }>('/api/design/recheck', {
        query: { project_dir: dir },
        method: 'POST',
        body: { before: current.id, after: compare.id, reviewer, comment, status, revision: data.revision },
      });
      if (!result.recorded) throw new Error('请重新核对记录。');
      setNotice({ text: '已记录本次人工复查意见。' });
      setComment('');
      notes.refresh();
    } catch (e) {
      setNotice({ text: writeError(e), error: true });
    } finally {
      setBusy(false);
    }
  }
  return (
    <Section
      title="截图批注复查"
      action={<Button label="添加截图批注" onClick={() => go('annotations')} />}
    >
      <p>
        使用同一页面、组件和视口的两张不同图片。修改后截图须属于当前设计版本，复查意见不会替代项目预览确认。
      </p>
      <LoadState {...notes} retry={notes.refresh} />
      {readOnly ? (
        <p>请先从授权链接打开控制台。</p>
      ) : current ? (
        <>
          <div className="ds-fields">
            <Select
              label="修改前"
              choices={choices(rows)}
              value={current.id}
              change={(v) => {
                setBefore(v);
                setAfter('');
                setComment('');
                setNotice(undefined);
              }}
            />
            {compare && (
              <Select
                label="修改后"
                choices={choices(candidates)}
                value={compare.id}
                change={(v) => {
                  setAfter(v);
                  setComment('');
                  setNotice(undefined);
                }}
              />
            )}
            <Capture key={current.id} dir={dir} row={current} />
            {compare ? (
              <Capture key={'after' + compare.id} dir={dir} row={compare} />
            ) : (
              <p className="ds-warning">还没有匹配的复查图，请在修改后保存相同页面和视口的截图。</p>
            )}
          </div>
          {compare && (
            <>
              <label className="ds-field">
                复查人
                <input value={reviewer} onChange={(e) => setReviewer(e.target.value)} maxLength={80} />
              </label>
              <label className="ds-field">
                复查说明
                <textarea
                  maxLength={2000}
                  placeholder="记录复测的操作、结果与遗留问题"
                  value={comment}
                  onChange={(e) => setComment(e.target.value)}
                />
              </label>
              <div className="row end">
                {['revisit', 'resolved'].map((status) => (
                  <Button
                    key={status}
                    label={status === 'resolved' ? '记录已解决' : '仍需修改'}
                    variant={status === 'resolved' ? 'primary' : 'secondary'}
                    isDisabled={!reviewer.trim() || !comment.trim() || busy}
                    onClick={() => void save(status)}
                  />
                ))}
              </div>
            </>
          )}
          <Feedback notice={notice} />
          {current.rechecks?.map((r) => (
            <p key={r.created_at}>
              {r.reviewer} · {timeLabel(r.created_at)} · {r.status === 'resolved' ? '已解决' : '仍需修改'} ·{' '}
              {r.comment} <small>复查图 {r.after}</small>
            </p>
          ))}
        </>
      ) : (
        <p>还没有带页面和版本信息的项目批注。</p>
      )}
    </Section>
  );
}
export function DesignReview(props: Props & SourceProps) {
  const { dir, data, value: s, run, readOnly } = props;
  const query = { project_dir: dir };
  const evidence = useApi<Evidence>(!readOnly && !run ? '/api/design/evidence' : undefined, query);
  const selected = useApi<RunReview>(
    !readOnly && run ? '/api/workflow/ui-review/' + encodeURIComponent(run.run_id) : undefined,
    query,
  );
  const match = matchingRun(run, selected.data);
  const reports = run
    ? match?.summary?.results
    : evidence.data?.revision === data.revision
      ? evidence.data.results
      : undefined;
  const shot =
    run &&
    match?.screenshot?.exists &&
    boundScreenshot(
      '/api/workflow/ui-review/' + encodeURIComponent(run.run_id) + '/screenshot',
      match.screenshot.url,
      run.project_dir,
    );
  const c = resolveColors(data, s);
  const checks = [
    ['按钮文字', ratio(c.primary, ink(c.primary))],
    ['背景正文', ratio(c.background, c.text)],
    ['表面正文', ratio(c.surface, c.text)],
  ] as const;
  return (
    <>
      <Section title="草稿可读性初检">
        <div className="ds-refs">
          {checks.map(([label, r]) => (
            <div key={label} className="ds-tile">
              <strong>
                {label} · {r.toFixed(2)}∶1
              </strong>
              <span className={r >= designRules.minTextContrast ? 'host-ok' : 'host-issue'}>
                {r >= designRules.minTextContrast ? <CircleCheck size={15} /> : <CircleAlert size={15} />}
                {r >= designRules.minTextContrast
                  ? '达到 ' + designRules.minTextContrast + '∶1'
                  : '需要调整'}
              </span>
            </div>
          ))}
        </div>
        <small>此处只计算当前草稿的颜色对比度。真实交互、键盘焦点和视觉效果请在运行中的项目中验证。</small>
      </Section>
      <Section
        title={run ? '所选运行 · ' + run.run_id : '当前项目的审查证据'}
        action={<Button label="查看交付与审查" onClick={() => props.go('delivery')} />}
      >
        <LoadState {...(run ? selected : evidence)} retry={run ? selected.refresh : evidence.refresh} />
        {readOnly && <p>请先授权再核对项目审查证据。</p>}
        {match?.summary?.historical && <p className="ds-warning">历史运行结果，仅供回顾。</p>}
        {Object.entries(kinds).map(([key, label]) => {
          const r = reports?.[key];
          return (
            <div className="ds-log" key={key}>
              <div className="row between">
                <strong>{label}</strong>
                <span>{r ? results[r.status] || r.status : '未取得当前证据'}</span>
              </div>
              {r && (
                <p className="muted">
                  {r.detail || r.reason} {timeLabel(r.observed_at)}
                </p>
              )}
            </div>
          );
        })}
        {shot && <img src={shot} alt="该运行绑定的截图" className="ds-capture" />}
      </Section>
      <Recheck {...props} />
    </>
  );
}
