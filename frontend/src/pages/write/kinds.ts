import type { Bi } from "@/api/shapes";
import type { Written } from "./saver";

export type Kind = Written["kind"];
/** A timed piece keeps its kind; the others can be chosen at the title. */
export const KINDS: Record<Exclude<Kind, "sample">, Bi> = {
  story: { hi: "कहानी", en: "Story" },
  journal: { hi: "डायरी", en: "Journal" },
  letter: { hi: "पत्र", en: "Letter" },
  memoir: { hi: "संस्मरण", en: "Memoir" },
  essay: { hi: "निबंध", en: "Essay" },
  speech: { hi: "भाषण", en: "Speech" },
  teaching: { hi: "सिखाने वाला पाठ", en: "Teaching text" },
  verse: { hi: "पद्य", en: "Verse" },
};
export const ALONE: Bi = { hi: "अकेले लिखा", en: "Written alone" };
export const isKind = (x: string | null): x is keyof typeof KINDS => x !== null && Object.hasOwn(KINDS, x);
