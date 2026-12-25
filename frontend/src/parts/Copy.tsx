import type { Bi } from "@/api/shapes";
import { useSay } from "@/text/language";
import { Button } from "./Button";
import { useTell } from "./Toast";

/** Copies text as plain text. False when the browser refuses. */
export async function copyText(text: string): Promise<boolean> {
  try {
    await navigator.clipboard.writeText(text);
    return true;
  } catch {
    return false;
  }
}
const COPY: Bi = { hi: "कॉपी करें", en: "Copy" };
const COPIED: Bi = { hi: "कॉपी हो गया", en: "Copied" };
const FAILED: Bi = { hi: "कॉपी नहीं हुआ", en: "Couldn’t copy" };
const BY_HAND: Bi = { hi: "पाठ चुनकर खुद कॉपी करें।", en: "Select the text and copy it manually." };

/** Tells how the copying went. `select` marks the text for copying by hand. */
export function useCopy(): (text: string, copied?: Bi, select?: () => void) => Promise<void> {
  const { tell } = useTell();
  return async (text, copied = COPIED, select) => {
    if (await copyText(text)) tell(copied);
    else tell(FAILED, { bad: true, more: BY_HAND, ...(select && { action: { label: { hi: "पाठ चुनें", en: "Select text" }, run: select } }) });
  };
}
export function CopyButton({ text, label = COPY, kind = "soft" }: { text: string; label?: Bi; kind?: "soft" | "quiet" | "plain" }) {
  const say = useSay(), copy = useCopy();
  return <Button kind={kind} icon="copy" onClick={() => void copy(text)}>{say(label)}</Button>;
}
