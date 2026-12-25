/** Pairs: pick a left half, then its right one. The same number stands on both halves of a pair. The next left half without one is
    picked by itself, so the right halves alone are enough. */
import { useMemo, useState } from "react";
import type { ExerciseCard, GradeResult } from "@/api/shapes";
import { RichLine, unmixed } from "@/parts/RichText";
import { useTell } from "@/parts/Toast";
import { fill, useSay } from "@/text/language";
import { Digit } from "./Choose";
import css from "./Exercise.module.css";
import { join, nextLeft, part, shuffled } from "./logic";

interface MatchProps {
  card: ExerciseCard;
  pairs: (number | null)[];
  onPairs: (pairs: (number | null)[]) => void;
  tone?: GradeResult["outcome"];
  locked: boolean;
}
const plain = (text: string) => text.replace(/\*\*/g, "");
export function Match({ card: { id, options }, pairs, onPairs, tone, locked }: MatchProps) {
  const say = useSay(), { announce } = useTell();
  const [left, setLeft] = useState(() => nextLeft(pairs, -1));
  const rights = useMemo(() => shuffled(options.length, id), [options.length, id]);
  const name = (n: number, side: "left" | "text") => plain(say(options[n]![side]!));
  const choose = (n: number) => {
    if (tone) onPairs(pairs);
    setLeft(n);
  };
  const mixed = (side: "left" | "text") => !options.every(o => unmixed(say(o[side]!)));
  const pick = (right: number) => {
    const owner = pairs.indexOf(right);
    if (left === null || owner === left) return void (owner >= 0 && (onPairs(part(pairs, owner)), setLeft(owner)));
    const next = join(pairs, left, right);
    onPairs(next);
    announce(fill({ hi: "जोड़ी बनी: {a}, {b}", en: "Paired: {a}, {b}" }, { a: name(left, "left"), b: name(right, "text") }));
    setLeft(nextLeft(next, left));
  };
  return (
    <div className={`${css.match} ${tone ? css[tone] : ""}`}>
      <div role="group" aria-label={say({ hi: "बाएँ", en: "Left" })} className={css.options}>
        {options.map((o, n) => {
          const right = pairs[n] ?? null;
          return (
            <button key={n} type="button" className={`${css.option} ${left === n && !tone ? css.chosen : right !== null ? css.paired : ""}`} aria-pressed={left === n} data-answer={left === n || undefined} disabled={locked} onClick={() => choose(n)}>
              {right !== null && <span className={css.badge} aria-hidden="true">{n + 1}</span>}
              <span><RichLine text={say(o.left!)} plain within={mixed("left")} /></span>
              {right !== null && <span className="sr-only">{say(fill({ hi: "जोड़ा: {b}", en: "paired with {b}" }, { b: name(right, "text") }))}</span>}
            </button>
          );
        })}
      </div>
      <div role="group" aria-label={say({ hi: "दाएँ", en: "Right" })} className={css.options}>
        {rights.map((n, i) => {
          const owner = pairs.indexOf(n);
          return (
            <button key={n} type="button" data-pick className={`${css.option} ${owner >= 0 ? (owner === left && !tone ? css.chosen : css.paired) : ""}`} disabled={locked} onClick={() => pick(n)}>
              {owner >= 0 ? <span className={css.badge} aria-hidden="true">{owner + 1}</span> : !tone && <Digit n={i + 1} />}
              <span><RichLine text={say(options[n]!.text)} plain within={mixed("text")} /></span>
              {owner >= 0 && <span className="sr-only">{say(fill({ hi: "जोड़ा: {b}", en: "paired with {b}" }, { b: name(owner, "left") }))}</span>}
            </button>
          );
        })}
      </div>
    </div>
  );
}
