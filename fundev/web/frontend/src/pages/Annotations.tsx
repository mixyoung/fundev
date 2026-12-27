import { useEffect, useState, useRef, type KeyboardEvent, type PointerEvent } from 'react';
import { Button } from '@astryxdesign/core/Button';
import { AlertDialog } from '@astryxdesign/core/AlertDialog';
import { SegmentedControl, SegmentedControlItem } from '@astryxdesign/core/SegmentedControl';
import { Selector } from '@astryxdesign/core/Selector';
import { TextArea } from '@astryxdesign/core/TextArea';
import { TextInput } from '@astryxdesign/core/TextInput';
import { api, errorText, writeError } from '../api';
import { Feedback, LoadState, type Notice, useGuardedDraft } from '../common';
import { useApi } from '../resources';
import type { DesignData } from '../design/model';
import { matchingRun, type Run } from '../workflow';
import '../Tools.css';
type ProjectProps = { projectDir: string };
import { strokeFrom, paintShape, type Tool, type Point, type Shape, type Trace } from '../annotations';
type Annotation = {
  id: string;
  run_id: string;
  surface_intent: string;
  note: string;
  image_path: string;
  created_at: string;
};
type AnnotationList = { items: Annotation[]; count: number };
type ReviewScreenshot = {
  run_id: string;
  project_dir: string;
  screenshot?: { exists: boolean; url: string; relative_path: string };
};
type Backdrop = { bitmap: ImageBitmap; path: string };
const annotationTools: Record<Tool, string> = { rect: '框选', arrow: '箭头', brush: '画笔', text: '文字' };

const annotationPath = '/api/ui-feedback/annotations';
const permittedImage = /^image\/(png|jpeg|webp|gif|bmp|avif|x-icon|vnd\.microsoft\.icon)(?:;|$)/i;

export function AnnotationsPanel({
  projectDir = '.',
  runId,
  run,
}: ProjectProps & { runId?: string; run?: Run }) {
  const annotations = useApi<AnnotationList>(annotationPath, { project_dir: projectDir });
  const review = useApi<ReviewScreenshot>(
    runId ? '/api/workflow/ui-review/' + encodeURIComponent(runId) : undefined,
    { project_dir: projectDir },
  );
  const canvas = useRef<HTMLCanvasElement>(null);
  const trace = useRef<Trace | undefined>(undefined);
  const imageRequest = useRef<AbortController | undefined>(undefined);
  const [background, setBackground] = useState<Backdrop>();
  const [shapes, setShapes] = useState<Shape[]>([]);
  const [preview, setPreview] = useState<Shape>();
  const [tool, setTool] = useState<Tool>('rect');
  const [color, setColor] = useState(() =>
    getComputedStyle(document.documentElement).getPropertyValue('--annotation-color').trim(),
  );
  const design = useApi<DesignData>('/api/design/catalog', { project_dir: projectDir });
  const [screen, setScreen] = useState<string>();
  const [component, setComponent] = useState<string>();
  const [viewport, setViewport] = useState('1440');
  const pageTitle = screen ?? design.data?.current?.selection?.screen ?? '工作台';
  const target = component ?? design.data?.current?.selection?.component ?? '';
  const [caption, setCaption] = useState('');
  const [surface, setSurface] = useState('operate');
  const [note, setNote] = useState('');
  const [notice, setNotice] = useState<Notice>();
  const [saving, setSaving] = useState(false);
  const savingRef = useRef(false);
  const filePicker = useRef<HTMLInputElement>(null);
  const [loadingImage, setLoadingImage] = useState(false);
  const [cursor, setCursor] = useState<Point>();
  const scale = background
    ? Math.min(1, 1120 / Math.max(background.bitmap.width, background.bitmap.height))
    : 1;
  const width = background ? Math.max(1, Math.round(background.bitmap.width * scale)) : 760;
  const height = background ? Math.max(1, Math.round(background.bitmap.height * scale)) : 420;
  const screenshot = matchingRun(run, review.data)?.screenshot;
  const [clear, setClear] = useState(false);
  const [saved, setSaved] = useState('');
  const signature = JSON.stringify([background?.path, shapes, note, surface, pageTitle, target, viewport]);
  const dirty = !!(background || shapes.length || note.trim() || caption.trim()) && saved !== signature;
  useGuardedDraft(dirty, saving);

  useEffect(() => () => imageRequest.current?.abort(), []);
  useEffect(() => () => background?.bitmap.close(), [background]);

  function renderCanvas(showCursor: boolean) {
    const context = canvas.current?.getContext('2d');
    if (!context) return;
    const palette = getComputedStyle(context.canvas);
    const paper = palette.getPropertyValue('--paper').trim();
    context.fillStyle = paper;
    context.fillRect(0, 0, width, height);
    if (background) context.drawImage(background.bitmap, 0, 0, width, height);
    for (const shape of shapes) paintShape(context, shape);
    if (showCursor && preview) paintShape(context, preview);
    if (showCursor && cursor) {
      context.beginPath();
      context.arc(cursor.x, cursor.y, 6, 0, 2 * Math.PI);
      context.strokeStyle = palette.getPropertyValue('--annotation-cursor-dark').trim();
      context.lineWidth = 3;
      context.stroke();
      context.strokeStyle = paper;
      context.lineWidth = 1;
      context.stroke();
    }
  }

  useEffect(() => {
    renderCanvas(true);
  });

  async function loadImage(source: (signal: AbortSignal) => Promise<Blob>, path = '') {
    if (dirty && !window.confirm('替换当前截图和未保存图形？')) return;
    imageRequest.current?.abort();
    const controller = new AbortController();
    imageRequest.current = controller;
    setLoadingImage(true);
    setNotice(undefined);
    try {
      const blob = await source(controller.signal);
      if (!permittedImage.test(blob.type)) throw new Error('请选择 PNG、JPEG、WebP 或其他受支持的位图。');
      const bitmap = await createImageBitmap(blob);
      if (controller.signal.aborted) {
        bitmap.close();
        return;
      }
      setBackground({ bitmap, path });
      setSaved('');
      setShapes([]);
      setCursor(undefined);
      cancelTrace();
    } catch (cause) {
      if (!controller.signal.aborted) setNotice({ text: errorText(cause), error: true });
    } finally {
      if (!controller.signal.aborted) setLoadingImage(false);
    }
  }

  function loadScreenshot() {
    if (!screenshot?.exists || !screenshot.url || !runId) return;
    void loadImage(async (signal) => {
      const url = new URL(screenshot.url, window.location.origin);
      const path = `/api/workflow/ui-review/${encodeURIComponent(runId)}/screenshot`;
      if (
        url.origin !== window.location.origin ||
        url.pathname !== path ||
        url.searchParams.getAll('project_dir').length !== 1 ||
        url.searchParams.get('project_dir') !== review.data?.project_dir
      )
        throw new Error('截图地址不属于当前运行。');
      const response = await fetch(url.href, { signal, redirect: 'error', cache: 'no-store' });
      if (!response.ok) throw new Error(`截图加载失败（HTTP ${response.status}）。`);
      return response.blob();
    }, screenshot.relative_path);
  }

  function cancelTrace() {
    trace.current = undefined;
    setPreview(undefined);
  }

  function start(point: Point) {
    if (shapes.length >= 50) {
      setNotice({ text: '每条批注最多包含 50 个图形。', error: true });
      return;
    }
    if (tool === 'text') {
      const text = (caption || note || '批注').trim().slice(0, 2000);
      if (text) setShapes((current) => [...current, { tool: 'text', color, ...point, text }]);
      return;
    }
    trace.current = { start: point, tool, color, points: [point] };
  }

  function move(point: Point) {
    const active = trace.current;
    if (!active) return;
    if (active.tool === 'brush' && active.points.length < 1999) active.points.push(point);
    setPreview(strokeFrom(active, point));
  }

  function finish(point: Point) {
    const active = trace.current;
    if (!active) return;
    if (active.points.length > 1 || active.start.x !== point.x || active.start.y !== point.y) {
      setShapes((current) => [...current, strokeFrom(active, point)]);
    }
    cancelTrace();
  }

  function contain(point: Point) {
    return {
      x: Math.round(Math.max(0, Math.min(width, point.x))),
      y: Math.round(Math.max(0, Math.min(height, point.y))),
    };
  }

  function pointerPoint(event: PointerEvent<HTMLCanvasElement>) {
    const rectangle = event.currentTarget.getBoundingClientRect();
    return contain({
      x: ((event.clientX - rectangle.left) * width) / rectangle.width,
      y: ((event.clientY - rectangle.top) * height) / rectangle.height,
    });
  }

  function keyboard(event: KeyboardEvent<HTMLCanvasElement>) {
    if (loadingImage || saving) return;
    const position = cursor ?? { x: Math.round(width / 2), y: Math.round(height / 2) };
    if (event.key === 'Escape') {
      cancelTrace();
      return;
    }
    if (event.key === 'Enter' || event.key === ' ') {
      event.preventDefault();
      if (event.repeat) return;
      setCursor(position);
      if (trace.current) finish(position);
      else start(position);
      return;
    }
    const direction = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[
      event.key
    ];
    if (!direction) return;
    event.preventDefault();
    const step = event.shiftKey ? 20 : 4;
    const next = contain({ x: position.x + direction[0] * step, y: position.y + direction[1] * step });
    setCursor(next);
    move(next);
  }

  async function save() {
    if (savingRef.current || (runId && !run)) return;
    savingRef.current = true;
    setSaving(true);
    setNotice(undefined);
    try {
      renderCanvas(false);
      const image = canvas.current?.toDataURL('image/png') ?? '';
      renderCanvas(true);
      const response = await api<AnnotationList & { saved: boolean; annotation: Annotation }>(
        annotationPath,
        {
          method: 'POST',
          query: { project_dir: projectDir },
          body: {
            run_id: runId ?? '',
            screen: pageTitle,
            component: target,
            viewport,
            design_revision: design.data?.revision || '',
            page_url: background?.path ?? '',
            surface_intent: surface,
            note: note.trim(),
            image_data_url: image,
            shapes,
          },
        },
      );
      if (!response.saved || !response.annotation?.id) throw new Error('未取得保存回执。');
      setSaved(JSON.stringify([background?.path, shapes, '', surface, pageTitle, target, viewport]));
      annotations.setData(response);
      if (annotations.error) annotations.refresh();
      setNote('');
      setNotice({ text: '已保存截图批注。' });
    } catch (cause) {
      setNotice({ text: writeError(cause), error: true });
    } finally {
      savingRef.current = false;
      setSaving(false);
    }
  }

  return (
    <section className="panel">
      <header className="panel-header">
        <h2>标出需要修改的位置</h2>
        <code>{runId || '保存到当前项目'}</code>
        <Button label="刷新批注" isDisabled={annotations.loading || saving} onClick={annotations.refresh} />
      </header>
      <div className="panel-body stack">
        <p>
          上传截图，用框或箭头标出问题，在下方写明期望效果，再保存批注。例如“把暂缓原因改成横向整行显示”。
        </p>
        <p className="muted">
          截图和说明保存在项目的 <code>.fundev/ui-feedback/</code>{' '}
          中。可让开发工具按批注修改，保存本身不会改代码或确认预览。
        </p>
        <LoadState {...design} retry={design.refresh} />
        <div className="fields three">
          <TextInput
            label="页面名称"
            value={pageTitle}
            isDisabled={saving}
            onChange={(v) => setScreen(v.slice(0, 60))}
          />
          <TextInput
            label="关联组件"
            placeholder="例如 SyncDialog"
            value={target}
            isDisabled={saving}
            onChange={(v) => setComponent(v.slice(0, 240))}
          />
          <TextInput
            label="复查视口宽度（CSS 像素）"
            value={viewport}
            isDisabled={saving}
            onChange={(v) => setViewport(v.slice(0, 50))}
          />
        </div>
        <p className="muted">
          修改后用相同的页面、组件和视口保存第二张图，在「UI 设计审查」中并排复查。视口为手动记录。
        </p>
        <Feedback notice={notice} />
        <div className="row">
          {screenshot?.exists && (
            <Button label="载入当前运行截图" isDisabled={loadingImage || saving} onClick={loadScreenshot} />
          )}
          <Button
            label="上传截图"
            onClick={() => filePicker.current?.click()}
            isDisabled={loadingImage || saving}
          />

          <input
            type="file"
            hidden
            ref={filePicker}
            aria-label="选择截图文件"
            accept="image/*"
            disabled={loadingImage || saving}
            onChange={(event) => {
              const file = event.currentTarget.files?.[0];
              if (file) void loadImage(async () => file);
              event.currentTarget.value = '';
            }}
          />
        </div>
        {review.error && <LoadState error={review.error} retry={review.refresh} />}
        {loadingImage && (
          <p className="muted" role="status">
            正在载入截图…
          </p>
        )}
        <div className="row" aria-label="批注工具" role="group">
          <SegmentedControl
            label="批注工具"
            value={tool}
            isDisabled={saving}
            onChange={(v) => {
              cancelTrace();
              setTool(v as Tool);
            }}
          >
            {(Object.keys(annotationTools) as Tool[]).map((kind) => (
              <SegmentedControlItem key={kind} value={kind} label={annotationTools[kind]} />
            ))}
          </SegmentedControl>
          <label className="tool-check">
            批注颜色
            <input
              type="color"
              value={color}
              disabled={saving}
              onChange={(event) => setColor(event.target.value)}
            />
          </label>
          <Button
            label="撤销"
            isDisabled={!shapes.length || saving}
            onClick={() => {
              cancelTrace();
              setShapes((current) => current.slice(0, -1));
            }}
          />
          <Button
            label="清空"
            isDisabled={(!background && !shapes.length) || saving || loadingImage}
            onClick={() => setClear(true)}
          />
          {clear && (
            <AlertDialog
              title="清空画布？"
              description="将移除当前截图和未保存的图形。"
              isOpen
              onOpenChange={setClear}
              actionLabel="清空画布"
              actionVariant="destructive"
              onAction={() => {
                cancelTrace();
                setShapes([]);
                setBackground(undefined);
                setClear(false);
              }}
            />
          )}
        </div>
        {tool === 'text' && (
          <TextInput
            label="批注文字"
            value={caption}
            isDisabled={saving}
            onChange={(v) => setCaption(v.slice(0, 2000))}
          />
        )}
        <p className="muted" id="annotation-key-controls">
          用方向键定位，按回车开始或完成标记，按 Esc 取消。
        </p>
        <div className="tool-canvas-shell annotation-surface">
          {!background && !shapes.length && !loadingImage && (
            <div className="canvas-guide">上传截图开始标记，也可以直接在画布上绘制</div>
          )}
          <canvas
            ref={canvas}
            className="tool-canvas"
            width={width}
            height={height}
            tabIndex={0}
            aria-label="截图批注画布"
            aria-describedby="annotation-key-controls"
            onPointerDown={(event) => {
              if (event.button !== 0 || !event.isPrimary || saving || loadingImage) return;
              setCursor(undefined);
              start(pointerPoint(event));
              if (trace.current) event.currentTarget.setPointerCapture(event.pointerId);
            }}
            onPointerMove={(event) => {
              if (event.currentTarget.hasPointerCapture(event.pointerId)) move(pointerPoint(event));
            }}
            onPointerUp={(event) => {
              if (event.currentTarget.hasPointerCapture(event.pointerId)) finish(pointerPoint(event));
            }}
            onPointerCancel={cancelTrace}
            onKeyDown={keyboard}
            onBlur={() => {
              setCursor(undefined);
              if (cursor) cancelTrace();
            }}
          />
        </div>
        <div className="fields">
          <Selector
            label="界面用途"
            value={surface}
            isDisabled={saving}
            onChange={setSurface}
            options={[
              { value: 'operate', label: '工作台 / 后台' },
              { value: 'persuade', label: '落地页 / 营销' },
              { value: 'read', label: '文档 / 阅读' },
              { value: 'experience', label: '画布 / 交互体验' },
            ]}
          />
          <TextArea
            label="批注说明"
            htmlMaxLength={4000}
            rows={2}
            value={note}
            isDisabled={saving}
            onChange={setNote}
          />
        </div>
        <div className="actions">
          <Button
            variant="primary"
            label="保存批注"
            isLoading={saving}
            isDisabled={
              saving ||
              loadingImage ||
              !design.data ||
              !!design.error ||
              !pageTitle.trim() ||
              !viewport.trim() ||
              annotations.loading ||
              !!annotations.error ||
              (!!runId && !run) ||
              (!background && !shapes.length && !note.trim())
            }
            onClick={() => void save()}
          />
        </div>
        <div className="tool-entry stack">
          <h3>已保存批注{annotations.data ? `（${annotations.data.count}）` : ''}</h3>
          {annotations.loading && (
            <p className="muted" role="status">
              正在读取批注…
            </p>
          )}
          {annotations.error && <LoadState error={annotations.error} retry={annotations.refresh} />}
          {!annotations.loading && !annotations.error && annotations.data?.items.length === 0 && (
            <p className="empty">当前项目暂无已保存批注。</p>
          )}
          {!!annotations.data?.items.length && (
            <ul className="tool-list">
              {annotations.data.items.map((item) => (
                <li key={item.id}>
                  <strong>{item.note || '矢量批注'}</strong> · {item.surface_intent}
                  {item.run_id && ` · ${item.run_id}`}
                  <div className="muted">
                    <code>{item.image_path}</code>
                  </div>
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>
    </section>
  );
}
