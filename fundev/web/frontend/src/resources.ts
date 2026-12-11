import { useCallback, useEffect, useState } from 'react';
import { api, errorText } from './api';

type Query = NonNullable<NonNullable<Parameters<typeof api>[1]>['query']>;

interface ResourceState<T> {
  data?: T;
  error?: string;
  loading: boolean;
}

export function useApi<T>(path: string | undefined, query?: Query, pollMs = 0, revision = 0) {
  const queryKey = JSON.stringify(query);
  const resourceKey = JSON.stringify([path, queryKey]);
  const [attempt, setAttempt] = useState(0);
  const [state, setState] = useState<ResourceState<T> & { key: string }>({
    key: resourceKey, loading: Boolean(path),
  });
  const refresh = useCallback(() => setAttempt((value) => value + 1), []);
  useEffect(() => {
    if (!path) return;
    const controller = new AbortController();
    let timer: number | undefined;

    async function load() {
      if (!path) return;
      try {
        const data = await api<T>(path, { query: queryKey ? JSON.parse(queryKey) : undefined, signal: controller.signal });
        if (!controller.signal.aborted) setState({ key: resourceKey, data, loading: false });
      } catch (error) {
        if (!controller.signal.aborted) {
          setState((previous) => ({
            key: resourceKey, data: previous.key === resourceKey ? previous.data : undefined,
            error: errorText(error), loading: false,
          }));
        }
      } finally {
        if (pollMs && !controller.signal.aborted) timer = window.setTimeout(load, pollMs);
      }
    }

    void load();
    return () => {
      controller.abort();
      window.clearTimeout(timer);
    };
  }, [path, queryKey, resourceKey, pollMs, attempt, revision]);
  const current: ResourceState<T> = state.key === resourceKey ? state : { loading: Boolean(path) };
  return { ...current, refresh };
}
