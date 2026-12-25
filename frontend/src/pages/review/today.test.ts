import { afterEach, describe, expect, it, vi } from "vitest";
import type { ReviewCard } from "@/api/shapes";
import { keepToday, position, readToday, wordAsked } from "./today";

const card = (exercise: Partial<ReviewCard["exercise"]>) => ({ exercise: { kind: "choose", show: null, prompt: { hi: "**गच्छति** का अर्थ क्या है?", en: "What does **गच्छति** mean?" }, options: [{ left: null, text: { hi: "जाना", en: "to go" } }], skills: ["word:gam.v1"], ...exercise } }) as ReviewCard;

describe("review", () => {
  it("knows the cards that ask for the meaning of a word", () => {
    expect(wordAsked(card({}))).toBe("गच्छति");
    expect(wordAsked(card({ kind: "fill" }))).toBeNull();
    expect(wordAsked(card({ skills: ["case.1.s"] }))).toBeNull();
    expect(wordAsked(card({ show: { slp1: "gacCati", deva: "गच्छति", iast: "gacchati" } }))).toBeNull();
    expect(wordAsked(card({ options: [{ left: null, text: { hi: "**गच्छतः**", en: "**गच्छतः**" } }] }))).toBeNull();
  });
  it("counts on while the answered card is still shown", () => {
    expect(position(0, 3, false)).toEqual({ at: 1, all: 3 });
    expect(position(1, 2, true)).toEqual({ at: 1, all: 3 });
    expect(position(1, 2, false)).toEqual({ at: 2, all: 3 });
    expect(position(3, 0, true)).toEqual({ at: 3, all: 3 });
  });
});
describe("what is kept", () => {
  afterEach(() => (vi.useRealTimers(), sessionStorage.clear()));
  it("lasts for the day", () => {
    vi.useFakeTimers({ now: new Date(2026, 11, 24, 12) });
    keepToday({ ...readToday(), done: 2, draft: { exercise: "drill:1", value: "गच्छ" } });
    expect(readToday()).toMatchObject({ done: 2, draft: { value: "गच्छ" } });
    vi.setSystemTime(new Date(2026, 11, 25, 0, 1));
    expect(readToday()).toEqual({ day: "2026-12-25", done: 0 });
  });
  it("is given up when it cannot be read", () => {
    sessionStorage.setItem("sanstok.review", "{");
    expect(readToday().done).toBe(0);
  });
});
