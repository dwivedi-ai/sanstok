/** An earlier text beside the present one: first by lines, then word by word where the lines differ. */
export interface Bit { text: string; changed: boolean }
export type Row =
  | { kind: "same"; text: string }
  /** `old` or `now` is null where the other side has nothing. */
  | { kind: "changed"; old: Bit[] | null; now: Bit[] | null }
  /** Lines that are the same on both sides and left out. */
  | { kind: "skipped"; lines: string[] };

type Step = "same" | "old" | "now";
// Beyond this many pairs a comparison would hold up the page; the two pieces of text then stand side by side unmarked.
const LARGEST = 4_000_000;

/** The shortest way from one list to the other. */
function steps(a: readonly string[], b: readonly string[]): Step[] {
  let start = 0, end = 0;
  while (start < a.length && start < b.length && a[start] === b[start]) start += 1;
  while (end < a.length - start && end < b.length - start && a[a.length - 1 - end] === b[b.length - 1 - end]) end += 1;
  const n = a.length - start - end, m = b.length - start - end;
  const middle: Step[] = [];
  if (n * m > LARGEST) middle.push(...Array<Step>(n).fill("old"), ...Array<Step>(m).fill("now"));
  else {
    const width = m + 1, longest = new Uint32Array((n + 1) * width);
    for (let i = n - 1; i >= 0; i--)
      for (let j = m - 1; j >= 0; j--)
        longest[i * width + j] = a[start + i] === b[start + j] ? longest[(i + 1) * width + j + 1]! + 1 : Math.max(longest[(i + 1) * width + j]!, longest[i * width + j + 1]!);
    for (let i = 0, j = 0; i < n || j < m; ) {
      if (i < n && j < m && a[start + i] === b[start + j]) (middle.push("same"), (i += 1), (j += 1));
      else if (i < n && (j === m || longest[(i + 1) * width + j]! >= longest[i * width + j + 1]!)) (middle.push("old"), (i += 1));
      else (middle.push("now"), (j += 1));
    }
  }
  return [...Array<Step>(start).fill("same"), ...middle, ...Array<Step>(end).fill("same")];
}

/** Puts neighbours of one kind together. A gap between two changed words belongs to the change. */
function bits(words: readonly { text: string; changed: boolean }[]): Bit[] {
  const out: Bit[] = [];
  words.forEach((w, i) => {
    const changed = w.changed || (!w.text.trim() && !!words[i - 1]?.changed && !!words[i + 1]?.changed);
    const last = out.at(-1);
    if (last && last.changed === changed) last.text += w.text;
    else out.push({ text: w.text, changed });
  });
  return out;
}
function byWord(old: string, now: string): { old: Bit[]; now: Bit[] } {
  const a = old.split(/(\s+)/).filter(Boolean), b = now.split(/(\s+)/).filter(Boolean);
  const left: Bit[] = [], right: Bit[] = [];
  let i = 0, j = 0;
  for (const step of steps(a, b)) {
    if (step !== "now") left.push({ text: a[i++]!, changed: step === "old" });
    if (step !== "old") right.push({ text: b[j++]!, changed: step === "now" });
  }
  return { old: bits(left), now: bits(right) };
}

export function compare(old: string, now: string): Row[] {
  const a = old ? old.split("\n") : [], b = now ? now.split("\n") : [];
  const out: Row[] = [];
  let gone: string[] = [], come: string[] = [], i = 0, j = 0;
  const flush = () => {
    if (gone.length && come.length) out.push({ kind: "changed", ...byWord(gone.join("\n"), come.join("\n")) });
    else if (gone.length) out.push({ kind: "changed", old: [{ text: gone.join("\n"), changed: true }], now: null });
    else if (come.length) out.push({ kind: "changed", old: null, now: [{ text: come.join("\n"), changed: true }] });
    [gone, come] = [[], []];
  };
  for (const step of steps(a, b)) {
    if (step === "old") gone.push(a[i++]!);
    else if (step === "now") come.push(b[j++]!);
    else {
      flush();
      out.push({ kind: "same", text: a[i]! });
      i += 1;
      j += 1;
    }
  }
  flush();
  return out;
}

const AROUND = 1, WORTH = 3;
/** Leaves out long stretches without a change; a line before and after each change stays. */
export function shortened(rows: readonly Row[]): Row[] {
  const near = (i: number) => rows.slice(Math.max(0, i - AROUND), i + AROUND + 1).some(r => r.kind === "changed");
  const out: Row[] = [];
  for (let i = 0; i < rows.length; ) {
    const lines: string[] = [];
    let end = i;
    for (; end < rows.length; end++) {
      const row = rows[end]!;
      if (row.kind !== "same" || near(end)) break;
      lines.push(row.text);
    }
    if (lines.length >= WORTH) out.push({ kind: "skipped", lines });
    else out.push(...lines.map(text => ({ kind: "same" as const, text })));
    if (end < rows.length) out.push(rows[end]!);
    i = end + 1;
  }
  return out;
}
export const differs = (rows: readonly Row[]): boolean => rows.some(r => r.kind === "changed");
