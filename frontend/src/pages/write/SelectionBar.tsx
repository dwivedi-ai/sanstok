/** The bar above selected text: cut, copy, paste, select all. */
import type { CSSProperties } from "react";
import type { Bi } from "@/api/shapes";
import { moveAlong } from "@/parts/roving";
import { useSay } from "@/text/language";
import css from "./SelectionBar.module.css";

export interface Clip { cut: () => void; copy: () => void; paste: () => void; all: () => void }
const BUTTONS: [keyof Clip, Bi][] = [["cut", { hi: "काटें", en: "Cut" }], ["copy", { hi: "कॉपी", en: "Copy" }], ["paste", { hi: "पेस्ट करें", en: "Paste" }], ["all", { hi: "सब चुनें", en: "Select all" }]];

export function SelectionBar({ at, clip }: { at: { left: number; top: number; below: boolean }; clip: Clip }) {
  const say = useSay();
  return (
    <div role="toolbar" aria-label={say({ hi: "चुना हुआ पाठ", en: "Selected text" })} className={`${css.bar} ${at.below ? css.below : ""}`} style={{ top: at.top, "--at": `${at.left}px` } as CSSProperties} onMouseDown={e => e.preventDefault()} onKeyDown={moveAlong}>
      {BUTTONS.map(([what, name]) => <button key={what} type="button" data-stop tabIndex={what === "copy" ? 0 : -1} className={what === "copy" ? css.main : ""} onClick={clip[what]}>{say(name)}</button>)}
    </div>
  );
}
