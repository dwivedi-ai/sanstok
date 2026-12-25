/** Small pieces that the panel and the dictionary share: a meaning in both languages, its notes, a row that leads on. */
import type { ReactNode } from "react";
import { Link } from "wouter";
import type { Bi, WordBrief } from "@/api/shapes";
import { Icon, type IconName } from "@/parts/Icon";
import { Notice } from "@/parts/Notice";
import { In, useLanguage, useSay } from "@/text/language";
import css from "./Said.module.css";

/** "जाना · to go". Without Hindi only the English stands there. */
export function Both({ hi, en }: Bi) {
  return (
    <>
      {hi && <In lang="hi">{hi}</In>}
      {hi && en && hi !== en && <> <span className={css.dot} aria-hidden="true">·</span> </>}
      {en && hi !== en && <In lang="en">{en}</In>}
    </>
  );
}
/** The meaning of a word in one line. The program repeats the English where the Hindi is missing. */
export const Brief = ({ word }: { word: WordBrief }) => <Both hi={word.hindi_missing ? "" : word.meaning.hi} en={word.meaning.en} />;

/** For someone who reads in English there is nothing missing. */
export function HindiMissing() {
  const say = useSay();
  return useLanguage() === "hi" ? <p className={css.note}>{say({ hi: "हिन्दी अर्थ अभी उपलब्ध नहीं है। अंग्रेज़ी अर्थ दिखाया गया है।", en: "Hindi is unavailable. The English meaning is shown instead." })}</p> : null;
}
/** A word that means something else in Hindi. */
export function DifferentInHindi({ text }: { text: Bi }) {
  const say = useSay();
  return (
    <Notice tone="check">
      <strong className={css.different}>{say({ hi: "हिन्दी से अलग", en: "Different in Hindi" })}</strong>
      <p>{say(text)}</p>
    </Notice>
  );
}

interface PanelRowProps { icon: IconName; children: ReactNode; more?: ReactNode; to?: string; onClick?: () => void }
/** A line of the panel that leads on: an icon, its text, an arrow. */
export function PanelRow({ icon, children, more, to, onClick }: PanelRowProps) {
  const inside = (
    <>
      <Icon name={icon} />
      <span className={css.rowText}><span>{children}</span>{more && <small>{more}</small>}</span>
      <Icon name="next" size={20} className={css.arrow} />
    </>
  );
  return to ? <Link href={to} className={css.row}>{inside}</Link> : <button type="button" className={css.row} onClick={onClick}>{inside}</button>;
}
