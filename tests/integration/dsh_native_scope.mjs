// Real frozen command registry + real Core; scripted agent/file adapter, no model.
// This does not claim AgentLoop, protected confirmation provenance or desktop acceptance.
import assert from 'node:assert/strict';
import { execFile } from 'node:child_process';
import { randomUUID } from 'node:crypto';
import { mkdir, mkdtemp, readdir, readFile, writeFile } from 'node:fs/promises';
import { createRequire } from 'node:module';
import path from 'node:path';
import test from 'node:test';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { promisify } from 'node:util';
import { apply } from '../../fundev/integrations/dsh_plugin/index.js';

const python = process.env.FUNDEV_DSH_TEST_PYTHON;
const frozen = process.env.FUNDEV_DSH_TEST_RUNTIME;
const base = process.env.FUNDEV_DSH_TEST_ROOT;
assert.ok(python && frozen && base, 'Explicit isolated runtime inputs are required');
const runtimeVersion = JSON.parse(await readFile(
  path.join(frozen, 'node_modules/@deepseek-ai/dsh-commands/package.json'), 'utf8',
)).version;
const reviewed = ['0.2.2-rc.3', '0.3.0-rc.1',
  '0.4.0-alpha.1', '0.4.0-alpha.2', '0.4.0-alpha.3', '0.4.0-rc.1', '0.4.1-alpha.1'];
assert.ok(reviewed.includes(runtimeVersion), 'Unreviewed DSH fixture ' + runtimeVersion);
console.log('DSH command registry fixture:', runtimeVersion);
const require = createRequire(path.join(frozen, 'node_modules/@deepseek-ai/dsh-commands/package.json'));
const { Context } = await import(pathToFileURL(require.resolve('@deepseek-ai/cordis')).href);
const { CommandRuntime } = await import(pathToFileURL(require.resolve('@deepseek-ai/dsh-commands')).href);
const run = promisify(execFile);
let serial = 0;

if (runtimeVersion.startsWith('0.4.')) {
  const service = async name => import(pathToFileURL(require.resolve('@deepseek-ai/dsh-' + name)).href);
  test('DSH accepts the manifest without exemptions and keeps the reviewed boundaries', async () => {
    const { evaluatePluginCompatibility, getDshRuntimeVersion } = await service('app-boot');
    const manifest = JSON.parse(await readFile(
      new URL('../../fundev/integrations/dsh_plugin/package.json', import.meta.url), 'utf8'));
    assert.equal(getDshRuntimeVersion(), runtimeVersion);
    assert.equal(evaluatePluginCompatibility(manifest), undefined);
    for (const version of ['0.2.2', '0.3.0-rc.5', ...reviewed.slice(2)]) {
      assert.equal(evaluatePluginCompatibility(manifest, {}, version), undefined, version);
    }
    for (const version of ['0.2.1', '0.3.0', '0.4.0-rc.2', '0.4.0', '0.4.1-alpha.2', '0.4.1', '0.5.0-alpha.1']) {
      assert.equal(evaluatePluginCompatibility(manifest, {}, version)?.exempted, false, version);
    }
  });

  test('DSH native tool dispatch, command registration and workspace changes', async () => {
    const { SystemPrompt } = await service('system-prompt');
    const { ToolRuntime } = await service('tools');
    const native = await service('tool-registry-native');
    const { root, agent } = await fixture();
    const ctx = new Context();
    new SystemPrompt(ctx, { toolOrder: { get: () => undefined } });
    const commands = new CommandRuntime(ctx);
    const tools = new ToolRuntime(ctx);
    native.apply(ctx);
    let cwd = root;
    let host;
    ctx.provide('workingDirectory');
    ctx.provide('agents');
    ctx.set('workingDirectory', { get: () => cwd, host: () => host });
    ctx.set('agents', { get: () => undefined });
    apply(ctx, { pythonExecutable: python });
    assert.deepEqual(commands.list(agent).map(c => c.name), ['fundev', 'fundev-jam']);
    assert.deepEqual(tools.getAll(agent).map(tool => tool.name), ['fundev_status']);
    let writes = 0;
    tools.register({
      name: 'write', description: 'Test dispatch only',
      parameters: { type: 'object', properties: {}, required: [], additionalProperties: false },
      output: { schema: { type: 'boolean' }, render: () => [{ type: 'text', text: 'sentinel' }] },
      async execute() { writes++; return true; },
    });
    const signal = AbortSignal.timeout(30000);
    async function call(name, args = {}) {
      const { results } = await tools.execute({
        agent, signal, calls: [{ id: randomUUID(), name, arguments: JSON.stringify(args) }],
      });
      return results[0].result;
    }
    const status = await call('fundev_status');
    assert.equal(status.isError, false);
    assert.equal(status.value.reason, 'not_setup');
    assert.match(status.content[0].text, /Fundev 项目检查/);
    assert.equal((await call('write')).isError, false);
    assert.equal(writes, 1);
    const other = await mkdtemp(path.join(base, 'other-'));
    await writeFile(path.join(other, 'AGENTS.local.md'),
      '<!-- BEGIN FUNDEV DSH -->\nmanaged\n<!-- END FUNDEV DSH -->\n');
    cwd = other;
    assert.equal((await call('write')).isError, false);
    assert.equal(writes, 2);
    await mkdir(path.join(other, '.fundev'));
    await writeFile(path.join(other, '.fundev/install-manifest.json'),
      JSON.stringify({targets:{'deepseek-harness':{scopes:{project:true}}}}));
    assert.match((await call('write')).error.message, /未绑定工作项/);
    assert.equal(writes, 2);
    assert.equal((await call('fundev_status')).value.policy.mode, 'strict');
    cwd = root;
    host = { id: 'remote', cwd: root };
    assert.equal((await call('fundev_status')).value.reason, 'workspace');
    const review = await commands.execute(agent, '/fundev 只读审查', [], signal);
    assert.equal(review.result.kind, 'error');
    assert.equal(agent.messages.length, 0);
    host = undefined;
    await writeFile(path.join(root, 'readme.txt'), 'fixture');
    assert.equal((await commands.execute(agent, '/fundev-jam 只读审查', [], signal)).result.kind, 'success');
    assert.equal(agent.messages.length, 1);
    assert.match((await call('write')).error.message, /门禁/);
    assert.equal(writes, 2);
    tools.register({
      name: 'read', description: 'Test dispatch only',
      parameters: { type: 'object', properties: { file_path: { type: 'string' } },
        required: ['file_path'], additionalProperties: false },
      output: { schema: { type: 'boolean' }, render: () => [{ type: 'text', text: 'read' }] },
      async execute() { return true; },
    });
    const args = { file_path: 'readme.txt' };
    assert.equal((await call('read', args)).isError, false);
    ctx.on('tools/pre-execute', async (_exec, next) => {
      const decision = await next();
      cwd = other;
      return decision;
    });
    assert.match((await call('read', args)).error.message, /已切换项目/);
  });
}

async function snapshot(root, prefix = '') {
  const result = {};
  for (const entry of await readdir(path.join(root, prefix), { withFileTypes: true })) {
    const relative = path.join(prefix, entry.name);
    if (entry.isDirectory()) Object.assign(result, await snapshot(root, relative));
    else result[relative] = (await readFile(path.join(root, relative))).toString('base64');
  }
  return result;
}

async function fixture({ commandName = 'fundev', pythonExecutable = python } = {}) {
  await mkdir(base, { recursive: true });
  const root = await mkdtemp(path.join(base, 'project-'));
  const events = [];
  const id = `native-scope-${++serial}`;
  const agent = {
    id, messages: [], followup(message) { this.messages.push(message); },
    session: { header: { id, cwd: root }, snapshotEvents: () => [...events],
      append(type, data) { const event = { type, data, seq: events.length }; events.push(event); return event; } },
  };
  function adapter({ pythonExecutable: executable = pythonExecutable } = {}) {
    const context = new Context();
    const commands = new CommandRuntime(context);
    const hooks = new Map();
    let prompt;
    const ctx = { commands,
      get: () => ({ask: ({questions:[q]})=>({answers:[{id:q.id,selected:[q.intent.approve]}]})}),
      tools: { guard(fn) { hooks.set('guard',fn); }, register(tool) { assert.equal(tool.name, 'fundev_status'); } }, agents: { get: () => undefined },
      workingDirectory: { get: () => root }, systemPrompt: { section(value) { prompt = value; } },
      on(name, handler) { hooks.set(name, handler); } };
    apply(ctx, { pythonExecutable: executable });
    return {
      hooks,
      instructions() { return prompt?.text({ agent }) ?? ''; },
      async command(input, signal = AbortSignal.timeout(15000)) { return (await commands.execute(agent, `/${commandName}${input ? ` ${input}` : ''}`, [], signal)).result; },
      async tool(name, file, content = '', signal = AbortSignal.timeout(15000)) {
        let executed = false;
        const result = await hooks.get('tools/pre-execute')({ agent, name, arguments: { file_path: file }, signal }, async () => {
          executed = true;
          if (name === 'read') return readFile(path.join(root, file), 'utf8');
          await writeFile(path.join(root, file), content);
          return 'written';
        });
        return { result, executed };
      },
    };
  }
  const host = adapter();
  async function operator(status) {
    const script = 'import sys; from fundev.workflow_guard import save_bound_docs_confirmation; save_bound_docs_confirmation(__import__("pathlib").Path(sys.argv[1]), {"status":sys.argv[2],"actor":"synthetic-Core-operator","comment":"补充失败路径"})';
    await run(python, ['-I', '-B', '-c', script, root, status], { cwd: root, env: process.env, windowsHide: true, timeout: 15000 });
  }
  async function documents() {
    const state = JSON.parse(await readFile(path.join(root, '.fundev/workflow-state.json'), 'utf8'));
    const item = state.work_item_id;
    await mkdir(path.join(root, 'output'), { recursive: true });
    for (const suffix of ['research', 'prd', 'architecture', 'uiux']) {
      const body = suffix === 'prd'
        ? '# Native task list\n\n## 功能需求\n\n### Requirement: TASK-01\n系统必须保存新建的任务。\n\n#### Scenario: 新建任务\n- GIVEN 任务清单为空\n- WHEN 用户新建任务\n- THEN 清单显示并保存该任务\n'
        : `# Fixture ${suffix}\n项目内保存任务；未验证的结果保持未验证。\n`;
      await writeFile(path.join(root, `output/${item}-${suffix}.md`), body);
    }
    return item;
  }
  async function ui(operation) {
    const helper = fileURLToPath(new URL('../support/ui_evidence_inputs.py', import.meta.url));
    const script = `import importlib.util,json,pathlib,sys
from fundev.reviewers.ui_review_evidence import UIReviewEvidence
from fundev.workflow_guard import save_bound_preview_confirmation
p=pathlib.Path(sys.argv[1]); action=sys.argv[2]
item=json.loads((p/'.fundev/workflow-state.json').read_text())['work_item_id']
spec=importlib.util.spec_from_file_location('synthetic_ui',sys.argv[3]); helper=importlib.util.module_from_spec(spec); spec.loader.exec_module(helper)
if action=='contract':
 helper.dump(p/'output'/f'{item}-ui-contract.json',{'screen_recipes':[{'id':'home','required_states':['saved']}],'verification_handoff':{'runtime_targets':helper.synthetic_runtime_targets()}})
else:
 helper.publish_browser(UIReviewEvidence(p,item))
 save_bound_preview_confirmation(p,{'status':action,'actor':'synthetic-Core-operator'})
`;
    await run(python, ['-I', '-B', '-c', script, root, operation, helper], { cwd: root, env: process.env, windowsHide: true, timeout: 15000 });
  }
  async function inspect() {
    const state = JSON.parse(await readFile(path.join(root, '.fundev/workflow-state.json'), 'utf8'));
    const request = { op: 'inspect', project: root, session: id, mode: 'standard', item: state.work_item_id };
    const result = await run(python, ['-I', '-B', '-m', 'fundev.integrations.dsh_plugin_bridge', JSON.stringify(request)], { cwd: root, env: process.env, windowsHide: true, timeout: 15000 });
    return JSON.parse(result.stdout);
  }
  async function previewStatus(status) {
    const script = 'import sys; from pathlib import Path; from fundev.workflow_guard import save_bound_preview_confirmation; save_bound_preview_confirmation(Path(sys.argv[1]), {"status":sys.argv[2],"actor":"synthetic-Core-operator"})';
    await run(python, ['-I', '-B', '-c', script, root, status], { cwd: root, env: process.env, windowsHide: true, timeout: 15000 });
  }
  return { root, agent, host, adapter, operator, documents, ui, inspect, previewStatus };
}

test('configuration failure before activation leaves the ordinary session unbound', async () => {
  const missing = path.join(base, 'not-installed-fundev-python.exe');
  await assert.rejects(readFile(missing), { code: 'ENOENT' });
  const f = await fixture({ pythonExecutable: missing });
  await writeFile(path.join(f.root, 'fundev.yaml'), 'name: fixture\nplatform: cli\nfrontend: none\nbackend: python\n');
  const before = await snapshot(f.root);
  const result = await f.host.command('开发合成任务清单');
  assert.equal(result.kind, 'error');
  assert.match(result.text, /Python/);
  assert.doesNotMatch(result.text, /已收到|已写入|一定未写入/);
  assert.equal(f.agent.messages.length, 0);
  assert.deepEqual(await snapshot(f.root), before);
  const cold = f.adapter({ pythonExecutable: python });
  await cold.hooks.get('agent/created')({ agent: f.agent, source: 'resume' });
  let continued = false;
  const step = await cold.hooks.get('agent/pre-step')({ agent: f.agent, signal: AbortSignal.timeout(15000) }, async () => { continued = true; });
  assert.equal(step, undefined);
  assert.equal(continued, true);
  assert.equal(cold.instructions(), '');
  assert.equal(f.agent.messages.length, 0);
  assert.deepEqual(await snapshot(f.root), before);
});

test('normal start success and cold resume verify the existing Core work item', async () => {
  const f = await fixture();
  await writeFile(path.join(f.root, 'fundev.yaml'), 'name: fixture\nplatform: cli\nfrontend: none\nbackend: python\n');
  const started = await f.host.command('开发合成任务清单');
  assert.equal(started.kind, 'success');
  const state = JSON.parse(await readFile(path.join(f.root, '.fundev/workflow-state.json'), 'utf8'));
  assert.equal(state.dsh_binding.session_id, f.agent.id);
  assert.ok(f.host.instructions().includes(state.work_item_id));
  assert.equal(f.agent.messages.length, 1);
  const before = await snapshot(f.root);
  const cold = f.adapter();
  assert.equal(cold.instructions(), '');
  await cold.hooks.get('agent/created')({ agent: f.agent, source: 'resume' });
  assert.ok(cold.instructions().includes(state.work_item_id));
  const status = await cold.command('');
  assert.equal(status.kind, 'success');
  assert.ok(status.text.includes(state.work_item_id));
  assert.equal(f.agent.messages.length, 1);
  assert.deepEqual(await snapshot(f.root), before);
});

test('native explicit review keeps an empty project unchanged and only permits reads', async () => {
  const f = await fixture();
  await writeFile(path.join(f.root, 'existing.md'), '# Read-only fixture');
  const before = await snapshot(f.root);
  assert.equal((await f.host.command('只读审查当前项目')).kind, 'success');
  assert.equal((await f.host.tool('read', 'existing.md')).executed, true);
  assert.equal((await f.host.tool('write', 'new.md', 'must not write')).executed, false);
  assert.deepEqual(await snapshot(f.root), before);
  assert.equal(f.agent.messages.length, 1);
  assert.match(f.agent.messages[0].content[0].text, /只读/);
  const resumed = f.adapter();
  await resumed.hooks.get('agent/created')({ agent: f.agent, source: 'resume' });
  assert.equal((await resumed.tool('write', 'new.md', 'must not write')).executed, false);
  assert.deepEqual(await snapshot(f.root), before);
});

test('native command text neither confirms nor requests document revision', async () => {
  const f = await fixture();
  await writeFile(path.join(f.root, 'fundev.yaml'), 'name: fixture\nplatform: cli\nfrontend: none\nbackend: python\n');
  assert.equal((await f.host.command('开发合成任务清单')).kind, 'success');
  await f.documents();
  const before = await snapshot(f.root);
  assert.equal((await f.host.command('确认文档 ' + '0'.repeat(64))).kind, 'error');
  assert.equal((await f.host.command('修改文档')).kind, 'error');
  assert.deepEqual(await snapshot(f.root), before);
});

for (const [commandName, input] of [
  ['fundev', '继续当前流程'],
  ['fundev-jam', '修改文档 命令备注不是返工内容'],
]) {
  test(`bound Core revision comment reaches the native followup: ${commandName}`, async () => {
    const f = await fixture({ commandName });
    await writeFile(path.join(f.root, 'fundev.yaml'), 'name: fixture\nplatform: cli\nfrontend: none\nbackend: python\n');
    assert.equal((await f.host.command('开发合成任务清单')).kind, 'success');
    await f.documents();
    const initial = f.agent.messages.length;
    assert.equal((await f.host.command('修改文档 命令备注不是返工内容')).kind, 'error');
    assert.equal(f.agent.messages.length, initial);
    await f.operator('revision_requested');
    const before = await snapshot(f.root);
    assert.equal((await f.host.command(input)).kind, 'success');
    assert.equal(f.agent.messages.length, initial + 1);
    const delivered = f.agent.messages.at(-1);
    assert.equal(delivered.role, 'user');
    assert.match(delivered.content[0].text, /补充失败路径/);
    assert.doesNotMatch(delivered.content[0].text, /命令备注不是返工内容/);
    assert.doesNotMatch(f.host.instructions(), /补充失败路径/);
    assert.deepEqual(await snapshot(f.root), before);
  });
}

test('only a current Core grant permits bounded edits; cancellation and cold recovery close it', async () => {
  const f = await fixture();
  await writeFile(path.join(f.root, 'fundev.yaml'), 'name: fixture\nplatform: cli\nfrontend: none\nbackend: python\n');
  await f.host.command('开发合成任务清单');
  const item = await f.documents();
  await f.operator('revision_requested');
  assert.equal((await f.host.command('继续当前流程')).kind, 'success');
  const stateBeforeEdits = await snapshot(path.join(f.root, '.fundev'));
  assert.equal((await f.host.tool('write', `output/${item}-prd.md`, '# Revised requirement')).executed, true);
  assert.equal((await f.host.tool('write', `output/${item}-architecture.md`, '# Revised architecture')).executed, true);
  assert.equal((await f.host.tool('write', 'source.py', 'must not write')).executed, false);
  assert.deepEqual(await snapshot(path.join(f.root, '.fundev')), stateBeforeEdits);
  f.host.hooks.get('agent/status')({ agent: f.agent, status: 'idle' });
  assert.equal((await f.host.tool('write', `output/${item}-uiux.md`, 'must wait after the turn')).executed, false);
  const resumed = f.adapter();
  await resumed.hooks.get('agent/created')({ agent: f.agent, source: 'resume' });
  assert.equal((await resumed.tool('write', `output/${item}-uiux.md`, 'not a renewed grant')).executed, false);
  await f.operator('pending_review');
  assert.equal((await f.host.tool('write', `output/${item}-uiux.md`, 'not allowed after cancellation')).executed, false);
  assert.equal((await f.host.command('继续当前流程')).kind, 'success');
  assert.equal((await f.host.tool('write', 'source.py', 'must remain blocked')).executed, false);
});

test('preview rework updates UIUX first, keeps document approval separate and returns to the preview gate', async () => {
  const f = await fixture();
  await writeFile(path.join(f.root, 'fundev.yaml'), 'name: fixture\nplatform: web\nfrontend: react\nbackend: python\n');
  await f.host.command('开发合成任务清单');
  const item = await f.documents();
  await f.ui('contract');
  await f.operator('confirmed');
  await f.host.command('继续当前流程');
  await mkdir(path.join(f.root, 'frontend'));
  assert.equal((await f.host.tool('write', 'frontend/index.html', '<title>Initial fixture</title>')).executed, true);
  await f.ui('revision_requested');
  await f.host.command('继续当前流程');
  assert.equal((await f.host.tool('write', 'frontend/index.html', 'too early')).executed, false);
  assert.equal((await f.host.tool('write', `output/${item}-uiux.md`, '# Revised UIUX')).executed, true);
  assert.equal((await f.host.tool('write', 'frontend/index.html', 'still needs document approval')).executed, false);
  await f.operator('confirmed');
  assert.equal((await f.inspect()).spec_ready, false);
  const beforeSpec = await readFile(path.join(f.root, 'frontend/index.html'), 'utf8');
  assert.equal((await f.host.tool('write', 'frontend/index.html', 'must wait for the current spec')).executed, false);
  assert.equal(await readFile(path.join(f.root, 'frontend/index.html'), 'utf8'), beforeSpec);
  await f.host.command('继续当前流程');
  assert.equal((await f.inspect()).spec_ready, true);
  const binding = JSON.parse(await readFile(path.join(f.root, '.fundev/workflow-state.json'), 'utf8')).dsh_spec_binding;
  const docs = JSON.parse(await readFile(path.join(f.root, '.fundev/review-state/document-confirmation.json'), 'utf8'));
  assert.equal(binding.docs_digest, docs.artifact_binding.digest);
  assert.equal((await f.host.tool('write', 'frontend/index.html', '<title>Revised fixture</title>')).executed, true);
  await f.ui('pending_review');
  const before = await snapshot(f.root);
  assert.equal((await f.host.tool('write', 'frontend/index.html', 'review must wait')).executed, false);
  assert.equal((await f.host.command('确认预览 ' + '0'.repeat(64))).kind, 'error');
  assert.deepEqual(await snapshot(f.root), before);
});

for (const timing of ['before-query', 'during-query']) {
  test(`normal cancellation closes the actual revision scope: ${timing}`, async () => {
    const f = await fixture();
    await writeFile(path.join(f.root, 'fundev.yaml'), 'name: fixture\nplatform: cli\nfrontend: none\nbackend: python\n');
    await f.host.command('开发合成任务清单');
    const item = await f.documents();
    await f.operator('revision_requested');
    await f.host.command('继续当前流程');
    assert.equal((await f.host.tool('write', `output/${item}-prd.md`, '# Current revision')).executed, true);
    const before = await snapshot(f.root);
    const cancellation = new AbortController();
    let timer;
    if (timing === 'before-query') cancellation.abort();
    else timer = setTimeout(() => cancellation.abort(), 10);
    assert.equal((await f.host.tool('write', `output/${item}-architecture.md`, 'cancelled', cancellation.signal)).executed, false);
    clearTimeout(timer);
    assert.equal((await f.host.tool('write', `output/${item}-architecture.md`, 'old range must be gone')).executed, false);
    assert.deepEqual(await snapshot(f.root), before);
    await f.operator('revision_requested');
    await f.host.command('继续当前流程');
    assert.equal((await f.host.tool('write', `output/${item}-architecture.md`, '# Rebound normal revision')).executed, true);
  });
}

for (const input of ['', '继续当前流程']) {
  test(`normal command cancellation revokes the cached range without a new followup: ${input || 'status'}`, async () => {
    const f = await fixture();
    await writeFile(path.join(f.root, 'fundev.yaml'), 'name: fixture\nplatform: cli\nfrontend: none\nbackend: python\n');
    await f.host.command('开发合成任务清单');
    const item = await f.documents();
    await f.operator('revision_requested');
    await f.host.command('继续当前流程');
    await f.host.tool('write', `output/${item}-prd.md`, '# Partial revision before command cancellation');
    const before = await snapshot(f.root);
    const count = f.agent.messages.length;
    const cancellation = new AbortController();
    const timer = setTimeout(() => cancellation.abort(), 10);
    try { await f.host.command(input, cancellation.signal); } catch (error) { assert.equal(error.name, 'AbortError'); }
    clearTimeout(timer);
    assert.equal(f.agent.messages.length, count);
    assert.equal((await f.host.tool('write', `output/${item}-architecture.md`, 'must not reuse command-cancelled scope')).executed, false);
    assert.deepEqual(await snapshot(f.root), before);
    await f.operator('revision_requested');
    await f.host.command('继续当前流程');
    assert.equal((await f.host.tool('write', `output/${item}-architecture.md`, '# Normal rebound revision')).executed, true);
  });
}

test('partial document revision resumes only after the existing Core entry rebinds its current version', async () => {
  const f = await fixture();
  await writeFile(path.join(f.root, 'fundev.yaml'), 'name: fixture\nplatform: cli\nfrontend: none\nbackend: python\n');
  await f.host.command('开发合成任务清单');
  const item = await f.documents();
  await f.operator('revision_requested');
  await f.host.command('继续当前流程');
  await f.host.tool('write', `output/${item}-prd.md`, '# Partial current document');
  f.host.hooks.get('agent/status')({ agent: f.agent, status: 'idle' });
  const cold = f.adapter();
  await cold.hooks.get('agent/created')({ agent: f.agent, source: 'resume' });
  assert.equal((await cold.tool('write', `output/${item}-architecture.md`, 'not rebound')).executed, false);
  await f.operator('revision_requested');
  await cold.command('继续当前流程');
  assert.equal((await cold.tool('write', `output/${item}-architecture.md`, '# Remaining approved revision')).executed, true);
  await f.operator('pending_review');
  assert.equal((await cold.tool('write', `output/${item}-uiux.md`, 'must wait again')).executed, false);
});

test('remaining preview work across idle uses current Core documents/spec and pending review without reusing the old range', async () => {
  const f = await fixture();
  await writeFile(path.join(f.root, 'fundev.yaml'), 'name: fixture\nplatform: web\nfrontend: react\nbackend: python\n');
  await f.host.command('开发合成任务清单');
  const item = await f.documents();
  await f.ui('contract');
  await f.operator('confirmed');
  await f.host.command('继续当前流程');
  await mkdir(path.join(f.root, 'frontend'));
  await f.host.tool('write', 'frontend/index.html', '<title>Initial fixture</title>');
  await f.ui('revision_requested');
  await f.host.command('继续当前流程');
  await f.host.tool('write', `output/${item}-uiux.md`, '# Finished UIUX revision');
  f.host.hooks.get('agent/status')({ agent: f.agent, status: 'idle' });
  const cold = f.adapter();
  await cold.hooks.get('agent/created')({ agent: f.agent, source: 'resume' });
  assert.equal((await cold.tool('write', 'frontend/index.html', 'not rebound')).executed, false);
  await f.operator('confirmed');
  await cold.command('继续当前流程');
  assert.equal((await f.inspect()).spec_ready, true);
  assert.equal((await cold.tool('write', 'frontend/index.html', 'old preview range is not reused')).executed, false);
  await f.previewStatus('pending_review');
  await cold.command('继续当前流程');
  assert.equal((await cold.tool('write', 'frontend/index.html', '<title>Current approved revision</title>')).executed, true);
  await f.ui('pending_review');
  assert.equal((await cold.tool('write', 'frontend/index.html', 'must wait at preview again')).executed, false);
});

test('a missing current specification never executes the remaining frontend write', async () => {
  const f = await fixture();
  await writeFile(path.join(f.root, 'fundev.yaml'), 'name: fixture\nplatform: web\nfrontend: react\nbackend: python\n');
  await f.host.command('开发合成任务清单');
  const item = await f.documents();
  await f.ui('contract');
  await f.operator('confirmed');
  await f.host.command('继续当前流程');
  await mkdir(path.join(f.root, 'frontend'));
  await f.host.tool('write', 'frontend/index.html', '<title>Initial fixture</title>');
  await f.ui('revision_requested');
  await f.host.command('继续当前流程');
  await f.host.tool('write', `output/${item}-uiux.md`, '# Current UIUX');
  await f.operator('confirmed');
  await f.host.command('继续当前流程');
  assert.equal((await f.inspect()).spec_ready, true);
  const { unlink } = await import('node:fs/promises');
  await unlink(path.join(f.root, `.fundev/changes/${item}/plan.md`));
  const current = await f.inspect();
  assert.equal(current.spec_ready, false);
  assert.equal(current.needs_spec, false);
  const before = await readFile(path.join(f.root, 'frontend/index.html'), 'utf8');
  assert.equal((await f.host.tool('write', 'frontend/index.html', 'must not execute stale specification')).executed, false);
  assert.equal(await readFile(path.join(f.root, 'frontend/index.html'), 'utf8'), before);
});

test('a native session can request but not approve handoff; cancellation releases on-demand work', async () => {
  const f=await fixture();
  await writeFile(path.join(f.root,'fundev.yaml'),'name: fixture\nplatform: cli\nfrontend: none\nbackend: python\n');
  assert.equal((await f.host.command('开发任务清单')).kind,'success');
  const owner=f.agent.id;
  const readState=async()=>JSON.parse(await readFile(path.join(f.root,'.fundev/workflow-state.json'),'utf8'));
  const started=await readState();
  const other=await fixture();
  other.agent.session.header.cwd=f.root;
  const hooks=new Map();
  const ctx={commands:{register(c){hooks.set(c.name,c.handler);}},tools:{register(){}},systemPrompt:{section(){}},
    workingDirectory:{get:()=>f.root},on(name,handler){hooks.set(name,handler)}};
  apply(ctx,{pythonExecutable:python});
  const invoke=rawInput=>hooks.get('fundev')({agent:other.agent,rawInput,signal:AbortSignal.timeout(18000)});
  const edit=async()=>hooks.get('tools/pre-execute')({agent:other.agent,name:'edit',arguments:{file_path:'new.py'}},()=>({kind:'host'}));
  assert.equal((await edit()).kind,'deny');
  const ticket=await invoke('申请交接');
  assert.equal(ticket.kind,'success',ticket.text);
  assert.equal((await readState()).dsh_binding.session_id,owner);
  const args=ticket.text.match(/--item (\S+) --revision (\d+) --request ([0-9a-f]+)/);
  assert.equal(args[1],started.work_item_id);
  const operate=async args=>run(python,['-I','-B','-m','fundev.cli','enforce',...args,'--host','dsh','--json','--confirm'],
    {cwd:f.root,windowsHide:true,timeout:25000});
  await operate(['handoff','--item',args[1],'--revision',args[2],'--request',args[3]]);
  assert.equal((await readState()).dsh_binding.session_id,other.agent.id);
  assert.equal((await f.host.tool('write','old.py','must not write')).executed,false);
  assert.equal((await invoke('继续当前流程')).kind,'success');
  assert.equal((await edit()).kind,'deny');
  await operate(['cancel','--item',args[1],'--revision',String((await readState()).revision)]);
  assert.equal((await edit()).kind,'host');
  assert.equal((await readState()).status,'cancelled');
});

test('DSH 0.4.1 configured Core still requires project-specific approval from a subdirectory', async () => {
  const f=await fixture();
  await mkdir(path.join(f.root,'src'));
  await mkdir(path.join(f.root,'.git/objects'),{recursive:true});
  await mkdir(path.join(f.root,'.git/refs'));
  await writeFile(path.join(f.root,'.git/HEAD'),'ref: refs/heads/main\n');
  f.agent.session.header.cwd=path.join(f.root,'src');
  let approved=false;
  const handlers = new Map();
  const ctx={commands:{register(c){handlers.set(c.name,c.handler);}},tools:{register(){}},systemPrompt:{section(){}},on(){},
    workingDirectory:{get:()=>f.agent.session.header.cwd},get:()=>({ask:({questions:[q]})=>{
      assert.ok(q.detail.includes(f.root));
      return {answers:[{id:q.id,selected:[approved?q.intent.approve:q.intent.reject]}]};
    }})};
  apply(ctx,{pythonExecutable:python});
  const call=()=>handlers.get('fundev')({agent:f.agent,rawInput:'开发新功能',signal:AbortSignal.timeout(30000)});
  const initial=await snapshot(f.root);
  assert.equal((await call()).kind,'error');
  assert.deepEqual(await snapshot(f.root),initial);
  approved=true;
  const result=await call();
  assert.equal(result.kind,'success',result.text);
  const receipt=JSON.parse(await readFile(path.join(f.root,'.fundev/install-manifest.json'),'utf8'));
  assert.equal(receipt.targets['deepseek-harness'].enforcement.mode,'on_demand');
  await assert.rejects(readFile(path.join(f.root,'src/.fundev/install-manifest.json')),{code:'ENOENT'});
});
