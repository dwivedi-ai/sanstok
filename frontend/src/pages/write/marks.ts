/** The marks of a check. They move with the text while the person types, and each goes when a word it speaks of changes. */
import type { ChangeDesc, Text } from "@codemirror/state";
import type { Diagnostic } from "@/api/shapes";
import { points, wholeLetters } from "@/text/points";
import { sentenceAt, wordAt, type Span } from "./text";

export type Level = Diagnostic["level"];
export interface Change extends Span { insert: string }
export interface Mark extends Span {
  id: string;
  level: Level;
  /** The other places involved, such as the noun an adjective belongs to. */
  related: Span[];
  /** Exactly as the program gave it. */
  found: Diagnostic;
  /** The sentence it stood in when it was found. */
  sentence: string;
  /** Where all this stood when it was found; `fixes` in the order of `found.fixes`. */
  origin: { from: number; related: Span[]; sentence: number; fixes: Change[][] };
}

/** `base` is where the checked `text` begins in the whole draft. */
export function marksFrom(text: string, base: number, found: readonly Diagnostic[]): Mark[] {
  const at = points(text), unit = (point: number) => at.toJs(point) + base;
  const place = (start: number, end: number): Span => {
    const [from, to] = wholeLetters(text, at.toJs(start), at.toJs(end));
    return { from: from + base, to: to + base };
  };
  return found.map(d => {
    const span = place(d.start, d.end), related = d.related.map(([s, e]) => place(s!, e!)), around = sentenceAt(text, at.toJs(d.start));
    const sentence = (around?.from ?? 0) + base, fixes = d.fixes.map(f => f.edits.map(e => ({ from: unit(e.start), to: unit(e.end), insert: e.text })));
    return { ...span, id: `${d.code}·${around?.text ?? ""}·${span.from - sentence}`, level: d.level, related, found: d, sentence: around?.text ?? "", origin: { from: span.from, related, sentence, fixes } };
  });
}
/** What a fix changes in the text as it is now, or null when the sentence has changed too much for it. */
export function changesOf(mark: Mark, fix: number, text: string): Change[] | null {
  const { origin, sentence } = mark, changes = origin.fixes[fix] ?? [], moved = mark.from - origin.from, start = origin.sentence + moved;
  if (text.slice(start, start + sentence.length) === sentence && changes.every(c => c.from >= origin.sentence && c.to <= origin.sentence + sentence.length)) return changes.map(c => ({ ...c, from: c.from + moved, to: c.to + moved }));
  const places = [{ from: origin.from, to: origin.from + mark.to - mark.from, moved }, ...origin.related.map((r, i) => ({ ...r, moved: mark.related[i]!.from - r.from }))];
  const out = changes.map(c => {
    const place = places.find(p => c.from >= p.from && c.to <= p.to);
    return place ? { ...c, from: c.from + place.moved, to: c.to + place.moved } : null;
  });
  return out.every(c => c !== null) ? out : null;
}
export const inOrder = (marks: readonly Mark[]): Mark[] => [...marks].sort((a, b) => a.from - b.from || a.to - b.to);
/** Both ends of a pair, in the order of the text. */
export const placesOf = (m: Mark): Span[] => [m, ...m.related].sort((a, b) => a.from - b.from);

const AROUND = 40;
/** A place with the rest of the words it touches: "गच्छ" of "गच्छन्ति" speaks of the whole word. */
function whole(doc: Text, { from, to }: Span): string {
  const start = Math.max(0, from - AROUND), near = doc.sliceString(start, Math.min(doc.length, to + AROUND));
  return near.slice(wordAt(near, from - start)?.from ?? from - start, wordAt(near, to - start)?.to ?? to - start);
}
/** Where a place is after a change, or null when one of its words is no longer the same. */
export function moved(span: Span, changes: ChangeDesc, before: Text, after: Text): Span | null {
  const from = changes.mapPos(span.from, 1), to = changes.mapPos(span.to, -1);
  if (!changes.touchesRange(Math.max(0, span.from - AROUND), Math.min(before.length, span.to + AROUND))) return { from, to };
  return to > from && whole(before, span) === whole(after, { from, to }) ? { from, to } : null;
}
export function carry(marks: readonly Mark[], changes: ChangeDesc, before: Text, after: Text): Mark[] {
  return marks.flatMap(m => {
    const [own, ...related] = [m, ...m.related].map(s => moved(s, changes, before, after));
    return own && related.every(r => r !== null) ? [{ ...m, ...own, related }] : [];
  });
}
