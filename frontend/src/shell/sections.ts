import type { Bi } from "@/api/shapes";
import type { IconName } from "@/parts/Icon";

export interface Section { to: string; icon: IconName; name: Bi }
const section = (to: string, icon: IconName, hi: string, en: string): Section => ({ to, icon, name: { hi, en } });
export const HOME = section("/", "home", "मुखपृष्ठ", "Home");
export const WRITE = section("/write", "write", "लिखें", "Write");
export const PIECES = section("/pieces", "folder", "मेरी रचनाएँ", "My writing");
export const LEARN = section("/learn", "learn", "सीखें", "Learn");
export const REVIEW = section("/review", "review", "दोहराएँ", "Review");
export const DICTIONARY = section("/dictionary", "dictionary", "शब्दकोश", "Dictionary");
export const LIBRARY = section("/library", "library", "पुस्तकालय", "Library");
export const PROGRESS = section("/progress", "progress", "प्रगति", "Progress");
export const SETTINGS = section("/settings", "settings", "सेटिंग्स", "Settings");
export const MENU = section("/menu", "menu", "मेनू", "Menu");
/** The groups of the sidebar, with a line between them. */
export const GROUPS = [[HOME, WRITE, PIECES], [LEARN, REVIEW, DICTIONARY, LIBRARY, PROGRESS], [SETTINGS]] as const;
export const TABS = [HOME, WRITE, LEARN, REVIEW, MENU] as const;

/** `/practice` belongs to "Learn". */
export const isIn = (place: string, { to }: Section): boolean => (to === "/" ? place === "/" : place === to || place.startsWith(`${to}/`) || (to === "/learn" && place.startsWith("/practice")));
/** On a phone everything without a tab of its own lies under "Menu". */
export const tabOf = (place: string): Section => TABS.find(t => isIn(place, t)) ?? MENU;
