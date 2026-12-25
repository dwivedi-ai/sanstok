/** Loads something from the program and keeps it, so that going back to a page shows it at once. */
import { useCallback, useEffect, useRef, useState, useSyncExternalStore } from "react";
import { address, api, asProblem, isAborted, type Address, type Answer, type Problem } from "./client";

export interface Loaded<T> {
  data: T | undefined;
  problem: Problem | undefined;
  loading: boolean;
  /** Asks again; the old answer stays on the screen until the new one is there. */
  reload: () => void;
}

const kept = new Map<string, unknown>();
const listeners = new Set<() => void>();
let round = 0;
/** After a change: forgets the answers whose address starts with one of these, and lets pages that show them ask again. */
export function forget(...starts: string[]): void {
  for (const key of kept.keys()) if (starts.some(s => key.startsWith(address(s)))) kept.delete(key);
  round += 1;
  listeners.forEach(tell => tell());
}
/** Puts in an answer that came another way, such as the settings after changing them. */
export function keep(path: string, value: unknown): void {
  kept.set(address(path), value);
  round += 1;
  listeners.forEach(tell => tell());
}
/** When the program answers again: everything on the screen that failed is asked once more. */
export function askAgain(): void {
  round += 1;
  listeners.forEach(tell => tell());
}
const subscribe = (tell: () => void) => (listeners.add(tell), () => void listeners.delete(tell));

interface Asked { path?: Record<string, unknown>; query?: Record<string, unknown> }
/** `path` null asks nothing yet. `input` may be a new object on every render. */
export function useGet<P extends Address<"get">>(path: P | null, input: Asked = {}): Loaded<Answer<P, "get">> {
  type T = Answer<P, "get">;
  const key = path === null ? null : address(path, input.path, input.query);
  const now = useSyncExternalStore(subscribe, () => round);
  const [again, setAgain] = useState(0);
  const [state, setState] = useState<{ key: string | null; data?: T; problem?: Problem }>({ key: null });
  const asked = useRef(input);
  asked.current = input;

  useEffect(() => {
    if (path === null || key === null) return;
    if (kept.has(key)) return;
    const stop = new AbortController();
    (api.get as (p: string, i: unknown) => Promise<T>)(path, { ...asked.current, signal: stop.signal }).then(
      data => {
        kept.set(key, data);
        setState({ key, data });
      },
      (e: unknown) => {
        if (!isAborted(e)) setState(old => ({ key, data: old.key === key ? old.data : undefined, problem: asProblem(e) }));
      },
    );
    return () => stop.abort();
  }, [path, key, now, again]);

  const data = key === null ? undefined : ((kept.get(key) as T | undefined) ?? (state.key === key ? state.data : undefined));
  const problem = state.key === key ? state.problem : undefined;
  const reload = useCallback(() => {
    if (key !== null && kept.has(key)) {
      setState({ key, data: kept.get(key) as T });
      kept.delete(key);
    }
    setAgain(n => n + 1);
  }, [key]);
  return { data, problem, loading: key !== null && data === undefined && !problem, reload };
}
