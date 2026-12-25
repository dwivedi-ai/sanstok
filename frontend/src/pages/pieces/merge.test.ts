import { describe, expect, it } from "vitest";
import type { Gloss, Piece } from "@/api/shapes";
import { detailsOf, merge, real, together } from "./merge";

const word = (deva: string, hi: string): Gloss => ({ word: { slp1: "", deva, iast: "" }, meaning: { hi, en: "" } });
const piece = (more: Partial<Piece> = {}): Piece => ({
  id: "p", kind: "story", title: "नदीतीरे", text: "सीता गच्छति।", created: "", updated: "", author: "अनया", place: "", audience: "", purpose: "", vikrama_date: "",
  translation_hi: "", translation_en: "", explanation: "", glosses: [], licence: "", status: "draft", helped: false, version: 1, ...more,
});
const base = detailsOf(piece());

describe("bringing two changes together", () => {
  it("keeps the newer text and version when only details changed here", () => {
    const { piece: out, clashes } = merge(base, { place: "काशी" }, piece({ text: "सीता गता।", version: 4 }));
    expect(clashes).toEqual([]);
    expect(out).toMatchObject({ place: "काशी", text: "सीता गता।", version: 4 });
  });
  it("keeps details changed elsewhere that were not touched here", () =>
    expect(merge(base, { place: "काशी" }, piece({ author: "अनया देवी" })).piece).toMatchObject({ place: "काशी", author: "अनया देवी" }));
  it("asks when both changed the same detail, and takes neither by itself", () => {
    const { piece: out, clashes } = merge(base, { title: "तीरे", place: "काशी" }, piece({ title: "नद्याः तीरे" }));
    expect(clashes).toEqual(["title"]);
    expect(out).toMatchObject({ title: "नद्याः तीरे", place: "काशी" });
  });
  it("does not ask when both made the same change", () => expect(merge(base, { title: "तीरे" }, piece({ title: "तीरे" })).clashes).toEqual([]));
  it("asks when one side emptied what the other changed", () => expect(merge(base, { title: "" }, piece({ title: "तीरे" })).clashes).toEqual(["title"]));
  it("does not take a value for a change that is as it was", () => expect(merge(base, { title: "नदीतीरे" }, piece({ title: "तीरे" })).piece.title).toBe("तीरे"));
  it("leaves out empty lines for words, and does not call them a change", () => {
    expect(real(base, { glosses: [word("", "")] })).toEqual([]);
    expect(merge(base, { glosses: [word("तीर", "किनारा"), word(" ", "")] }, piece()).piece.glosses).toHaveLength(1);
  });
  it("never sends another text, licence or state", () => {
    const theirs = piece({ licence: "CC BY 4.0", status: "finished", version: 9 });
    expect(merge(base, { author: "क" }, theirs).piece).toEqual({ ...theirs, author: "क" });
  });
});
it("keeps both texts, and the words of both once", () => {
  expect(together<"explanation">("एक", "दो")).toBe("एक\n\nदो");
  expect(together<"explanation">("", "दो")).toBe("दो");
  expect(together<"glosses">([word("तीर", "किनारा")], [word("तीर", "किनारा"), word("तीर", "बाण")])).toEqual([word("तीर", "किनारा"), word("तीर", "बाण")]);
});
