/** Copies a Sanskrit text in Devanagari, or by the small menu beside it in Latin letters or in both. */
import type { Bi } from "@/api/shapes";
import { iast } from "@/text/iast";
import { useSay } from "@/text/language";
import { Button } from "./Button";
import { useCopy } from "./Copy";
import css from "./CopyAs.module.css";
import { Icon } from "./Icon";
import { Menu } from "./Menu";

const AS: Bi = { hi: "कैसे कॉपी करें", en: "Copy as" };
/** `short`: on a phone only the picture, where it shares its line with others. */
export function CopyAs({ text, short = false, className = "" }: { text: string; short?: boolean; className?: string }) {
  const say = useSay(), copy = useCopy();
  const latin = () => iast(text), both = () => text.split("\n").flatMap(line => (line.trim() ? [line, iast(line)] : [line])).join("\n");
  return (
    <div className={`${css.pair} ${short ? css.short : ""} ${className}`}>
      <Button kind="soft" icon="copy" onClick={() => void copy(text)}>{say({ hi: "कॉपी करें", en: "Copy text" })}</Button>
      <Menu label={say(AS)}
        trigger={open => <button type="button" className={css.more} aria-label={say(AS)} title={say(AS)} {...open}><Icon name="down" size={18} /></button>}
        items={[
          { key: "deva", label: "देवनागरी", lang: "hi", icon: "copy", run: () => void copy(text) },
          { key: "iast", label: "IAST", lang: "en", icon: "copy", run: () => void copy(latin()) },
          { key: "both", label: say({ hi: "दोनों लिपियाँ", en: "Both scripts" }), icon: "copy", run: () => void copy(both()) },
        ]} />
    </div>
  );
}
