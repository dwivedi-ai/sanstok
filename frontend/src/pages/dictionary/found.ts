/** What a search has found, sorted into what was asked for and what is only near it. */
import type { Bi, Entry, Hit, Sa, SearchResult, Sense } from "@/api/shapes";

export interface Found {
  /** Words that are what was typed, in any language, script or form. */
  hits: Hit[];
  /** When there are none: the nearest spelling. */
  spelling?: Sa;
}
/** गछति gives गच्छति, a form with another spelling than the one that was read. */
const respelled = (hit: Hit, read: readonly Sa[]) => hit.matched === "form" && !!hit.form && !read.some(r => r.deva === hit.form!.text.deva);

export function sortHits({ hits, read_as }: SearchResult): Found {
  const exact = hits.filter(h => h.matched !== "fuzzy" && !respelled(h, read_as));
  if (exact.length) return { hits: exact };
  const nearest = hits[0];
  return { hits: [], spelling: nearest && (nearest.form?.text ?? nearest.entry.lemma) };
}
/** The hit whose form was typed, for "गच्छति is a form of गम्". */
export const formHit = (hits: readonly Hit[]): Hit | undefined => (hits[0]?.matched === "form" && hits[0].form && hits[0].form.text.deva !== hits[0].entry.lemma.deva ? hits[0] : undefined);

/** The commonest first. Words that were never counted come last. */
export const byRank = (hits: readonly Hit[]): Hit[] => [...hits].sort((a, b) => (a.entry.rank ?? Infinity) - (b.entry.rank ?? Infinity) || 0);

/** The meaning that was asked for: who types "book" sees "book, work, treatise" even where it is the second meaning. */
export function senseFor({ entry, matched }: Pick<Hit, "entry" | "matched">, query: string): Sense | undefined {
  const [first] = entry.senses, asked = query.trim().toLowerCase();
  if (matched !== "hindi" && matched !== "english") return first;
  const holds = (text: string | undefined) => !!text && ` ${text.toLowerCase().replace(/[^\p{L}\p{M}\p{N}]+/gu, " ")} `.includes(` ${asked} `);
  return entry.senses.find(s => holds(matched === "hindi" ? s.hi : s.en)) ?? first;
}

const KINDS: Record<Entry["pos"], Bi> = {
  n: { hi: "संज्ञा", en: "Noun" },
  adj: { hi: "विशेषण", en: "Adjective" },
  pron: { hi: "सर्वनाम", en: "Pronoun" },
  num: { hi: "संख्या", en: "Number word" },
  v: { hi: "क्रिया", en: "Verb" },
  ind: { hi: "अव्यय", en: "Unchanging word" },
  name: { hi: "नाम", en: "Name" },
  prefix: { hi: "उपसर्ग", en: "Prefix" },
};
export const kindOf = (entry: Pick<Entry, "pos">): Bi => KINDS[entry.pos];
