import { describe, expect, it } from "vitest";
import type { Features, LineSentence, LineWord, Sa, WordBrief } from "@/api/shapes";
import { asSa, formOf, piecesAt, wished } from "./find";

const sa = (deva: string): Sa => ({ slp1: deva, deva, iast: deva });
const brief = (id: string, deva: string): WordBrief => ({ id, lemma: sa(deva), kind: { hi: "", en: "" }, meaning: { hi: "", en: id }, hindi_missing: false, reviewed: false });
const features = (some: Partial<Features>): Features => ({ pos: "n", ...some }) as Features;
const word = (start: number, end: number, text: string, more: Partial<LineWord> = {}): LineWord =>
  ({ surface: text, text: sa(text), base: null, word: null, form: null, features: null, members: [], joined_by: [], sure: true, others: [], start, end, ...more }) as LineWord;
const sentence = (...readings: LineWord[][]): LineSentence => ({ readings: readings.map(words => ({ words })) }) as LineSentence;

const GOES = word(6, 12, "गच्छति", { word: brief("gam.v1", "गम्"), base: sa("गम्"), features: features({ pos: "v", person: 3, number: 1 }) });
const RAMA = word(0, 5, "रामः", { word: brief("rAma.name", "राम"), base: sa("राम"), features: features({ case: 1, number: 1 }) });

describe("piecesAt", () => {
  it("takes only the word at the place that was clicked", () => {
    expect(piecesAt([sentence([RAMA, GOES])], 6, 12).map(way => way.map(p => p.meanings[0]?.id))).toEqual([["gam.v1"]]);
  });
  it("gives the words that were joined into one", () => {
    const na = word(0, 1, "न", { word: brief("na.ind", "न"), base: sa("न") }), asti = word(1, 6, "अस्ति", { word: brief("as.v2", "अस्"), base: sa("अस्") });
    expect(piecesAt([sentence([na, asti])], 0, 6)[0]!.map(p => p.text.deva)).toEqual(["न", "अस्ति"]);
  });
  it("keeps readings that split alike together and others apart", () => {
    const noun = { ...RAMA, features: features({ case: 1, number: 2 }) }, half = [word(0, 2, "रा"), word(2, 5, "मः")];
    const ways = piecesAt([sentence([RAMA], [noun], half, [RAMA])], 0, 5);
    expect(ways).toHaveLength(2);
    expect(ways[0]![0]!.meanings.map(m => m.features?.number)).toEqual([1, 2]);
  });
  it("leaves out what has no entry where something else has one", () => {
    const unsure = { ...GOES, others: [{ word: null, lemma: sa("गच्छत्"), form: { hi: "", en: "" }, features: features({}), sure: false }] };
    expect(piecesAt([sentence([unsure])], 6, 12)[0]![0]!.meanings.map(m => m.id)).toEqual(["gam.v1"]);
    expect(piecesAt([sentence([word(0, 3, "फबक", { base: sa("फबक") })])], 0, 3)[0]![0]!.meanings).toHaveLength(1);
  });
  it("has nothing to say about an unknown word", () => {
    expect(piecesAt([sentence([word(0, 3, "फबक")])], 0, 3)[0]![0]!.meanings).toEqual([]);
    expect(piecesAt([], 0, 3)).toEqual([]);
  });
});

describe("wished", () => {
  const meanings = piecesAt([sentence([{ ...GOES, others: [{ word: brief("gacCat.adj", "गच्छत्"), lemma: sa("गच्छत्"), form: { hi: "", en: "" }, features: features({ pos: "adj", case: 7, number: 1 }), sure: true }] }])], 6, 12)[0]![0]!.meanings;
  it("is the likeliest without a wish", () => expect(wished(meanings, {})).toBe(0));
  it("follows the id, or the features", () => {
    expect(wished(meanings, { id: "gacCat.adj" })).toBe(1);
    expect(wished(meanings, { features: features({ pos: "adj", case: 7 }) })).toBe(1);
  });
  it("is none of them when the page names another entry", () => expect(wished(meanings, { id: "yA.v2" })).toBe(-1));
  it("falls back to the likeliest for features that fit none", () => expect(wished(meanings, { features: features({ case: 3 }) })).toBe(0));
});

describe("asSa and formOf", () => {
  it("writes the letters of a text that the program did not read", () => expect(asSa("गच्छति")).toEqual({ slp1: "", deva: "गच्छति", iast: "gacchati" }));
  it("is no form without features", () => expect(formOf(sa("गम्"), null)).toBeNull());
});
