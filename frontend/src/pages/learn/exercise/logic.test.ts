import { describe, expect, it } from "vitest";
import type { ExerciseCard } from "@/api/shapes";
import { answerOf, cut, emptyDraft, filled, fits, join, languageOf, nextLeft, part, shuffled, turn } from "./logic";

const word = (text: string) => ({ left: null, text: { hi: text, en: text } });
const card = (kind: ExerciseCard["kind"], options: string[] = [], show?: { deva: string; iast: string }) => ({ kind, options: options.map(word), show: show ? { slp1: "", ...show } : null });

describe("matching", () => {
  it("starts without pairs and is sent only when every left half has one", () => {
    const match = card("match", ["a", "b", "c"]), none = emptyDraft(match);
    expect(none).toEqual([null, null, null]);
    expect(answerOf(match, none)).toBeNull();
    expect(answerOf(match, [2, null, 1])).toBeNull();
    expect(answerOf(match, [2, 0, 1])).toEqual([2, 0, 1]);
  });
  it("gives a right half to one left half only", () => {
    expect(join([null, 1, null], 0, 1)).toEqual([1, null, null]);
    expect(join([2, 1, null], 0, 0)).toEqual([0, 1, null]);
    expect(part([2, 1, null], 1)).toEqual([2, null, null]);
  });
  it("goes on to the next left half without a pair", () => {
    expect(nextLeft([0, null, null], 0)).toBe(1);
    expect(nextLeft([null, 1, 2], 2)).toBe(0);
    expect(nextLeft([null, 1], 0)).toBe(0);
    expect(nextLeft([0, 1], 0)).toBeNull();
  });
  it("mixes the halves the same way every time, and never leaves them in order", () => {
    for (let n = 2; n <= 6; n += 1)
      for (const seed of ["A01-1", "B07-3", "drill:310f84f7a5f6", "x"]) {
        const mixed = shuffled(n, seed);
        expect([...mixed].sort()).toEqual(Array.from({ length: n }, (_, i) => i));
        expect(mixed.every((v, i) => v === i)).toBe(false);
        expect(shuffled(n, seed)).toEqual(mixed);
      }
    expect(shuffled(1, "x")).toEqual([0]);
  });
});

describe("ordering", () => {
  const order = card("order", ["लिखामि", "अहम्", "अहम्"]);
  it("adds a word at the end and takes it out again", () => {
    expect(turn([], 1)).toEqual([1]);
    expect(turn([1], 0)).toEqual([1, 0]);
    expect(turn([1, 0, 2], 0)).toEqual([1, 2]);
  });
  it("sends the words themselves once all are used, the same word twice included", () => {
    expect(answerOf(order, [1, 0])).toBeNull();
    expect(answerOf(order, [1, 2, 0])).toEqual(["अहम्", "अहम्", "लिखामि"]);
  });
});

describe("typed answers", () => {
  it("are sent as they were typed", () => {
    expect(answerOf(card("type_form"), "")).toBeNull();
    expect(answerOf(card("type_form"), "  ")).toBeNull();
    expect(answerOf(card("type_form"), " hasAmi ")).toBe(" hasAmi ");
  });
  it("begin with the sentence that has the mistake, which is not yet an answer", () => {
    const fix = card("fix", [], { deva: "अहं पठामि अस्मि।", iast: "ahaṃ paṭhāmi asmi." });
    expect(emptyDraft(fix)).toBe("अहं पठामि अस्मि।");
    expect(answerOf(fix, "अहं पठामि अस्मि।")).toBeNull();
    expect(answerOf(fix, "अहं पठामि।")).toBe("अहं पठामि।");
  });
  it("put a missing letter into its word", () => {
    const letter = card("letter", [], { deva: "नृपो_त्र", iast: "nṛpo_tra" });
    expect(answerOf(letter, "ऽ")).toBe("नृपोऽत्र");
    expect(answerOf(letter, "'")).toBe("nṛpo'tra");
    expect(answerOf(letter, "नृपोऽत्र")).toBe("नृपोऽत्र");
  });
  it("tell Hindi from English", () => {
    expect(languageOf("मैं जाता हूँ")).toBe("hi");
    expect(languageOf("I go")).toBe("en");
  });
});

describe("something kept from before", () => {
  it("is used only while it fits the exercise", () => {
    const match = card("match", ["a", "b"]), order = card("order", ["a", "b"]), choose = card("choose", ["a", "b"]);
    expect(fits(match, [1, null])).toBe(true);
    expect(fits(match, [1])).toBe(false);
    expect(fits(match, [1, 1])).toBe(false);
    expect(fits(match, [2, null])).toBe(false);
    expect(fits(order, [1])).toBe(true);
    expect(fits(order, [null])).toBe(false);
    expect(fits(choose, "1")).toBe(true);
    expect(fits(choose, "2")).toBe(false);
    expect(fits(card("free_write"), "अहम्")).toBe(true);
    expect(fits(card("free_write"), [0])).toBe(false);
    expect(fits(card("free_write"), undefined)).toBe(false);
  });
});

describe("an answer in its sentence", () => {
  it("fills one gap or several", () => {
    expect(filled("___ दीपः ज्वलति।", " लघुः ")).toEqual({ line: "लघुः दीपः ज्वलति।", places: [[0, 4]] });
    expect(filled("___ गुरुः, ___ शिष्यः।", "यथा, तथा")).toEqual({ line: "यथा गुरुः, तथा शिष्यः।", places: [[0, 3], [11, 14]] });
    expect(filled("___ गुरुः, ___ शिष्यः।", "यथा")).toBeNull();
  });
  it("is cut at its marks", () => {
    expect(cut("अहं पठति।", [{ start: 4, end: 8 }])).toEqual([{ text: "अहं ", marked: false }, { text: "पठति", marked: true }, { text: "।", marked: false }]);
    expect(cut("अहं पठति", [{ start: 0, end: 8 }])).toEqual([{ text: "अहं पठति", marked: false }]);
    expect(cut("क ख ग", [{ start: 2, end: 3 }, { start: 0, end: 3 }])).toEqual([{ text: "क ख", marked: true }, { text: " ग", marked: false }]);
    expect(cut("", [])).toEqual([]);
  });
});
