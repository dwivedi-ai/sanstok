/** A sentence pattern such as "यथा … एवं …": the fixed words, and the places the person fills. */
export interface Gap {
  /** What stands right before or after the place in the frame, as in "…एन": the word that goes there ends so. */
  ending: string;
  start: string;
  /** Punctuation that stays when the place is filled. */
  after: string;
}
export type FramePart = string | Gap;

export function partsOf(frame: string): FramePart[] {
  const out: FramePart[] = [];
  let fixed: string[] = [];
  for (const token of frame.split(/\s+/).filter(Boolean)) {
    const gap = /^(.*?)…(.*?)([,।॥?!]*)$/.exec(token);
    if (!gap) {
      fixed.push(token);
      continue;
    }
    if (fixed.length) out.push(fixed.join(" "));
    fixed = [];
    out.push({ start: gap[1]!, ending: gap[2]!, after: gap[3]! });
  }
  return fixed.length ? [...out, fixed.join(" ")] : out;
}
/** The sentence with what is filled in; places still empty keep their dots. */
export function filled(parts: readonly FramePart[], values: readonly string[]): string {
  let n = 0;
  return parts
    .map(p => {
      if (typeof p === "string") return p;
      const value = (values[n++] ?? "").trim();
      return (value || `${p.start}…${p.ending}`) + p.after;
    })
    .join(" ")
    .replace(/\s+([।॥,])/g, "$1");
}
