// Project discovery and execution identity belong to DSH. Only Core grants a scope.
import { lstatSync, realpathSync, readFileSync } from 'node:fs';
import { homedir } from 'node:os';
import path from 'node:path';
import { createHash } from 'node:crypto';

const records = ['install-manifest.json', 'workflow-state.json', 'workflow-history/latest.json'];
const modes = ['off', 'on_demand', 'strict'];
const reasons = ['off', 'idle', 'active', 'strict_idle', 'recovery'];

export function cleanPolicy(value) {
  if (!value || !modes.includes(value.mode) || !reasons.includes(value.reason)
      || !['project','legacy_project','none'].includes(value.source)
      || !['none','active','ended','recovery'].includes(value.lifecycle)
      || !['unknown','owner','other'].includes(value.relation)
      || !['block','host','bound'].includes(value.decision)
      || ![value.policy_revision,value.task_revision].every(n => Number.isSafeInteger(n) && n >= 0)
      || (value.decision === 'host' && (value.mode === 'strict' || !['none','ended'].includes(value.lifecycle)
          || !['idle','off'].includes(value.reason)))) throw new Error('无效的项目策略');
  return Object.fromEntries(['mode','reason','source','lifecycle','relation','decision','policy_revision','task_revision'].map(k => [k,value[k]]));
}

export function policyText(policy) {
  const mode = { off: '未接入或已停用', on_demand: '按需管理', strict: '强制管理' }[policy.mode];
  const reason = { off: '日常操作按 DSH 设置执行', idle: '没有活动任务，日常操作由 DSH 处理',
    recovery: '策略或任务无法核验，请先恢复项目记录', strict_idle: '修改前请先启动工作项',
    active: policy.relation === 'owner' ? '工作项属于当前会话' : '活动工作项受保护，请返回原会话或申请交接' }[policy.reason];
  return '项目管理：' + mode + '。' + reason + '。' + (policy.source === 'legacy_project'
    ? '沿用旧项目设置。空闲时可运行 fundev enforce mode on-demand --host dsh。' : '');
}

function info(file) {
  return lstatSync(file, { throwIfNoEntry: false, bigint: true });
}

function canonical(file) {
  let cursor = file;
  while (!info(cursor) && cursor !== path.dirname(cursor)) cursor = path.dirname(cursor);
  return path.join(realpathSync.native(cursor), path.relative(cursor, file));
}

// A foreign host's files alone must not require a working Fundev installation.
// This is a negative discovery filter, never an authorization for a candidate.
function candidate(base) {
  for (const name of records) {
    const file=path.join(base,name);
    const st=info(file);
    if (!st) continue;
    if (!st.isFile() || st.size>1048576n || st.isSymbolicLink() || path.relative(realpathSync.native(file),file)) return true;
    let row;
    try { row=JSON.parse(readFileSync(file,'utf8')); }
    catch { return true; }
    if (name==='install-manifest.json') {
      const entry=row?.targets?.['deepseek-harness'];
      if (entry !== undefined && (!entry || typeof entry!=='object' || Array.isArray(entry)
          || (entry.scopes !== undefined && (!entry.scopes || typeof entry.scopes!=='object' || Array.isArray(entry.scopes)))
          || (Object.hasOwn(entry,'enforcement') && entry.scopes?.project===undefined))) return true;
      if (entry?.scopes?.project!==undefined && entry.scopes.project!==false) return true;
    } else if (row?.dsh_binding && row?.work_item_id) return true;
  }
  return false;
}

function checkout(root) {
  try {
    let git = path.join(root, '.git');
    const marker = info(git);
    if (!marker || marker.isSymbolicLink()) return false;
    if (marker.isFile()) {
      if (marker.size > 4096n) return false;
      const pointer = readFileSync(git, 'utf8').trim();
      if (!pointer.startsWith('gitdir: ')) return false;
      git = realpathSync.native(path.resolve(root, pointer.slice(8)));
      const back=path.join(git,'gitdir');
      if (info(back)?.isFile() && info(back).size<=4096n) {
        if (path.relative(path.resolve(git,readFileSync(back,'utf8').trim()),path.join(root,'.git'))) return false;
      } else {
        const cfg=path.join(git,'config');
        if (!info(cfg)?.isFile() || info(cfg).size>1048576n) return false;
        const section = readFileSync(cfg,'utf8').match(/^\s*\[core\]\s*$([^\[]*)/im);
        const workdir = section && section[1].match(/^\s*worktree\s*=\s*(.+)$/im);
        if (!workdir || path.relative(path.resolve(git,workdir[1].trim().replace(/^"|"$/g,'')),root)) return false;
      }
    }
    if (!info(path.join(git, 'HEAD'))?.isFile()) return false;
    const common = path.join(git, 'commondir');
    if (info(common)?.isFile()) {
      if (info(common).size > 4096n) return false;
      git = path.resolve(git, readFileSync(common, 'utf8').trim());
    }
    return info(path.join(git, 'objects'))?.isDirectory() && info(path.join(git, 'refs'))?.isDirectory();
  } catch { return false; }
}

// No interpreter is needed to leave an explicitly disabled, empty project alone.
// Any current state or recovery evidence still requires authoritative inspection.
export function disabledAndEmpty(root) {
  const base=path.join(root,'.fundev');
  if (info(path.join(base,'workflow-state.json')) || info(path.join(base,'workflow-history'))) return false;
  try {
    const file=path.join(base,'install-manifest.json');
    if (!info(file)?.isFile() || info(file).size>1048576n || path.relative(realpathSync.native(file),file)) return false;
    const entry=JSON.parse(readFileSync(file,'utf8')).targets?.['deepseek-harness'];
    return entry?.scopes?.project===true && entry.enforcement?.mode==='off'
      && Number.isSafeInteger(entry.enforcement.revision) && entry.enforcement.revision>0;
  } catch { return false; }
}

export function projectAt(directory) {
  const start = canonical(directory);
  const candidates = [];
  let checkoutRoot;
  for (let root = start; root !== path.dirname(root) && root !== homedir(); root = path.dirname(root)) {
    const base = path.join(root, '.fundev');
    if (info(base) && candidate(base)) candidates.push(root);
    if (checkout(root)) { checkoutRoot = root; break; }
  }
  return {root:candidates[0] ?? checkoutRoot ?? start, records:candidates.length>0, candidates};
}

// Match the local filesystem provider's home expansion. Resolve physical
// ancestors before ".." on POSIX so that links cannot redirect a grant.
export function localTarget(cwd, raw) {
  if (raw === '~' || raw.startsWith('~/') || (process.platform==='win32' && raw.startsWith('~\\'))) {
    raw = path.join(homedir(), raw.slice(2));
  }
  if (process.platform==='win32' || !raw.split('/').includes('..')) return path.resolve(cwd,raw);
  let current = path.isAbsolute(raw) ? '/' : cwd;
  for (const part of raw.split('/')) {
    if (part === '..') current = path.dirname(canonical(current));
    else if (part && part!=='.') current=path.join(current,part);
  }
  return current;
}

// Never interpret shell strings as file names. A patch can affect both sides of a move.
export function locations(cwd,exec) {
  const args = exec.arguments ?? {};
  const targets = [];
  for (const key of ['file_path','path','source','destination','old_path','new_path','target_path','source_path','destination_path']) {
    if (typeof args[key] === 'string' && args[key]) targets.push(args[key]);
  }
  if (exec.name === 'apply_patch') {
    const patch = typeof args === 'string' ? args : (args.patch ?? args.input ?? '');
    for (const line of String(patch).split('\n')) {
      const header = line.replace(/^\p{White_Space}+/u, '');
      const match = header.match(/^\*\*\* (?:Update File|Add File|Delete File|Move to): (.+)/);
      if (match) targets.push(match[1].replace(/\p{White_Space}+$/u, ''));
    }
  }
  const roots = new Map();
  const files = [];
  const add = directory => {
    const scope = projectAt(directory);
    roots.set(scope.root,scope);
    for(const root of scope.candidates) roots.set(root,{root,records:true});
  };
  if(!targets.length || !['write','edit','str_replace_editor','apply_patch','move','rename'].includes(exec.name)) add(cwd);
  for(const key of ['cwd','workdir','working_directory']) {
    if(typeof args[key]==='string' && args[key]) add(localTarget(cwd,args[key]));
  }
  for (const raw of targets) {
    const file = localTarget(cwd,raw);
    const actual = canonical(file);
    files.push(file,actual);
    add(path.dirname(file));
    add(path.dirname(actual));
  }
  return {roots:[...roots.values()],files};
}

function fingerprint(file,record=false) {
  const st = info(file);
  if (!st) return null;
  if (record && (st.isSymbolicLink() || !st.isFile() || st.size>1048576n || path.relative(realpathSync.native(file),file))) throw new Error('项目记录不可用');
  return [String(st.dev),String(st.ino),String(st.nlink),String(st.mtimeNs),String(st.size),
    record ? createHash('sha256').update(readFileSync(file)).digest('hex') : ''];
}

// This is a synchronous veto only. It cannot extend a Core grant.
function gateStamps(root,item) {
  if (!/^dsh-[0-9a-f]{20}$/.test(item)) return [];
  const spec = path.join(root,'.fundev','changes',item);
  const files = ['document-confirmation','preview-confirmation','baseline-confirmation',
    'stage-ledger','resume-gate','ui-revision','architecture-revision','quality-revision']
    .map(name => path.join(root,'.fundev','review-state',name+'.json'));
  for (const name of ['research.md','prd.md','architecture.md','uiux.md','ui-contract.json',
    'baseline-audit.md','baseline-audit.json','frontend-runtime.json','ui-review.json',
    'ui-review.md','ui-contract-alignment.json']) files.push(path.join(root,'output',item+'-'+name));
  for (const name of ['proposal.md','change.yaml','plan.md','tasks.md','checklist.md',
    'specs/'+item+'/spec.md']) files.push(path.join(spec,name));
  return files.map(file => fingerprint(file,true));
}

export function observation(cwd,exec,item='') {
  const {roots,files} = locations(cwd,exec);
  const stamps = roots.map(({root,records:present}) => [
    root,present && records.map(name => fingerprint(path.join(root,'.fundev',name),true)),
  ]);
  const targets = files.map(file => [file,fingerprint(file)]);
  const gates = item ? roots.map(({root})=>gateStamps(root,item)) : [];
  return {roots,stamps,key:JSON.stringify([cwd,exec.name,exec.arguments,stamps,targets,gates])};
}

export function readQuery(exec,cwd,tools) {
  if (!['bash','pwsh','shell','run_command'].includes(exec.name)) return false;
  // The persistent providers reuse the same name but retain a mutable cwd.
  const registration=tools?.getRegistration?.(exec.name,exec.agent);
  if (!registration?.parameters?.properties?.workdir || !registration.parameters.properties.timeoutMs) return false;
  const args = exec.arguments;
  if (!args || typeof args.command !== 'string' || Object.keys(args).some(k => !['command','description','timeout','timeout_ms','timeoutMs'].includes(k))) return false;
  if (args.command.startsWith('git ')) {
    // A repository can ask Git to invoke an external filesystem monitor or pager.
    // Restrict this convenience path to simple local configurations.
    for(let root=cwd;root!==path.dirname(root);root=path.dirname(root)){
      const git=path.join(root,'.git');
      if(!info(git)) continue;
      const config=path.join(git,'config');
      try {
        if(!info(git).isDirectory() || info(git).isSymbolicLink() || !info(config)?.isFile()
            || info(config).isSymbolicLink() || info(config).size>1048576n
            || /fsmonitor|pager|include|submodule|filter\s|diff\s|textconv|external\s*=/i.test(readFileSync(config,'utf8'))) return false;
      } catch {return false;}
      break;
    }
  }
  // No shell syntax, arbitrary flags, aliases, redirects, cwd or env overrides.
  return /^(?:pwd|git status(?: --short| -s| -sb)?|git log --oneline(?: -[1-9]\d?)?)$/.test(args.command)
    && !/[\r\n]/.test(args.command);
}
