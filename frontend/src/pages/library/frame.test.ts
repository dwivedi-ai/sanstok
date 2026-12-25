import { describe, expect, it } from "vitest";
import { filled, partsOf } from "./frame";

const gap = (after = "", ending = "", start = "") => ({ start, ending, after });
describe("sentence patterns", () => {
  it("finds the fixed words and the places", () => {
    expect(partsOf("यथा … एवं …")).toEqual(["यथा", gap(), "एवं", gap()]);
    expect(partsOf("येन अहं न … स्याम् किम्")).toEqual(["येन अहं न", gap(), "स्याम् किम्"]);
  });
  it("keeps endings and commas with their place", () => {
    expect(partsOf("…एन … न …ऐः")).toEqual([gap("", "एन"), gap(), "न", gap("", "ऐः")]);
    expect(partsOf("… न …, वयम् एव …")).toEqual([gap(), "न", gap(","), "वयम् एव", gap()]);
  });
  it("puts in what was typed and leaves dots where nothing was", () => {
    const parts = partsOf("… न …, वयम् एव …");
    expect(filled(parts, ["कालः", " यातः "])).toBe("कालः न यातः, वयम् एव …");
    expect(filled(partsOf("…एन … न …ऐः"), ["उद्यमेन", "कार्यम्"])).toBe("उद्यमेन कार्यम् न …ऐः");
  });
  it("closes the gap before a bar", () => expect(filled(partsOf("अवनमय … । उन्नमय … ।"), ["शिरः", "मनः"])).toBe("अवनमय शिरः। उन्नमय मनः।"));
});
