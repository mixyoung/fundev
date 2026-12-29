import assert from 'node:assert/strict';
import { mkdir, mkdtemp, readFile, realpath, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import path from 'node:path';
import test from 'node:test';
import { apply } from '../../fundev/integrations/dsh_plugin/index.js';
import { connectOnFirstUse } from '../../fundev/integrations/dsh_plugin/setup.js';

const { version } = JSON.parse(await readFile(
  new URL('../../fundev/integrations/dsh_plugin/package.json', import.meta.url), 'utf8'));

async function fixture(t) {
  const home = await realpath(await mkdtemp(path.join(tmpdir(), 'fundev-connect-')));
  const root = path.join(home, 'project');
  const tools = path.join(home, 'tools');
  const bin = path.join(home, '.local', 'bin');
  const settings = path.join(home, '.fundev', 'dsh.json');
  const win = process.platform === 'win32';
  const python = path.join(tools, 'fundev', win ? 'Scripts/python.exe' : 'bin/python');
  const uv = path.join(bin, win ? 'uv.exe' : 'uv');
  const old = ['HOME', 'USERPROFILE', 'PATH'].map(key => [key, process.env[key]]);
  t.after(async () => {
    for (const [key, value] of old) {
      if (value === undefined) delete process.env[key];
      else process.env[key] = value;
    }
    await rm(home, { recursive: true, force: true });
  });
  process.env.USERPROFILE = process.env.HOME = home;
  process.env.PATH = root;
  await mkdir(root);
  await mkdir(bin, { recursive: true });
  await writeFile(uv, '');
  const agent = { id: 'one', session: { header: { id: 'one', cwd: root }, snapshotEvents: () => [] } };
  const calls = [];
  const ctx = { workingDirectory: { get: () => root }, get: () => ({ ask: async ({ questions: [q] }) =>
    ({ answers: [{ id: q.id, selected: [q.intent.approve] }] }) }) };
  async function installed() {
    await mkdir(path.dirname(python), { recursive: true });
    await writeFile(python, '');
    await writeFile(path.join(tools, 'fundev/uv-receipt.toml'), '');
  }
  async function execute(file, args, options) {
    assert.equal(options.shell, false);
    assert.equal(file, args[0] === 'tool' ? uv : python);
    calls.push(args);
    if (args[1] === 'dir') return { stdout: tools };
    if (args[1] === 'install') return installed();
    if (args.includes('-c')) return { stdout: version };
    assert.equal(options.cwd, root);
    await mkdir(path.dirname(settings));
    await writeFile(settings, JSON.stringify({ pythonExecutable: python }));
  }
  return { agent, ctx, root, installed, calls, uv, execute, settings };
}

for (const change of ['directory', 'host']) {
  test('first use stops when approval switches the ' + change, async t => {
    const f = await fixture(t);
    const service = f.ctx.get();
    f.ctx.get = () => ({ ask: request => {
      if (change === 'directory') f.ctx.workingDirectory.get = () => path.dirname(f.root);
      else f.ctx.workingDirectory.host = () => ({ id: 'remote', cwd: f.root });
      return service.ask(request);
    } });
    assert.match(await connectOnFirstUse(f.ctx, f.agent, f.root, undefined, f.execute), /项目已切换/);
    assert.deepEqual(f.calls, []);
  });
}

for (const alreadyInstalled of [false, true]) {
  test('desktop reuses the CLI installation path, preinstalled=' + alreadyInstalled, async t => {
    const f = await fixture(t);
    if (alreadyInstalled) await f.installed();
    const connect = () => connectOnFirstUse(f.ctx, f.agent, f.root, undefined, f.execute);
    assert.equal(await connect(), null);
    assert.equal(await connect(), null);
    const installs = f.calls.filter(args => args[1] === 'install');
    assert.equal(installs.length, alreadyInstalled ? 0 : 1);
    if (!alreadyInstalled) assert.equal(installs[0].at(-1), 'fundev==' + version);
    assert.equal(f.calls.filter(args => args.includes('fundev.cli')).length, 1);
    assert.deepEqual(f.calls.at(-1).slice(-7),
      ['fundev.cli', 'install', '--host', 'deepseek-harness', '--with-dsh-plugin', '--yes', '--skip-doctor']);
  });
}

test('no installation on skipped, ambiguous or absent approval or via project uv', async t => {
  const f = await fixture(t);
  for (const selected of [[], ['取消'], ['安装并接入', '取消']]) {
    const ctx = { get: () => ({ ask: () => ({ answers: [{ id: 'fundev-setup', selected }] }) }) };
    assert.match(await connectOnFirstUse(ctx, f.agent, f.root, undefined, f.execute), /取消/);
  }
  assert.match(await connectOnFirstUse({}, f.agent, f.root, undefined, f.execute), /无法显示/);
  await rm(f.uv);
  await writeFile(path.join(f.root, path.basename(f.uv)), '');
  assert.match(await connectOnFirstUse(f.ctx, f.agent, f.root, undefined, f.execute), /未找到 uv/);
  assert.deepEqual(f.calls, []);
});

test('an existing different core is left untouched', async t => {
  const f = await fixture(t);
  await f.installed();
  const runner = (file, args, options) => args.includes('-c')
    ? { stdout: '2.0.0' } : f.execute(file, args, options);
  assert.match(await connectOnFirstUse(f.ctx, f.agent, f.root, undefined, runner), /版本不同/);
  assert.equal(f.calls.length, 1);
  await assert.rejects(readFile(f.settings), { code: 'ENOENT' });
});

test('a rejected first start does not dispatch or treat command text as consent', async t => {
  const f = await fixture(t);
  let asks = 0;
  const commands = {};
  apply({ commands: { register: cmd => { commands[cmd.name] = cmd; } },
    systemPrompt: { section() {} }, tools: { register() {} }, on() {},
    workingDirectory: { get: () => f.root },
    get: () => ({ ask: () => { asks++; return { answers: [] }; } }),
  });
  for (const cmd of Object.values(commands)) {
    const request = rawInput => {
      const commandId = 'running';
      f.agent.session.snapshotEvents = () => [{ type: 'command/run',
        data: { commandId, name: cmd.name, args: rawInput, source: { kind: 'user' } } }];
      return cmd.handler({ commandId, rawInput, agent: f.agent });
    };
    await request('只读审查项目');
    await request('');
    assert.match((await request('安装并接入')).text, /取消接入/);
  }
  assert.equal(asks, 2);
  await assert.rejects(readFile(f.settings), { code: 'ENOENT' });
});
