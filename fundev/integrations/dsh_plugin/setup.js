import { projectAt } from './policy.js';
import { execFile } from 'node:child_process';
import { lstat, readFile, realpath, stat } from 'node:fs/promises';
import { homedir } from 'node:os';
import path from 'node:path';
import { promisify } from 'node:util';

const run = promisify(execFile);
const windows = process.platform === 'win32';
const manual = '请用 uv 安装同版 fundev，在项目目录执行 fundev install --host dsh --with-dsh-plugin。';
let installing = false;

async function exists(file) {
  try { await lstat(file); return true; }
  catch (error) { if (error.code === 'ENOENT') return false; throw error; }
}

function outside(root, file) {
  const rel = path.relative(root, file);
  return rel === '..' || rel.startsWith('..' + path.sep) || path.isAbsolute(rel);
}

// Never resolve an installer relative to the session, or follow a link into it.
async function uvExecutable(root) {
  const dirs = [path.join(homedir(), '.local', 'bin'), ...(process.env.PATH ?? '').split(path.delimiter)];
  for (const dir of dirs) {
    if (!path.isAbsolute(dir) || !outside(root, dir)) continue;
    const file = path.join(dir, windows ? 'uv.exe' : 'uv');
    try {
      const resolved = await realpath(file);
      if (outside(root, resolved) && (await stat(resolved)).isFile()) return resolved;
    } catch { /* Try the next absolute directory. */ }
  }
  return null;
}

async function approve(service, agent, signal, version, root, uv) {
  const id = 'fundev-setup';
  const approve = '安装并接入';
  const reject = '取消';
  const result = await service.ask({
    agent, signal,
    questions: [{
      id, question: '首次使用 Fundev，是否接入当前项目？',
      detail: '使用 ' + uv + ' 查找 Fundev ' + version
        + '，缺少时从 PyPI 安装同版核心。写入用户级插件副本及 Python 配置，'
        + '为当前项目安装技能和规则。新接入默认按需管理，任务结束后恢复普通开发。\n项目目录 ' + root,
      options: [{ label: approve }, { label: reject }],
      intent: { kind: 'approval', approve, reject },
    }],
  });
  const answer = result?.answers?.[0];
  return result?.answers?.length === 1 && answer?.id === id && !answer.custom
    && Array.isArray(answer.selected) && answer.selected.length === 1 && answer.selected[0] === approve;
}

function setupEnvironment() {
  const allow = new Set(['SYSTEMROOT', 'WINDIR', 'SYSTEMDRIVE', 'PATH', 'HOME', 'USERPROFILE',
    'HOMEDRIVE', 'HOMEPATH', 'APPDATA', 'LOCALAPPDATA', 'TEMP', 'TMP', 'TMPDIR',
    'XDG_CONFIG_HOME', 'XDG_DATA_HOME', 'XDG_CACHE_HOME', 'UV_TOOL_DIR', 'UV_TOOL_BIN_DIR',
    'UV_CACHE_DIR', 'LANG', 'LC_ALL', 'DSH_HOME']);
  const env = Object.fromEntries(Object.entries(process.env).filter(([k]) => allow.has(k.toUpperCase())));
  // Keep the installer's default home aligned with Node's configuration lookup.
  env.HOME = homedir();
  return env;
}

export async function connectOnFirstUse(ctx, agent, root, signal, execute = run) {
  const settings = path.join(homedir(), '.fundev', 'dsh.json');
  if (!outside(root, settings)) return '请在用户配置目录之外选择项目。';
  if (await exists(settings)) return null;
  if (installing) return '另一个会话正在接入 Fundev，请稍后重试。';
  installing = true;
  try {
    const { version } = JSON.parse(await readFile(new URL('./package.json', import.meta.url), 'utf8'));
    if (!/^\d+\.\d+\.\d+$/.test(version)) return '无法核对插件版本。';
    const uv = await uvExecutable(root);
    if (!uv) return '未找到 uv。请先安装 uv 并重启 DSH。';
    const service = ctx.get?.('userQuestions');
    if (!service?.ask) return '当前 DSH 无法显示安装确认。' + manual;
    if (!await approve(service, agent, signal, version, root, uv) || signal?.aborted) {
      return '已取消接入，未启动任务。';
    }
    // The host may change the active root without changing the session header.
    const sameProject = () => ctx.workingDirectory.host?.(agent.session) == null
      && projectAt(agent.session.header.cwd).root === root
      && projectAt(ctx.workingDirectory.get(agent.session)).root === root;
    if (path.relative(await realpath(root), root) || !sameProject()) return '项目已切换，请在目标项目重试。';
    const options = { cwd: homedir(), env: setupEnvironment(), signal, shell: false,
      windowsHide: true, timeout: 15000, maxBuffer: 512 * 1024 };
    const { stdout } = await execute(uv, ['tool', 'dir', '--no-config'], options);
    const tools = stdout.trim();
    if (!path.isAbsolute(tools) || !outside(root, tools)) return 'uv 工具目录必须在项目之外。';
    const tool = path.join(tools, 'fundev');
    const python = path.join(tool, ...(windows ? ['Scripts', 'python.exe'] : ['bin', 'python']));
    if (!await exists(tool)) {
      await execute(uv, ['tool', 'install', '--no-config', '--default-index', 'https://pypi.org/simple',
        'fundev==' + version], { ...options, timeout: 180000 });
    }
    const bin = path.dirname(python);
    if (!outside(root, await realpath(python)) || path.relative(await realpath(bin), bin)
        || !await exists(path.join(tool, 'uv-receipt.toml'))) return '无法核对 uv 工具环境。' + manual;
    const check = await execute(python, ['-I', '-B', '-c', 'import fundev, fundev.project_policy; print(fundev.__version__)'], options);
    if (check.stdout.trim() !== version) {
      return '已有核心与插件版本不同，已保留原安装。请将两者统一到 ' + version + ' 再试。';
    }
    if (signal?.aborted || await exists(settings) || !sameProject()) return '接入已取消或项目、配置已变化，请重新核对。';
    // The desktop already owns the bundle. Reuse the CLI's preparation-only mode.
    await execute(python, ['-I', '-B', '-X', 'utf8', '-m', 'fundev.cli', 'install',
      '--host', 'deepseek-harness', '--with-dsh-plugin', '--yes', '--skip-doctor'],
      { ...options, cwd: root, timeout: 60000 });
    const saved = JSON.parse(await readFile(settings, 'utf8'));
    if (path.relative(python, saved.pythonExecutable)) return '未核对到同版 Fundev 用户配置。' + manual;
    return null;
  } catch {
    return signal?.aborted ? '已取消接入，未启动任务。' : '未完成核心安装或项目接入。' + manual;
  } finally {
    installing = false;
  }
}
