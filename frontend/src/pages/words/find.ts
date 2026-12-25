/** What a clicked word is: the pieces it is joined from, and what each piece can be, the likeliest first. */
import type { Bi, Features, Form, LineSentence, LineWord, Sa, WordBrief } from "@/api/shapes";
import { hasDevanagari, iast } from "@/text/iast";
import type { WordRef } from "@/word/word";

/** One thing a word can be. */
export interface Meaning {
  /** Its dictionary entry, where there is one. */
  id?: string;
  word: WordBrief | null;
  lemma: Sa;
  form: Bi | null;
  features: Features | null;
  sure: boolean;
}
/** One word as it stands in a text. A written word can be several: नास्ति is न and अस्ति. */
export interface Piece {
  /** As it is written, and the same word standing alone. */
  surface: string;
  text: Sa;
  /** The words before the last one in a compound. */
  members: Sa[];
  meanings: Meaning[];
}

const same = (a: Meaning, b: Meaning) => (a.id ?? a.lemma.slp1) === (b.id ?? b.lemma.slp1) && JSON.stringify(a.features) === JSON.stringify(b.features);
function meaningsOf(w: LineWord): Meaning[] {
  const first: Meaning[] = w.base || w.word ? [{ id: w.word?.id, word: w.word, lemma: w.base ?? w.word!.lemma, form: w.form, features: w.features, sure: w.sure }] : [];
  return [...first, ...w.others.map(o => ({ id: o.word?.id, word: o.word, lemma: o.lemma, form: o.form, features: o.features, sure: o.sure }))];
}
/** Those with an entry come first where the program was not sure of the others. */
function add(to: Meaning[], more: Meaning[]): void {
  for (const m of more) if (!to.some(old => same(old, m))) to.push(m);
}

/** The ways to read what stands between two places of a text. Mostly one; each is a row of pieces. */
export function piecesAt(sentences: readonly LineSentence[], start: number, end: number): Piece[][] {
  const ways = new Map<string, Piece[]>();
  for (const sentence of sentences)
    for (const reading of sentence.readings) {
      const here = reading.words.filter(w => w.start < end && w.end > start);
      if (!here.length) continue;
      const key = here.map(w => `${w.start}:${w.text.slp1}`).join(" "), known = ways.get(key);
      if (!known) ways.set(key, here.map(w => ({ surface: w.surface, text: w.text, members: w.members, meanings: meaningsOf(w) })));
      else here.forEach((w, i) => add(known[i]!.meanings, meaningsOf(w)));
    }
  for (const pieces of ways.values()) for (const piece of pieces) piece.meanings = withEntriesFirst(piece.meanings);
  return [...ways.values()];
}
/** A meaning without an entry has nothing to open, so it is kept only where there is no other. */
function withEntriesFirst(all: Meaning[]): Meaning[] {
  const known = all.filter(m => m.id);
  return known.length ? known : all;
}

/** Text of the page as `Sa`, where the program has not told it. Its `slp1` stays empty: the program asks for the features then. */
export const asSa = (text: string): Sa => ({ slp1: "", deva: text, iast: hasDevanagari(text) ? iast(text) : text });

/** The meaning that the page asks for by an id or by features. Without such a wish, the likeliest. */
export function wished(meanings: readonly Meaning[], ref: Pick<WordRef, "id" | "features">): number {
  const fits = (m: Meaning, f: Features) => Object.entries(f).every(([name, value]) => !value || m.features?.[name as keyof Features] === value);
  const { id, features } = ref;
  const at = [
    (m: Meaning) => !!features && m.id === id && fits(m, features),
    (m: Meaning) => !!features && !id && fits(m, features),
    (m: Meaning) => !!id && m.id === id,
  ].map(test => meanings.findIndex(test)).find(i => i >= 0);
  return at ?? (id ? -1 : 0);
}

/** The form that a meaning says a piece is. Null for a word that is only named, not used. */
export const formOf = (text: Sa, features: Features | null | undefined): Form | null => (features ? { text, features, status: "usual", rules: [] } : null);
