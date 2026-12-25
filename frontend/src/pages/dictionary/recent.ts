/** The words the person looked at last, kept in this browser only. */
import { useSyncExternalStore } from "react";
import type { Bi, Entry, Sa } from "@/api/shapes";

export interface Recent { id: string; lemma: Sa; meaning: Bi }
const KEY = "sanstok.words", MOST = 6;
const listeners = new Set<() => void>();
let kept: Recent[] | undefined;

function read(): Recent[] {
  if (kept) return kept;
  try {
    const all: unknown = JSON.parse(localStorage.getItem(KEY) ?? "[]");
    kept = Array.isArray(all) ? all.filter((r): r is Recent => typeof r?.id === "string" && typeof r.lemma?.deva === "string" && typeof r.meaning?.en === "string").slice(0, MOST) : [];
  } catch {
    kept = [];
  }
  return kept;
}
function write(all: Recent[]): void {
  kept = all;
  try {
    localStorage.setItem(KEY, JSON.stringify(all));
  } catch {
    // Without storage the list lasts as long as the page.
  }
  listeners.forEach(tell => tell());
}
export function remember({ id, lemma, senses }: Entry): void {
  const [first] = senses, all = read();
  if (all[0]?.id === id) return;
  write([{ id, lemma, meaning: { hi: first?.hi ?? "", en: first?.en ?? "" } }, ...all.filter(r => r.id !== id)].slice(0, MOST));
}
export const forgetRecent = (): void => write([]);
const subscribe = (tell: () => void) => (listeners.add(tell), () => void listeners.delete(tell));
export const useRecent = (): Recent[] => useSyncExternalStore(subscribe, read);
