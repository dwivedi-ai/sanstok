/** What the panels beside the text have in common. */
import type { ReactNode } from "react";
import type { Bi, Edit } from "@/api/shapes";
import { Button } from "@/parts/Button";
import { Icon, type IconName } from "@/parts/Icon";
import { Line } from "@/parts/Sanskrit";
import { State } from "@/parts/States";
import { useSay } from "@/text/language";
import type { WordRef } from "@/word/word";
import type { SentenceAt } from "../text";
import css from "./panels.module.css";

export type Tool = "words" | "readings" | "add" | "change" | "build" | "dictionary";
export type Place = "start" | "tools" | "results" | Tool | { mark: string };
export interface Desk {
  /** The sentence at the caret, once the person has rested there. */
  sentence: SentenceAt | null;
  go: (to: Place) => void;
  /** Opens a word of the sentence; `at` counts code points in it. */
  open: (word: WordRef) => void;
  /** Edits the text as one step to undo. Does nothing when it is no longer what the edits were made for. `context` stands at `from`. */
  edit: (from: number, context: string, edits: readonly Edit[], said: Bi) => void;
  /** Puts a sentence the program has built after the one at the caret. */
  add: (sentence: string) => void;
  /** Leaves the panel; on a wide screen the one before it comes back. */
  close: () => void;
  /** Lies over the text, where there is no room beside it. */
  over: boolean;
}
export interface PanelProps { desk: Desk }

export const NAMES: Record<Tool, { name: Bi; icon: IconName }> = {
  words: { name: { hi: "शब्द-दर-शब्द", en: "Word by word" }, icon: "split" },
  readings: { name: { hi: "अर्थ चुनें", en: "Choose a reading" }, icon: "split" },
  add: { name: { hi: "और क्या जोड़ूँ?", en: "What can I add?" }, icon: "plus" },
  change: { name: { hi: "वाक्य बदलें", en: "Change this sentence" }, icon: "swap" },
  build: { name: { hi: "वाक्य बनाएँ", en: "Build a sentence" }, icon: "layers" },
  dictionary: { name: { hi: "शब्दकोश", en: "Dictionary" }, icon: "dictionary" },
};
export function ToolRows({ tools, onPick }: { tools: readonly Tool[]; onPick: (tool: Tool) => void }) {
  const say = useSay();
  return (
    <ul className={css.tools}>
      {tools.map(t => (
        <li key={t}><button type="button" className={css.tool} onClick={() => onPick(t)}><Icon name={NAMES[t].icon} /><span>{say(NAMES[t].name)}</span><Icon name="next" size={20} className={css.next} /></button></li>
      ))}
    </ul>
  );
}
export const SentenceLine = ({ desk, sentence }: { desk: Desk; sentence: SentenceAt }) => <Line of={sentence.text} size="emphasis" onWord={desk.open} className={css.sentence} />;

/** Shown by the tools that need a sentence while there is none. */
export function NoSentence({ desk }: PanelProps) {
  const say = useSay();
  return (
    <State small icon="write" title={{ hi: "पहले एक वाक्य लिखें", en: "Write a sentence first" }} text={{ hi: "कर्सर जिस वाक्य में होगा, उसी के बारे में यहाँ बताया जाएगा।", en: "This panel speaks of the sentence your cursor is in." }}>
      <Button kind="soft" icon="layers" onClick={() => desk.go("build")}>{say(NAMES.build.name)}</Button>
    </State>
  );
}
export const Note = ({ children }: { children: ReactNode }) => <p className={css.note}>{children}</p>;
