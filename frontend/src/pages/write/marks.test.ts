import { ChangeSet, Text } from "@codemirror/state";
import { describe, expect, it } from "vitest";
import type { Diagnostic } from "@/api/shapes";
import { checker, partsOf } from "./check";
import { carry, changesOf, marksFrom, placesOf, type Mark } from "./marks";

const mark = (start: number, end: number, related: [number, number][] = []): Diagnostic => ({ code: "agree.number", level: "error", start, end, related, title: { hi: "", en: "" }, hints: [], explain: { hi: "", en: "" }, rules: [], fixes: [], example: null, confidence: 1 });
const TEXT = "प्रातः सीता वनं गच्छन्ति।";
const VERB = TEXT.indexOf("गच्छन्ति"), NOUN = TEXT.indexOf("सीता");
const one = (text = TEXT) => marksFrom(text, 0, [mark(VERB, VERB + 8, [[NOUN, NOUN + 4]])]);
const change = (marks: Mark[], text: string, from: number, to: number, insert: string) => {
  const before = Text.of(text.split("\n")), changes = ChangeSet.of({ from, to, insert }, before.length), after = changes.apply(before);
  return carry(marks, changes, before, after).map(m => placesOf(m).map(p => after.sliceString(p.from, p.to)));
};
const PAIR = ["सीता", "गच्छन्ति"];

describe("marks", () => {
  it("show both ends of a pair in the order of the text", () => expect(placesOf(one()[0]!).map(p => TEXT.slice(p.from, p.to))).toEqual(PAIR));
  it("are widened to whole letters", () => {
    const [m] = marksFrom("क्षेत्रम्", 0, [mark(0, 1)]);
    expect("क्षेत्रम्".slice(m!.from, m!.to)).toBe("क्षे");
  });
  it("stand in the right place after an emoji", () => {
    const text = `🪷 ${TEXT}`, [m] = marksFrom(text, 0, [mark(VERB + 2, VERB + 10)]);
    expect(text.slice(m!.from, m!.to)).toBe("गच्छन्ति");
  });
  it("move with what is typed before, between and after them", () => {
    expect(change(one(), TEXT, 0, 0, "अद्य ")).toEqual([PAIR]);
    expect(change(one(), TEXT, NOUN + 4, NOUN + 4, " शीघ्रं")).toEqual([PAIR]);
    expect(change(one(), TEXT, TEXT.length, TEXT.length, "\nसा")).toEqual([PAIR]);
    expect(change(one(), TEXT, VERB + 8, VERB + 9, "?")).toEqual([PAIR]);
  });
  it("go when their word changes, or the other one of the pair", () => {
    expect(change(one(), TEXT, VERB + 5, VERB + 8, "ति")).toEqual([]);
    expect(change(one(), TEXT, VERB + 8, VERB + 8, "क")).toEqual([]);
    expect(change(one(), TEXT, VERB - 1, VERB, "")).toEqual([]);
    expect(change(one(), TEXT, NOUN, NOUN + 4, "बालिकाः")).toEqual([]);
    expect(change(one(), TEXT, 0, TEXT.length, "")).toEqual([]);
  });
  it("on part of a word go when another part of it changes", () => {
    const part = marksFrom(TEXT, 0, [mark(VERB, VERB + 1)]);
    expect(change(part, TEXT, VERB + 8, VERB + 8, "म्")).toEqual([]);
  });
});
describe("the change of a fix", () => {
  const fix = (edits: [number, number, string][]) => ({ label: { hi: "", en: "" }, result: "", edits: edits.map(([start, end, text]) => ({ start, end, text })) });
  const [found] = marksFrom(TEXT, 0, [{ ...mark(VERB, VERB + 8, [[NOUN, NOUN + 4]]), fixes: [fix([[VERB, VERB + 8, "गच्छति"]]), fix([[VERB - 1, VERB - 1, " न"]])] }]);
  const after = (from: number, to: number, insert: string, which: number) => {
    const before = Text.of([TEXT]), changes = ChangeSet.of({ from, to, insert }, before.length), doc = changes.apply(before);
    const [m] = carry([found!], changes, before, doc), made = m && changesOf(m, which, doc.toString());
    return made ? ChangeSet.of(made, doc.length).apply(doc).toString() : null;
  };
  it("goes where the word is now", () => {
    expect(after(0, 0, "अद्य। ", 0)).toBe("अद्य। प्रातः सीता वनं गच्छति।");
    expect(after(0, 0, "अद्य। ", 1)).toBe("अद्य। प्रातः सीता वनं न गच्छन्ति।");
    expect(after(NOUN + 4, NOUN + 4, " शीघ्रं", 0)).toBe("प्रातः सीता शीघ्रं वनं गच्छति।");
  });
  it("is not made when the sentence around it has changed", () => expect(after(NOUN + 4, NOUN + 4, " शीघ्रं", 1)).toBeNull());
});
describe("a long text", () => {
  const sentence = "सीता वनं गच्छति। ", long = Array.from({ length: 40 }, () => sentence.repeat(20)).join("\n\n");
  it("is checked in parts that join up again and end after sentences", () => {
    const parts = partsOf(long);
    expect(parts.length).toBeGreaterThan(5);
    parts.forEach((p, i) => i && expect(p.from).toBe(parts[i - 1]!.to));
    expect(parts.every(p => /।\s*$/.test(long.slice(p.from, p.to)))).toBe(true);
    expect(partsOf(TEXT)).toHaveLength(1);
  });
  it("asks again only for what changed, and puts the marks in their places", async () => {
    const asked: string[] = [];
    const check = checker(async text => {
      asked.push(text);
      const at = text.indexOf("रामः");
      return { found: at < 0 ? [] : [mark(at, at + 4)], understood: at < 0 ? 1 : 0, words: 1 };
    });
    const signal = new AbortController().signal;
    await check(long, signal);
    const before = asked.length, spot = long.lastIndexOf(sentence), changed = `${long.slice(0, spot)}रामः ${long.slice(spot)}`;
    const { marks, understood } = await check(changed, signal);
    expect(asked.length).toBe(before + 1);
    expect(marks.map(m => changed.slice(m.from, m.to))).toEqual(["रामः"]);
    expect(understood).toBeCloseTo(1 - 1 / partsOf(changed).length);
  });
});
