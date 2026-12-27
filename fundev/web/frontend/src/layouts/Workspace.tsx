import { loadView } from './loadView';
import { useCallback, useEffect, useState } from 'react';
import { AppShell } from '@astryxdesign/core/AppShell';
import { TopNav } from '@astryxdesign/core/TopNav';
import { Layout } from '@astryxdesign/core/Layout';
import { SideNav, SideNavItem, SideNavSection } from '@astryxdesign/core/SideNav';
import { Button } from '@astryxdesign/core/Button';
import { IconButton } from '@astryxdesign/core/IconButton';
import { TextInput } from '@astryxdesign/core/TextInput';
import { StatusDot } from '@astryxdesign/core/StatusDot';

import {
  ChevronDown,
  Folder,
  History,
  Monitor,
  Moon,
  RefreshCw,
  Settings,
  Sun,
  Workflow,
} from 'lucide-react';
import { useApi } from '../resources';
import { pairingError } from '../api';

import type { Mode } from '../main';
import { Boundary } from '../components/Boundary';
import { navigation, pages, type Page } from './navigation';
import { type Artifact, type Run, type Stage, timeLabel } from '../workflow';
import { Modal, LoadState, Pill, mayLeave, Feedback } from '../common';
import { type Gate, gateSettings } from '../gates';
const GateReview = loadView(() => import('../Review'));
import { Overview } from '../pages/Overview';

import type { Drafts } from '../design/model';
const Design = loadView(() => import('../design/Design'));
const Documents = loadView(() => import('../pages/Documents'));
const HistoryPage = loadView(() => import('../pages/History'));
const Reader = loadView(() => import('../pages/Reader'));
const RunControl = loadView(async () => ({ default: (await import('../RunControl')).RunControl }));
const Evidence = loadView(async () => ({ default: (await import('../Evidence')).Evidence }));
const Experts = loadView(() => import('../pages/Experts'));
const Setup = loadView(() => import('../pages/Settings'));
const Hosts = loadView(async () => ({ default: (await import('../Tools')).HostsPanel }));
const Parking = loadView(() => import('../pages/Parking'));
const Annotations = loadView(async () => ({
  default: (await import('../pages/Annotations')).AnnotationsPanel,
}));
type Overlay =
  'project' | 'preferences' | 'health' | 'key' | { gate: Gate } | { stage: Stage } | { item: Artifact };
type Preferences = { mode: Mode; setMode: (mode: Mode) => void };
const SettingsPanel = loadView(() => import('./Preferences'));
const ApiKey = loadView(async () => ({ default: (await import('./Preferences')).ApiKey }));

function storedProject() {
  try {
    return sessionStorage.getItem('fundevProjectDir') || '.';
  } catch {
    return '.';
  }
}

export function Workspace(prefs: Preferences) {
  const [dir, setDir] = useState(storedProject);
  return (
    <Project
      key={dir}
      {...prefs}
      dir={dir}
      onProject={(value) => {
        try {
          sessionStorage.setItem('fundevProjectDir', value);
        } catch {
          /* session only */
        }
        setDir(value);
      }}
    />
  );
}

function Project({
  dir,
  onProject,
  mode,
  setMode,
}: Preferences & { dir: string; onProject: (dir: string) => void }) {
  const [page, setPage] = useState<Page>('overview');
  const [designDrafts, setDesignDrafts] = useState<Drafts>();
  const [menu, setMenu] = useState(false);
  const [collapsed, setCollapsed] = useState(() => {
    try {
      const stored = sessionStorage.getItem('fundevCollapsed');
      if (stored) return stored === '1';
    } catch {
      /* default */
    }
    return innerWidth < 1280;
  });

  const [dialog, setDialog] = useState<Overlay>();
  const [draft, setDraft] = useState(dir);
  const [selected, setSelected] = useState<string>();
  const [limit, setLimit] = useState(20);
  const [revision, refresh] = useState(0);
  const [notice, setNotice] = useState('');
  const [copyError, setCopyError] = useState(false);
  const query = { project_dir: dir };
  const health = useApi<{ status: string; version: string; authorized?: boolean; auth_mode?: string }>(
    '/api/health',
    undefined,
    30000,
  );
  const config = useApi<{ name: string }>('/api/config', query, 0, revision);
  const list = useApi<{ runs: Run[] }>(
    '/api/workflow/runs',
    { ...query, limit, compact: true },
    0,
    revision,
  );
  const runs = list.data?.runs;
  const runId =
    selected ?? runs?.find((r) => ['running', 'queued', 'cancelling'].includes(r.status))?.run_id;
  const run = useApi<Run>(
    runId ? '/api/workflow/status/' + encodeURIComponent(runId) : undefined,
    query,
    6000,
    revision,
  );
  const listed = runs?.find((item) => item.run_id === runId);
  const mismatched =
    !!run.data &&
    (run.data.run_id !== runId || (!!listed?.project_dir && listed.project_dir !== run.data.project_dir));
  const data = !mismatched && !run.error ? run.data : undefined;
  const project =
    config.data?.name || (dir === '.' ? '当前项目' : dir.split(/[\\/]/).filter(Boolean).at(-1)) || dir;
  const connected = health.data?.status === 'healthy' && !health.error;
  const state = health.error
    ? health.error.includes('超时')
      ? '响应超时'
      : '连接失败'
    : connected
      ? '已连接'
      : health.loading
        ? '连接中'
        : '未知';
  const readOnly = connected && health.data?.authorized === false;
  const authHint =
    pairingError ||
    (health.data?.auth_mode === 'local'
      ? '当前为只读。需要保存、审阅文件或启动新运行时，请打开终端中的一次性授权链接。'
      : health.data?.auth_mode === 'key'
        ? '当前为只读。请在设置中填写与启动服务时相同的 API 密钥。'
        : '当前为只读。请在本机交互终端运行 fundev web，或在启动前设置 FUNDEV_API_KEY。');
  const close = useCallback(() => setDialog(undefined), []);
  const update = useCallback(() => refresh((n) => n + 1), []);
  const gate = (value: Gate) => setDialog({ gate: value });
  const read = (item: Artifact) => setDialog({ item });
  const themeIcon = mode === 'system' ? <Monitor /> : mode === 'light' ? <Sun /> : <Moon />;
  useEffect(() => {
    if (!notice) return;
    const id = setTimeout(() => setNotice(''), 3200);
    return () => clearTimeout(id);
  }, [notice]);
  useEffect(() => {
    const key = () => setDialog('key');
    window.addEventListener('fundev-open-key', key);
    return () => window.removeEventListener('fundev-open-key', key);
  }, []);
  function go(next: Page, force = false) {
    if (!force && next !== page && !mayLeave()) return;
    close();
    setMenu(false);
    setPage(next);
    requestAnimationFrame(() => {
      const target = document.getElementById('main');
      target?.focus({ preventScroll: true });
      target?.scrollIntoView({ block: 'start' });
    });
  }
  function select(id: string) {
    if (!mayLeave()) return;
    setSelected(id);
    go('overview', true);
  }
  const sidebar = (
    <SideNav
      aria-label="工作区导航"
      className="fd-nav"
      collapsible={{
        isCollapsed: collapsed,
        onCollapsedChange: (next) => {
          setCollapsed(next);
          try {
            sessionStorage.setItem('fundevCollapsed', next ? '1' : '0');
          } catch {
            /* session only */
          }
        },
      }}
    >
      {navigation.map(([title, items]) => (
        <SideNavSection key={title} title={title}>
          {items.map(([id, label, Icon]) => (
            <SideNavItem
              key={id}
              icon={<Icon size={18} />}
              label={label}
              isSelected={page === id}
              aria-current={page === id ? 'page' : undefined}
              onClick={() => go(id)}
            />
          ))}
        </SideNavSection>
      ))}
    </SideNav>
  );
  const runPick = (
    <button
      className="scope run-pick"
      aria-label={
        runId && runId.length > 17
          ? '运行历史 · ' + runId.slice(0, 7) + '…' + runId.slice(-7) + ' · ' + runId
          : runId
            ? '运行历史 · ' + runId
            : '查看运行历史'
      }
      onClick={() => go('history')}
      title={runId || '运行历史'}
    >
      <Workflow size={16} />
      <code>
        {runId && runId.length > 17 ? runId.slice(0, 7) + '…' + runId.slice(-7) : runId || '运行历史'}
      </code>
      <ChevronDown size={14} />
    </button>
  );
  const service = (
    <button className="scope service" aria-label={'本机服务' + state} onClick={() => setDialog('health')}>
      <StatusDot
        label={'本机服务' + state}
        variant={connected ? 'success' : health.error ? 'error' : 'neutral'}
      />
      <span>
        本机服务{state}
        {readOnly ? ' · 只读' : ''}
      </span>
    </button>
  );
  const top = (
    <TopNav
      label="控制台"
      heading={
        <div className="top-left">
          <picture className="brand">
            <source media="(max-width:767px)" srcSet="./fundev-icon.svg" />
            <img src="./fundev-lockup.png" alt="Fundev" />
          </picture>
          <button
            className="scope project-pick"
            title={dir}
            aria-label={'切换项目 · ' + project}
            onClick={() => {
              setMenu(false);
              setDraft(dir);
              setDialog('project');
            }}
          >
            <Folder size={17} />
            <strong>{project}</strong>
            <ChevronDown size={14} />
          </button>
          <div className="desktop-only">{runPick}</div>
        </div>
      }
      endContent={
        <div className="top-right">
          <div className="desktop-only">{service}</div>
          <IconButton
            variant="ghost"
            label="主题模式"
            icon={themeIcon}
            onClick={() => setDialog('preferences')}
          />
          <IconButton
            variant="ghost"
            label="设置"
            icon={<Settings />}
            onClick={() => setDialog('preferences')}
          />
        </div>
      }
    />
  );
  const runningElsewhere = runs?.find(
    (r) => r.run_id !== runId && ['running', 'queued', 'cancelling'].includes(r.status),
  );
  return (
    <AppShell
      variant="section"
      sideNav={sidebar}
      topNav={top}
      mobileNav={{ breakpoint: 'lg', isOpen: menu, onOpenChange: setMenu }}
    >
      <Layout
        height="auto"
        padding={0}
        content={
          <div className="workspace" id="main" tabIndex={-1}>
            <div className="mobile-context">
              {runPick}
              {service}
            </div>
            <header className="page-head">
              <h1>{pages.find(([id]) => id === page)?.[1]}</h1>
              <div className="row">
                {page === 'overview' && (
                  <Button
                    variant="secondary"
                    label="运行历史"
                    icon={<History size={16} />}
                    onClick={() => go('history')}
                  />
                )}
                <IconButton
                  label="刷新当前数据"
                  variant="secondary"
                  icon={<RefreshCw size={16} />}
                  onClick={() => {
                    update();
                    window.dispatchEvent(new Event('fundev-refresh'));
                  }}
                />
              </div>
            </header>
            {health.error && (
              <LoadState
                error={health.error}
                retry={() => window.dispatchEvent(new Event('fundev-refresh'))}
              />
            )}
            {readOnly && (
              <div className="auth-hint row between">
                <span>{authHint}</span>
                <Button size="sm" label="授权说明" onClick={() => setDialog('key')} />
              </div>
            )}
            {selected && page === 'overview' && (
              <div className="row between">
                <span>正在查看所选运行</span>
                <Button label="返回当前项目" onClick={() => setSelected(undefined)} />
              </div>
            )}
            {mismatched && <LoadState error="当前记录与所选运行不匹配，请重新选择。" retry={update} />}
            {notice && <Feedback notice={{ text: notice, error: copyError }} />}
            {['overview', 'history', 'execute', 'delivery'].includes(page) && list.error && (
              <LoadState error={list.error} retry={list.refresh} />
            )}
            {run.error && ['overview', 'execute', 'delivery', 'annotations'].includes(page) && (
              <LoadState error={run.error + ' · 请核对所选运行。'} retry={run.refresh} />
            )}
            <Boundary key={page}>
              {['design', 'inspiration', 'palette', 'components', 'compare', 'uiReview'].includes(page) && (
                <Design
                  dir={dir}
                  page={page}
                  go={go}
                  readOnly={readOnly}
                  run={data}
                  refresh={update}
                  drafts={designDrafts}
                  setDrafts={setDesignDrafts}
                />
              )}
              {page === 'overview' && (
                <Overview
                  dir={dir}
                  run={data}
                  runs={runs}
                  checked={run.checked}
                  loading={list.loading || run.loading}
                  failed={!!(list.error || run.error || mismatched)}
                  configError={config.error}
                  go={go}
                  openGate={gate}
                  openStage={(stage) => setDialog({ stage })}
                  read={read}
                  revision={revision}
                  select={select}
                />
              )}
              {page === 'documents' && (
                <Documents
                  projectDir={dir}
                  revision={revision}
                  read={read}
                  review={() => gate('docs')}
                  readOnly={readOnly}
                />
              )}
              {page === 'history' && (
                <HistoryPage
                  runs={runs}
                  active={runId}
                  onSelect={select}
                  error={list.error}
                  overview={() => go('overview')}
                  execute={() => go('execute')}
                  project={project}
                  limit={limit}
                  setLimit={setLimit}
                  loading={list.loading}
                />
              )}
              {page === 'settings' && (
                <Setup
                  projectDir={dir}
                  readOnly={readOnly}
                  onProjectChanged={update}
                  openDesign={() => go('design')}
                />
              )}
              {page === 'hosts' && <Hosts projectDir={dir} readOnly={readOnly} />}
              {page === 'experts' && <Experts />}
              {page === 'parking' && <Parking projectDir={dir} />}
              {page === 'execute' && (
                <RunControl
                  overview={() => go('overview')}
                  blocked={
                    list.loading || run.loading
                      ? '正在核对运行状态'
                      : (readOnly ? '获得本机授权后可以启动新运行。' : undefined) ||
                        list.error ||
                        run.error ||
                        (mismatched ? '无法确认运行目标' : undefined) ||
                        (runningElsewhere ? '其他运行仍在进行 · ' + runningElsewhere.run_id : undefined)
                  }
                  projectDir={dir}
                  run={run.error ? undefined : data}
                  onStarted={(id) => {
                    setSelected(id);
                    update();
                  }}
                  onChanged={update}
                />
              )}
              {page === 'delivery' && (
                <Evidence
                  readOnly={readOnly}
                  key={runId}
                  projectDir={dir}
                  run={run.error ? undefined : data}
                  onDocument={read}
                  onGate={gate}
                />
              )}
              {page === 'annotations' && (
                <Annotations
                  key={runId}
                  projectDir={dir}
                  runId={runId}
                  run={run.error ? undefined : data}
                />
              )}
            </Boundary>
          </div>
        }
      />
      {dialog === 'project' && (
        <Modal title="切换项目" onClose={close} dirty={draft !== dir}>
          <p>当前项目 · {project}</p>
          <code>{dir === '.' ? '服务启动目录' : dir}</code>
          <TextInput
            label="项目目录"
            value={draft}
            onChange={setDraft}
            description="输入本机服务可访问的目录，使用 . 返回服务启动目录。"
          />
          <div className="row end">
            <Button label="取消" onClick={close} />
            <Button
              label="切换项目"
              variant="primary"
              onClick={() => {
                if (!mayLeave()) return;
                onProject(draft.trim() || '.');
                go('overview', true);
              }}
            />
          </div>
        </Modal>
      )}
      {dialog === 'health' && (
        <Modal title="本机服务" onClose={close}>
          <strong>
            {state} · {health.data?.version && 'Fundev ' + health.data.version}
          </strong>
          <p>
            上次核对 · {health.checked ? timeLabel(new Date(health.checked).toISOString()) : '尚未核对'}
          </p>
          {connected && <p>{readOnly ? authHint : '当前浏览器已授权，可提交需要权限的操作。'}</p>}
          <LoadState error={health.error} />
          <Button label="重新检查" onClick={health.refresh} />
        </Modal>
      )}
      {dialog === 'key' && <ApiKey close={close} />}
      {dialog === 'preferences' && (
        <SettingsPanel
          mode={mode}
          setMode={setMode}
          close={close}
          go={go}
          runId={runId}
          openKey={() => setDialog('key')}
          setNotice={setNotice}
          setCopyError={setCopyError}
        />
      )}
      {typeof dialog === 'object' && 'gate' in dialog && (
        <GateReview
          key={dialog.gate}
          gate={dialog.gate}
          readOnly={readOnly}
          projectDir={dir}
          project={project}
          runId={page === 'documents' ? undefined : runId}
          onSaved={update}
          onClose={close}
        />
      )}
      {typeof dialog === 'object' && 'stage' in dialog && (
        <Modal title={dialog.stage.name} onClose={close}>
          <div className="row">
            <Pill status={dialog.stage.status} />
            <code>{runId}</code>
          </div>
          <p>{dialog.stage.description}</p>
          {dialog.stage.guidance && <p>{dialog.stage.guidance}</p>}
          {dialog.stage.evidence && <p className="muted">{dialog.stage.evidence}</p>}
          {dialog.stage.files?.map((file) => (
            <code key={file}>{file}</code>
          ))}
          {['docs', 'docs_confirm'].includes(dialog.stage.canonical_id || dialog.stage.id) && (
            <Button label="查看文档列表" onClick={() => go('documents')} />
          )}
          {Object.entries({
            docs_confirm: 'docs',
            preview_confirm: 'preview',
            baseline: 'baseline',
          } as const).map(
            ([id, key]) =>
              id === (dialog.stage.canonical_id || dialog.stage.id) &&
              dialog.stage.status !== 'not_applicable' && (
                <Button key={id} label={'查看' + gateSettings[key][1]} onClick={() => gate(key)} />
              ),
          )}
        </Modal>
      )}
      {typeof dialog === 'object' && 'item' in dialog && (
        <Modal title={dialog.item.name} wide onClose={close}>
          <Boundary>
            <Reader item={dialog.item} projectDir={dir} runId={page === 'documents' ? undefined : runId} />
          </Boundary>
        </Modal>
      )}
    </AppShell>
  );
}
