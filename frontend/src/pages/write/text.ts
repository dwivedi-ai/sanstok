/** Sentences and words of a draft, found as the program finds them. Places are UTF-16 units. */
export interface Span { from: number; to: number }
export interface Counts { words: number; sentences: number }
export interface SentenceAt extends Span { text: string }

// A dot inside a word, as in Velthuis spelling (".n"), ends nothing. Closing quotes belong to the sentence before them.
const END = /(?:[।॥|?!…]|\.(?![\p{L}\p{M}]))+["'”’»›)\]}]*|\n/gu;
const LETTER = /\p{L}/u;
const IN_WORD = /[\p{L}\p{M}\p{N}\u200c\u200d]/u;

function trimmed(text: string, from: number, to: number): Span {
  while (from < to && /\s/.test(text[from]!)) from += 1;
  while (to > from && /\s/.test(text[to - 1]!)) to -= 1;
  return { from, to };
}
/** What holds no letter, such as the number of a verse, belongs to the sentence before it on the same line. */
export function sentencesOf(text: string): Span[] {
  const out: Span[] = [];
  let from = 0, lineStart = true;
  const add = (to: number) => {
    const s = trimmed(text, from, to), last = out[out.length - 1];
    if (LETTER.test(text.slice(s.from, s.to))) (out.push(s), (lineStart = false));
    else if (s.to > s.from && last && !lineStart) last.to = s.to;
    from = to;
  };
  for (const m of text.matchAll(END)) {
    add(m[0] === "\n" ? m.index : m.index + m[0].length);
    if (m[0] === "\n") (lineStart = true, (from = m.index + 1));
  }
  add(text.length);
  return out;
}
export const countsOf = (text: string): Counts => ({ words: text.match(/\S*\p{L}\S*/gu)?.length ?? 0, sentences: sentencesOf(text).length });

const lineAround = (text: string, at: number): Span => {
  const end = text.indexOf("\n", at);
  return { from: text.lastIndexOf("\n", at - 1) + 1, to: end < 0 ? text.length : end };
};
/** The sentence a place belongs to: the one around it, or else the last one before it. A line break always ends a sentence. */
export function sentenceAt(text: string, at: number): SentenceAt | null {
  let line = lineAround(text, at);
  while (line.from > 0 && !LETTER.test(text.slice(line.from, line.to))) line = lineAround(text, line.from - 1);
  const all = sentencesOf(text.slice(line.from, line.to)).map(s => ({ from: s.from + line.from, to: s.to + line.from }));
  const found = all.find(s => at <= s.to && at >= s.from) ?? all.filter(s => s.to < at).pop() ?? all[0];
  return found ? { ...found, text: text.slice(found.from, found.to) } : null;
}
/** The word a place touches. Punctuation is no part of it. */
export function wordAt(text: string, at: number): SentenceAt | null {
  let from = at, to = at;
  while (from > 0 && IN_WORD.test(text[from - 1]!)) from -= 1;
  while (to < text.length && IN_WORD.test(text[to]!)) to += 1;
  const word = text.slice(from, to);
  return LETTER.test(word) ? { from, to, text: word } : null;
}

// Capitals and marks of every way of writing Sanskrit in Latin letters; dots and bars end sentences there.
const LATIN = /[\p{Script=Latin}~^][\p{Script=Latin}\p{Mn}~^'’]*(?:[ .-]+[\p{Script=Latin}~^][\p{Script=Latin}\p{Mn}~^'’]*)*(?: ?[.|।॥]+)?/gu;
/** The stretch of Latin letters a place is in or just after, not before `after`. */
export function latinAt(line: string, at: number, after = 0): Span | null {
  for (const m of line.slice(after).matchAll(LATIN)) {
    const from = m.index + after, to = from + m[0].length;
    if (at > from && at <= to) return { from, to };
  }
  return null;
}
