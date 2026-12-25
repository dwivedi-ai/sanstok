/** Takes a passage apart into its sentences, and gives each the words that are explained in it. */
import { wordsOf } from "@/parts/Sanskrit";

export function sentencesOf(text: string): string[] {
  const parts = text.match(/[^।॥]+[।॥]*/g) ?? [];
  const out: string[] = [];
  for (const part of parts) {
    const tidy = part.trim().replace(/\s+([।॥])/g, "$1");
    if (/\p{L}/u.test(tidy)) out.push(tidy);
    else if (tidy && out.length) out[out.length - 1] += ` ${tidy}`;
  }
  return out;
}

const run = <T>(all: readonly T[], from: number, same: (a: T, b: T) => boolean) => {
  let end = from + 1;
  while (end < all.length && same(all[end]!, all[from]!)) end += 1;
  return end - from;
};
/** The explained words stand in the order of the text. One written word can be explained as two (नास्ति is न and अस्ति),
    and the same word can stand twice in a row, so runs of equal words are shared out evenly. */
export function bySentence<W extends { at: string }>(sentences: readonly string[], words: readonly W[]): W[][] {
  const written = sentences.flatMap((s, i) => wordsOf(s).filter(w => w.text).map(w => ({ text: w.text, sentence: i })));
  const out: W[][] = sentences.map(() => []);
  const bare = (w: W) => wordsOf(w.at)[0]?.text ?? w.at;
  let next = 0;
  for (let i = 0; i < written.length && next < words.length; ) {
    const here = run(written, i, (a, b) => a.text === b.text);
    const explained = bare(words[next]!) === written[i]!.text ? run(words, next, (a, b) => bare(a) === bare(b)) : here;
    for (let n = 0; n < explained && next < words.length; n++, next++) out[written[i + Math.min(here - 1, Math.floor((n * here) / explained))]!.sentence]!.push(words[next]!);
    i += here;
  }
  out.at(-1)?.push(...words.slice(next));
  return out;
}
