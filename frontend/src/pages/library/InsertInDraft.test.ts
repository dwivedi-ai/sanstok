import { expect, it } from "vitest";
import { withLine } from "./InsertInDraft";

it("puts a line below what is there, without empty lines between", () => {
  expect(withLine("", "क")).toBe("क");
  expect(withLine(" \n", "क")).toBe("क");
  expect(withLine("अ।\n\n", "क")).toBe("अ।\nक");
  expect(withLine("  अ।", "क")).toBe("  अ।\nक");
});
