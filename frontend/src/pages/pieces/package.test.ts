import { expect, it } from "vitest";
import { explained, packagesOf, versionIn } from "./package";

it("finds the packages of one piece only, the latest first", () => {
  const all = ["/a/2026-nadi-v2", "/a/2026-nadi-v10", "/a/2026-nadi-v10-2", "/a/2026-nadi-tire-v3", "C:\\b\\2026-nadi-v1"].map(folder => ({ folder, damaged: [] }));
  expect(packagesOf(all, "2026-nadi").map(p => p.folder)).toEqual(["/a/2026-nadi-v10-2", "/a/2026-nadi-v10", "/a/2026-nadi-v2", "C:\\b\\2026-nadi-v1"]);
  expect(versionIn("/a/2026-nadi-very-old-v3", "2026-nadi")).toBeNull();
  expect(versionIn("/a/2026-nadi-v3/", "2026-nadi")).toBe(3);
});
it("puts what to read first at the top and keeps files it does not know", () =>
  expect(explained(["text.txt", "new.bin", "SHA256SUMS.txt", "0-READ-ME.txt"]).map(f => [f.name, !!f.what])).toEqual([["0-READ-ME.txt", true], ["text.txt", true], ["SHA256SUMS.txt", true], ["new.bin", false]]));
