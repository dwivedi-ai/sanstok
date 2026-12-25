/** Where the person is inside the panel, and the way back: each step remembers its scrolling and which button had the focus. */
import { useCallback, useLayoutEffect, useRef, useState, type RefObject } from "react";
import type { WordRef } from "@/word/word";
import { pick, type Picked } from "./useOpenWord";

export type View =
  | { at: "word"; all?: boolean }
  /** `tile` is the id of a transformation; `table` the one beside its own that is shown now. */
  | { at: "form"; tile: string; table?: string }
  | { at: "made" }
  | { at: "rule"; id: string }
  | { at: "examples" };
interface Mark { focus: number; scroll: number }
interface Step { word: number; view: View; left?: Mark }
export interface Trail {
  picked: Picked;
  view: View;
  deeper: boolean;
  go: (view: View) => void;
  /** Opens another word inside the panel. */
  open: (word: WordRef) => void;
  back: () => void;
  /** Changes what is picked about the word, or how this step is shown, without a new step. */
  change: (picked: Partial<Picked>) => void;
  show: (view: View) => void;
}

const start = (word: WordRef): { words: Picked[]; steps: Step[] } => {
  const steps: Step[] = [{ word: 0, view: { at: "word", all: word.show === "forms" } }];
  if (word.show === "examples") steps.push({ word: 0, view: { at: "examples" } });
  else if (typeof word.show === "object") steps.push({ word: 0, view: { at: "form", tile: word.show.form } });
  return { words: [pick(word)], steps };
};
const stops = (root: HTMLElement) => [...root.querySelectorAll<HTMLElement>("button, a[href], [data-stop]")];
const scroller = (root: HTMLElement) => root.parentElement!;

/** `root` holds the content of the panel; what scrolls is its parent. */
export function useTrail(word: WordRef, root: RefObject<HTMLElement | null>): Trail {
  const [of, setOf] = useState(word);
  const [{ words, steps }, set] = useState(() => start(word));
  const moved = useRef<{ back?: Mark } | null>(null);
  if (of !== word) (setOf(word), set(start(word)));
  const top = steps[steps.length - 1]!, picked = words[top.word]!;

  useLayoutEffect(() => {
    const here = root.current, move = moved.current;
    moved.current = null;
    if (!here || !move) return;
    scroller(here).scrollTop = move.back?.scroll ?? 0;
    ((move.back && stops(here)[move.back.focus]) ?? here).focus({ preventScroll: true });
  }, [steps.length, root]);
  // A new word from the page starts at the top.
  useLayoutEffect(() => void (root.current && (scroller(root.current).scrollTop = 0)), [of, root]);

  const leave = useCallback((next: (words: number) => Omit<Step, "left">, more?: Picked) => {
    const here = root.current, left = here ? { focus: stops(here).indexOf(document.activeElement as HTMLElement), scroll: scroller(here).scrollTop } : undefined;
    moved.current = {};
    set(old => ({ words: more ? [...old.words, more] : old.words, steps: [...old.steps.slice(0, -1), { ...old.steps[old.steps.length - 1]!, left }, next(old.words.length)] }));
  }, [root]);
  return {
    picked,
    view: top.view,
    deeper: steps.length > 1,
    go: useCallback((view: View) => leave(() => ({ word: top.word, view })), [leave, top.word]),
    open: useCallback((ref: WordRef) => leave(words => ({ word: words, view: { at: "word" } }), pick(ref)), [leave]),
    back: useCallback(() => {
      const before = steps[steps.length - 2];
      if (!before) return;
      moved.current = { back: before.left };
      set(old => ({ words: old.words.slice(0, before.word + 1), steps: old.steps.slice(0, -1) }));
    }, [steps]),
    change: useCallback((some: Partial<Picked>) => set(old => ({ ...old, words: old.words.map((w, i) => (i === top.word ? { ...w, ...some } : w)) })), [top.word]),
    show: useCallback((view: View) => set(old => ({ ...old, steps: old.steps.map((s, i) => (i === old.steps.length - 1 ? { ...s, view } : s)) })), []),
  };
}
