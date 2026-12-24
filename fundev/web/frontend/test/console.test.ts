import { strokeFrom } from '../src/annotations';
import assert from 'node:assert/strict';
import { test } from 'node:test';
import { zipSync, strToU8 } from 'fflate';
import { readDocument } from '../src/document';
import { apiUrl, uncertain, ApiFailure } from '../src/api';
import {
  boundScreenshot,
  coreDocuments,
  matchingRun,
  filterRuns,
  readinessLabel,
  changedFields,
  settingKeys,
  safeSettings,
  validSettings,
  uninitialized,
} from '../src/workflow';

const run = { run_id: 'r-1', project_dir: 'C:/atlas', status: 'failed' };
test('a project or run mismatch fails closed, even with the same run number', () => {
  assert.equal(matchingRun(run, run), run);
  assert.equal(matchingRun(run, { ...run, project_dir: 'C:/another' }), undefined);
  assert.equal(matchingRun(run, { ...run, run_id: 'r-10' }), undefined);
  assert.equal(matchingRun(run, { run_id: run.run_id }), undefined);
});
test('screenshots must belong to the same endpoint and project', () => {
  const endpoint = '/api/workflow/ui-review/r-1/screenshot';
  const url = apiUrl(endpoint, { project_dir: run.project_dir });
  assert.equal(boundScreenshot(endpoint, url, run.project_dir), url);
  for (const other of [
    url + '&project_dir=a',
    url.replace('r-1', 'r-10'),
    'https://example.invalid' + url,
    url.replace('atlas', 'other'),
  ]) {
    assert.equal(boundScreenshot(endpoint, other, run.project_dir), undefined);
  }
});
test('ambiguous bindings and unsafe ZIP entries are not selected', () => {
  const item = { path: 'a/doc-prd.md', relative_path: 'doc-prd.md', name: 'doc-prd.md', size_bytes: 2 };
  assert.equal(coreDocuments({ files: [item.path] }, [item, item])[0].artifact, undefined);
  const zip = zipSync({ '../unsafe.md': strToU8('x') });
  assert.throws(() => readDocument(zip, '../unsafe.md'), /超出/);
});
test('server ordering is immutable and search is scoped to loaded history', () => {
  const history = Array.from({ length: 500 }, (_, i) => ({
    ...run,
    run_id: 'Run-' + i,
    updated_at: new Date(i * 1000).toISOString(),
  }));
  assert.equal(filterRuns(history, '', 'failed', 'latest')[0].run_id, 'Run-499');
  assert.equal(history[0].run_id, 'Run-0');
  assert.equal(filterRuns(history, 'run-499', '', 'server').length, 1);
  assert.equal(filterRuns(history.slice(0, 20), 'run-499', '', 'server').length, 0);
});
test('missing, conflicting or incomplete evidence never implies project approval', () => {
  const target = { target_version: '1.0.0', project_name: 'a' };
  const valid = { ...target, passed: true };
  for (const s of [
    readinessLabel(),
    readinessLabel(target),
    readinessLabel({ passed: true }),
    readinessLabel({ ...valid, blocked_unknowns: ['x'] }),
    readinessLabel(valid, { ...target, project_name: 'b' }),
    readinessLabel({ ...valid, failed_checks: ['x'] }),
  ]) {
    assert.doesNotMatch(s, /已通过/);
  }
  assert.match(readinessLabel(valid, target), /已通过/);
});
test('only explicit configuration fields can be submitted', () => {
  const original = {
    quality_gate: 90,
    host_compatibility_min_score: 80,
    host_compatibility_min_ready_hosts: 2,
    language_preferences: ['rust'],
    name: 'foo',
  };
  assert.equal(validSettings(original), true);
  assert.equal(validSettings({ ...original, quality_gate: NaN }), false);
  assert.equal(validSettings({ ...original, host_compatibility_min_ready_hosts: 51 }), false);
  assert.equal('name' in safeSettings(original), false);
  assert.deepEqual(changedFields(original, { ...original, name: 'bar', quality_gate: 91 }, settingKeys), {
    quality_gate: 91,
  });
});
test('unknown configuration and missing write receipts are not successes', () => {
  assert.equal(uninitialized('404: 项目未初始化'), true);
  assert.equal(uninitialized('访问失败，项目未初始化？'), false);
  assert.equal(uncertain(new ApiFailure(409, '冲突')), false);
  assert.equal(uncertain(new TypeError('offline')), true);
  assert.equal(uncertain(new ApiFailure(500, 'error')), true);
  assert.throws(() => apiUrl('/api/../sensitive'));
});

test('annotation shapes retain direction, negative extents and all sampled points', () => {
  const start = { x: 54, y: 90 },
    end = { x: 11, y: 1 },
    color = '#dc2626';
  const trace = { start, color, points: [start] };
  assert.deepEqual(strokeFrom({ ...trace, tool: 'rect' }, end), {
    tool: 'rect',
    color,
    ...start,
    w: -43,
    h: -89,
  });
  assert.deepEqual(strokeFrom({ ...trace, tool: 'arrow' }, end), {
    tool: 'arrow',
    color,
    x1: 54,
    y1: 90,
    x2: 11,
    y2: 1,
  });
  assert.deepEqual(strokeFrom({ ...trace, tool: 'brush' }, end), {
    tool: 'brush',
    color,
    points: [start, end],
  });
  assert.equal(trace.points.length, 1);
});
