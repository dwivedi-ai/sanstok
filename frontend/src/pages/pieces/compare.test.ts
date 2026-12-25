import { describe, expect, it } from "vitest";
import { compare, differs, shortened, type Bit, type Row } from "./compare";

const show = (bits: Bit[] | null) => bits?.map(b => (b.changed ? `[${b.text}]` : b.text)).join("") ?? null;
const brief = (rows: Row[]) => rows.map(r => (r.kind === "same" ? r.text : r.kind === "skipped" ? r.lines.length : [show(r.old), show(r.now)]));
/** Whatever is shown on a side has to be that side's text, letter for letter. */
const side = (rows: Row[], which: "old" | "now") => rows.flatMap(r => (r.kind === "same" ? [r.text] : r.kind === "skipped" ? r.lines : r[which] ? [r[which]!.map(b => b.text).join("")] : [])).join("\n");

describe("two versions side by side", () => {
  it("marks only the words that differ", () => expect(brief(compare("प्रातः सीता गच्छति।", "प्रातः सीता नदीतीरं गच्छति।"))).toEqual([["प्रातः सीता गच्छति।", "प्रातः सीता [नदीतीरं ]गच्छति।"]]));
  it("shows added and removed lines on their side only", () => {
    expect(brief(compare("क\nख", "क\nख\nग"))).toEqual(["क", "ख", [null, "[ग]"]]);
    expect(brief(compare("क\nख\nग", "क\nग"))).toEqual(["क", ["[ख]", null], "ग"]);
  });
  it("takes two changed words and the gap between them as one change", () => expect(brief(compare("क ख ग घ", "क च छ घ"))).toEqual([["क [ख ग] घ", "क [च छ] घ"]]));
  it("knows an empty text", () => {
    expect(compare("", "")).toEqual([]);
    expect(brief(compare("", "क"))).toEqual([[null, "[क]"]]);
    expect(brief(compare("क", ""))).toEqual([["[क]", null]]);
  });
  it("finds nothing where nothing changed", () => expect(differs(compare("क\n\nख", "क\n\nख"))).toBe(false));
  it("loses no letter on either side", () => {
    const pairs = [["क ख\n\nग  घ\nङ", "क  ख\nग घ\n\nङ च"], ["अ\nब\nस\nद", "ब\nद\nअ"], [" क ", "क"], ["a\n", "a"]] as const;
    for (const [a, b] of pairs) expect([side(compare(a, b), "old"), side(compare(a, b), "now")]).toEqual([a, b]);
  });
  it("holds with long texts", () => {
    const long = Array.from({ length: 3000 }, (_, i) => `वाक्यम् ${i}`), other = [...long];
    other[1500] = "अन्यत् वाक्यम्";
    const rows = shortened(compare(long.join("\n"), other.join("\n")));
    expect(rows.map(r => r.kind)).toEqual(["skipped", "same", "changed", "same", "skipped"]);
    expect(side(rows, "now")).toBe(other.join("\n"));
    const all = compare(long.map(l => `${l} क`).join(" "), long.map(l => `${l} ख`).join(" "));
    expect(differs(all)).toBe(true);
  });
  it("does not leave out a few lines", () => expect(brief(shortened(compare("क\nख\nग", "क\nख\nघ")))).toEqual(["क", "ख", ["[ग]", "[घ]"]]));
});
