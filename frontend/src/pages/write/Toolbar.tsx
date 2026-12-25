/** The line above the text. On a phone what does not fit lies behind the three dots. */
import { useLocation } from "wouter";
import type { Bi, Piece } from "@/api/shapes";
import { IconButton } from "@/parts/Button";
import { Icon } from "@/parts/Icon";
import { Menu, type MenuItem } from "@/parts/Menu";
import { useSay } from "@/text/language";
import { CopyMenu, useTakeItems } from "./CopyMenu";
import css from "./Desk.module.css";
import type { Take } from "./useTake";

export type Script = "deva" | "latin";
interface ToolbarProps {
  small: boolean;
  piece: Piece | null;
  text: string;
  take: Take;
  undo: (() => void) | null;
  redo: (() => void) | null;
  script: Script;
  onScript: (script: Script) => void;
  /** Offers Devanagari for the Latin letters at the caret, when there are any. */
  onConvert: (() => void) | null;
  onAlone: () => void;
  onDictionary: () => void;
  full: boolean;
  onFull: () => void;
}
const ALONE: Bi = { hi: "अकेले लिखें", en: "Alone mode" };
export function UndoRedo({ undo, redo }: Pick<ToolbarProps, "undo" | "redo">) {
  const say = useSay();
  return (
    <>
      <IconButton icon="undo" className={css.undo} label={say({ hi: "पिछला बदलाव वापस लें", en: "Undo" })} disabled={!undo} onClick={() => undo?.()} />
      <IconButton icon="redo" className={css.undo} label={say({ hi: "फिर से करें", en: "Redo" })} disabled={!redo} onClick={() => redo?.()} />
    </>
  );
}
export function Toolbar(p: ToolbarProps) {
  const say = useSay(), [, go] = useLocation(), take = useTakeItems(p.take);
  const full = say(p.full ? { hi: "पूरी स्क्रीन से बाहर आएँ", en: "Leave full screen" } : { hi: "पूरी स्क्रीन", en: "Full screen" });
  const scripts: (MenuItem | "line")[] = [
    { key: "deva", label: <Way name={say({ hi: "देवनागरी", en: "Devanagari" })} more={say({ hi: "जो लिखें, वही रहेगा", en: "Your letters stay as typed" })} />, chosen: p.script === "deva", run: () => p.onScript("deva") },
    { key: "latin", label: <Way name="Latin" more={say({ hi: "gacchāmi या gacchami लिखें, फिर गच्छामि चुनें", en: "Type gacchāmi or gacchami, then pick गच्छामि" })} />, chosen: p.script === "latin", run: () => p.onScript("latin") },
    ...(p.onConvert ? ["line" as const, { key: "convert", icon: "swap" as const, label: say({ hi: "यहाँ के Latin अक्षर देवनागरी में बदलें", en: "Turn the Latin letters here into Devanagari" }), run: p.onConvert }] : []),
  ];
  return (
    <div role="toolbar" aria-label={say({ hi: "लिखने के औज़ार", en: "Writing toolbar" })} className={css.toolbar}>
      <UndoRedo undo={p.undo} redo={p.redo} />
      {!p.small && <IconButton icon="paste" label={say({ hi: "कर्सर पर पेस्ट करें", en: "Paste at cursor" })} onClick={() => void p.take.paste()} />}
      <span className={css.divider} />
      <Menu align="start" label={say({ hi: "किन अक्षरों में लिखेंगे?", en: "Letters you type in" })} items={scripts}
        trigger={open => <button type="button" className={css.quiet} {...open}><Icon name="keyboard" size={20} /><span>{p.script === "deva" ? say({ hi: "देवनागरी", en: "Devanagari" }) : "Latin"}</span><Icon name="down" size={18} /></button>} />
      {p.small ? (
        <>
          <IconButton icon="timer" className={css.first} label={say(ALONE)} onClick={p.onAlone} />
          <IconButton icon="dictionary" label={say({ hi: "शब्दकोश", en: "Dictionary" })} onClick={p.onDictionary} />
          <Menu label={say({ hi: "और", en: "More" })} trigger={open => <button type="button" className={css.dots} aria-label={say({ hi: "और", en: "More" })} {...open}><Icon name="dots" /></button>} items={[
            ...take, "line",
            { key: "full", icon: "expand", label: full, run: p.onFull },
            ...(p.piece ? [{ key: "versions", icon: "review" as const, label: say({ hi: "पुराने संस्करण", en: "Version history" }), run: () => go(`/pieces/${p.piece!.id}/versions`) }] : []),
          ]} />
        </>
      ) : (
        <>
          <CopyMenu take={p.take} text={p.text} />
          <button type="button" className={`${css.quiet} ${css.first}`} onClick={p.onAlone}><Icon name="timer" size={20} /><span>{say(ALONE)}</span></button>
          <span className={css.divider} />
          <IconButton icon="expand" label={full} aria-pressed={p.full} onClick={p.onFull} />
        </>
      )}
    </div>
  );
}
const Way = ({ name, more }: { name: string; more: string }) => <span className={css.way}><b>{name}</b><span>{more}</span></span>;
