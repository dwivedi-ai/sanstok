/** One tab stop for a group of words or cells; the arrow keys move inside it. */
import type { KeyboardEvent } from "react";

const items = (root: HTMLElement, what: string) => [...root.querySelectorAll<HTMLElement>(what)].filter(e => e.offsetParent !== null || !e.isConnected);
function go(root: HTMLElement, what: string, to: HTMLElement | undefined): boolean {
  if (!to) return false;
  for (const e of root.querySelectorAll<HTMLElement>(what)) e.tabIndex = e === to ? 0 : -1;
  to.focus();
  return true;
}
/** For a row of words: left, right, Home, End. Give it to `onKeyDown` of the group; mark the words with `data-stop`. */
export function moveAlong(event: KeyboardEvent<HTMLElement>, what = "[data-stop]"): void {
  const root = event.currentTarget, all = items(root, what), at = all.indexOf(event.target as HTMLElement);
  if (at < 0 || event.altKey || event.ctrlKey || event.metaKey) return;
  const to = { ArrowRight: at + 1, ArrowDown: at + 1, ArrowLeft: at - 1, ArrowUp: at - 1, Home: 0, End: all.length - 1 }[event.key];
  if (to !== undefined && go(root, what, all[to])) event.preventDefault();
}
/** For a table: all four arrows, Home and End in a row. Mark the cells with `data-stop`. */
export function moveInTable(event: KeyboardEvent<HTMLElement>, what = "[data-stop]"): void {
  const cell = (event.target as HTMLElement).closest<HTMLElement>("td, th"), row = cell?.closest("tr");
  if (!cell || !row || event.altKey || event.ctrlKey || event.metaKey) return;
  const root = event.currentTarget, inRow = items(row, what), at = inRow.indexOf(event.target as HTMLElement);
  const rows = [...root.querySelectorAll("tr")].map(r => items(r, what)).filter(r => r.length), here = rows.findIndex(r => r.includes(event.target as HTMLElement));
  const to = { ArrowRight: inRow[at + 1], ArrowLeft: inRow[at - 1], Home: inRow[0], End: inRow[inRow.length - 1], ArrowDown: rows[here + 1]?.[Math.min(at, rows[here + 1]!.length - 1)], ArrowUp: rows[here - 1]?.[Math.min(at, rows[here - 1]!.length - 1)] }[event.key];
  if (to && go(root, what, to)) event.preventDefault();
}
