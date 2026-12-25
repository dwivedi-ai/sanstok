import { describe, expect, it } from "vitest";
import { countsOf, latinAt, sentenceAt, sentencesOf, wordAt } from "./text";

const shown = (text: string) => sentencesOf(text).map(s => text.slice(s.from, s.to));
describe("sentences", () => {
  it("end at a danda, another mark or a line break", () => {
    expect(shown("सीता गच्छति। सा कुत्र अस्ति? वने\nरामः  ")).toEqual(["सीता गच्छति।", "सा कुत्र अस्ति?", "वने", "रामः"]);
  });
  it("keep the closing quote and the number of a verse", () => {
    expect(shown("“अहं गच्छामि।” इति ॥ १ ॥\n॥ २ ॥\nरामः")).toEqual(["“अहं गच्छामि।”", "इति ॥ १ ॥", "रामः"]);
  });
  it("do not end at a dot inside a word", () => expect(shown("k.r.s.na.h asti. saH")).toEqual(["k.r.s.na.h asti.", "saH"]));
  it("are counted with the words", () => {
    expect(countsOf("प्रातः सीता नदीतीरं गच्छति।\nतत्र  कमलानि सन्ति ।")).toEqual({ words: 7, sentences: 2 });
    expect(countsOf(" ।\n ")).toEqual({ words: 0, sentences: 0 });
  });
});
describe("the sentence at a place", () => {
  const text = "सीता गच्छति। रामः वदति।\n\nबालकः";
  const at = (place: number) => sentenceAt(text, place)?.text;
  it("is the one around it", () => expect([at(0), at(12), at(14)]).toEqual(["सीता गच्छति।", "सीता गच्छति।", "रामः वदति।"]));
  it("is the last one written when nothing stands there", () => expect([at(24), sentenceAt("सीता गच्छति। ", 13)?.text]).toEqual(["रामः वदति।", "सीता गच्छति।"]));
  it("is none in an empty text", () => expect(sentenceAt(" \n", 1)).toBeNull());
});
describe("the word at a place", () => {
  const text = "सा (गच्छन्ति)।";
  it("is whole, without punctuation", () => expect([wordAt(text, 4)?.text, wordAt(text, 7)?.text, wordAt(text, 12)?.text]).toEqual(["गच्छन्ति", "गच्छन्ति", "गच्छन्ति"]));
  it("is none beside punctuation or a number", () => expect([wordAt("क । १", 3), wordAt("क । १", 5)]).toEqual([null, null]));
});
describe("Latin letters", () => {
  const found = (line: string, at = line.length, after?: number) => {
    const s = latinAt(line, at, after);
    return s && line.slice(s.from, s.to);
  };
  it("are taken as one stretch with their stop", () => {
    expect(found("सीता gRhaM gacchati.")).toBe("gRhaM gacchati.");
    expect(found("gacchāmi")).toBe("gacchāmi");
    expect(found("k.r.s.na.h")).toBe("k.r.s.na.h");
  });
  it("are none before a place that was kept, nor away from it", () => {
    expect(found("hello namaste", 13, 5)).toBe("namaste");
    expect(found("namaste सीता")).toBeNull();
    expect(found("सीता")).toBeNull();
  });
});
