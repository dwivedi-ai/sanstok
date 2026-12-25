/** What could not be saved yet, kept in the browser. Each window keeps its own, so that two windows never write over each other's. */
import type { Written } from "./saver";

export interface Kept {
  written: Written;
  /** The version it was written on; 0 for a piece that was never saved. */
  version: number;
  at: string;
}
export interface Shelf {
  put(id: string | null, kept: Kept): void;
  drop(id: string | null): void;
  /** Everything kept for a piece, the latest first. It stays until it is dropped. */
  find(id: string | null): (Kept & { drop: () => void })[];
}
const START = "sanstok.unsaved.", WINDOW = "sanstok.window";

function windowName(): string {
  try {
    const known = sessionStorage.getItem(WINDOW) ?? Math.random().toString(36).slice(2, 8);
    sessionStorage.setItem(WINDOW, known);
    return known;
  } catch {
    return "one";
  }
}
const isKept = (x: unknown): x is Kept => {
  const k = x as Kept | null;
  return typeof k?.written?.text === "string" && typeof k.written.title === "string" && typeof k.version === "number" && typeof k.at === "string";
};
export function browserShelf(store: Storage | undefined = globalThis.localStorage, mine = windowName()): Shelf {
  const key = (id: string | null, name = mine) => `${START}${id ?? "new"}.${name}`;
  const quietly = <T>(run: () => T, otherwise: T): T => {
    try {
      return run();
    } catch {
      return otherwise;                                 // A browser that keeps nothing still works.
    }
  };
  return {
    put: (id, kept) => quietly(() => store.setItem(key(id), JSON.stringify(kept)), undefined),
    drop: id => quietly(() => store.removeItem(key(id)), undefined),
    find: id => quietly(() => {
      const start = key(id, ""), names = Array.from({ length: store.length }, (_, i) => store.key(i)!).filter(k => k.startsWith(start));
      return names.flatMap(name => {
        const kept: unknown = quietly(() => JSON.parse(store.getItem(name)!), null);
        return isKept(kept) ? [{ ...kept, drop: () => quietly(() => store.removeItem(name), undefined) }] : [];
      }).sort((a, b) => b.at.localeCompare(a.at));
    }, []),
  };
}
