import { describe, expect, it } from "vitest";
import type { Entry, Form, Hit, Sa, SearchResult, Sense } from "@/api/shapes";
import { byRank, formHit, senseFor, sortHits } from "./found";

const sa = (deva: string): Sa => ({ slp1: deva, deva, iast: deva });
const sense = (hi: string, en: string): Sense => ({ id: en, hi, en, source: { id: "" } }) as Sense;
const entry = (id: string, deva: string, rank: number | null, ...senses: Sense[]): Entry => ({ id, lemma: sa(deva), pos: "n", rank, senses }) as unknown as Entry;
const hit = (matched: Hit["matched"], of: Entry, form?: string): Hit => ({ entry: of, matched, form: form ? ({ text: sa(form) } as Form) : null, score: 0.5 });
const result = (read: string[], ...hits: Hit[]): SearchResult => ({ query: "", read_as: read.map(sa), hits });

const GAM = entry("gam.v1", "गम्", 31, sense("जाना", "to go")), DOSHA = entry("doza.n", "दोष", 600, sense("दोष", "fault"));
const BOOK = entry("granTa.n", "ग्रन्थ", null, sense("गाँठ", "knot"), sense("ग्रंथ, किताब", "book, work, treatise"));

describe("sortHits", () => {
  it("leaves out what is only similar once there is a true answer", () => expect(sortHits(result(["गच्छति"], hit("form", GAM, "गच्छति"), hit("fuzzy", DOSHA))).hits.map(h => h.entry.id)).toEqual(["gam.v1"]));
  it("offers the nearest spelling when there is none", () => {
    expect(sortHits(result(["गछति"], hit("form", GAM, "गच्छति"), hit("fuzzy", DOSHA)))).toEqual({ hits: [], spelling: sa("गच्छति") });
    expect(sortHits(result(["दोश"], hit("fuzzy", DOSHA))).spelling?.deva).toBe("दोष");
  });
  it("is empty for nothing", () => expect(sortHits(result([]))).toEqual({ hits: [], spelling: undefined }));
});
describe("what stands beside the hits", () => {
  it("says of what a form is one, but not of the word itself", () => {
    expect(formHit([hit("form", GAM, "गच्छति")])?.entry.id).toBe("gam.v1");
    expect(formHit([hit("form", GAM, "गम्")])).toBeUndefined();
    expect(formHit([])).toBeUndefined();
  });
  it("shows the meaning that was asked for", () => {
    expect(senseFor(hit("english", BOOK), "Book")?.en).toBe("book, work, treatise");
    expect(senseFor(hit("hindi", BOOK), "किताब")?.hi).toBe("ग्रंथ, किताब");
    expect(senseFor(hit("lemma", BOOK), "ग्रन्थ")?.en).toBe("knot");
    expect(senseFor(hit("english", BOOK), "books")?.en).toBe("knot");
  });
  it("puts common words first and uncounted ones last", () => expect(byRank([hit("lemma", BOOK), hit("lemma", DOSHA), hit("form", GAM)]).map(h => h.entry.id)).toEqual(["gam.v1", "doza.n", "granTa.n"]));
});
