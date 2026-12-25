/** How a piece is called and dated wherever it stands in a list. */
import type { Bi, PieceCard } from "@/api/shapes";
import { Latin, type SanskritSize } from "@/parts/Sanskrit";
import { useSettings } from "@/settings/settings";
import { hasDevanagari, iast } from "@/text/iast";
import { count, useDate, useSay } from "@/text/language";
import { isKind, KINDS } from "@/pages/write/kinds";
import css from "./Pieces.module.css";

export const kindName = (kind: PieceCard["kind"]): Bi => (isKind(kind) ? KINDS[kind] : { hi: "समय में लिखा अंश", en: "Timed writing" });
export const wordCount = (n: number): Bi => count(n, { hi: "{n} शब्द", en: "{n} words" }, { hi: "1 शब्द", en: "1 word" });
export const placeOf = (id: string, more = "") => `/pieces/${encodeURIComponent(id)}${more}`;

const NONE: Bi = { hi: "बिना शीर्षक", en: "Untitled" };
/** The title as it was typed; where there is none, how the text begins. */
export function Title({ of, size = "form" }: { of: { title: string; start?: string; text?: string }; size?: Extract<SanskritSize, "form" | "table" | "emphasis"> }) {
  const say = useSay(), { settings } = useSettings(), start = of.start ?? of.text?.trim().split("\n")[0] ?? "", text = of.title.trim() || start;
  if (!text) return <span className="muted">{say(NONE)}</span>;
  const sanskrit = hasDevanagari(text);
  return (
    <>
      <span lang={sanskrit ? "sa" : undefined} className={`${css.name} ${css[size]} ${of.title.trim() ? "" : css.start}`}>{text}</span>
      {sanskrit && settings.latin && <span className={css.latin}><Latin>{iast(text)}</Latin></span>}
    </>
  );
}

const sameDay = (a: Date, b: Date) => a.toDateString() === b.toDateString();
/** "Today", or the day; with the hour where two of a day have to be told apart. */
export function useWhen(): (iso: string, hour?: boolean) => string {
  const say = useSay(), date = useDate();
  return (iso, hour = false) => {
    const day = new Date(iso), now = new Date();
    const text = sameDay(day, now) ? say({ hi: "आज", en: "Today" }) : date(iso, { day: "numeric", month: "short", ...(day.getFullYear() !== now.getFullYear() && { year: "numeric" }) });
    return hour ? `${text}, ${date(iso, { hour: "numeric", minute: "2-digit" })}` : text;
  };
}
