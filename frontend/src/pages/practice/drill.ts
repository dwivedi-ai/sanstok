/** A set of questions that is under way. Kept for this window, so that a reload neither changes the questions nor loses what was typed. */
import type { ExerciseCard } from "@/api/shapes";

export interface DrillSet {
  skill: string;
  cards: ExerciseCard[];
  /** The question on the screen; the number of questions means: finished. */
  at: number;
  /** How many were right at the first try, without help. */
  right: number;
  draft?: unknown;
}
const KEY = "sanstok.drill";
export function readSet(skill: string): DrillSet | null {
  try {
    const kept = JSON.parse(sessionStorage.getItem(KEY) ?? "null") as DrillSet | null;
    return kept?.skill === skill && Array.isArray(kept.cards) && kept.at < kept.cards.length ? kept : null;
  } catch {
    return null;
  }
}
export function keepSet(set: DrillSet): void {
  try {
    sessionStorage.setItem(KEY, JSON.stringify(set));
  } catch {
    // Without a store a reload brings new questions; nothing else changes.
  }
}
