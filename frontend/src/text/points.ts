/** Places in a text. The program counts Unicode code points, the browser counts UTF-16 units. */
export interface Points {
  toJs(point: number): number;
  fromJs(unit: number): number;
}
export function points(text: string): Points {
  // Sanskrit alone never needs converting; an emoji or a rare letter does.
  if (!/[\ud800-\udfff]/.test(text)) return { toJs: p => Math.min(p, text.length), fromJs: u => Math.min(u, text.length) };
  const units = [0];
  for (const letter of text) units.push(units[units.length - 1]! + letter.length);
  return {
    toJs: p => units[Math.min(p, units.length - 1)]!,
    fromJs(unit) {
      const at = units.findIndex(u => u >= unit);
      return at < 0 ? units.length - 1 : at;
    },
  };
}

const syllables = new Intl.Segmenter("sa", { granularity: "grapheme" });
/** Widens a range so that it never cuts through a joined letter. In UTF-16 units. */
export function wholeLetters(text: string, start: number, end: number): [number, number] {
  let from = start, to = end;
  // A mark is short and lies within a few words: looking around it is enough.
  const left = Math.max(0, text.lastIndexOf("\n", start - 1) + 1);
  for (const { index, segment } of syllables.segment(text.slice(left, end + 24))) {
    const a = left + index, b = a + segment.length;
    if (a < start && b > start) from = a;
    if (a < end && b > end) to = b;
    if (a >= end) break;
  }
  return [from, to];
}
/** The place one letter before or after, never inside a joined letter. In UTF-16 units. */
export function nextLetter(text: string, at: number, forward: boolean): number {
  let last = 0;
  for (const { index } of syllables.segment(text)) {
    if (forward && index > at) return index;
    if (!forward && index >= at) return last;
    last = index;
  }
  return forward ? text.length : last;
}
/** Applies the edits of a fix, last to first, as the program asks. */
export function applyEdits(text: string, edits: readonly { start: number; end: number; text: string }[]): string {
  const at = points(text);
  return [...edits].sort((a, b) => b.start - a.start).reduce((t, e) => t.slice(0, at.toJs(e.start)) + e.text + t.slice(at.toJs(e.end)), text);
}
