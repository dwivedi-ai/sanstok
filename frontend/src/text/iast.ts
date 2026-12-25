/** Devanagari in Latin letters (IAST), for text that is only in the page: a draft while it is being typed, a word in a lesson.
    What the program sends has its own `iast`; the tests hold this to the same spelling. */
const VOWELS: Record<string, string> = { अ: "a", आ: "ā", इ: "i", ई: "ī", उ: "u", ऊ: "ū", ऋ: "ṛ", ॠ: "ṝ", ऌ: "ḷ", ॡ: "ḹ", ए: "e", ऐ: "ai", ओ: "o", औ: "au" };
const SIGNS: Record<string, string> = { "ा": "ā", "ि": "i", "ी": "ī", "ु": "u", "ू": "ū", "ृ": "ṛ", "ॄ": "ṝ", "ॢ": "ḷ", "ॣ": "ḹ", "े": "e", "ै": "ai", "ो": "o", "ौ": "au", "्": "" };
const CONSONANTS: Record<string, string> = {
  क: "k", ख: "kh", ग: "g", घ: "gh", ङ: "ṅ", च: "c", छ: "ch", ज: "j", झ: "jh", ञ: "ñ", ट: "ṭ", ठ: "ṭh", ड: "ḍ", ढ: "ḍh", ण: "ṇ",
  त: "t", थ: "th", द: "d", ध: "dh", न: "n", प: "p", फ: "ph", ब: "b", भ: "bh", म: "m", य: "y", र: "r", ल: "l", व: "v", श: "ś", ष: "ṣ", स: "s", ह: "h", ळ: "ḻ",
};
const OTHERS: Record<string, string> = { "ं": "ṃ", "ः": "ḥ", "ँ": "m̐", ऽ: "'", "।": ".", "॥": "..", ॐ: "oṃ", "\u200c": "", "\u200d": "" };

export function iast(text: string): string {
  let out = "", open = false;
  for (const letter of text.normalize("NFC")) {
    const sign = SIGNS[letter];
    if (open && sign === undefined) out += "a";
    open = false;
    if (letter in CONSONANTS) (out += CONSONANTS[letter], (open = true));
    else if (letter >= "०" && letter <= "९") out += letter.charCodeAt(0) - 0x966;
    else out += VOWELS[letter] ?? sign ?? OTHERS[letter] ?? letter;
  }
  return open ? `${out}a` : out;
}
export const hasDevanagari = (text: string): boolean => /[\u0900-\u097f]/.test(text);
