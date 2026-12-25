/** Saves one piece: after a short rest, one save at a time, and never over text that is newer. What could not be saved lies on the shelf. */
import { api, asProblem, type Problem } from "@/api/client";
import type { Piece } from "@/api/shapes";
import type { Kept, Shelf } from "./shelf";

/** What the person writes on this page. Everything else of a piece stays as it is. */
export type Written = Pick<Piece, "title" | "kind" | "text" | "helped">;
export type SaveState =
  | { at: "empty" | "saved" | "waiting" | "saving" }
  /** It is tried again by itself. */
  | { at: "failed"; problem: Problem }
  /** The piece was changed in another window. The person chooses. */
  | { at: "clash"; theirs: Piece }
  /** The piece was deleted meanwhile. */
  | { at: "gone"; problem: Problem };

export interface Store {
  create(written: Written, leaving: boolean): Promise<Piece>;
  save(piece: Piece, leaving: boolean): Promise<Piece>;
  read(id: string): Promise<Piece>;
}
// A browser finishes a request after the page is closed only when it is small.
const LAST_WORDS = 60_000;
const outlives = (body: unknown, leaving: boolean) => leaving && new TextEncoder().encode(JSON.stringify(body)).length < LAST_WORDS;
export const program: Store = {
  // A new piece cannot say yet that it was helped; the save after it does.
  create: ({ title, kind, text }, leaving) => {
    const body = { title, kind, text, author: "", place: "", audience: "", purpose: "" };
    return api.post("/pieces", { body, keepalive: outlives(body, leaving) });
  },
  save: (body, leaving) => api.put("/pieces/{piece_id}", { path: { piece_id: body.id }, body, keepalive: outlives(body, leaving) }),
  read: piece_id => api.get("/pieces/{piece_id}", { path: { piece_id } }),
};

const REST = 1500, KEEP = 400, FIRST_WAIT = 4000, LONGEST_WAIT = 30_000;
export const written = ({ title, kind, text, helped }: Written): Written => ({ title, kind, text, helped });
const same = (a: Written, b: Written) => a.text === b.text && a.title === b.title && a.kind === b.kind && !a.helped === !b.helped;
const isEmpty = (w: Written) => !w.text.trim() && !w.title.trim();

export class Saver {
  piece: Piece | null;
  now: Written;
  state: SaveState;
  private saved: Written;
  private busy: Promise<void> | null = null;
  private timer = 0;
  private keepTimer = 0;
  private tries = 0;
  private closed = false;
  private listeners = new Set<() => void>();

  /** `begin` is what the person had written when it was not saved, if it differs from the piece. */
  constructor(private store: Store, private shelf: Shelf, piece: Piece | null, kind: Written["kind"], private begin?: Kept & { drop?: () => void }) {
    this.piece = piece;
    this.saved = piece ? written(piece) : { title: "", kind, text: "", helped: false };
    this.now = begin?.written ?? this.saved;
    this.state = { at: piece ? "saved" : "empty" };
    if (!begin || same(this.now, this.saved)) return;
    if (piece && begin.version !== piece.version) this.state = { at: "clash", theirs: piece };
    else this.wait();
  }
  subscribe = (tell: () => void) => (this.listeners.add(tell), () => void this.listeners.delete(tell));
  private set(state: SaveState) {
    this.state = state;
    this.listeners.forEach(tell => tell());
  }
  get dirty(): boolean {
    return !same(this.now, this.saved) && (this.piece !== null || !isEmpty(this.now));
  }

  change(what: Partial<Written>): void {
    this.now = { ...this.now, ...what };
    if (!this.dirty) {
      if (this.state.at === "waiting") (clearTimeout(this.timer), this.shelf.drop(this.piece?.id ?? null), this.set({ at: this.piece ? "saved" : "empty" }));
      return;
    }
    this.keepTimer ||= window.setTimeout(() => this.keep(), KEEP);
    if (this.state.at === "empty" || this.state.at === "saved" || this.state.at === "waiting") this.wait();
  }
  private wait() {
    clearTimeout(this.timer);
    this.timer = window.setTimeout(() => void this.save(), REST);
    if (this.state.at !== "waiting") this.set({ at: "waiting" });
  }
  private keep() {
    clearTimeout(this.keepTimer);
    this.keepTimer = 0;
    if (this.dirty) this.shelf.put(this.piece?.id ?? null, { written: this.now, version: this.piece?.version ?? 0, at: new Date().toISOString() });
  }

  /** Saves what is there now. Called while a save runs, it waits for that one and then saves what has come since. */
  async save(leaving = false): Promise<void> {
    clearTimeout(this.timer);
    this.keep();
    while (this.busy) await this.busy;
    if (!this.dirty || this.state.at === "clash" || this.state.at === "gone") return;
    this.busy = this.send(leaving).finally(() => (this.busy = null));
    await this.busy;
  }
  private async send(leaving: boolean) {
    const sending = this.now, before = this.piece;
    if (this.state.at !== "failed") this.set({ at: "saving" });
    try {
      const piece = before ? await this.store.save({ ...before, ...sending }, leaving) : await this.store.create(sending, leaving);
      this.settle(piece, sending);
    } catch (e) {
      await this.failed(asProblem(e));
    }
  }
  private settle(piece: Piece, sent: Written) {
    this.shelf.drop(this.piece?.id ?? null);
    this.begin?.drop?.();
    [this.piece, this.saved, this.tries] = [piece, { ...sent, helped: piece.helped }, 0];
    if (this.dirty) (this.set({ at: "waiting" }), this.keep(), this.closed || this.wait());
    else this.set({ at: "saved" });
  }
  private async failed(problem: Problem) {
    if (problem.code === "piece.changed_elsewhere") {
      const theirs = await this.store.read(this.piece!.id).catch(asProblem);
      if (!(theirs instanceof Error)) return this.set({ at: "clash", theirs });
      problem = theirs;
    }
    if (problem.code === "piece.not_found") return this.set({ at: "gone", problem });
    this.set({ at: "failed", problem });
    if (!this.closed) this.timer = window.setTimeout(() => void this.save(), Math.min(LONGEST_WAIT, FIRST_WAIT * 2 ** this.tries++));
  }

  /** After a clash: both texts stay among the versions, and the chosen one is the last. */
  async choose(which: "mine" | "theirs"): Promise<void> {
    if (this.state.at !== "clash") return;
    const { theirs } = this.state, mine = this.now;
    [this.piece, this.saved] = [theirs, written(theirs)];
    this.set({ at: "waiting" });
    await this.save();
    if (which === "mine" || this.now !== mine) return;
    this.change(written(theirs));
    await this.save();
  }
  /** Goes on as a new piece, and leaves the other one as it is. */
  async asNew(): Promise<void> {
    this.shelf.drop(this.piece?.id ?? null);
    this.piece = null;
    this.saved = { title: "", kind: this.now.kind, text: "", helped: false };
    this.set({ at: "waiting" });
    await this.save();
  }
  open(): void {
    this.closed = false;
  }
  /** The program wrote the piece itself, as it does at the end of a timed session. */
  adopt(piece: Piece): void {
    clearTimeout(this.timer);
    this.shelf.drop(piece.id);
    [this.piece, this.saved] = [piece, written(piece)];
    if (this.dirty) (this.keep(), this.set({ at: "waiting" }), this.wait());
    else this.set({ at: "saved" });
  }
  /** The last save when the page is left. What fails now is offered again when the piece is opened. */
  async close(): Promise<void> {
    this.closed = true;
    await this.save(true);
    clearTimeout(this.timer);
  }
}

/** Finds what was not saved last time. What was saved after all is cleared away. */
export function unsaved(shelf: Shelf, piece: Piece | null, last: Piece | null = piece): ReturnType<Shelf["find"]>[number] | undefined {
  return shelf.find(piece?.id ?? null).find(kept => {
    const known = last !== null && same(kept.written, written(last));
    if (known) kept.drop();
    return !known;
  });
}
