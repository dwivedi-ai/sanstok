/** Puts a form the person picked into the sentence, joined the way the rest of the text is. */
import { api } from "@/api/client";
import type { Features } from "@/api/shapes";
import { applyEdits, points } from "@/text/points";

interface Picked { entryId: string; text: { deva: string }; features: Features }
async function placed(text: string, at: number, form: Picked): Promise<string> {
  const bare = () => `${text.slice(0, at)}${/\S$/.test(text.slice(0, at)) ? " " : ""}${form.text.deva}${/^[\s।॥,.?!]|^$/.test(text.slice(at)) ? "" : " "}${text.slice(at)}`;
  if (!text.trim()) return bare();
  return api.post("/compose/insert", { body: { text, cursor: points(text).fromJs(at), entry_id: form.entryId, features: form.features } }).then(s => applyEdits(text, s.edits), bare);
}
/** The sentence with the form at the caret, or in place of the word `at` when that is another form of the same word. */
export async function withForm(sentence: string, caret: number, form: Picked, at?: { from: number; to: number }): Promise<{ text: string; replaced: boolean }> {
  if (at) {
    const start = points(sentence).fromJs(at.from);
    const same = await api.post("/read/words", { body: { text: sentence } }).then(r => r.sentences.some(s => s.readings.some(({ words }) => words.some(w => w.start <= start && w.end > start && (w.word?.id === form.entryId || w.others.some(o => o.word?.id === form.entryId))))), () => false);
    if (same) {
      const before = sentence.slice(0, at.from), after = sentence.slice(at.to).replace(/^ /, "");
      return { text: before.trim() || after.replace(/[।॥\s]/g, "") ? await placed(before + after, before.length, form) : before + form.text.deva + after, replaced: true };
    }
  }
  // After its stop a sentence takes nothing more in.
  return { text: await placed(sentence, Math.min(caret, sentence.replace(/[।॥|.?!…\s]+$/, "").length), form), replaced: false };
}
