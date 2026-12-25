import { expect, it } from "vitest";
import { kindsOfForms, measured, span } from "./measured";

const sample = (started: string, words_per_minute: number | null, ended: string | null = started) => ({ piece_id: started, started, ended, words_per_minute, range: { cases: 3, tenses: 1 } });

it("takes finished sessions, the oldest first", () => {
  expect(measured([sample("2026-12-20", 9), sample("2026-12-01", 5), sample("2026-12-22", null), sample("2026-12-23", 4, null)]).map(s => s.started)).toEqual(["2026-12-01", "2026-12-20"]);
  expect(kindsOfForms(measured([sample("2026-12-20", 9)])[0]!)).toBe(4);
});
it("leaves room around a single value and never divides by nothing", () => {
  for (const values of [[1], [0], [0.92], [12, 12]]) {
    const [low, high] = span(values);
    expect(high).toBeGreaterThan(low);
    expect(low).toBeGreaterThanOrEqual(0);
  }
  expect(span([4, 12, 8])).toEqual([4, 12]);
});
