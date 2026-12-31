import assert from 'node:assert/strict';
import { copyFile, mkdir, mkdtemp, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import path from 'node:path';
import test from 'node:test';
import { apply } from '../../fundev/integrations/dsh_plugin/index.js';

async function fixture(t,pythonExecutable=process.env.FUNDEV_DSH_TEST_PYTHON) {
  const root = await mkdtemp(path.join(tmpdir(), 'fundev-gate-'));
  t.after(() => rm(root, { recursive: true, force: true }));
  const hooks = new Map();
  const agent = {
    id: 'test',
    session: { header: { id: 'test', cwd: root }, snapshotEvents: () => [] },
  };
  let cwd = root;
  apply({
    commands: { register() {} }, tools: { getRegistration:()=>({parameters:{properties:{workdir:{},timeoutMs:{}}}}), register(tool) { hooks.set(tool.name,tool); }, guard(fn) { hooks.set('guard',fn); } }, systemPrompt: { section() {} },
    workingDirectory: { get: () => cwd }, on(name, fn) { hooks.set(name, fn); },
  }, {pythonExecutable});
  const put = async (name, data) => {
    const file = path.join(root, name);
    await mkdir(path.dirname(file), { recursive: true });
    await writeFile(file, data);
  };
  const run = async (name, next = async () => ({ kind: 'allow' })) =>
    hooks.get('tools/pre-execute')({ name, agent, arguments: { file_path: 'probe.txt' } }, next);
  return { root, put, run, agent, hooks, chdir(dir) { cwd = dir; } };
}

async function putReceipt(root) {
  await mkdir(path.join(root,'.fundev'),{recursive:true});
  await writeFile(path.join(root,'.fundev/install-manifest.json'),receipt(true));
}

const receipt = project => JSON.stringify({
  targets: { 'deepseek-harness': { scopes: { project, global: true } } },
});

test('project enrollment gates writes before the first command and follows removal', async t => {
  const { root, put, run, chdir } = await fixture(t);
  const manifest = '.fundev/install-manifest.json';
  await put(manifest, receipt(true));
  await mkdir(path.join(root, 'src'));
  chdir(path.join(root, 'src'));
  for (const name of ['write', 'edit', 'apply_patch', 'bash', 'run_code', 'unknown_writer']) {
    const result = await run(name, () => assert.fail('must not dispatch a write'));
    assert.equal(result.kind, 'deny');
    assert.match(result.reason, /未绑定.*工作项/);
    if (name === 'run_code') assert.match(result.reason, /原生工具模式/);
    assert.match(result.reason, /\/fundev-jam/);
  }
  for (const name of ['read', 'read_image', 'glob', 'grep', 'fundev_status', 'skill']) {
    assert.equal((await run(name)).kind, 'allow');
  }
  await put(manifest, '{"targets":{}}');
  assert.equal((await run('write')).kind, 'allow');
});

test('a locally bound session cannot delegate its grant to PTC or another host', async t => {
  const { root, agent, hooks } = await fixture(t);
  agent.session.snapshotEvents = () => [
    { type: 'command/run', data: { source: { kind: 'user' }, commandId: '1', name: 'fundev', args: 'demo' } },
    { type: 'command/done', data: { commandId: '1', kind: 'success', text: 'Fundev 已绑定 DSH 工作项 dsh-01234567890123456789。' } },
  ];
  const guard = hooks.get('tools/pre-execute');
  const next = () => assert.fail('must not dispatch');
  assert.match((await guard({ agent, name: 'run_code' }, next)).reason, /原生工具模式/);
  assert.equal((await guard({ agent, name: 'fundev_status', host: { id: 'other', cwd: root } }, next)).kind, 'deny');
  assert.equal((await guard({ agent, name: 'fundev_status' }, () => ({ kind: 'allow' }))).kind, 'allow');
});

test('ordinary workspaces and other host installs keep their own tool policy', async t => {
  const { run, put } = await fixture(t);
  const next = async () => ({ kind: 'host-decision' });
  assert.equal((await run('write', next)).kind, 'host-decision');
  await put('.fundev/install-manifest.json', '{"targets":{"codex":{"scopes":{"project":true}}}}');
  await put('AGENTS.local.md', 'Fundev notes without a managed section');
  await put('.dsh/skills/fundev/SKILL.md', 'Local notes');
  await put('.fundev/workflow-state.json', '{"work_item_id":"other"}');
  for (const name of ['write', 'edit', 'bash', 'apply_patch', 'run_code']) {
    assert.equal((await run(name, next)).kind, 'host-decision');
  }
  await put('.fundev/install-manifest.json', receipt(false));
  assert.equal((await run('write', next)).kind, 'host-decision');
});

test('a damaged project receipt is not silently treated as a successful opt-out', async t => {
  const { run, put } = await fixture(t);
  await put('.fundev/install-manifest.json', '{');
  await put('AGENTS.local.md', '<!-- BEGIN FUNDEV DSH -->\r\nrules\r\n<!-- END FUNDEV DSH -->\r\n');
  assert.equal((await run('write')).kind, 'deny');
});

test('a residual protocol alone does not enroll a project', async t => {
  const { run, put } = await fixture(t);
  await put('.fundev/workflow-state.json', JSON.stringify({
    dsh_binding: { protocol: 'dsh-v1', session_id: 'another' },
  }));
  assert.equal((await run('write')).kind, 'allow');
});

for (const name of ['fundev', 'fundev-jam']) {
  test('checked-in skill alone leaves an ordinary workspace alone: ' + name, async t => {
    const { run, root } = await fixture(t);
    const file = '.dsh/skills/' + name + '/SKILL.md';
    await mkdir(path.dirname(path.join(root, file)), { recursive: true });
    await copyFile(new URL('../../' + file, import.meta.url), path.join(root, file));
    assert.equal((await run('edit')).kind, 'allow');
    await putReceipt(root);
    assert.equal((await run('edit')).kind, 'deny');
  });
}

test('DSH-01/02/03 a workspace switch is scoped to the actual target and guard rechecks approval', async t => {
  const a=await fixture(t), b=await fixture(t);
  await putReceipt(a.root);
  await mkdir(path.join(a.root,'src'));
  const call=(name,args)=>a.hooks.get('tools/pre-execute')({agent:a.agent,name,arguments:args},()=>({kind:'next'}));
  a.chdir(path.join(a.root,'src'));
  a.agent.session.header.cwd=path.join(a.root,'src');
  assert.equal((await call('edit',{file_path:'a.txt'})).kind,'deny');
  assert.equal((await call('edit',{file_path:path.join(b.root,'notes.md')})).kind,'next');
  const query = () => a.hooks.get('fundev_status').execute({}, {agent:a.agent});
  assert.equal((await query()).policy.mode,'strict');
  a.chdir(b.root);
  assert.equal((await call('edit',{file_path:'b.txt'})).kind,'next');
  assert.equal((await query()).policy.decision,'host');
  const cross=path.join(a.root,'a.txt');
  assert.equal((await call('edit',{file_path:cross})).kind,'deny');
  assert.equal((await call('apply_patch',{input:'*** Update File: local\n*** Move to: '+cross})).kind,'deny');
  const exec={agent:a.agent,name:'write',arguments:{file_path:'b.txt'}};
  await a.hooks.get('tools/pre-execute')(exec,()=>({kind:'next'}));
  assert.equal(a.hooks.get('guard')(exec),undefined);
  await putReceipt(b.root);
  assert.match(a.hooks.get('guard')(exec),/重新发起/);
});

test('DSH-04/07 idle on demand, strict queries and explicit opt out', async t=>{
  const {put,hooks,agent,run}=await fixture(t);
  const mode=m=>put('.fundev/install-manifest.json',JSON.stringify({
    targets:{'deepseek-harness':{scopes:{project:true},enforcement:{mode:m,revision:1}}}
  }));
  await mode('on_demand');
  assert.equal((await run('edit')).kind,'allow');
  await mode('strict');
  const bash=command=>hooks.get('tools/pre-execute')({agent,name:'bash',arguments:{command}},()=>({kind:'host'}));
  for(const command of ['git status','git status -sb','git log --oneline -3']) assert.equal((await bash(command)).kind,'host');
  for(const command of ['git status && echo foo','git status >out','git status\n','git log --output=f']) assert.equal((await bash(command)).kind,'deny');
  await mode('off');
  assert.equal((await run('edit')).kind,'allow');
});

test('DSH-01 released fragments and managed file residue cannot take over a project', async t=>{
  const {run,put}=await fixture(t);
  await put('AGENTS.local.md','<!-- BEGIN FUNDEV DSH -->\nmanaged\n<!-- END FUNDEV DSH -->');
  await put('.fundev/install-manifest.json',receipt(false));
  await put('.fundev/workflow-state.json',JSON.stringify({status:'released',dsh_binding:{protocol:'dsh-v1'}}));
  assert.equal((await run('bash')).kind,'allow');
});

test('DSH-041 protects the real patch paths, home expansion and nested records',async t=>{
  const a=await fixture(t), b=await fixture(t);
  await putReceipt(a.root);
  await a.put('src/.git','');
  await a.put('src/.fundev/install-manifest.json','{"targets":{"deepseek-harness":{}}}');
  const file=path.join(a.root,'src','f.py');
  const call=(name,args)=>b.hooks.get('tools/pre-execute')({agent:b.agent,name,arguments:args},()=>({kind:'host'}));
  for (const op of ['Add File','Delete File','Update File','Move to']) {
    const input='*** Begin Patch\n  *** '+op+': '+file+'\n+sample\n*** End Patch\n';
    assert.equal((await call('apply_patch',{input})).kind,'deny');
  }
  await a.put('.git/objects/marker','');
  await a.put('.git/refs/marker','');
  await a.put('.git/HEAD','ref: refs/heads/main\n');
  await a.put('src/.git','gitdir: ../.git');
  assert.equal((await call('edit',{file_path:file})).kind,'deny');
  const old=[process.env.HOME,process.env.USERPROFILE];
  try {
    process.env.HOME=process.env.USERPROFILE=path.dirname(a.root);
    assert.equal((await call('edit',{file_path:'~/'+path.basename(a.root)+'/src/f.py'})).kind,'deny');
  } finally {
    for (const [i,key] of ['HOME','USERPROFILE'].entries()) {
      if(old[i]===undefined) delete process.env[key]; else process.env[key]=old[i];
    }
  }
  assert.equal((await call('str_replace_editor',{path:file,command:'view'})).kind,'host');
  assert.equal((await call('str_replace_editor',{path:file,command:'insert'})).kind,'deny');
  await a.put('src/.fundev/install-manifest.json',JSON.stringify({targets:{'deepseek-harness':{scopes:{project:true},enforcement:{mode:'off',revision:1}}}}));
  assert.equal((await call('edit',{file_path:file})).kind,'deny');
});

test('DSH-041 rechecks query eligibility during approval and rejects persistent shells',async t=>{
  const {root,agent,put,hooks}=await fixture(t);
  await putReceipt(root);
  await put('.git/config','[core]\n\tbare = false\n');
  const exec={name:'pwsh',agent,arguments:{command:'git status',timeoutMs:2000}};
  assert.equal(await hooks.get('tools/pre-execute')(exec,()=>true),true);
  await put('.git/config','[core]\n\tfsmonitor = example\n');
  assert.match(hooks.get('guard')(exec),/重新发起/);
  const {readQuery}=await import('../../fundev/integrations/dsh_plugin/policy.js');
  assert.equal(readQuery({...exec,arguments:{command:'pwd'}},root,
    {getRegistration:()=>({parameters:{properties:{command:{}}}})}),false);
});

test('DSH-041 an expired one-turn review never binds an ordinary session on restart',async t=>{
  const {run,agent,hooks}=await fixture(t);
  agent.session.snapshotEvents=()=>[
    {type:'command/run',data:{source:{kind:'user'},commandId:'1',name:'fundev',args:'只读审查'}},
    {type:'command/done',data:{commandId:'1',kind:'success',text:'Fundev 本轮只读。'}},
    {type:'turn/end',data:{}},
  ];
  await hooks.get('agent/created')({agent,source:'resume'});
  assert.equal((await run('write')).kind,'allow');
});

test('DSH-041 state, confirmation, document and Spec changes invalidate a pending grant',async t=>{
  const {root,put}=await fixture(t);
  const {observation}=await import('../../fundev/integrations/dsh_plugin/policy.js');
  const item='dsh-00000000000000000000';
  const signature=()=>observation(root,{name:'write',arguments:{file_path:'foo.py'}},item).key;
  for (const file of ['.fundev/review-state/document-confirmation.json','output/'+item+'-prd.md',
    '.fundev/changes/'+item+'/tasks.md','.fundev/review-state/preview-confirmation.json']) {
    const before=signature();
    await put(file,'changed');
    assert.notEqual(signature(),before,file);
  }
});

test('disabled vacant workspaces do not depend on the interpreter',async t=>{
  const {run,put}=await fixture(t,'missing');
  await put('.fundev/install-manifest.json',JSON.stringify({targets:{'deepseek-harness':{
    scopes:{project:true},enforcement:{mode:'off',revision:1}}}}));
  assert.equal((await run('edit')).kind,'allow');
  await put('.fundev/workflow-state.json','{');
  assert.equal((await run('edit')).kind,'deny');
});
