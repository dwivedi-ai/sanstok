import type { Bi, PackageCard } from "@/api/shapes";

/** What each file of a package is for, in the order a reader needs them. The same words stand in the package's own READ-ME. */
const FILES: Record<string, Bi> = {
  "0-READ-ME.txt": { hi: "सबसे पहले इसे पढ़ें", en: "Read this first" },
  "text.txt": { hi: "पाठ, ठीक वैसा ही जैसा लिखा गया", en: "The text, exactly as written" },
  "text-words-separated.txt": { hi: "वही पाठ देवनागरी में, हर शब्द अलग (प्रोग्राम ने अलग किए; गलती संभव है)", en: "The same text in Devanagari, every word separated (by a program; it can be wrong)" },
  "text-latin-letters.txt": { hi: "वही पाठ, रोमन अक्षरों में", en: "The same text in Latin letters" },
  "complete.txt": { hi: "सब कुछ एक सादी फ़ाइल में: जानकारी, पाठ, अर्थ, अनुवाद", en: "Everything in one plain file: facts, text, notes, translations" },
  "page.html": { hi: "पढ़ने के लिए पन्ना; किसी भी वेब ब्राउज़र में खुलता है", en: "A page for reading; opens in any web browser" },
  "page.pdf": { hi: "छापने के लिए पन्ने", en: "Pages for printing" },
  "about.json": { hi: "यही जानकारी कंप्यूटर प्रोग्रामों के लिए", en: "The same facts for computer programs" },
  "SHA256SUMS.txt": { hi: "फ़ाइलों की पहचान: इनसे बाद में पता चलता है कि कोई फ़ाइल बिगड़ी तो नहीं", en: "Fingerprints of the files: they show later whether a file was damaged" },
};
export function explained(files: readonly string[]): { name: string; what?: Bi }[] {
  const order = Object.keys(FILES), place = (name: string) => (order.indexOf(name) + 1 || order.length + 1);
  return [...files].sort((a, b) => place(a) - place(b) || a.localeCompare(b)).map(name => ({ name, what: FILES[name] }));
}

const nameOf = (folder: string) => folder.split(/[\\/]/).filter(Boolean).at(-1) ?? "";
/** Which version of a piece a package holds, by its folder's name: `<piece>-v<version>`, with a number behind it when there are several. */
export function versionIn(folder: string, piece: string): number | null {
  const rest = nameOf(folder).startsWith(`${piece}-v`) ? nameOf(folder).slice(piece.length + 2) : "";
  return /^\d+(-\d+)?$/.test(rest) ? parseInt(rest, 10) : null;
}
export const packagesOf = (all: readonly PackageCard[], piece: string): (PackageCard & { version: number })[] =>
  all.flatMap(p => (versionIn(p.folder, piece) === null ? [] : [{ ...p, version: versionIn(p.folder, piece)! }])).sort((a, b) => b.version - a.version || b.folder.localeCompare(a.folder, undefined, { numeric: true }));
