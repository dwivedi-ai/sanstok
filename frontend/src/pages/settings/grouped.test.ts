import { expect, it } from "vitest";
import { grouped, kindOf } from "./grouped";

it("knows what a licence amounts to, and hides none it does not know", () => {
  expect(["CC BY 4.0", "GNU GPL 3.0", "ancient text; Vidyut data MIT", "out of copyright", "cited only", "in copyright; single short phrases used as facts", "Own work", "our own", "some new licence"].map(kindOf)).toEqual(["licence", "licence", "licence", "old", "cited", "cited", "own", "own", "licence"]);
});
it("shows a work once, however many parts name it", () => {
  const s = (module: string, id: string, label: string, licence: string) => ({ module, id, label, licence, url: "" });
  const groups = grouped([s("a", "dcs", "DCS", "CC BY 4.0"), s("b", "dcs", "Digital Corpus of Sanskrit", "CC BY 4.0"), s("c", "whitney", "Whitney", "out of copyright")]);
  expect(groups.map(([k, l]) => [k, l.map(x => x.label)])).toEqual([["licence", ["Digital Corpus of Sanskrit"]], ["old", ["Whitney"]]]);
});
