/** The title and the kind of the piece, edited where they stand. */
import { useLocation } from "wouter";
import type { Bi, Piece } from "@/api/shapes";
import { Icon } from "@/parts/Icon";
import { Menu, type MenuItem } from "@/parts/Menu";
import { useSay } from "@/text/language";
import { ALONE, isKind, KINDS, type Kind } from "./kinds";
import css from "./Title.module.css";

const NAME: Bi = { hi: "शीर्षक", en: "Title" };
const EMPTY: Bi = { hi: "शीर्षक दें", en: "Add a title" };
export function Title({ title, onChange, onDone }: { title: string; onChange: (title: string) => void; onDone: () => void }) {
  const say = useSay();
  return (
    <textarea rows={1} lang={title ? "sa" : undefined} className={css.title} value={title} maxLength={300} placeholder={say(EMPTY)} aria-label={say(NAME)} spellCheck={false}
      onChange={e => onChange(e.target.value.replace(/\s*\n\s*/g, " "))}
      onKeyDown={e => e.key === "Enter" && !e.nativeEvent.isComposing && (e.preventDefault(), onDone())} />
  );
}
export function KindMenu({ kind, piece, onChange }: { kind: Kind; piece: Piece | null; onChange: (kind: Kind) => void }) {
  const say = useSay(), [, go] = useLocation();
  const kinds = Object.entries(KINDS).map(([key, name]) => ({ key, label: say(name), chosen: key === kind, run: () => onChange(key as Kind) }));
  const more: (MenuItem | "line")[] = [
    ...(piece ? ["line" as const, { key: "about", icon: "document" as const, label: <span className={css.one}>{say({ hi: "रचना की जानकारी", en: "About this piece" })}</span>, run: () => go(`/pieces/${piece.id}`) }] : []),
    ...(piece ? [{ key: "new", icon: "plus" as const, label: say({ hi: "नई रचना", en: "New piece" }), run: () => go("/write?new=1") }] : []),
  ];
  return (
    <Menu titled label={say({ hi: "रचना का प्रकार", en: "Kind of piece" })} items={isKind(kind) ? [...kinds, ...more] : more}
      trigger={open => <button type="button" className={css.kind} {...open}>{say(isKind(kind) ? KINDS[kind] : ALONE)}<Icon name="down" size={18} /></button>} />
  );
}
