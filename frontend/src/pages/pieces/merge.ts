/** The details of a piece are changed here and its text at the writing desk, perhaps in two windows at once.
    Nothing is written over: what only one side changed is taken, and what both changed is asked. */
import type { Gloss, Piece } from "@/api/shapes";

export const FIELDS = ["title", "author", "place", "audience", "purpose", "vikrama_date", "glosses", "explanation", "translation_hi", "translation_en"] as const;
export type Field = (typeof FIELDS)[number];
export type Details = Pick<Piece, Field>;
export type Changes = Partial<Details>;

const filled = (g: Gloss) => !!(g.word.deva.trim() || g.meaning.hi.trim() || g.meaning.en.trim());
/** An empty line for a word is no change yet. */
const plain = (value: Details[Field]): string => (typeof value === "string" ? value : JSON.stringify(value.filter(filled).map(g => [g.word.deva, g.meaning.hi, g.meaning.en])));
/** For reading: the notes on words one below the other. */
export const inWords = (value: Details[Field]): string => (typeof value === "string" ? value : value.map(g => `${g.word.deva}: ${[g.meaning.hi, g.meaning.en].filter(Boolean).join("; ")}`).join("\n"));
export const same = (a: Details[Field], b: Details[Field]): boolean => plain(a) === plain(b);

export const detailsOf = (piece: Details): Details => Object.fromEntries(FIELDS.map(f => [f, piece[f]])) as unknown as Details;
/** Of the changes, those that differ from `base`. */
export const real = (base: Details, mine: Changes): Field[] => FIELDS.filter(f => mine[f] !== undefined && !same(mine[f], base[f]));

/** `base` is the piece as the person began with it, `theirs` as it is now. */
export function merge(base: Details, mine: Changes, theirs: Piece): { piece: Piece; clashes: Field[] } {
  const changed = real(base, mine);
  const clashes = changed.filter(f => !same(theirs[f], base[f]) && !same(theirs[f], mine[f]!));
  const taken = Object.fromEntries(changed.filter(f => !clashes.includes(f)).map(f => [f, mine[f]]));
  const piece: Piece = { ...theirs, ...taken };
  return { piece: { ...piece, glosses: piece.glosses.filter(filled) }, clashes };
}

/** For what is long enough to keep both of: one text below the other, or the words of both. */
export const canKeepBoth = (field: Field): boolean => ["glosses", "explanation", "translation_hi", "translation_en", "purpose"].includes(field);
export function together<F extends Field>(theirs: Details[F], mine: Details[F]): Details[F] {
  if (typeof theirs === "string" || typeof mine === "string") return [theirs, mine].filter(Boolean).join("\n\n") as Details[F];
  const there = new Set(theirs.map(g => plain([g])));
  return [...theirs, ...mine.filter(g => !there.has(plain([g])))] as Details[F];
}
