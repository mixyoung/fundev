type Query = Record<string, string | number | boolean | undefined | null>;

interface RequestOptions {
  query?: Query;
  method?: string;
  body?: unknown;
  signal?: AbortSignal;
  headers?: Record<string, string>;
}

export const getApiKey = () => localStorage.getItem('fundevApiKey') || '';

export function apiUrl(path: string, query: Query = {}) {
  if (!path.startsWith('/api/') || path.includes('\\')) throw new Error('无效的控制台 API 路径');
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
  const apiKey = getApiKey();
  if (apiKey && !headers.has('X-Fundev-Key')) headers.set('X-Fundev-Key', apiKey);
  if (body !== undefined) headers.set('Content-Type', 'application/json');
  const response = await fetch(apiUrl(path, query), {
    method, signal, headers, redirect: 'error', cache: 'no-store',
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  if (!response.ok) {
    const payload = await response.json().catch(() => null);
    const detail = payload?.detail;
    const reason = typeof detail === 'string' ? detail : Array.isArray(detail)
      ? detail.map((entry) => entry.msg).filter(Boolean).join('；')
      : detail?.message;
    throw new Error(reason || `接口请求失败（HTTP ${response.status}）`);
  }
  return response;
}

export async function api<T = unknown>(path: string, options: RequestOptions = {}): Promise<T> {
  const response = await request(path, options);
  return response.json();
}

export async function archiveBytes(path: string, query: Query, signal: AbortSignal) {
  const response = await request(path, { query, signal });
  return new Uint8Array(await response.arrayBuffer());
}

export function errorText(error: unknown) {
  if (error instanceof TypeError) return '无法连接 Fundev 服务，请检查本机服务后重试。';
  return error instanceof Error ? error.message : String(error);
}
