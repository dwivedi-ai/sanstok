/** The word whose details are open. Any Sanskrit word on any page opens the same panel. */
import { createContext, lazy, Suspense, useCallback, useContext, useEffect, useMemo, useState, type ReactNode } from "react";
import { useLocation } from "wouter";
import type { Features, Sa, VerbSpec } from "@/api/shapes";

export interface WordRef {
  /** As it stands in the text, without punctuation. */
  text: string;
  /** The id of its dictionary entry, where it is known. Otherwise the panel looks the word up. */
  id?: string;
  /** The sentence it stands in and its place there (code points), so that it is read in its context. */
  line?: string;
  at?: number;
  features?: Features;
  /** Opens at a place further inside: all its forms, one of them with its table (the id of a `Transformation`), or its examples. */
  show?: "forms" | "examples" | { form: string };
}
/** A form picked in the word panel, to be put into a sentence. */
export interface ChosenForm {
  entryId: string;
  text: Sa;
  features: Features;
  /** For a form of a verb: which verb it is made from. */
  verb?: VerbSpec | null;
}
interface Held {
  word: WordRef | null;
  open: (word: WordRef) => void;
  close: () => void;
  dock: () => () => void;
}
const Context = createContext<Held>({ word: null, open: () => {}, close: () => {}, dock: () => () => {} });
export const useWord = (): Omit<Held, "dock"> => useContext(Context);

const WordPanel = lazy(() => import("@/pages/words/WordPanel"));

export function WordProvider({ children }: { children: ReactNode }) {
  const [word, setWord] = useState<WordRef | null>(null);
  const [docks, setDocks] = useState(0);
  const [place] = useLocation();
  const close = useCallback(() => setWord(null), []);
  const dock = useCallback(() => {
    setDocks(n => n + 1);
    return () => setDocks(n => n - 1);
  }, []);
  useEffect(close, [place, close]);
  const held = useMemo(() => ({ word, open: setWord, close, dock }), [word, close, dock]);
  return (
    <Context value={held}>
      {children}
      {word && docks === 0 && (
        <Suspense fallback={null}>
          <WordPanel word={word} onClose={close} over />
        </Suspense>
      )}
    </Context>
  );
}
/** Words inside are opened by `open` instead, as those in the word panel, which go on in the panel itself. */
export function WordsOpen({ open, children }: { open: (word: WordRef) => void; children: ReactNode }) {
  const held = useContext(Context);
  const inside = useMemo(() => ({ ...held, open }), [held, open]);
  return <Context value={inside}>{children}</Context>;
}
/** For a page that shows the word panel in a column of its own, such as the writing desk. It then renders `WordPanel` itself. */
export function useDockedWord(): Omit<Held, "dock"> {
  const held = useContext(Context);
  useEffect(() => held.dock(), [held.dock]);
  return held;
}
