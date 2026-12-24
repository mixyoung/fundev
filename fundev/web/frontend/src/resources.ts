import { useCallback, useEffect, useRef, useState } from 'react';
import { api, errorText } from './api';

type Query = NonNullable<NonNullable<Parameters<typeof api>[1]>['query']>;
type Resource<T> = { key: string; data?: T; error?: string; loading: boolean; checked?: number };
type Request = { controller: AbortController; readers: number; promise: Promise<unknown> };
const inflight = new Map<string, Request>();

// Share concurrent reads, including the StrictMode mount probe. Never cache a write.
function acquire(key: string, path: string, query?: Query) {
  let current = inflight.get(key);
  if (!current) {
    const controller = new AbortController();
    const promise = api(path, { query, signal: controller.signal }).finally(() => {
      if (inflight.get(key)?.controller === controller) inflight.delete(key);
    });
    current = { controller, promise, readers: 0 };
    inflight.set(key, current);
  }
  const entry = current;
  let released = false;
  entry.readers++;
  return {
    promise: entry.promise,
    release() {
      if (released) return;
      released = true;
      entry.readers--;
      queueMicrotask(() => {
        if (!entry.readers && inflight.get(key) === entry) {
          inflight.delete(key);
          entry.controller.abort();
        }
      });
    },
  };
}

export function useApi<T>(path: string | undefined, query?: Query, pollMs = 0, revision = 0) {
  const params = JSON.stringify(query);
  const key = JSON.stringify([path, params]);
  const generation = useRef(0);
  const [attempt, setAttempt] = useState(0);
  const [state, setState] = useState<Resource<T>>({ key, loading: !!path });
  const refresh = useCallback(() => setAttempt((n) => n + 1), []);
  const setData = useCallback(
    (data: T) => {
      generation.current++;
      setState({ key, data, checked: Date.now(), loading: false });
    },
    [key],
  );
  useEffect(() => {
    if (!path) return;
    let timer = 0;
    let active = true;
    let request: ReturnType<typeof acquire> | undefined;
    const load = async () => {
      if (request || !active) return;
      clearTimeout(timer);
      const readGeneration = generation.current;
      request = acquire(JSON.stringify([key, attempt, revision]), path, params && JSON.parse(params));
      try {
        const data = (await request.promise) as T;
        if (active && readGeneration === generation.current) setData(data);
      } catch (error) {
        if (active && readGeneration === generation.current)
          setState((prev) => ({
            key,
            loading: false,
            error: errorText(error),
            ...(prev.key === key ? { data: prev.data, checked: prev.checked } : {}),
          }));
      } finally {
        request.release();
        request = undefined;
        if (pollMs && active)
          timer = window.setTimeout(() => {
            if (!document.hidden) void load();
          }, pollMs);
      }
    };
    const resume = () => {
      if (!document.hidden) void load();
    };
    void load();
    window.addEventListener('online', resume);
    if (pollMs) document.addEventListener('visibilitychange', resume);
    window.addEventListener('fundev-key', refresh);
    window.addEventListener('fundev-refresh', refresh);
    return () => {
      active = false;
      request?.release();
      clearTimeout(timer);
      window.removeEventListener('online', resume);
      document.removeEventListener('visibilitychange', resume);
      window.removeEventListener('fundev-key', refresh);
      window.removeEventListener('fundev-refresh', refresh);
    };
  }, [path, key, params, pollMs, attempt, revision, refresh, setData]);
  const current: Resource<T> = state.key === key ? state : { key, loading: !!path };
  return { ...current, refresh, setData };
}
