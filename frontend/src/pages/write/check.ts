/** Asks for the marks of a text. A long one is asked for in parts, so that the first answer comes soon and what has not changed is not asked again. */
import { api } from "@/api/client";
import type { Diagnostic } from "@/api/shapes";
import { inOrder, marksFrom, type Mark } from "./marks";
import { sentencesOf, type Span } from "./text";

const WHOLE = 2000, PART = 1200, KEPT = 120, AT_ONCE = 2;

/** Cut after sentences, best where a paragraph or verse ends, so that one changed sentence leaves the parts further on as they were. */
export function partsOf(text: string): Span[] {
  if (text.length <= WHOLE) return [{ from: 0, to: text.length }];
  const out: Span[] = [];
  let from = 0;
  for (const { to } of sentencesOf(text)) {
    const size = to - from, ends = /॥["'”’»›)\]}]*$/.test(text.slice(Math.max(from, to - 4), to)) || /^[ \t]*\n[ \t]*\n/.test(text.slice(to, to + 40));
    if (size >= PART || (ends && size >= PART / 3)) (out.push({ from, to }), (from = to));
  }
  if (text.slice(from).trim()) out.push({ from, to: text.length });
  return out;
}

interface Answer { found: Diagnostic[]; understood: number; words: number }
export type Ask = (text: string, signal: AbortSignal) => Promise<Answer>;
const askProgram: Ask = async (text, signal) => {
  const { diagnostics, understood, score } = await api.post("/check", { body: { text }, signal });
  return { found: diagnostics, understood, words: score.words };
};
export interface Checked { text: string; marks: Mark[]; understood: number; sentences: number }

/** Remembers the parts that were answered. One for each open piece, and a new one when the way of joining words is changed. */
export function checker(ask: Ask = askProgram): (text: string, signal: AbortSignal) => Promise<Checked> {
  const known = new Map<string, Answer>();
  return async (text, signal) => {
    const parts = partsOf(text).map(p => ({ base: p.from, text: text.slice(p.from, p.to) })), waiting = [...parts];
    const work = async () => {
      for (let part = waiting.shift(); part; part = waiting.shift()) if (!known.has(part.text)) known.set(part.text, await ask(part.text, signal));
    };
    await Promise.all(Array.from({ length: AT_ONCE }, work));
    const answers = parts.map(p => ({ ...p, ...known.get(p.text)! }));
    while (known.size > KEPT) known.delete(known.keys().next().value!);
    const words = answers.reduce((n, a) => n + a.words, 0);
    return {
      text,
      marks: inOrder(answers.flatMap(a => marksFrom(a.text, a.base, a.found))),
      understood: words ? answers.reduce((n, a) => n + a.understood * a.words, 0) / words : 1,
      sentences: sentencesOf(text).length,
    };
  };
}
