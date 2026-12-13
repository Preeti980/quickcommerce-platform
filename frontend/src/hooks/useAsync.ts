import { useCallback, useEffect, useRef, useState } from "react";

interface AsyncState<T> { data: T | null; loading: boolean; error: string | null; reload: () => void }

/** Runs `fn` on mount and whenever `deps` change. Ignores stale responses (fast typing, route changes). */
export function useAsync<T>(fn: () => Promise<T>, deps: unknown[] = [], enabled = true): AsyncState<T> {
  const [data, setData] = useState<T | null>(null);
  const [loading, setLoading] = useState(enabled);
  const [error, setError] = useState<string | null>(null);
  const [tick, setTick] = useState(0);
  const latest = useRef(0);

  useEffect(() => {
    if (!enabled) return;
    const id = ++latest.current;
    setLoading(true);
    setError(null);
    fn()
      .then((d) => latest.current === id && setData(d))
      .catch((e: Error) => latest.current === id && setError(e.message))
      .finally(() => latest.current === id && setLoading(false));
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [...deps, tick, enabled]);

  const reload = useCallback(() => setTick((t) => t + 1), []);
  return { data, loading, error, reload };
}
