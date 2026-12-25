import { useEffect, useMemo, useState } from "react";
import { sentenceAt, type SentenceAt } from "./text";

const TYPING = 700, MOVING = 120;
/** The sentence at the caret, once the person has rested in it: the panels never follow every letter.
    A panel that has just been opened (`panel` is another one) does not wait: it speaks of what stands there now. */
export function useSentence(text: string, head: number, panel: unknown): SentenceAt | null {
  const now = useMemo(() => sentenceAt(text, head), [text, head]);
  const [state, setState] = useState({ now, text, panel });
  if (state.panel !== panel) setState({ now, text, panel });
  const same = state.now?.text === now?.text && state.now?.from === now?.from;
  useEffect(() => {
    if (same) return;
    const timer = window.setTimeout(() => setState({ now, text, panel }), state.text === text ? MOVING : TYPING);
    return () => clearTimeout(timer);
  });
  return state.now;
}
