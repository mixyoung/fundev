import assert from 'node:assert/strict';
import { test } from 'node:test';
import { strToU8, zipSync } from 'fflate';
import { archiveBytes } from '../src/api';
import { readDocument } from '../src/document';

const path = '/api/workflow/artifacts/run-23/archive';
const query = { project_dir: 'E:/项目 目录' };
const name = 'output/atlas-prd.md';
const zip = zipSync({ [name]: strToU8('可阅读的内容') });
const range = 'bytes 0-' + (zip.length - 1) + '/' + zip.length;
function reply(status: number, contentRange?: string, type = 'application/zip') {
  const headers = new Headers({ 'Content-Type': type });
  if (contentRange) headers.set('Content-Range', contentRange);
  return new Response(status === 204 ? null : new Uint8Array(zip), { status, headers });
}

test('archive requests the entire range and accepts complete 206 or 200 replies', async (t) => {
  const signal = new AbortController().signal;
  const mock = t.mock.method(globalThis, 'fetch', async () => reply(206, range));
  const bytes = await archiveBytes(path, query, signal);
  const [url, init] = mock.mock.calls[0].arguments;
  assert.ok(init);
  assert.equal(new Headers(init.headers).get('Range'), 'bytes=0-');
  assert.equal(url, path + '?' + new URLSearchParams(query).toString());
  assert.equal(init.redirect, 'error');
  assert.equal(readDocument(bytes, name), '可阅读的内容');
  mock.mock.mockImplementation(async () => reply(200));
  assert.deepEqual(await archiveBytes(path, query, signal), bytes);
});

test('archive rejects empty, partial and unexpected responses before extraction', async (t) => {
  const mock = t.mock.method(globalThis, 'fetch', async () => reply(204));
  const read = () => archiveBytes(path, query, new AbortController().signal);
  await assert.rejects(read, /未收到项目归档/);
  for (const header of [undefined, 'bytes 1-3/4', 'bytes 0-1/10', 'bytes 0-1/2', 'bytes 0-1/*']) {
    mock.mock.mockImplementation(async () => reply(206, header));
    await assert.rejects(read, /归档不完整/);
  }
  mock.mock.mockImplementation(async () => reply(200, undefined, 'text/html'));
  await assert.rejects(read, /归档格式/);
  mock.mock.mockImplementation(
    async () => new Response('not a zip', { headers: { 'Content-Type': 'application/zip' } }),
  );
  await assert.rejects(read, /归档格式/);
  mock.mock.mockImplementation(async () => new Response(null, { status: 401 }));
  await assert.rejects(read, /密钥/);
  assert.equal(mock.mock.callCount(), 9);
});
