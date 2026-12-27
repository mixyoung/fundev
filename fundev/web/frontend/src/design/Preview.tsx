import { useState, type CSSProperties } from 'react';
import {
  ArrowUpRight,
  Check,
  CircleAlert,
  FileText,
  PanelsTopLeft,
  RefreshCw,
  Search,
  X,
} from 'lucide-react';
import {
  densityLabels,
  rowSpacing,
  fontAvailable,
  ink,
  ratio,
  resolveColors,
  styles,
  swatchNames,
  type DesignData,
  type Selection,
  type Sample,
} from './model';

export function ColorsLine({ data, selection: s }: { data: DesignData; selection: Selection }) {
  const c = resolveColors(data, s);
  return (
    <div className="ds-swatch">
      {[c.primary, c.secondary, c.accent, c.background, c.surface, c.text].map((color, i) => (
        <span key={i} title={color} style={{ backgroundColor: color }} />
      ))}
    </div>
  );
}
export function Preview({
  data,
  selection: s,
  sample,
  compact = false,
}: {
  data: DesignData;
  selection: Selection;
  sample: Sample;
  compact?: boolean;
}) {
  const c = resolveColors(data, s);
  const f = data.library.typography.find((x) => x.name === s.font) || data.library.typography[0];
  const missing = [...new Set([f.heading_font, f.body_font])].filter((x) => !fontAvailable(x));
  const [focus, setFocus] = useState(0);
  const [opened, setOpen] = useState(false);
  const editorial = s.layout === 'Editorial Spread';
  const timeline = s.layout === 'Timeline';
  const canvas = s.layout === 'Canvas Studio';
  const info = {
    operate: ['工作清单', '核对变更', '本次任务', '工作环境', '同步设置', '操作记录'],
    persuade: ['产品介绍', '了解方案', '产品亮点', '团队协作', '多端同步', '客户支持'],
    read: ['阅读清单', '阅读文章', '精选内容', '使用指南', '更新说明', '实践案例'],
    experience: ['创作空间', '查看作品', '我的项目', '品牌规范', '产品图册', '界面草稿'],
  }[s.intent];
  const waiting = sample === 'loading',
    failed = sample === 'error',
    empty = sample === 'empty',
    conflict = sample === 'conflict';
  const long =
    '新设备首次接入时的配置差异与历史版本恢复说明 · ' + 'configuration-2026-desktop-workspace-preview.json';
  const rows = [sample === 'long' ? long : info[3], info[4], info[5]];
  const css = {
    '--ds-surface': c.surface,
    '--ds-edge': c.border,
    '--ds-bg': c.background,
    '--ds-text': c.text,
    '--ds-key': c.primary,
    '--ds-on': ink(c.primary),
    '--ds-accent': c.accent,
    '--ds-secondary': c.secondary,
    '--ds-pad': rowSpacing(s.density) + 'px',
    '--ds-corner': s.radius + 'px',
    '--ds-heading': '"' + f.heading_font + '",var(--font-family-heading)',
    '--ds-body': '"' + f.body_font + '",var(--font-family-body)',
  } as CSSProperties;
  const kind = s.style.toLowerCase().replaceAll(' ', '-');
  return (
    <div className="ds-preview">
      <div className="ds-preview-bar">
        <span>示例预览 · {s.screen || info[0]}</span>
        <span>{compact ? '方案对照' : '可交互样例'}</span>
      </div>
      <div
        style={css}
        className={'ds-sample ds-' + kind + (s.layout === 'Canvas Studio' ? ' is-canvas' : '')}
      >
        <div className="ds-sample-top">
          <span>
            <PanelsTopLeft size={16} />
            {data.name}
          </span>
          <span>{info[0]}</span>
        </div>
        <div className="ds-sample-body">
          <div className="ds-sample-title">
            <h3>
              {failed
                ? '读取失败'
                : empty
                  ? '暂无内容'
                  : conflict
                    ? '1 项待处理'
                    : waiting
                      ? '正在加载…'
                      : info[2]}
            </h3>
            <button
              className="ds-primary"
              disabled={waiting || empty || sample === 'disabled'}
              onClick={() => setOpen(true)}
            >
              {failed ? '重试' : conflict ? '比较版本' : info[1]}
              <ArrowUpRight size={14} />
            </button>
          </div>
          {waiting ? (
            <div role="status" className="ds-skeleton">
              <i />
              <i />
              <i />
            </div>
          ) : failed || empty ? (
            <div className="ds-placeholder">
              {failed ? <CircleAlert /> : <Search />}
              {failed ? '连接不可用，数据未更改。' : '没有符合当前条件的项目。'}
            </div>
          ) : (
            <div
              className={
                'ds-records ' +
                (editorial ? 'editorial' : canvas ? 'studio' : timeline ? 'sequence' : 'master')
              }
            >
              {rows.map((row, i) => (
                <button
                  key={i}
                  aria-pressed={focus === i}
                  onClick={() => setFocus(i)}
                  disabled={sample === 'disabled'}
                  className="ds-record"
                >
                  {timeline ? <time>09:{10 + i * 12}</time> : <FileText size={16} />}
                  <strong>{row}</strong>
                  {conflict && i === 0 ? (
                    <span>
                      <CircleAlert size={15} />
                      冲突
                    </span>
                  ) : (
                    <span>
                      <Check size={14} />
                      就绪
                    </span>
                  )}
                </button>
              ))}
              {!timeline && (
                <div className="ds-detail">
                  <small>当前选择</small>
                  <strong>{rows[focus]}</strong>
                  <span>
                    {conflict && focus === 0 ? '两个版本的内容不同，请逐项核对。' : '最后更新 · 今天 09:34'}
                  </span>
                </div>
              )}
            </div>
          )}
          {conflict && (
            <div className="ds-alert">
              <CircleAlert size={16} />
              解决冲突后才可继续，当前没有写入。
            </div>
          )}
          {opened && (
            <div className="ds-alert" role="status">
              <RefreshCw size={15} />
              这是交互演示，未连接项目数据。
              <button aria-label="关闭提示" onClick={() => setOpen(false)}>
                <X size={14} />
              </button>
            </div>
          )}
        </div>
      </div>
      <div className="ds-caption">
        <span>
          {swatchNames[
            data.library.colors.indexOf(data.library.colors.find((x) => x.name === s.palette)!)
          ] || s.palette}{' '}
          · {styles[s.style]} · {densityLabels[s.density]}
        </span>
        <span>
          按钮 {ratio(c.primary, ink(c.primary)).toFixed(2)}∶1 · 正文 {ratio(c.text, c.surface).toFixed(2)}
          ∶1
        </span>
      </div>
      {!compact && (
        <small className="muted">
          标题 {f.heading_font} · 正文 {f.body_font}。
          {missing.length
            ? '本机未检测到 ' + missing.join('、') + '，使用系统字体预览。'
            : '已使用本机字体预览。'}
        </small>
      )}
    </div>
  );
}
