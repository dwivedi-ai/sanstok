import { describe, expect, it } from "vitest";
import type { Course, SkillTopic } from "@/api/shapes";
import { grouped, lessonOf, search, suggested } from "./topics";

const topic = (id: string, more: Partial<SkillTopic> = {}): SkillTopic => ({ id, title: { hi: id, en: id }, strength: null, seen: 0, fresh: true, ...more });
const lesson = (id: string, skills: string[], state: "done" | "next" | "open") => ({ id, title: { hi: "", en: "" }, goal: { hi: "", en: "" }, minutes: 15, skills, words: 9, state });
const course = {
  next_lesson: "A02",
  stages: [{ id: "A", title: { hi: "", en: "" }, goal: { hi: "", en: "" }, done: 1, lessons: [lesson("A01", ["tense.a"], "done"), lesson("A02", ["script.b", "tense.a"], "next"), lesson("A03", ["case.c"], "open")] }],
} as Course;
const ids = (topics: SkillTopic[]) => topics.map(t => t.id);

describe("topics", () => {
  const taught = lessonOf(course);
  it("belong to the first lesson that has them", () => {
    expect(taught.get("tense.a")?.lesson.id).toBe("A01");
    expect(taught.get("case.c")).toMatchObject({ stage: "A", n: 3 });
    expect(lessonOf(undefined).size).toBe(0);
  });
  it("are suggested weakest first, then from the next lesson, and new questions before old ones", () => {
    const all = [topic("case.c"), topic("script.b"), topic("tense.a", { seen: 3, strength: 0.6 }), topic("verb.d", { seen: 1, strength: 0.2 }), topic("write.e", { fresh: false, seen: 1, strength: 0 })];
    expect(ids(suggested(all, taught, 5))).toEqual(["verb.d", "tense.a", "script.b", "case.c", "write.e"]);
    expect(suggested(all, taught, 2)).toHaveLength(2);
  });
  it("stand in groups in the order of the course, and none is lost", () => {
    const groups = grouped([topic("tense.z"), topic("tense.a"), topic("odd.x"), topic("case.c")], taught);
    expect(groups.map(g => ids(g.topics))).toEqual([["tense.a", "tense.z"], ["case.c"], ["odd.x"]]);
  });
  it("are found by a word of either language", () => {
    const all = [topic("a", { title: { hi: "विसर्ग ः", en: "the sign ः (visarga)" } }), topic("b", { title: { hi: "मैं: -आमि", en: "I: -āmi" } })];
    expect(ids(search(all, "Visarga"))).toEqual(["a"]);
    expect(ids(search(all, "मैं"))).toEqual(["b"]);
    expect(ids(search(all, ""))).toEqual(["a", "b"]);
  });
});
