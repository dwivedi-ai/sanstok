import { expect, it } from "vitest";
import { topicOf } from "./Rule";

it("finds the topic that practises a rule, and none where there is none", () => {
  const topics = ["case.2.s", "case.2.p", "sandhi.when", "tense.lat.1.s", "tense.lan", "agree.verb"].map(id => ({ id }));
  expect(topicOf("sandhi.when", topics)).toBe("sandhi.when");
  expect(topicOf("case.2", topics)).toBe("case.2.s");
  expect(topicOf("agree.verb-subject", topics)).toBe("agree.verb");
  expect(topicOf("tense.la", topics)).toBeUndefined();
  expect(topicOf("6.1.77", topics)).toBeUndefined();
});
