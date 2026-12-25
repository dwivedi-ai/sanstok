import { beforeEach, describe, expect, it } from "vitest";
import type { ExerciseCard, LessonStep } from "@/api/shapes";
import { afresh, BEGIN, goTo, keepPlace, partsOf, readPlace } from "./place";

const step = (kind: LessonStep["kind"], exercise?: Partial<ExerciseCard>) => ({ kind, exercise }) as LessonStep;
const steps = (kinds: string) => [...kinds].map(k => step(({ E: "explain", x: "example", T: "table", U: "rule", o: "exercise", R: "read", W: "write" } as const)[k]!));
const outline = (kinds: string) => partsOf(steps(kinds)).map(p => `${p.name} ${p.from}-${p.to}`);

describe("the parts of a lesson", () => {
  it("are its runs of steps, with the end after the last", () => {
    expect(outline("EExxxTooW")).toEqual(["start 0-2", "examples 2-6", "exercises 6-8", "writing 8-9", "end 9-10"]);
    expect(outline("EERUooW")).toEqual(["start 0-2", "reading 2-3", "rule 3-4", "exercises 4-6", "writing 6-7", "end 7-8"]);
  });
  it("keep an explanation with what came before it", () => {
    expect(outline("EExxETooW")).toEqual(["start 0-2", "examples 2-6", "exercises 6-8", "writing 8-9", "end 9-10"]);
    expect(outline("EERExo")).toEqual(["start 0-2", "reading 2-4", "examples 4-5", "exercises 5-6", "end 6-7"]);
  });
});

describe("the place", () => {
  beforeEach(() => localStorage.clear());
  it("goes on and back, and remembers how far it was", () => {
    const third = goTo(goTo(BEGIN, 1, 5), 2, 5), back = goTo(third, 0, 5);
    expect(third).toMatchObject({ at: 2, far: 2 });
    expect(back).toMatchObject({ at: 0, far: 2 });
    expect(goTo(back, 9, 5)).toMatchObject({ at: 5, far: 5 });
    expect(goTo(back, -1, 5)).toMatchObject({ at: 0, far: 2 });
  });
  it("is there again after a reload, with everything written", () => {
    const place = { at: 3, far: 6, drafts: { "A01-4": "hasA", "A01-1": [2, null, 1] } };
    keepPlace("A01", place);
    expect(readPlace("A01", 17)).toEqual(place);
    expect(readPlace("A02", 17)).toEqual(BEGIN);
  });
  it("survives a lesson that has become shorter, and nonsense in the store", () => {
    keepPlace("A01", { at: 12, far: 15, drafts: {} });
    expect(readPlace("A01", 10)).toEqual({ at: 10, far: 10, drafts: {} });
    for (const kept of ["{", "7", "null", '{"at":-1,"far":"x","drafts":3}', '{"at":1.5}']) {
      localStorage.setItem("sanstok.lesson.A01", kept);
      expect(readPlace("A01", 10)).toEqual(BEGIN);
    }
  });
  it("starts afresh without losing what was written freely", () => {
    const lesson = [step("explain"), step("exercise", { id: "a", kind: "fill" }), step("write", { id: "b", kind: "free_write" })];
    expect(afresh({ at: 3, far: 3, drafts: { a: "x", b: "मम दिनम्" } }, lesson)).toEqual({ at: 0, far: 3, drafts: { b: "मम दिनम्" } });
  });
});
