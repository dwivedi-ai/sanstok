import { describe, expect, it } from "vitest";
import type { PassageCard, Saying } from "@/api/shapes";
import { fold, matching, passage, saying } from "./entries";

const bi = (hi: string, en: string) => ({ hi, en });
const sa = (deva: string, iast: string) => ({ slp1: "", deva, iast });
const river = passage({ id: "river", level: 1, kind: "reader", title: bi("नदी के किनारे", "By the river"), author: bi("sanstok", "sanstok"), work: bi("sanstok के लिए", "For sanstok"), start: sa("सीता नदीतीरं गच्छति", "sītā nadītīraṃ gacchati"), words: 4, tags: ["story"], composed: true } satisfies PassageCard);
const peace = passage({ id: "peace", level: 3, kind: "model", title: bi("शान्ति", "Peace"), author: bi("व्यास", "Vyāsa"), work: bi("महाभारत", "Mahābhārata"), start: sa("शान्तिः", "śāntiḥ"), words: 1, tags: ["wisdom"], composed: false } satisfies PassageCard);
const said = (verdict: "real" | "altered" | null): Saying => ({
  id: "s", text: sa("सत्यमेव जयते", "satyameva jayate"), literal: bi("", ""), meaning: bi("सच जीतता है, नदी नहीं", "Truth wins"), use: bi("", ""), hindi: "", readers: "wide", tags: [], check: "checked",
  correction: verdict && { verdict, belief: bi("", ""), facts: bi("", "") },
});

describe("searching the library", () => {
  const all = [saying(said(null)), river, peace];
  const ids = (text: string, more = {}) => matching(all, { text, ...more }).map(e => e.id);
  it("finds Sanskrit in both scripts, with and without marks", () => {
    for (const text of ["नदीतीरं", "nadītīraṃ", "naditiram", "nadeeteeram", "NADITIRAM"]) expect(ids(text)).toEqual(["river"]);
    for (const text of ["shanti", "śānti", "शान्ति"]) expect(ids(text)).toEqual(["peace"]);
  });
  it("needs every word, in any order", () => {
    expect(ids("गच्छति सीता")).toEqual(["river"]);
    expect(ids("सीता शान्ति")).toEqual([]);
  });
  it("puts those first that have it in their name", () => expect(ids("नदी")).toEqual(["river", "s"]));
  it("keeps to the level and the tag", () => {
    expect(ids("", { level: 3 })).toEqual(["peace"]);
    expect(ids("", { tag: "story" })).toEqual(["river"]);
    expect(ids("शान्ति", { level: 1 })).toEqual([]);
  });
  it("does not take apart Devanagari", () => expect(fold("नदीतीरे ज़रूरी")).toBe("नदीतीरे ज़रूरी".normalize("NFC")));
});
it("marks only the quotations that are not genuine", () => {
  expect(saying(said("altered")).doubtful).toBe(true);
  expect(saying(said("real")).doubtful).toBe(false);
  expect(saying(said(null)).doubtful).toBe(false);
});
