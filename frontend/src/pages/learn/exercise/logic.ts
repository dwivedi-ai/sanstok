/** What the person has put together so far, and how it is sent. Knows nothing of the screen. */
import type { ExerciseCard, GradeRequest } from "@/api/shapes";
import { hasDevanagari } from "@/text/iast";
import { points, wholeLetters } from "@/text/points";

export type Answer = GradeRequest["answer"];
/** Typed text, or the number of the chosen option as text; for pairs the right half of each left one, null while it has none;
    for an order the numbers of the words chosen so far. Plain JSON, so that it can be kept over a reload. */
export type Draft = string | (number | null)[];

type Card = Pick<ExerciseCard, "kind" | "options" | "show">;
export const isTyped = (kind: ExerciseCard["kind"]): boolean => !["choose", "match", "order"].includes(kind);

export function emptyDraft({ kind, options, show }: Card): Draft {
  if (kind === "match") return options.map(() => null);
  if (kind === "order") return [];
  // The sentence to be put right is there already: a mistake is mended, not typed anew.
  return kind === "fix" ? show?.deva ?? "" : "";
}
/** Whether something kept earlier still belongs to this exercise, which may have been rewritten since. */
export function fits({ kind, options }: Card, draft: unknown): draft is Draft {
  if (isTyped(kind)) return typeof draft === "string";
  if (kind === "choose") return draft === "" || (typeof draft === "string" && options[Number(draft)] !== undefined);
  if (!Array.isArray(draft) || !draft.every(n => (kind === "match" && n === null) || (Number.isInteger(n) && options[n as number] !== undefined))) return false;
  const used = draft.filter(n => n !== null);
  return new Set(used).size === used.length && (kind === "order" || draft.length === options.length);
}
/** The answer as the program wants it, or null while it is not complete. */
export function answerOf(card: Card, draft: Draft): Answer | null {
  if (typeof draft === "string") {
    if (!draft.trim() || (card.kind === "fix" && draft === card.show?.deva)) return null;
    return card.kind === "letter" ? inPlace(card, draft) : draft;
  }
  if (card.kind === "match") return draft.includes(null) ? null : (draft as number[]);
  return draft.length === card.options.length ? draft.map(n => card.options[n!]!.text.hi) : null;
}
/** A missing letter is sent inside its word, since a sign alone says nothing. A whole word is sent as it is. */
function inPlace({ show }: Card, typed: string): string {
  const letter = typed.trim(), word = hasDevanagari(letter) ? show?.deva : show?.iast;
  return word?.includes("_") && [...letter].length <= 3 ? word.replace("_", () => letter) : typed;
}

/** 0 … n-1 in an order that depends on nothing but `seed`, so that it is the same after a reload, and is never the plain one. */
export function shuffled(n: number, seed: string): number[] {
  let state = 2166136261;
  for (const letter of seed) state = Math.imul(state ^ letter.codePointAt(0)!, 16777619);
  const next = () => {
    state = Math.imul(state ^ (state >>> 15), 2246822519) + 1;
    return ((state ^ (state >>> 13)) >>> 0) / 2 ** 32;
  };
  const out = Array.from({ length: n }, (_, i) => i);
  for (let i = n - 1; i > 0; i -= 1) {
    const j = Math.floor(next() * (i + 1));
    [out[i], out[j]] = [out[j]!, out[i]!];
  }
  return n > 1 && out.every((v, i) => v === i) ? [...out.slice(1), 0] : out;
}

/** Joins a left half with a right one. A right half belongs to one left half only, so it leaves the one it had. */
export const join = (pairs: readonly (number | null)[], left: number, right: number): (number | null)[] => pairs.map((r, l) => (l === left ? right : r === right ? null : r));
export const part = (pairs: readonly (number | null)[], left: number): (number | null)[] => pairs.map((r, l) => (l === left ? null : r));
/** The left half to go on with: the next without a pair, looking round from `after`; null when all have one. */
export function nextLeft(pairs: readonly (number | null)[], after: number): number | null {
  for (let step = 1; step <= pairs.length; step += 1) {
    const left = (after + step) % pairs.length;
    if (pairs[left] === null) return left;
  }
  return null;
}
/** Puts a word at the end of the sentence, or takes it out again. */
export const turn = (chosen: readonly (number | null)[], word: number): (number | null)[] => (chosen.includes(word) ? chosen.filter(n => n !== word) : [...chosen, word]);

/** A typed meaning is Hindi when it is in Devanagari. */
export const languageOf = (typed: string): "hi" | "en" => (hasDevanagari(typed) ? "hi" : "en");

/** The sentence with the typed words in its gaps, and where they stand in it (code points); null when they cannot be told apart. */
export function filled(show: string, typed: string): { line: string; places: [number, number][] } | null {
  const parts = show.split(/_+/), gaps = parts.length - 1;
  const words = gaps === 1 ? [typed.trim()] : typed.trim().split(/[\s,]+/);
  if (words.length !== gaps) return null;
  let line = parts[0]!;
  const places = words.map((word, i): [number, number] => {
    const from = [...line].length;
    line += word + parts[i + 1]!;
    return [from, from + [...word].length];
  });
  return { line, places };
}
/** Cuts a text at the places of its marks (code points), whole letters only. Marks that cover all of it say nothing about where. */
export function cut(text: string, marks: readonly { start: number; end: number }[]): { text: string; marked: boolean }[] {
  const at = points(text);
  const ranges = marks.filter(m => m.end > m.start).map(m => wholeLetters(text, at.toJs(m.start), at.toJs(m.end))).filter(([a, b]) => text.slice(0, a).trim() || text.slice(b).trim()).sort((a, b) => a[0] - b[0]);
  const out: { text: string; marked: boolean }[] = [];
  let done = 0;
  for (const [a, b] of ranges) {
    if (b <= done) continue;
    const from = Math.max(a, done);
    if (from > done) out.push({ text: text.slice(done, from), marked: false });
    out.push({ text: text.slice(from, b), marked: true });
    done = b;
  }
  if (done < text.length) out.push({ text: text.slice(done), marked: false });
  return out;
}
