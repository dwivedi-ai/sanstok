/** When the text is checked, and what became of it. Marks are only put on the text they were made for. */
import type { EditorView } from "@codemirror/view";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { asProblem, isAborted, type Problem } from "@/api/client";
import type { Bi } from "@/api/shapes";
import { useTell } from "@/parts/Toast";
import { useSettings } from "@/settings/settings";
import { count } from "@/text/language";
import { checker, type Checked } from "./check";
import { show } from "./editor";
import type { Mark } from "./marks";
import { sentenceAt } from "./text";

const REST = 4000;
const SHORT = 700;
export const marksText = (n: number): Bi => count(n, { hi: "{n} निशान", en: "{n} marks" }, { hi: "1 निशान", en: "1 mark" });
const NOTHING: Bi = { hi: "कोई गलती नहीं मिली", en: "No issues found" };

export interface Check {
  busy: boolean;
  problem: Problem | null;
  /** The last check that was finished; its text may have changed since. */
  last: Checked | null;
  /** Asked for by the person: the result is read out, and a wait or a failure is shown. */
  run: () => Promise<boolean>;
  /** After every change: checks by itself after a longer rest. */
  rest: () => void;
  /** The person leaves this place as it is. */
  dismiss: (mark: Mark) => void;
}
const isDone = (sentence: string) => /[।॥|.?!…]["'”’»›)\]}]*$/.test(sentence);

export function useCheck(view: { current: EditorView | null }, on: boolean): Check {
  const { announce } = useTell(), { style } = useSettings().settings;
  const [state, setState] = useState<Pick<Check, "busy" | "problem" | "last">>({ busy: false, problem: null, last: null });
  const check = useMemo(() => (void style, checker()), [style]);
  const stop = useRef<AbortController>(null), timer = useRef(0), asking = useRef(false), left = useRef(new Set<string>());

  const go = useCallback(async (asked: boolean): Promise<boolean> => {
    clearTimeout(timer.current);
    stop.current?.abort();
    const editor = view.current, mine = (stop.current = new AbortController());
    if (!editor || !on) return false;
    const { doc } = editor.state, text = doc.toString();
    asking.current ||= asked;
    if (asked) setState(old => ({ ...old, busy: true, problem: null }));
    const end = (now: (old: Pick<Check, "problem" | "last">) => Pick<Check, "problem" | "last">) => {
      asking.current = false;
      setState(old => ({ busy: false, ...now(old) }));
    };
    try {
      if (!/\p{L}/u.test(text)) return (end(() => ({ problem: null, last: null })), show.marks(editor, []), false);
      const last = await check(text, mine.signal);
      // The person went on writing: this answer is too late, and `rest` has set the next check.
      if (mine.signal.aborted || !editor.state.doc.eq(doc)) return false;
      // Nobody is told that a sentence is wrong while they are still in it.
      const here = asked ? null : sentenceAt(text, editor.state.selection.main.head), open = here && !isDone(here.text) ? here : null;
      const marks = last.marks.filter(m => !left.current.has(m.id) && !(open && m.from >= open.from && m.to <= open.to));
      show.marks(editor, marks);
      end(() => ({ problem: null, last }));
      if (asked) announce(marks.length ? marksText(marks.length) : NOTHING);
      return true;
    } catch (e) {
      if (!isAborted(e) && !mine.signal.aborted) end(old => ({ last: old.last, problem: asked ? asProblem(e) : old.problem }));
      return false;
    }
  }, [view, on, check, announce]);

  useEffect(() => () => (clearTimeout(timer.current), stop.current?.abort()), [go]);
  const run = useCallback(() => go(true), [go]);
  const rest = useCallback(() => {
    clearTimeout(timer.current);
    if (on) timer.current = window.setTimeout(() => void go(asking.current), asking.current ? SHORT : REST);
  }, [go, on]);
  const dismiss = useCallback((mark: Mark) => void left.current.add(mark.id), []);
  return useMemo(() => ({ ...state, run, rest, dismiss }), [state, run, rest, dismiss]);
}
