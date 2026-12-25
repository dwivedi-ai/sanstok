import { describe, expect, it } from "vitest";
import { iast } from "./iast";
import { count, fill } from "./language";
import { applyEdits, nextLetter, points, wholeLetters } from "./points";

describe("iast", () => {
  // Written by the program itself (sanstok.text): both must spell alike.
  it.each([
    ["प्रातः सीता नदीतीरं गच्छति।", "prātaḥ sītā nadītīraṃ gacchati."],
    ["कार्त्स्न्यम्", "kārtsnyam"], ["क्षेत्रं ज्ञानम्", "kṣetraṃ jñānam"], ["पितॄणाम्", "pitṝṇām"], ["कॢप्तः", "kḷptaḥ"],
    ["रामोऽस्ति", "rāmo'sti"], ["प्रउगम्", "praugam"], ["अइउण्", "aiuṇ"], ["१२॥", "12.."], ["ऋषिः औषधम् ऐक्यम्", "ṛṣiḥ auṣadham aikyam"],
  ])("%s", (deva, latin) => expect(iast(deva)).toBe(latin));
  it("leaves other letters alone", () => expect(iast("Hello, राम!")).toBe("Hello, rāma!"));
});

describe("places in a text", () => {
  const text = "🙂 गच्छति 𑀅 x";
  it("converts both ways", () => {
    const p = points(text), letters = [...text];
    letters.forEach((_, i) => {
      expect(p.toJs(i)).toBe(letters.slice(0, i).join("").length);
      expect(p.fromJs(p.toJs(i))).toBe(i);
    });
    expect(p.toJs(letters.length)).toBe(text.length);
    expect(points("गज").toJs(99)).toBe(2);
  });
  it("never marks half a joined letter", () => {
    const word = "स गच्छन्ति। न";
    expect(wholeLetters(word, 4, 5)).toEqual([3, 6]);          // च्छ
    expect(wholeLetters(word, 2, 10)).toEqual([2, 10]);
    expect(wholeLetters(word, 6, 8)).toEqual([6, 10]);         // न्ति
  });
  it("steps over whole letters", () => {
    expect(nextLetter("प्रातः", 0, true)).toBe(4);
    expect(nextLetter("प्रातः", 4, false)).toBe(0);
    expect(nextLetter("प्रातः", 6, true)).toBe(6);
    expect(nextLetter("प्रातः", 0, false)).toBe(0);
  });
  it("applies several edits from the last to the first", () => {
    expect(applyEdits("🙂 अहं गच्छति", [{ start: 2, end: 5, text: "त्वं" }, { start: 6, end: 12, text: "गच्छसि" }])).toBe("🙂 त्वं गच्छसि");
  });
});

it("fills in numbers and values", () => {
  const many = { hi: "{n} शब्द", en: "{n} words" }, one = { hi: "1 शब्द", en: "1 word" };
  expect(count(1, many, one).en).toBe("1 word");
  expect(count(3, many, one)).toEqual({ hi: "3 शब्द", en: "3 words" });
  expect(fill({ hi: "{a}{b}", en: "{a} {c}" }, { a: 1 }).en).toBe("1 {c}");
});
