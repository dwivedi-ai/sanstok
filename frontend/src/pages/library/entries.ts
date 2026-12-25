/** Everything in the library as one kind of line, so that it can be listed, searched and kept alike. */
import type { Bi, EditingStep, FalseFriend, Fault, Figure, Idiom, Maxim, PassageCard, Pattern, RuleCard, Sa, Saying } from "@/api/shapes";

export interface Entry {
  id: string;
  /** What it is called: in Sanskrit, or in the language of the page. */
  name: Sa | Bi;
  more: Bi;
  level?: number;
  tags: readonly string[];
  /** A popular quotation that is not what people take it for. */
  doubtful?: boolean;
  /** Everything it can be found by. */
  words: string;
}
export const isSanskrit = (name: Sa | Bi): name is Sa => "deva" in name;

const both = (...texts: (Bi | null | undefined)[]) => texts.map(t => (t ? `${t.hi} ${t.en}` : ""));
const sanskrit = (...texts: (Sa | null | undefined)[]) => texts.map(t => (t ? `${t.deva} ${t.iast}` : ""));
const entry = (e: Omit<Entry, "words" | "tags"> & { tags?: readonly string[] }, ...words: (string | string[])[]): Entry => ({
  tags: [],
  ...e,
  words: fold([isSanskrit(e.name) ? sanskrit(e.name) : both(e.name), both(e.more), words].flat(2).join(" ")),
});

export const passage = (p: PassageCard): Entry =>
  entry({ id: p.id, name: p.title, more: p.composed ? p.work : { hi: `${p.author.hi} · ${p.work.hi}`, en: `${p.author.en} · ${p.work.en}` }, level: p.level, tags: p.tags }, sanskrit(p.start), both(p.author, p.work));
export const idiom = (i: Idiom): Entry => entry({ id: i.id, name: i.phrase, more: i.meaning, tags: i.tags }, sanskrit(i.present, i.example?.text), both(i.literal), i.hindi);
export const maxim = (m: Maxim): Entry => entry({ id: m.id, name: m.text, more: m.literal, tags: m.tags }, both(m.meaning), m.hindi);
export const saying = (s: Saying): Entry =>
  entry({ id: s.id, name: s.text, more: s.meaning, tags: s.tags, doubtful: !!s.correction && s.correction.verdict !== "real" }, sanskrit(s.correction?.instead?.text), both(s.literal, s.speaker), s.hindi);
export const pattern = (p: Pattern): Entry => entry({ id: p.id, name: p.title, more: p.use, level: p.level, tags: p.tags }, sanskrit(p.frame, p.example.text), both(p.example.meaning));
export const rule = (r: RuleCard): Entry =>
  entry({ id: r.id, name: r.title, more: r.say, level: r.level }, r.id, sanskrit(r.sutra, ...r.examples.map(e => e.text)), both(r.detail));
export const figure = (f: Figure): Entry => entry({ id: f.id, name: f.name, more: f.does }, both(f.how), sanskrit(f.example.text));
export const fault = (f: Fault): Entry => entry({ id: f.id, name: f.question, more: f.why }, sanskrit(f.weak.text, f.better?.text));
export const step = (s: EditingStep): Entry => entry({ id: s.id, name: s.ask, more: s.do });
/** A word can differ from Hindi in its meaning and in its gender; it is one line all the same. */
export function falseFriends(all: readonly FalseFriend[]): Entry[] {
  const words = new Map<string, FalseFriend[]>();
  for (const f of all) words.set(f.word.iast, [...(words.get(f.word.iast) ?? []), f]);
  return [...words].map(([id, same]) => entry({ id, name: same[0]!.word, more: same[0]!.say }, both(...same.flatMap(f => [f.hindi, f.say])), sanskrit(...same.flatMap(f => f.instead))));
}

/** Makes spellings alike: नदीतीरे is found by "naditire", "nadītīre" and "nadeeteere". */
export function fold(text: string): string {
  return text
    .toLowerCase()
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .normalize("NFC")
    .replace(/[\u200c\u200d"“”'‘’?!,;:()]/g, "")
    .replace(/sh/g, "s")
    .replace(/aa/g, "a")
    .replace(/ii|ee/g, "i")
    .replace(/uu|oo/g, "u")
    .replace(/w/g, "v");
}
export interface Wish { text: string; level?: number; tag?: string }
export const isEmpty = (w: Wish): boolean => !w.text.trim() && !w.level && !w.tag;

/** Those that have every word of the search. The ones that have it in their name come first; otherwise the order stays. */
export function matching(entries: readonly Entry[], { text, level, tag }: Wish): Entry[] {
  const asked = fold(text).split(/\s+/).filter(Boolean);
  const inName = (e: Entry) => {
    const name = fold(isSanskrit(e.name) ? `${e.name.deva} ${e.name.iast}` : `${e.name.hi} ${e.name.en}`);
    return asked.every(a => name.includes(a));
  };
  const found = entries.filter(e => (!level || e.level === level) && (!tag || e.tags.includes(tag)) && asked.every(a => e.words.includes(a)));
  return asked.length ? [...found.filter(inName), ...found.filter(e => !inName(e))] : found;
}
