import test from 'node:test';
import assert from 'node:assert/strict';
import { combineHosts, findHosts, frontendChoices, rowsForStatus } from '../src/catalogView';
import { describeChanges } from '../src/workflow';

const tools = [
  { id: 'codex', name: 'Codex 桌面', category: 'assistant', aliases: ['桌面版'] },
  { id: 'codex-cli', name: 'Codex CLI', category: 'cli' },
  { id: 'vscode-copilot', name: 'GitHub Copilot', category: 'ide' },
];

test('An empty registration list is different from a failed check', () => {
  assert.deepEqual(
    combineHosts(tools, []).map((r) => r.status),
    Array(3).fill('absent'),
  );
  assert.deepEqual(
    combineHosts(tools, undefined).map((r) => r.status),
    Array(3).fill('unknown'),
  );
});

test('Merging retains old project entries without inventing a catalog or readiness', () => {
  const rows = combineHosts(tools, [
    { id: 'codex', ready: true },
    { id: 'codex-cli', ready: false },
    { id: 'old', ready: null },
  ]);
  assert.deepEqual(
    rows.map((r) => r.status),
    ['ready', 'issue', 'absent', 'unknown'],
  );
  assert.equal(rows[3].host, undefined);
  assert.equal(findHosts(rows, ' CODEX ', 'assistant', 'ready')[0].id, 'codex');
  assert.equal(findHosts(rows, '桌面版', 'all', 'all').length, 1);
  assert.equal(findHosts(rows, 'vscode', 'all', 'issue').length, 0);
  assert.equal(findHosts(rows, '', 'cli', 'issue')[0].id, 'codex-cli');
});

test('Target suggestions keep the current choice and do not mutate the pipeline catalog', () => {
  const original = [{ id: 'react', name: 'React' }];
  const choices = [
    ...original,
    { id: 'tauri', name: 'Tauri', platforms: ['desktop'] },
    { id: 'next', name: 'Next.js', platforms: ['web'] },
  ];
  assert.deepEqual(
    frontendChoices(choices, 'desktop', 'react', true).map((c) => c.id),
    ['react', 'tauri'],
  );
  assert.equal(frontendChoices(choices, 'desktop', 'react', false).length, 3);
  assert.equal(frontendChoices(original, 'web', 'react', true).length, 1);
  assert.equal(original.length, 1);
});

test('Industry changes are visible even with an unchanged custom domain', () => {
  const config = {
    language_preferences: [],
    quality_gate: 90,
    host_compatibility_min_score: 80,
    host_compatibility_min_ready_hosts: 1,
    domain: '设备接续',
  };
  assert.deepEqual(
    describeChanges(config, { ...config, industry: 'C' }, [], [], [{ id: 'C', name: '制造业' }]),
    ['所属行业 · 不限行业 → 制造业'],
  );
});

test('A repair keeps only the expanded result until the user closes it or changes filters', () => {
  const updated = combineHosts(tools, [{ id: 'codex', ready: true }]);
  for (const filter of ['absent', 'issue']) {
    const view = rowsForStatus(updated, filter, 'codex');
    assert.equal(view.retained, true);
    assert.equal(view.visible.filter(row => row.id === 'codex').length, 1);
    assert.equal(view.visible.find(row => row.id === 'codex')?.status, 'ready');
    assert.equal(rowsForStatus(updated, filter, '').visible.some(row => row.id === 'codex'), false);
  }
  assert.equal(rowsForStatus(updated, 'ready', 'codex').retained, false);
  assert.equal(rowsForStatus(updated.slice(1), 'issue', 'codex').visible.length, 0);
});
