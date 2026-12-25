import type { Sample } from "@/api/shapes";

/** Sessions that were finished and could be measured, the oldest first. `/progress` declares them as plain objects; they are `Sample`s. */
export const measured = (samples: readonly unknown[]): Sample[] =>
  (samples as readonly Sample[]).filter(s => s.ended !== null && s.words_per_minute !== null).sort((a, b) => a.started.localeCompare(b.started));

/** How many different cases, tenses, persons and so on were used, all together. */
export function kindsOfForms({ range }: Sample): number | null {
  return range ? Object.values(range).reduce<number>((sum, n) => sum + Number(n), 0) : null;
}
/** The span of the y axis: a little room around the values, never below nothing, and never flat. */
export function span(values: readonly number[]): [number, number] {
  const low = Math.min(...values), high = Math.max(...values);
  if (low === high) return [Math.max(0, low - Math.max(1, low * 0.25)), high + Math.max(high <= 1 ? 0.1 : 1, high * 0.25)];
  return [low, high];
}
