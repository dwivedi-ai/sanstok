import { expect, it } from "vitest";
import { enough } from "./enough";

it("stops when the rest would be too hard, and not after one slip", () => {
  expect(enough([undefined, undefined])).toBe(false);
  expect(enough([false, false, undefined])).toBe(false);
  expect(enough([false, false, false, undefined])).toBe(true);
  expect(enough([true, false, false, true, true, false, undefined])).toBe(false);
  expect(enough([false, false, true, false, false, undefined])).toBe(true);
  expect(enough([true, true, true, true, true, true, false, true, false, false, false])).toBe(true);
});
