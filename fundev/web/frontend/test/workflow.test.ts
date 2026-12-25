import assert from 'node:assert/strict';
import { test } from 'node:test';
import { strToU8, zipSync } from 'fflate';
import { readDocument } from '../src/document';
import {
  type PipelineSummary,
  coreDocuments,
  pendingGate,
  phases,
  projectDocuments,
  stageHelp,
} from '../src/workflow';

test('the display follows the nine canonical stages', () => {
  assert.deepEqual(
    phases.map(([id]) => id),
    [
      'research',
      'docs',
      'docs_confirm',
      'spec',
      'frontend',
      'preview_confirm',
      'backend',
      'quality',
      'delivery',
    ],
  );
});

test('action cards reflect pending gates from server status', () => {
  const summary: PipelineSummary = {
    workflow_status: 'waiting_docs_confirmation',
    current_stage_id: 'confirmation_gate',
    current_stage_name: '核心文档确认',
    stages: [
      { id: 'confirmation_gate', canonical_id: 'docs_confirm', name: '核心文档确认', status: 'waiting' },
    ],
  };
  assert.equal(pendingGate(summary), 'docs');
  assert.equal(pendingGate({ ...summary, workflow_status: 'waiting_preview_confirmation' }), 'preview');
  assert.equal(pendingGate({ ...summary, workflow_status: 'missing_spec' }), undefined);
  assert.equal(pendingGate({ ...summary, workflow_status: 'waiting_baseline_confirmation' }), undefined);
  assert.equal(pendingGate(undefined), undefined);
});

test('core document selection uses exact server-bound artifacts across Windows path separators', () => {
  const current = {
    name: 'plan-prd.md',
    path: 'C:\\projects\\demo\\output\\plan-prd.md',
    relative_path: 'output/plan-prd.md',
    size_bytes: 100,
  };
  const unrelated = { ...current, path: 'C:/projects/demo/output/other/plan-prd.md' };
  const binding = { files: ['C:/projects/demo/output/plan-prd.md'] };
  const docs = coreDocuments(binding, [unrelated, current]);
  assert.equal(docs[0].artifact, current);
  assert.equal(docs[1].artifact, undefined);
  assert.equal(coreDocuments(undefined, [current])[0].artifact, undefined);
});

test('Markdown preview reads only the selected artifact path from the server ZIP', () => {
  const zip = zipSync({
    'output/actual-prd.md': strToU8('# 实际文档'),
    'output/old/actual-prd.md': strToU8('# 历史稿'),
  });
  assert.equal(readDocument(zip, 'output/actual-prd.md'), '# 实际文档');
  assert.throws(() => readDocument(zip, 'actual-prd.md'), /不含该文档/);
});

test('host projects use only the bound core files, without inventing a Web run', () => {
  const binding = { files: ['E:/demo/output/demo-prd.md', 'E:/demo/output/demo-ui-contract.json'] };
  const files = projectDocuments(binding);
  assert.equal(files.length, 1);
  assert.equal(files[0].relative_path, 'output/demo-prd.md');
  assert.equal(coreDocuments(binding, files).filter((doc) => doc.artifact).length, 1);
  assert.deepEqual(projectDocuments(), []);
  assert.ok(phases.every(([id]) => stageHelp[id]));
});
