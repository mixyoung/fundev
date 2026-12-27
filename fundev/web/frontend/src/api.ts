type Query = Record<string, string | number | boolean | undefined | null>;

interface RequestOptions {
  query?: Query;
  method?: string;
  body?: unknown;
  signal?: AbortSignal;
  headers?: Record<string, string>;
}

let pairedKey = '';
export let pairingError = '';
export function sessionKey() {
  try {
    return pairedKey || sessionStorage.getItem('fundevSessionKey') || '';
  } catch {
    return pairedKey;
  }
}

export function clearSession() {
  pairedKey = '';
  pairingError = '';
  try {
    sessionStorage.removeItem('fundevSessionKey');
  } catch {
    /* Memory-only tab. */
  }
}

// Run once before React mounts. The one-time ticket never appears in request URLs.
export async function pairFromTerminal() {
  if (!location.hash.startsWith('#pair=')) return;
  const ticket = location.hash.slice(6);
  history.replaceState(null, '', location.pathname + location.search);
  try {
    const response = await fetch('/api/session/pair', {
      method: 'POST',
      headers: { 'X-Fundev-Pair': ticket },
      redirect: 'error',
      cache: 'no-store',
      signal: AbortSignal.timeout(8000),
    });
    if (!response.ok) throw new Error();
    const payload = await response.json();
    if (typeof payload?.key !== 'string' || !payload.key) throw new Error();
    pairedKey = payload.key;
    try {
      sessionStorage.setItem('fundevSessionKey', pairedKey);
    } catch {
      /* The current page can still use the in-memory session. */
    }
  } catch {
    pairingError =
      '未能完成授权。链接仅可使用一次，5 分钟内有效。请回到已授权的标签页，或重启 fundev web 获取新链接。';
  }
}

export function getApiKey() {
  try {
    return localStorage.getItem('fundevApiKey') || '';
  } catch {
    return '';
  }
}

export class ApiFailure extends Error {
  constructor(
    public status: number,
    message: string,
  ) {
    super(message);
  }
}
export function uncertain(error: unknown) {
  return !(error instanceof ApiFailure) || error.status >= 500 || error.status === 408;
}
export function writeError(error: unknown) {
  return (uncertain(error) ? '提交结果未知，请先核对。' : '未能提交。') + errorText(error);
}

export function apiUrl(path: string, query: Query = {}) {
  if (path.includes('..') || !path.startsWith('/api/') || path.includes('\\'))
    throw new Error('无效的控制台 API 路径');
  const params = new URLSearchParams();
  for (const [key, value] of Object.entries(query)) {
    if (value !== undefined && value !== null) params.set(key, String(value));
  }
  const search = params.toString();
  return search ? `${path}?${search}` : path;
}

async function request(path: string, options: RequestOptions) {
  const { query, body, method = 'GET', signal } = options;
  const headers = new Headers(options.headers);
  const apiKey = sessionKey() || getApiKey();
  if (apiKey && !headers.has('X-Fundev-Key')) headers.set('X-Fundev-Key', apiKey);
  if (body !== undefined) headers.set('Content-Type', 'application/json');
  const timeout = AbortSignal.timeout(
    path === '/api/health'
      ? 8000
      : path.startsWith('/api/release/')
        ? 600000
        : method !== 'GET' || /archive|doctor|validate/.test(path)
          ? 120000
          : 45000,
  );
  const response = await fetch(apiUrl(path, query), {
    method,
    signal: signal ? AbortSignal.any([signal, timeout]) : timeout,
    headers,
    redirect: 'error',
    cache: 'no-store',
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  if (!response.ok) {
    const payload = await response.json().catch(() => null);
    const detail = payload?.detail;
    const reason =
      typeof detail === 'string'
        ? detail
        : Array.isArray(detail)
          ? detail
              .map((entry) => entry.msg)
              .filter(Boolean)
              .join('；')
          : detail?.message;
    const message =
      response.status === 429
        ? '请求过于频繁，请稍后重试。'
        : response.status === 401
          ? '未获授权。请打开终端的一次性链接，或在设置中核对 API 密钥。'
          : response.status === 403
            ? '当前操作权限不足。'
            : reason || `接口请求失败（HTTP ${response.status}）`;
    throw new ApiFailure(response.status, apiKey ? message.replaceAll(apiKey, '••••') : message);
  }
  return response;
}

export async function api<T = unknown>(path: string, options: RequestOptions = {}): Promise<T> {
  const response = await request(path, options);
  return response.json();
}

// Reading and downloading use the same archive. Some Windows clients return
// an empty 204 for ordinary ZIP attachments. Ask for a single complete range;
// servers without range support may still return the entire file as a 200.
export async function archiveBlob(path: string, query: Query, signal: AbortSignal) {
  const response = await request(path, { query, signal, headers: { Range: 'bytes=0-' } });
  if (response.status === 204) throw new Error('未收到项目归档，请检查浏览器下载设置后重试。');
  const blob = await response.blob();
  if (!blob.size) throw new Error('未收到项目归档，请重试。');
  const range = response.headers.get('Content-Range');
  if (response.status === 206 || range !== null) {
    const match = /^bytes 0-(\d+)\/(\d+)$/i.exec(range ?? '');
    if (!match || Number(match[1]) !== blob.size - 1 || Number(match[2]) !== blob.size)
      throw new Error('归档不完整，请重新获取。');
  } else if (response.status !== 200) {
    throw new Error('服务未返回完整归档。');
  }
  const signature = new Uint8Array(await blob.slice(0, 4).arrayBuffer());
  if (
    blob.type.split(';')[0] !== 'application/zip' ||
    signature[0] !== 0x50 ||
    signature[1] !== 0x4b ||
    !((signature[2] === 3 && signature[3] === 4) || (signature[2] === 5 && signature[3] === 6))
  ) {
    throw new Error('项目归档格式无效，请重新获取。');
  }
  return blob;
}

export async function archiveBytes(path: string, query: Query, signal: AbortSignal) {
  const blob = await archiveBlob(path, query, signal);
  return new Uint8Array(await blob.arrayBuffer());
}

export function errorText(error: unknown) {
  if (error instanceof Error && error.name === 'TimeoutError')
    return '请求超时，服务可能仍在处理其他任务。请稍后重试。';
  if (error instanceof TypeError) return '无法连接 Fundev 服务，请检查本机服务后重试。';
  return error instanceof Error ? error.message : String(error);
}

export async function annotationBlob(id: string, dir: string, signal: AbortSignal) {
  const response = await request('/api/design/capture/' + encodeURIComponent(id), {
    query: { project_dir: dir },
    signal,
  });
  return response.blob();
}
