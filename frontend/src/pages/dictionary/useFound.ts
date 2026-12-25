/** Searching while the person types: waits for a short pause, drops answers that come too late, and keeps the old ones until the new are there. */
import { useEffect, useMemo, useRef, useState } from "react";
import type { Problem } from "@/api/client";
import type { SearchResult } from "@/api/shapes";
import { useGet } from "@/api/useGet";
import { sortHits, type Found } from "./found";

const PAUSE = 120;
const LIMIT = 30;
export interface Search {
  /** What the answer on the screen belongs to; empty when there is none. */
  query: string;
  found?: Found;
  /** The answer on the screen is still the one for an earlier text. */
  old: boolean;
  problem?: Problem;
  retry: () => void;
}
export const searchOf = (query: string) => ({ query: { q: query, limit: LIMIT } });
export function useFound(text: string): Search {
  const wanted = text.trim().normalize("NFC"), [query, setQuery] = useState(wanted), last = useRef<SearchResult>(undefined);
  useEffect(() => {
    const timer = setTimeout(() => setQuery(wanted), wanted ? PAUSE : 0);
    return () => clearTimeout(timer);
  }, [wanted]);
  const loaded = useGet(query ? "/dictionary/search" : null, searchOf(query));
  if (loaded.data) last.current = loaded.data;
  else if (!wanted || loaded.problem) last.current = undefined;
  const shown = wanted ? last.current : undefined;
  const found = useMemo(() => shown && sortHits(shown), [shown]);
  return { query: shown?.query ?? "", found, old: query !== wanted || !loaded.data, problem: wanted ? loaded.problem : undefined, retry: loaded.reload };
}
