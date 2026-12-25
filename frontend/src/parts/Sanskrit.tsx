/** Sanskrit on the page: set in Shobhika, marked as Sanskrit, with IAST when the person has switched it on. */
import type { KeyboardEvent, ReactNode } from "react";
import type { Bi, Sa } from "@/api/shapes";
import { useSettings } from "@/settings/settings";
import { iast } from "@/text/iast";
import { fill, useSay } from "@/text/language";
import { points } from "@/text/points";
import { useWord, type WordRef } from "@/word/word";
import { moveAlong } from "./roving";
import css from "./Sanskrit.module.css";

/** Sizes of the design: Headword 46, title 40, editor 32, emphasis 25, form 22, table 20. `text` is for a sentence of other words: it looks like them. */
export type SanskritSize = "headword" | "title" | "editor" | "emphasis" | "form" | "table" | "text";
const OPEN: Bi = { hi: "{word}, अर्थ खोलें", en: "{word}, open meaning" };
const OPEN_KIND: Bi = { hi: "{word}, {kind}, अर्थ खोलें", en: "{word}, {kind}, open meaning" };

/** A form or a title that is only read. IAST stands below, or `beside` it. */
export function Sanskrit({ of, size = "text", latin = "below", as: Tag = "span", className = "" }: { of: Sa; size?: SanskritSize; latin?: "below" | "beside" | "no"; as?: "span" | "h1" | "h2" | "h3" | "p"; className?: string }) {
  const { settings } = useSettings();
  const show = settings.latin && latin !== "no" && of.iast !== of.deva;
  return (
    <Tag className={`${css[size]} ${show && latin === "below" ? css.stack : ""} ${className}`}>
      <span lang="sa" className={size === "text" ? "within" : undefined}>{of.deva}</span>
      {show && <Latin>{of.iast}</Latin>}
    </Tag>
  );
}
export const Latin = ({ children }: { children: ReactNode }) => <span lang="sa-Latn" className={css.latin}>{children}</span>;

/** One word that opens its details. Inside `Words` or `Line`, or alone. */
export function SanskritWord({ word, kind, children, chosen, alone = true, onOpen, className = "" }: { word: WordRef; kind?: Bi; children?: ReactNode; chosen?: boolean; alone?: boolean; onOpen?: (word: WordRef) => void; className?: string }) {
  const say = useSay(), { word: now, open } = useWord();
  const here = chosen ?? (now !== null && now.text === word.text && now.line === word.line && now.at === word.at);
  const run = () => (onOpen ?? open)(word);
  const keys = (e: KeyboardEvent) => (e.key === "Enter" || e.key === " ") && !e.altKey && !e.ctrlKey && !e.metaKey && (e.preventDefault(), run());
  return (
    <span role="button" lang="sa" data-stop tabIndex={alone ? 0 : -1} aria-pressed={here || undefined} aria-label={say(kind ? fill(OPEN_KIND, { word: word.text, kind: say(kind) }) : fill(OPEN, { word: word.text }))} className={`${css.word} ${here ? css.here : ""} ${className}`} onClick={run} onKeyDown={keys}>
      {children ?? word.text}
    </span>
  );
}

const EDGE = /^[\s"'“”‘’()[\]{},;:.!?।॥–—-]+|[\s"'“”‘’()[\]{},;:.!?।॥–—-]+$/g;
/** The words of a line, each with its place in it (code points). Punctuation stays with its word on the screen but not in `text`. */
export function wordsOf(line: string): { shown: string; text: string; at: number }[] {
  const p = points(line);
  return [...line.matchAll(/\S+/g)].map(m => {
    const text = /\p{L}/u.test(m[0]) ? m[0].replace(EDGE, "") : "";
    return { shown: m[0], text, at: p.fromJs(m.index + (text ? m[0].indexOf(text) : 0)) };
  });
}
interface LineProps {
  of: Sa | string;
  size?: SanskritSize;
  latin?: "below" | "no";
  /** Entry ids by the word's place in the line, where they are known. */
  ids?: ReadonlyMap<number, string>;
  onWord?: (word: WordRef) => void;
  className?: string;
}
/** A sentence whose every word opens its details: one tab stop, then the arrow keys. */
export function Line({ of, size = "editor", latin = "below", ids, onWord, className = "" }: LineProps) {
  const { settings } = useSettings();
  const deva = typeof of === "string" ? of : of.deva, letters = typeof of === "string" ? iast(of) : of.iast;
  return (
    <div className={`${css.line} ${css[size]} ${className}`}>
      <p lang="sa" className={css.words} onKeyDown={moveAlong}>
        <Words line={deva} ids={ids} onWord={onWord} />
      </p>
      {settings.latin && latin === "below" && <p><Latin>{letters}</Latin></p>}
    </div>
  );
}
/** The clickable words alone, for text that brings its own surroundings. The first takes the tab stop unless `quiet`. */
export function Words({ line, ids, onWord, quiet = false }: { line: string; ids?: ReadonlyMap<number, string>; onWord?: (word: WordRef) => void; quiet?: boolean }) {
  const words = wordsOf(line), first = words.findIndex(w => w.text);
  return words.map(({ shown, text, at }, i) => (
    <span key={at}>
      {i > 0 && " "}
      {text ? <SanskritWord word={{ text, line, at, id: ids?.get(at) }} alone={i === first && !quiet} onOpen={onWord}>{shown}</SanskritWord> : shown}
    </span>
  ));
}
