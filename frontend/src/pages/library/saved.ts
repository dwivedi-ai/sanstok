/** Lines kept for later. The program has no place for them, so they stay in this browser. */
import { useSyncExternalStore } from "react";
import type { Bi, Sa } from "@/api/shapes";

export interface SavedLine { place: string; name: Sa | Bi; about: Bi }
const PLACE = "sanstok.library.saved";

let held: SavedLine[] | null = null;
const listeners = new Set<() => void>();
function saved(): SavedLine[] {
  try {
    return (held ??= JSON.parse(localStorage.getItem(PLACE) ?? "[]") as SavedLine[]);
  } catch {
    return (held = []);
  }
}
function subscribe(tell: () => void) {
  const elsewhere = (e: StorageEvent) => {
    if (e.key !== PLACE) return;
    held = null;
    tell();
  };
  listeners.add(tell);
  addEventListener("storage", elsewhere);
  return () => {
    listeners.delete(tell);
    removeEventListener("storage", elsewhere);
  };
}
/** False when the browser keeps nothing. */
function put(lines: SavedLine[]): boolean {
  try {
    localStorage.setItem(PLACE, JSON.stringify(lines));
  } catch {
    return false;
  }
  held = lines;
  listeners.forEach(tell => tell());
  return true;
}
export function useSaved() {
  const lines = useSyncExternalStore(subscribe, saved);
  return {
    lines,
    has: (place: string) => lines.some(l => l.place === place),
    add: (line: SavedLine) => put([line, ...lines.filter(l => l.place !== line.place)]),
    remove: (place: string) => put(lines.filter(l => l.place !== place)),
  };
}
