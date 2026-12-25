/** Today's review: which cards ask for a meaning, how far one has come, and what is kept over a reload. */
import type { Bi, ReviewCard } from "@/api/shapes";
import type { IconName } from "@/parts/Icon";

export const ORIGINS: Record<ReviewCard["origin"], { icon: IconName; name: Bi }> = {
  word: { icon: "save", name: { hi: "सहेजा हुआ शब्द", en: "Saved word" } },
  lesson: { icon: "learn", name: { hi: "पाठ से", en: "From a lesson" } },
  mistake: { icon: "review", name: { hi: "पिछला सुधार", en: "Past correction" } },
};

const BOLD = /\*\*([^*]+)\*\*/g;
/** The word whose meaning is asked, or null for any other question. One remembers it alone, before any meanings are shown. */
export function wordAsked({ exercise: { kind, show, prompt, options, skills } }: ReviewCard): string | null {
  const words = [...prompt.hi.matchAll(BOLD)];
  const meanings = kind === "choose" && !show && skills.some(s => s.startsWith("word:")) && options.every(o => !o.text.hi.includes("**"));
  return meanings && words.length === 1 ? words[0]![1]! : null;
}

export interface Today {
  day: string;
  /** Cards answered since the day began, in this window. */
  done: number;
  draft?: { exercise: string; value: unknown };
}
const KEY = "sanstok.review";
const today = () => new Date().toLocaleDateString("sv");
export function readToday(): Today {
  const empty: Today = { day: today(), done: 0 };
  try {
    const kept = JSON.parse(sessionStorage.getItem(KEY) ?? "null") as Today | null;
    return kept?.day === empty.day && Number.isInteger(kept.done) ? kept : empty;
  } catch {
    return empty;
  }
}
export function keepToday(now: Today): void {
  try {
    sessionStorage.setItem(KEY, JSON.stringify(now));
  } catch {
    // Without a store only the count begins again after a reload.
  }
}
/** "2 / 3": the card on the screen and how many there are today. `counted`: it has been answered and is no longer among the `due`. */
export const position = (done: number, due: number, counted: boolean): { at: number; all: number } => ({ at: counted ? done : done + 1, all: Math.max(done + due, 1) });
