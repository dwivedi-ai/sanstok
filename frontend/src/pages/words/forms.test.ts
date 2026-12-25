import { describe, expect, it } from "vitest";
import type { Features, Form, Table, Transformation } from "@/api/shapes";
import { inPlainWords, mainTiles, otherEndings, sameForm, startIn, tableText, tabsOf, tileOf, tileTitle } from "./forms";

const form = (deva: string, features: Partial<Features>): Form => ({ text: { slp1: deva, deva, iast: deva }, features: { pos: "n", ...features } as Features, status: "usual", rules: [] });
const tile = (id: string, group: Transformation["group"], sample: Form, table: string | null = null): Transformation =>
  ({ id, group, title: { hi: id, en: id }, explain: { hi: "", en: "" }, sample, level: 1, table }) as Transformation;
const verb = (lakara: Features["lakara"], more: Partial<Features> = {}): Partial<Features> => ({ pos: "v", lakara, person: 3, number: 1, pada: "P", voice: "active", ...more });

const LAT = tile("lat", "tense", form("करोति", verb("lat")), "lat.P.active"), LAN = tile("lan", "tense", form("अकरोत्", verb("lan")), "lan.P.active");
const LAT_A = tile("lat.A", "tense", form("कुरुते", verb("lat", { pada: "A" })), "lat.A.active"), PASSIVE = tile("passive.lat", "voice", form("क्रियते", verb("lat", { pada: "A", voice: "passive" })), "lat.A.passive");
const TA = tile("ta", "participle", form("कृतः", { pos: "adj", krt: "ta", gender: "m", case: 1, number: 1 }), "ta.m");
const VERB = [LAT, LAN, LAT_A, PASSIVE, TA];
const WHO = tile("case_1", "case", form("सुन्दरः", { pos: "adj", gender: "m", case: 1, number: 1 }), "m"), MANY = tile("plural", "case", form("सुन्दराः", { pos: "adj", gender: "m", case: 1, number: 3 }), "m");
const M = tile("masculine", "gender", form("सुन्दरः", { pos: "adj", gender: "m", case: 1, number: 1 }), "m"), F = tile("feminine", "gender", form("सुन्दरी", { pos: "adj", gender: "f", case: 1, number: 1 }), "f"), N = tile("neuter", "gender", form("सुन्दरम्", { pos: "adj", gender: "n", case: 1, number: 1 }), "n");

describe("mainTiles", () => {
  it("fills up when the usual four are not all there", () => expect(mainTiles(VERB, { verb: { root: "kf", gana: 8, prefixes: [], upadesha: "", padas: ["P", "A"], derived: "" } }).map(t => t.id)).toEqual(["lat", "lan", "lat.A", "passive.lat"]));
  it("shows the genders first and not the same form twice", () => expect(mainTiles([WHO, MANY, M, F, N], { verb: null }).map(t => t.id)).toEqual(["masculine", "feminine", "neuter", "plural"]));
  it("is empty for a word without forms", () => expect(mainTiles([], { verb: null })).toEqual([]));
});

describe("tileOf", () => {
  it("finds the tense, whichever person", () => expect(tileOf(VERB, form("कुर्वन्ति", verb("lat", { number: 3 })))).toBe(LAT));
  it("tells active from passive and one set of endings from the other", () => {
    expect(tileOf(VERB, form("कुर्वते", verb("lat", { pada: "A", number: 3 })))).toBe(LAT_A);
    expect(tileOf(VERB, form("क्रियन्ते", verb("lat", { pada: "A", voice: "passive", number: 3 })))).toBe(PASSIVE);
  });
  it("finds the participle in any gender", () => expect(tileOf(VERB, form("कृतानि", { pos: "adj", krt: "ta", gender: "n", case: 1, number: 3 }))).toBe(TA));
  it("finds nothing for what is not there", () => expect(tileOf(VERB, form("चकार", verb("lit")))).toBeUndefined());
  it("finds the gender of a form without a button of its own", () => expect(tileOf([WHO, MANY, M, F, N], form("सुन्दर्या", { pos: "adj", gender: "f", case: 3, number: 1 }))).toBe(F));
});

describe("tabsOf", () => {
  it("gives the tenses of the same voice and endings", () => expect(tabsOf("lat.P.active", VERB).map(t => t.id)).toEqual(["lat.P.active", "lan.P.active"]));
  it("gives the genders of an adjective, and all three of a participle", () => {
    expect(tabsOf("m", [M, F, N], ["m", "f", "n"]).map(t => t.id)).toEqual(["m", "f", "n"]);
    expect(tabsOf("ta.m", VERB).map(t => t.id)).toEqual(["ta.m", "ta.f", "ta.n"]);
  });
  it("knows the other endings only where the verb has them", () => {
    expect(otherEndings("lat.P.active", VERB)).toBe("lat.A.active");
    expect(otherEndings("lan.P.active", VERB)).toBeUndefined();
    expect(otherEndings("lat.A.passive", VERB)).toBeUndefined();
  });
});

describe("a table", () => {
  const cell = (features: Partial<Features>, ...forms: string[]) => ({ features: { pos: "pron", ...features } as Features, label: { hi: "", en: "" }, forms: forms.map(f => form(f, { pos: "pron", ...features })) });
  const table: Table = { id: "mfn", title: { hi: "", en: "" }, explain: { hi: "", en: "" }, rows: [{ hi: "", en: "whom" }, { hi: "", en: "call" }], columns: [{ hi: "", en: "one" }, { hi: "", en: "two" }],
    cells: [[cell({ case: 2, number: 1 }, "माम्", "मा"), cell({ case: 2, number: 2 }, "आवाम्", "नौ")], [cell({ case: 8, number: 1 }), cell({ case: 8, number: 2 })]] };
  it("opens on the form that was chosen, else on the same place", () => {
    expect(startIn(table, form("मा", { pos: "pron", case: 2, number: 1 }))?.text.deva).toBe("मा");
    expect(startIn(table, form("त्वाम्", { pos: "pron", case: 2, number: 2 }))?.text.deva).toBe("आवाम्");
    expect(startIn(table, form("अहम्", { pos: "pron", case: 1, number: 1 }))?.text.deva).toBe("माम्");
  });
  it("is copied with every form and a dash for what does not exist", () => expect(tableText(table, b => b.en, r => table.rows[r]!.en)).toBe("\tone\ttwo\nwhom\tमाम् / मा\tआवाम् / नौ\ncall\t—\t—"));
});

describe("words for a form", () => {
  it("are plain", () => {
    expect(inPlainWords(form("गच्छति", verb("lat")), LAT).en).toBe("He, she or it · now, or always");
    expect(inPlainWords(form("कमले", { case: 7, number: 1 })).en).toBe("One · in, on, at");
    expect(inPlainWords(form("च", { pos: "ind" })).hi).toBe("यह शब्द कभी नहीं बदलता।");
    expect(inPlainWords(null).en).toMatch(/^This is the basic form/);
  });
  it("name the tiles shortly", () => {
    expect(tileTitle(LAT).en).toBe("Present");
    expect(tileTitle(MANY).en).toBe("Many");
  });
  it("forgive a gender that the form does not show", () => {
    expect(sameForm(form("मया", { pos: "pron", case: 3, number: 1 }), form("मया", { pos: "pron", case: 3, number: 1, gender: "m" }))).toBe(true);
    expect(sameForm(form("कमले", { case: 1, number: 2 }), form("कमले", { case: 7, number: 1 }))).toBe(false);
  });
});
