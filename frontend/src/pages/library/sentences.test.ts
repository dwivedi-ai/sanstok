import { describe, expect, it } from "vitest";
import { bySentence, sentencesOf } from "./sentences";

describe("sentences of a passage", () => {
  it("cuts at the bars and closes the gap before them", () => {
    expect(sentencesOf("पुत्रः रोदिति । माता पृच्छति ।")).toEqual(["पुत्रः रोदिति।", "माता पृच्छति।"]);
    expect(sentencesOf("आत्मनस्तु कामाय ॥")).toEqual(["आत्मनस्तु कामाय॥"]);
  });
  it("keeps what has no bar at its end, and the number of a verse with its verse", () => {
    expect(sentencesOf("सत्यं वद । धर्मं चर")).toEqual(["सत्यं वद।", "धर्मं चर"]);
    expect(sentencesOf("मा शुचः ॥ ६६ ॥")).toEqual(["मा शुचः॥ ६६॥"]);
    expect(sentencesOf("")).toEqual([]);
  });
});
describe("explained words", () => {
  const words = (...at: string[]) => at.map((a, i) => ({ at: a, i }));
  const places = (sentences: string[], ...at: string[]) => bySentence(sentences, words(...at)).map(s => s.map(w => w.i));
  it("go to the sentence they stand in", () => expect(places(["पुत्रः रोदिति।", "वत्स, किम्।"], "पुत्रः", "रोदिति", "वत्स,", "किम्")).toEqual([[0, 1], [2, 3]]));
  it("can be two for one written word", () => expect(places(["नास्ति दोषः।", "सः आह।"], "नास्ति", "नास्ति", "दोषः", "सः", "आह")).toEqual([[0, 1, 2], [3, 4]]));
  it("can be the same word twice", () => expect(places(["खण्डं खण्डं।", "कृत्वा गतः।"], "खण्डं", "खण्डं", "कृत्वा", "गतः")).toEqual([[0, 1], [2, 3]]));
  it("can be the same word at the end of one sentence and the start of the next", () => expect(places(["सः गतः।", "गतः सः।"], "सः", "गतः", "गतः", "सः")).toEqual([[0, 1], [2, 3]]));
  it("are never lost, even where the spelling differs", () => expect(places(["सः आह।", "कः अत्र।"], "सः", "प्राह", "कः", "अत्र", "एव").flat()).toEqual([0, 1, 2, 3, 4]));
});
