/** The course of a lesson: its parts, where the person is, and what they have written. Kept in the browser, so that a reload or a
    pause of a week loses nothing. */
import type { LessonStep } from "@/api/shapes";
import type { Draft } from "./exercise/logic";

export type PartName = "start" | "examples" | "rule" | "exercises" | "reading" | "writing" | "end";
/** A run of steps with one purpose, `from` its first step to before `to`. */
export interface Part { name: PartName; from: number; to: number }
const PART: Record<LessonStep["kind"], PartName> = { explain: "start", example: "examples", table: "examples", rule: "rule", exercise: "exercises", read: "reading", write: "writing" };

/** An explanation between other steps belongs to what came before it. The end is a step of its own after the last. */
export function partsOf(steps: readonly Pick<LessonStep, "kind">[]): Part[] {
  const parts: Part[] = [];
  steps.forEach(({ kind }, i) => {
    const last = parts.at(-1), name = kind === "explain" && last ? last.name : PART[kind];
    if (last?.name === name) last.to = i + 1;
    else parts.push({ name, from: i, to: i + 1 });
  });
  return [...parts, { name: "end", from: steps.length, to: steps.length + 1 }];
}

export interface Place {
  /** The step on the screen. The number of steps means: at the end. */
  at: number;
  /** The furthest step reached. Up to here one may go back and forth. */
  far: number;
  /** By the id of the exercise. */
  drafts: Record<string, Draft>;
}
export const BEGIN: Place = { at: 0, far: 0, drafts: {} };
export const goTo = (place: Place, step: number, steps: number): Place => {
  const at = Math.max(0, Math.min(step, steps));
  return { ...place, at, far: Math.max(place.far, at) };
};
/** From the beginning once more: the exercises are empty again, what the person wrote freely stays. */
export function afresh(place: Place, steps: readonly LessonStep[]): Place {
  const own = new Set(steps.flatMap(s => (s.exercise?.kind === "free_write" ? [s.exercise.id] : [])));
  return { at: 0, far: steps.length, drafts: Object.fromEntries(Object.entries(place.drafts).filter(([id]) => own.has(id))) };
}

const key = (lesson: string) => `sanstok.lesson.${lesson}`;
/** A lesson may have been rewritten since, and the store may hold anything: only what still makes sense is used. */
export function readPlace(lesson: string, steps: number): Place {
  try {
    const kept = JSON.parse(localStorage.getItem(key(lesson)) ?? "null") as Partial<Place> | null;
    const whole = (n: unknown) => (typeof n === "number" && Number.isInteger(n) && n >= 0 ? Math.min(n, steps) : 0);
    const at = whole(kept?.at), drafts = kept?.drafts;
    return { at, far: Math.max(at, whole(kept?.far)), drafts: typeof drafts === "object" && drafts !== null ? drafts : {} };
  } catch {
    return BEGIN;
  }
}
export function keepPlace(lesson: string, place: Place): void {
  try {
    localStorage.setItem(key(lesson), JSON.stringify(place));
  } catch {
    // A browser that keeps nothing still works, only without the place.
  }
}
/** Whether the person has gone beyond the first step. */
export const isBegun = (lesson: string): boolean => readPlace(lesson, Infinity).far > 0;
