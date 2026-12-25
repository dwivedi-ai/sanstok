import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { Problem } from "@/api/client";
import type { Piece } from "@/api/shapes";
import { program as real, Saver, unsaved, written, type Store } from "./saver";
import { browserShelf, type Shelf } from "./shelf";

/** The program, as far as saving goes. */
function fake() {
  const pieces = new Map<string, Piece>(), log: string[] = [];
  const state = { fail: null as Problem | null, atOnce: 0, most: 0, slow: 10 };
  const answer = async <T>(run: () => T): Promise<T> => {
    state.most = Math.max(state.most, ++state.atOnce);
    await new Promise(done => setTimeout(done, state.slow));
    state.atOnce -= 1;
    if (state.fail) throw state.fail;
    return run();
  };
  const store: Store = {
    create: w => answer(() => {
      const piece = { ...w, helped: false, id: `p${pieces.size + 1}`, version: 1 } as Piece;
      (pieces.set(piece.id, piece), log.push(`new ${w.text}`));
      return piece;
    }),
    save: p => answer(() => {
      const old = pieces.get(p.id);
      if (!old) throw new Problem("piece.not_found", { hi: "", en: "" }, 404);
      if (old.version !== p.version) throw new Problem("piece.changed_elsewhere", { hi: "", en: "" }, 409);
      const piece = { ...p, version: p.version + 1 };
      (pieces.set(p.id, piece), log.push(p.text));
      return piece;
    }),
    read: async id => pieces.get(id)!,
  };
  return { store, pieces, log, state };
}
const DOWN = new Problem("offline", { hi: "", en: "" });
let program: ReturnType<typeof fake>, shelf: Shelf;
const start = (piece: Piece | null = null, begin?: ConstructorParameters<typeof Saver>[4]) => new Saver(program.store, shelf, piece, "story", begin);
const rest = (ms = 1600) => vi.advanceTimersByTimeAsync(ms);
const begun = async (text = "एक") => {
  const s = start();
  s.change({ text });
  await rest();
  return s;
};
beforeEach(() => {
  vi.useFakeTimers();
  localStorage.clear();
  [program, shelf] = [fake(), browserShelf(localStorage, "a")];
});
afterEach(() => void vi.useRealTimers());

describe("saving", () => {
  it("stores nothing until something is written", async () => {
    const s = start();
    s.change({ kind: "letter" });
    s.change({ text: " " });
    await rest();
    expect([program.log, s.state.at]).toEqual([[], "empty"]);
  });
  it("saves once after a rest, not at every letter", async () => {
    const s = start();
    for (const text of ["स", "सी", "सीता"]) (s.change({ text }), await rest(500));
    expect([program.log, s.state.at]).toEqual([[], "waiting"]);
    await rest();
    expect([program.log, s.state.at, s.piece?.version]).toEqual([["new सीता"], "saved", 1]);
  });
  it("never runs two saves at once, and what came meanwhile follows", async () => {
    program.state.slow = 3000;
    const s = start();
    s.change({ text: "एक" });
    await rest();
    s.change({ text: "एक दो" });
    void s.save();
    void s.save();
    await rest(20_000);
    expect([program.state.most, program.log, s.state.at]).toEqual([1, ["new एक", "एक दो"], "saved"]);
  });
  it("needs no save when a change is taken back", async () => {
    const s = await begun();
    s.change({ text: "एक दो" });
    s.change({ text: "एक" });
    expect(s.state.at).toBe("saved");
    await rest();
    expect(program.log).toEqual(["new एक"]);
  });
});
describe("a new piece", () => {
  it("sends only what the program takes", async () => {
    const asked = vi.spyOn(globalThis, "fetch").mockResolvedValue(new Response("{}", { status: 201 }));
    await real.create({ title: "", kind: "story", text: "एकः", helped: true }, false);
    expect(Object.keys(JSON.parse(String(asked.mock.calls[0]![1]!.body))).sort()).toEqual(["audience", "author", "kind", "place", "purpose", "text", "title"]);
    asked.mockRestore();
  });
  it("is marked as helped by the save after the first", async () => {
    const s = start();
    s.change({ text: "एकः बकः तिष्ठति।", helped: true });
    await rest(4000);
    expect([...program.pieces.values()][0]).toMatchObject({ helped: true, version: 2 });
    expect(s.state.at).toBe("saved");
  });
});

describe("a save that fails", () => {
  it("is said, kept in the browser and tried again", async () => {
    const s = await begun();
    program.state.fail = DOWN;
    s.change({ text: "एक दो" });
    await rest();
    expect(s.state.at).toBe("failed");
    expect(shelf.find("p1")[0]?.written.text).toBe("एक दो");
    s.change({ text: "एक दो त्रीणि" });
    expect(s.state.at).toBe("failed");
    program.state.fail = null;
    await rest(10_000);
    expect([program.pieces.get("p1")!.text, s.state.at, shelf.find("p1")]).toEqual(["एक दो त्रीणि", "saved", []]);
  });
  it("is offered again when the piece is opened, also when it was never saved", async () => {
    program.state.fail = DOWN;
    const s = start();
    s.change({ text: "एक" });
    void s.close();
    await rest();
    program.state.fail = null;
    const kept = unsaved(browserShelf(localStorage, "b"), null)!;
    expect(kept.written.text).toBe("एक");
    const again = new Saver(program.store, browserShelf(localStorage, "b"), null, "story", kept);
    await rest();
    expect([program.log, again.state.at, shelf.find(null)]).toEqual([["new एक"], "saved", []]);
  });
  it("is forgotten when it had arrived after all", async () => {
    const s = await begun();
    shelf.put("p1", { written: s.now, version: 1, at: "2026-12-24T10:00:00Z" });
    expect([unsaved(shelf, s.piece), shelf.find("p1")]).toEqual([undefined, []]);
  });
});
describe("a piece changed in another window", () => {
  const clash = async () => {
    const s = await begun(), other = start(s.piece);
    other.change({ text: "दूसरा" });
    await rest();
    s.change({ text: "मेरा" });
    await rest();
    return s;
  };
  it("is not written over: both texts are shown", async () => {
    const s = await clash();
    expect(s.state.at === "clash" && s.state.theirs.text).toBe("दूसरा");
    s.change({ text: "मेरा पाठ" });
    await rest(60_000);
    expect(program.pieces.get("p1")!.text).toBe("दूसरा");
  });
  it.each([["mine", ["मेरा"]], ["theirs", ["मेरा", "दूसरा"]]] as const)("keeps %s last and the other among the versions", async (which, more) => {
    const s = await clash();
    void s.choose(which);
    await rest();
    expect([program.log, s.state.at, s.now.text]).toEqual([["new एक", "दूसरा", ...more], "saved", more[more.length - 1]]);
  });
  it("can go on as a piece of its own", async () => {
    const s = await clash();
    void s.asNew();
    await rest();
    expect([...program.pieces.values()].map(p => p.text)).toEqual(["दूसरा", "मेरा"]);
  });
  it("is asked about when unsaved text was written on an older version", async () => {
    const s = await begun();
    const newer = { ...s.piece!, version: 3, text: "नया" }, kept = { written: { ...written(newer), text: "पुराना" }, version: 1, at: "" };
    expect(start(newer, kept).state.at).toBe("clash");
    expect(start({ ...newer, version: 1 }, kept).state.at).toBe("waiting");
  });
});
it("a deleted piece can be saved as a new one", async () => {
  const s = await begun();
  program.pieces.clear();
  s.change({ text: "एक दो" });
  await rest();
  expect(s.state.at).toBe("gone");
  void s.asNew();
  await rest();
  expect([s.state.at, [...program.pieces.values()].map(p => p.text)]).toEqual(["saved", ["एक दो"]]);
});
