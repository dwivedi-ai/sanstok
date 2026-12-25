import type { Bi } from "@/api/shapes";
import { fill } from "@/text/language";

/** The program counts the levels from 1; the person sees the letters of the course. */
export const LEVELS = [1, 2, 3, 4, 5] as const;
export const levelName = (level: number): Bi => fill({ hi: "स्तर {l}", en: "Level {l}" }, { l: "ABCDE"[level - 1] ?? level });
