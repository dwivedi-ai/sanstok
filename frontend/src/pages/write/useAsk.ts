/** Asks the program about a sentence and remembers the last answers, so that going back and forth in the panels does not wait. */
import { useCallback, useEffect, useRef, useState } from "react";
import { asProblem, isAborted, type Problem } from "@/api/client";
import type { Loaded } from "@/api/useGet";
import { useSettings } from "@/settings/settings";

const known = new Map<string, unknown>(), KEPT = 60;

/** `question` names what is asked, with all that the answer depends on. Null asks nothing. */
export function useAsk<T>(question: string | null, ask: (signal: AbortSignal) => Promise<T>): Loaded<T> {
  // Answers follow the person's way of joining words.
  const { style } = useSettings().settings, key = question && `${style}·${question}`;
  const [state, setState] = useState<{ key: string | null; data?: T; problem?: Problem }>({ key: null });
  const [again, setAgain] = useState(0);
  const latest = useRef(ask);
  latest.current = ask;
  useEffect(() => {
    if (key === null || known.has(key)) return;
    const stop = new AbortController();
    latest.current(stop.signal).then(
      data => {
        known.set(key, data);
        if (known.size > KEPT) known.delete(known.keys().next().value!);
        setState({ key, data });
      },
      (e: unknown) => void (isAborted(e) || setState({ key, problem: asProblem(e) })),
    );
    return () => stop.abort();
  }, [key, again]);
  const data = key === null ? undefined : ((known.get(key) as T | undefined) ?? (state.key === key ? state.data : undefined));
  const problem = state.key === key ? state.problem : undefined;
  const reload = useCallback(() => (setState({ key: null }), setAgain(n => n + 1)), []);
  return { data, problem, loading: key !== null && data === undefined && !problem, reload };
}
