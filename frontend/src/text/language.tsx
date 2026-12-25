/** Hindi and English. Every text the person reads is `{hi, en}`; `useSay()` picks the language chosen in the settings. */
import { createContext, useContext, type ReactNode } from "react";
import type { Bi } from "@/api/shapes";

export type Language = "hi" | "en";
export type Say = (text: Bi) => string;

export const LanguageContext = createContext<Language>("hi");
export const useLanguage = (): Language => useContext(LanguageContext);
export function useSay(): Say {
  const language = useLanguage();
  return text => text[language] || text.en || text.hi;
}
/** Puts values into the places marked {name} of a text. Digits stay European in both languages, as the design has them. */
export const fill = (text: Bi, values: Record<string, string | number>): Bi => ({ hi: put(text.hi, values), en: put(text.en, values) });
const put = (text: string, values: Record<string, string | number>) => text.replace(/\{(\w+)\}/g, (whole, name: string) => String(values[name] ?? whole));
/** English needs a form for one: `count(3, {hi: "{n} शब्द", en: "{n} words"}, {hi: "1 शब्द", en: "1 word"})`. */
export const count = (n: number, many: Bi, one: Bi): Bi => fill(n === 1 ? one : many, { n });

/** Text in the other language than the page's, marked for screen readers and fonts. */
export const In = ({ lang, children }: { lang: Language; children: ReactNode }) => <span lang={lang}>{children}</span>;

const DAY: Intl.DateTimeFormatOptions = { day: "numeric", month: "short", year: "numeric" };
export function useDate(): (iso: string, options?: Intl.DateTimeFormatOptions) => string {
  const language = useLanguage();
  return (iso, options = DAY) => new Intl.DateTimeFormat(language === "hi" ? "hi-IN-u-nu-latn" : "en-GB", options).format(new Date(iso));
}
