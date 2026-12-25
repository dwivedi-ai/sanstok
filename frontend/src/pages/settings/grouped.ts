import type { SourceCard } from "@/api/shapes";

type Kind = "licence" | "old" | "cited" | "own";
/** What the wording of a licence amounts to for a reader. Anything not recognised counts as a licence, so that it is never hidden. */
export function kindOf(licence: string): Kind {
  const text = licence.toLowerCase();
  if (/\bcc\b|gpl|\bmit\b|apache|ofl|credit|bsd/.test(text)) return "licence";
  if (/^(our )?own/.test(text)) return "own";
  if (/cited|in copyright|facts only/.test(text)) return "cited";
  if (/ancient|old text|out of copyright|public domain/.test(text)) return "old";
  return "licence";
}
/** Every work once: the parts of the program name the same works in their own words, and the longest wording is kept. */
export function grouped(all: readonly SourceCard[]): [Kind, SourceCard[]][] {
  const works = new Map<string, SourceCard>();
  for (const s of all) {
    const key = `${s.id}|${kindOf(s.licence)}`;
    const old = works.get(key);
    if (!old || s.label.length > old.label.length) works.set(key, s);
  }
  const kinds: Kind[] = ["licence", "old", "cited", "own"];
  return kinds.map((k): [Kind, SourceCard[]] => [k, [...works.values()].filter(s => kindOf(s.licence) === k).sort((a, b) => a.label.localeCompare(b.label))]).filter(([, list]) => list.length > 0);
}
