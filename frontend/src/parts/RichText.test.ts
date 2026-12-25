import { expect, it } from "vitest";
import { blocks } from "./RichText";
import { wordsOf } from "./Sanskrit";

it("reads the text of a lesson", () => {
  expect(blocks("### पढ़ने का नियम\nपहली पंक्ति\nदूसरी\n\n| अंत | चिह्न |\n|---|---|\n| अ | **-ः** |\n\n1. एक\n2. दो\n- **अहम्** = मैं")).toEqual([
    { kind: "heading", text: "पढ़ने का नियम" },
    { kind: "text", text: "पहली पंक्ति\nदूसरी" },
    { kind: "table", head: ["अंत", "चिह्न"], rows: [["अ", "**-ः**"]] },
    { kind: "list", ordered: true, items: ["एक", "दो"] },
    { kind: "list", ordered: false, items: ["**अहम्** = मैं"] },
  ]);
});
it("finds the words of a line and their places", () => {
  expect(wordsOf("सः “गच्छति”। 🙂 तत्र-")).toEqual([
    { shown: "सः", text: "सः", at: 0 }, { shown: "“गच्छति”।", text: "गच्छति", at: 4 }, { shown: "🙂", text: "", at: 13 }, { shown: "तत्र-", text: "तत्र", at: 15 },
  ]);
});
