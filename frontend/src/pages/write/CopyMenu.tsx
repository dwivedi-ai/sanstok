/** Copies the piece at a press; the arrow beside it opens the other ways to take the text along. */
import { Icon } from "@/parts/Icon";
import { Menu, type MenuItem } from "@/parts/Menu";
import { useSay } from "@/text/language";
import { iast } from "@/text/iast";
import css from "./CopyMenu.module.css";
import type { Take } from "./useTake";

const COPY = { hi: "कॉपी करें", en: "Copy text" }, AS = { hi: "किस रूप में?", en: "Copy as" };
export function useTakeItems(take: Take): (MenuItem | "line")[] {
  const say = useSay();
  return [
    { key: "all", icon: "selectAll", label: say({ hi: "सब चुनें", en: "Select all" }), run: take.selectAll },
    { key: "paste", icon: "paste", label: say({ hi: "कर्सर पर पेस्ट करें", en: "Paste at cursor" }), run: () => void take.paste() },
    { key: "file", icon: "download", label: say({ hi: "टेक्स्ट फ़ाइल सहेजें", en: "Save text file" }), run: take.file },
    { key: "print", icon: "print", label: say({ hi: "प्रिंट करें", en: "Print" }), run: take.print },
  ];
}
export function CopyMenu({ take, text, up = false }: { take: Take; text: string; up?: boolean }) {
  const say = useSay(), rest = useTakeItems(take), first = text.split("\n").find(line => line.trim()) ?? "";
  const way = (key: "deva" | "iast" | "both", name: string, more: string, lang?: string): MenuItem => ({
    key, after: "copy", run: () => take.copy(key),
    label: <span className={css.way}><b>{name}</b><span lang={lang}>{more}</span></span>,
  });
  return (
    <div className={css.split}>
      <Menu titled up={up} align={up ? "end" : "start"} label={say(AS)}
        items={[way("deva", say({ hi: "देवनागरी", en: "Devanagari" }), first, "sa"), way("iast", "IAST", iast(first), "sa-Latn"), way("both", say({ hi: "दोनों लिपियाँ", en: "Both scripts" }), say({ hi: "हर पंक्ति के नीचे IAST", en: "IAST below each line" })), "line", ...rest]}
        trigger={open => (
          <>
            <button type="button" className={css.copy} onClick={() => take.copy("deva")}><Icon name="copy" size={20} /><span>{say(COPY)}</span></button>
            <button type="button" className={css.more} aria-label={say({ hi: "कॉपी के और तरीके", en: "More ways to copy" })} {...open}><Icon name="down" size={18} /></button>
          </>
        )} />
    </div>
  );
}
