import {
  ArrowRight, Check, ChevronRight, ClipboardList, Download, FileText, Folder,
  History, KeyRound, LayoutDashboard, Menu, Play, RefreshCw, ScanLine, Settings,
  ShieldCheck, Terminal, Users,
} from 'lucide-react';
import { type FormEvent, useRef, useState } from 'react';
import { createRoot } from 'react-dom/client';
import { getApiKey } from './api';
import { Evidence, Experts } from './Evidence';
import { DocumentReview, type Gate, GateReview, gateSettings, LoadState, Modal } from './Review';
import { RunControl, RunHistory } from './RunControl';
import { AnnotationsPanel, HostsPanel, ParkingPanel, SetupPanel } from './Tools';
import { useApi } from './resources';
import {
  type Artifact, type HostWorkflow, type Run, type Stage, coreDocuments, pendingGate, phases, stageGroups, statusLabel, timeLabel,
} from './workflow';
import './style.css';

const navigation = [
  ['overview', '工作流概览', LayoutDashboard], ['history', '运行历史', History], ['documents', '待审文档', FileText],
  ['settings', '项目配置', Settings], ['hosts', '宿主生态', Terminal], ['execute', '执行工作流', Play],
  ['experts', '专家团队', Users], ['delivery', '交付与审查', Download],
  ['parking', '未决事项', ClipboardList], ['annotations', '截图批注', ScanLine],
] as const;
type Page = Exclude<typeof navigation[number][0], 'documents'>;
type RunDialog = { gate: Gate } | { item: Artifact } | { stage: Stage };

function Pill({ status }: { status: string }) {
  return <span className={`pill pill-${status}`}><span aria-hidden="true" />{statusLabel[status] ?? status}</span>;
}

function titleFor(page: Page) {
  return navigation.find(([key]) => key === page)?.[1];
}

function Overview({ run, scope, host, busy, unavailable, onPage, onDialog, onDocuments }: {
  run?: Run; scope: string; host?: HostWorkflow; busy: boolean; unavailable: boolean;
  onPage: (page: Page) => void; onDialog: (value: RunDialog) => void; onDocuments: () => void;
}) {
  const summary = run?.pipeline_summary;
  const runId = run?.run_id;
  const archive = useApi<{ items: Artifact[] }>(
    runId ? `/api/workflow/artifacts/${encodeURIComponent(runId)}` : undefined, { project_dir: scope }, 12000,
  );
  const stages = new Map(summary?.stages.map((stage) => [stage.canonical_id || stage.id, stage]));
  const docs = coreDocuments(summary?.docs_gate?.artifact_binding, archive.data?.items);
  const docCount = docs.filter((doc) => doc.artifact).length;
  const gate = pendingGate(summary);
  const checkpoint = summary?.workflow_status || host?.blocking_gate;
  const waiting = Boolean(checkpoint?.startsWith('waiting_'));
  const stageName = summary?.current_stage_name || host?.current_stage_name;
  const blocker = summary?.blocker || host?.blocking_reason;
  const command = summary?.recommended_command || host?.recommended_workflow_command;
  const complete = phases.filter(([id]) => stages.get(id)?.status === 'completed').length;
  const notApplicable = phases.filter(([id]) => stages.get(id)?.status === 'not_applicable').length;
  const heading = gate === 'docs' ? '待文档确认' : gate === 'preview' ? '待预览确认'
    : (waiting && checkpoint && statusLabel[checkpoint]) || stageName ||
      (unavailable ? '无法读取当前状态' : busy ? '正在读取当前状态' : '暂无运行');
  const activity = [
    { label: '预览确认记录', state: summary?.preview_confirmation?.status, at: summary?.preview_confirmation?.updated_at },
    { label: '三文档确认记录', state: summary?.docs_confirmation?.status, at: summary?.docs_confirmation?.updated_at },
    { label: '运行结束', state: run?.status, at: run?.finished_at },
    { label: '运行开始', state: undefined, at: run?.started_at },
    { label: '创建运行', state: undefined, at: run?.created_at },
  ].filter((event) => event.at).sort((a, b) => Date.parse(b.at!) - Date.parse(a.at!));

  return <>
    <section className="next-card" aria-labelledby="next-title">
      <div className="next-copy">
        <div className="next-caption"><span className="next-icon"><ShieldCheck aria-hidden="true" /></span>
          <strong>当前待办</strong>{runId && <code>{runId}</code>}{waiting && <Pill status="waiting" />}</div>
        <h2 id="next-title">{heading}</h2>
        {stageName && heading !== stageName && <p className="current-stage">当前阶段 · {stageName}</p>}
        <p>{blocker || command || (unavailable ? '请重试上方的请求。' : busy ? '正在向本机服务查询。'
          : run?.message || '打开运行历史，或在已初始化的项目中执行工作流。')}</p>
        {blocker && command && <p className="next-instruction">{command}</p>}
        <div className="actions">
          {gate === 'docs' && <>
            <button type="button" className="button button-primary" onClick={onDocuments}>查看三份文档 <ArrowRight /></button>
            <button type="button" className="button" onClick={() => onDialog({ gate })}>查看文档确认</button>
          </>}
          {gate === 'preview' && <button type="button" className="button button-primary"
            onClick={() => onDialog({ gate })}>查看预览确认 <ArrowRight /></button>}
          {!run && !busy && !unavailable && <button type="button" className="button button-primary" onClick={() => onPage('execute')}>
            前往工作流 <ArrowRight /></button>}
          {run && !gate && <button type="button" className="button" onClick={() => onPage('execute')}>运行详情 <ArrowRight /></button>}
        </div>
      </div>
      <div className="next-meter">
        <div className="meter-line"><strong>流水线进度</strong><code>{summary ? String(complete).padStart(2, '0') : '—'} / 09</code></div>
        <div className="meter-bars" aria-hidden="true">{phases.map(([id]) =>
          <span key={id} data-status={stages.get(id)?.status} />)}
        </div>
        <p>{summary ? `已完成 ${complete} 个阶段${notApplicable ? ` · ${notApplicable} 个不适用` : ''}` : '暂无阶段状态'}</p>
      </div>
    </section>
    <div className="overview-grid">
      <section className="panel" aria-labelledby="pipeline-title">
        <header className="panel-header"><div><h2 id="pipeline-title">流水线</h2><p>从需求研究到交付</p></div>
          <span className="stage-count">09</span></header>
        <div className="stage-list">
          {stages.has('baseline') && <p className="baseline">基线 · {statusLabel[stages.get('baseline')!.status]}</p>}
          {stageGroups.map((group) => <div key={group.name}>
            <h3 className="phase-group">{group.name}</h3>
            {group.stages.map(([id, name]) => {
              const stage = stages.get(id);
              const isCurrent = id === (summary?.current_stage_canonical_id || host?.current_stage_canonical_id);
              const status = stage?.status ?? (host && isCurrent && waiting ? 'waiting' : 'unknown');
              const inner = <><span className="step-num" data-status={status}>
                {status === 'completed' ? <Check aria-hidden="true" /> : String(phases.findIndex(([key]) => key === id) + 1).padStart(2, '0')}
              </span><strong>{name}</strong><Pill status={status} />{stage && <ChevronRight aria-hidden="true" />}</>;
              return stage ? <button type="button" key={id} className="stage-row" aria-current={isCurrent ? 'step' : undefined}
                onClick={() => onDialog({ stage })}>{inner}</button>
                : <div key={id} className="stage-row" aria-current={isCurrent ? 'step' : undefined}>{inner}</div>;
            })}
          </div>)}
        </div>
      </section>
      <div className="right-column">
        <section className="panel" id="documents" tabIndex={-1} aria-labelledby="documents-title">
          <header className="panel-header"><div><h2 id="documents-title">待审文档</h2>
            <p>{run ? '项目当前绑定的核心文档' : '选择运行后查看三份核心文档'}</p></div>
            {gate === 'docs' && docCount > 0 && <span className="pill pill-waiting">{docCount} 份待审</span>}
          </header>
          <LoadState {...archive} retry={archive.refresh} />
          {run && archive.data && <ul className="document-list">{docs.map(({ id, title, artifact }) => <li key={id}>
            {artifact ? <button type="button" className="document-row" onClick={() => onDialog({ item: artifact })}>
              <span className="file-icon"><FileText aria-hidden="true" /></span>
              <span><strong>{title}</strong><small>{artifact.name}</small></span>
              <ChevronRight aria-hidden="true" />
            </button> : <div className="document-row"><span className="file-icon"><FileText aria-hidden="true" /></span>
              <span><strong>{title}</strong><small>暂无已绑定文档</small></span></div>}
          </li>)}</ul>}
          {run && <div className="panel-footer"><button type="button" className="text-button"
            onClick={() => onDialog({ gate: 'docs' })}>三文档确认状态 <ArrowRight /></button></div>}
        </section>
        <section className="panel" aria-labelledby="activity-title">
          <header className="panel-header"><div><h2 id="activity-title">最近活动</h2>
            {run && <p>当前运行及项目确认记录</p>}</div><History aria-hidden="true" /></header>
          {activity.length ? <ul className="activity-list">{activity.map(({ label, at, state }) => <li key={label}>
            <span className="activity-dot" data-status={state} aria-hidden="true" />
            <div>{label}{state && <small>{statusLabel[state] ?? state}</small>}</div>
            <time dateTime={at}>{timeLabel(at)}</time>
          </li>)}</ul> : <p className="empty">暂无活动记录。</p>}
        </section>
      </div>
    </div>
  </>;
}

function SelectedRun({ projectDir, page, runId, listLoaded, listFailed, onPage, onStarted, onChanged }: {
  projectDir: string; page: Page; runId?: string; listLoaded: boolean; listFailed: boolean; onPage: (page: Page) => void;
  onStarted: (runId: string) => void; onChanged: () => void;
}) {
  const path = runId ? encodeURIComponent(runId) : undefined;
  const [dialog, setDialog] = useState<RunDialog>();
  const [revision, setRevision] = useState(0);
  const query = { project_dir: projectDir };
  const run = useApi<Run>(path ? `/api/workflow/status/${path}` : undefined, query, 6000, revision);
  const host = useApi<{ workflow_context: HostWorkflow }>(
    page === 'overview' && listLoaded && !listFailed && !runId ? '/api/workflow/baseline-confirmation' : undefined,
    query, 12000,
  );
  const artifacts = useApi<{ items: Artifact[] }>(
    page === 'delivery' && path ? `/api/workflow/artifacts/${path}` : undefined, query);
  const data = run.error ? undefined : run.data;
  const jumpToDocs = () => requestAnimationFrame(() => {
    document.getElementById('documents')?.focus();
  });
  const update = () => {
    setRevision((value) => value + 1);
    onChanged();
  };
  const documentDialog = dialog && 'item' in dialog ? dialog.item : undefined;
  const gateDialog = dialog && 'gate' in dialog ? dialog.gate : undefined;
  const stageDialog = dialog && 'stage' in dialog ? dialog.stage : undefined;
  return <>
    <LoadState {...run} retry={run.refresh} />
    {page === 'overview' && <><LoadState {...host} retry={host.refresh} />
      <Overview run={data} scope={projectDir} host={host.error ? undefined : host.data?.workflow_context}
        busy={!listLoaded || run.loading || host.loading} unavailable={listFailed || Boolean(run.error || host.error)}
        onPage={onPage} onDialog={setDialog} onDocuments={jumpToDocs} /></>}
    {page === 'execute' && <RunControl projectDir={projectDir} run={data} onStarted={onStarted} onChanged={update} />}
    {page === 'delivery' && <><LoadState {...artifacts} retry={artifacts.refresh} />
      <Evidence projectDir={projectDir} run={data} artifacts={artifacts.data?.items}
        onDocument={(item) => setDialog({ item })} onGate={(gate) => setDialog({ gate })} /></>}
    {page === 'annotations' && <AnnotationsPanel projectDir={projectDir} runId={runId} />}
    {documentDialog && runId && <Modal title={documentDialog.name} onClose={() => setDialog(undefined)}>
      <DocumentReview item={documentDialog} runId={runId} projectDir={projectDir} /></Modal>}
    {gateDialog && runId && <Modal title={gateSettings[gateDialog][1]} onClose={() => setDialog(undefined)}>
      <GateReview gate={gateDialog} projectDir={projectDir} runId={runId} onSaved={update} /></Modal>}
    {stageDialog && <Modal title={stageDialog.name} onClose={() => setDialog(undefined)}>
      <div className="stack"><div><Pill status={stageDialog.status} /></div><p>{stageDialog.description}</p>
        {runId && ['docs_confirm', 'preview_confirm'].includes(stageDialog.canonical_id ?? '') &&
          stageDialog.status !== 'not_applicable' &&
          <button type="button" className="button" onClick={() =>
            setDialog({ gate: stageDialog.canonical_id === 'docs_confirm' ? 'docs' : 'preview' })
          }>{stageDialog.canonical_id === 'docs_confirm' ? '查看文档确认' : '查看预览确认'}</button>}
      </div>
    </Modal>}
  </>;
}

function ApiKey({ onClose }: { onClose: () => void }) {
  const [key, setKey] = useState(getApiKey);
  return <Modal title="API 密钥" onClose={onClose}>
    <form className="stack" onSubmit={(event) => {
      event.preventDefault();
      if (key.trim()) localStorage.setItem('fundevApiKey', key.trim());
      else localStorage.removeItem('fundevApiKey');
      onClose();
    }}>
      <p>初始化、确认和其他写操作需要当前服务配置的密钥。密钥保存在此浏览器，留空保存可清除。</p>
      <label className="field">Fundev API 密钥<input type="password" value={key} autoComplete="off"
        onChange={(event) => setKey(event.target.value)} /></label>
      <div className="actions"><button type="submit" className="button button-primary">保存密钥</button></div>
    </form>
  </Modal>;
}

function Project({ projectDir, page, onPage, refreshConfig }: {
  projectDir: string; page: Page; onPage: (page: Page) => void; refreshConfig: () => void;
}) {
  const [selected, setSelected] = useState<string>();
  const list = useApi<{ runs: Run[] }>('/api/workflow/runs', { project_dir: projectDir, limit: 20 });
  const runId = selected ?? list.data?.runs[0]?.run_id;
  return <>
    <div className="page-intro">
      <div><div className="eyebrow"><span />项目治理 <ChevronRight aria-hidden="true" /> {page === 'overview' ? '当前运行' : titleFor(page)}</div>
        <h1>{titleFor(page)}</h1>
        {page === 'overview' && <p>查看当前阶段、人工确认和下一步操作。</p>}
      </div>
      <div className="actions">
        {page === 'overview' && <button type="button" className="button" onClick={() => onPage('history')}>
          运行历史 <History aria-hidden="true" /></button>}
        {(page === 'overview' || page === 'history') && <button type="button" className="button icon-button"
          aria-label="刷新运行列表" onClick={list.refresh}><RefreshCw aria-hidden="true" /></button>}
      </div>
    </div>
    {(page === 'overview' || page === 'history' || page === 'execute') && <LoadState {...list} retry={list.refresh} />}
    {page === 'history' && <section className="panel"><RunHistory runs={list.data?.runs} active={runId}
      onSelect={(id) => { setSelected(id); onPage('overview'); }} /></section>}
    {['overview', 'execute', 'delivery', 'annotations'].includes(page) && <SelectedRun
      key={runId ?? ''} projectDir={projectDir} page={page} runId={runId} onPage={onPage}
      listLoaded={Boolean(list.data)} listFailed={Boolean(list.error)}
      onStarted={(id) => { setSelected(id); list.refresh(); }} onChanged={list.refresh} />}
    {page === 'settings' && <SetupPanel projectDir={projectDir}
      onProjectChanged={() => { list.refresh(); refreshConfig(); }} />}
    {page === 'hosts' && <HostsPanel projectDir={projectDir} />}
    {page === 'experts' && <Experts />}
    {page === 'parking' && <ParkingPanel projectDir={projectDir} />}
  </>;
}

function App() {
  const [projectDir, setProjectDir] = useState(() => sessionStorage.getItem('fundevProjectDir') || '.');
  const [draftDir, setDraftDir] = useState(projectDir);
  const [page, setPage] = useState<Page>('overview');
  const [menu, setMenu] = useState(false);
  const [keyOpen, setKeyOpen] = useState(false);
  const main = useRef<HTMLElement>(null);
  const health = useApi<{ status: string; version: string }>('/api/health', undefined, 30000);
  const config = useApi<{ name?: string }>('/api/config', { project_dir: projectDir });
  const projectName = config.data?.name ?? (projectDir === '.' ? '当前项目' : projectDir.split(/[\\/]/).filter(Boolean).at(-1));
  const connection = health.error ? '服务连接失败' : health.data?.status === 'healthy' ? '本机服务已连接' : '正在连接本机服务';

  function go(next: Page | 'documents') {
    setPage(next === 'documents' ? 'overview' : next);
    setMenu(false);
    requestAnimationFrame(() => {
      if (next === 'documents') document.getElementById('documents')?.focus();
      else main.current?.focus();
    });
  }

  function chooseProject(event: FormEvent) {
    event.preventDefault();
    const next = draftDir.trim() || '.';
    sessionStorage.setItem('fundevProjectDir', next);
    setProjectDir(next);
    setDraftDir(next);
    go('overview');
  }

  return <>
    <a className="skip-link" href="#main">跳到主要内容</a>
    <div className="shell">
      <aside className="rail">
        <div className="brand-row">
          <div className="brand"><img src="./fundev-icon.svg" width="34" height="34" alt="" />
            <div><strong>Fundev</strong><small>项目控制台</small></div></div>
          <button type="button" className="button icon-button menu-toggle" aria-controls="workspace-nav"
            aria-expanded={menu} onClick={() => setMenu(!menu)}><Menu aria-hidden="true" /><span>菜单</span></button>
        </div>
        <div className="rail-project"><span className="file-icon"><Folder aria-hidden="true" /></span>
          <div><strong>{projectName}</strong><small title={projectDir}>{projectDir === '.' ? '服务启动目录' : projectDir}</small></div>
        </div>
        <nav id="workspace-nav" className={menu ? 'nav expanded' : 'nav'} aria-label="工作区导航">
          {navigation.map(([id, title, Icon]) => <button type="button" key={id}
            aria-current={page === id ? 'page' : undefined} onClick={() => go(id)}>
            <Icon aria-hidden="true" />{title}</button>)}
        </nav>
        <div className="rail-status"><span className={health.error ? 'offline' : health.data ? 'online' : ''} aria-hidden="true" />
          <div><strong>{connection}</strong>{health.data?.version && <small>Fundev {health.data.version}</small>}</div>
        </div>
      </aside>
      <div className="surface">
        <header className="shell-bar">
          <form className="project-picker" onSubmit={chooseProject}>
            <label htmlFor="project-dir">项目目录</label>
            <input id="project-dir" type="text" value={draftDir} onChange={(event) => setDraftDir(event.target.value)} />
            <button type="submit" className="button button-small">切换项目</button>
          </form>
          <button type="button" className="button button-small" onClick={() => setKeyOpen(true)}>
            <KeyRound aria-hidden="true" /> API 密钥</button>
        </header>
        <main id="main" tabIndex={-1} className="main" ref={main}>
          <Project key={projectDir} projectDir={projectDir} page={page} onPage={go} refreshConfig={config.refresh} />
        </main>
      </div>
    </div>
    {keyOpen && <ApiKey onClose={() => setKeyOpen(false)} />}
  </>;
}

createRoot(document.getElementById('root')!).render(<App />);
