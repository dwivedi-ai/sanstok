import { IconButton } from "@/parts/Button";
import { useCopy } from "@/parts/Copy";
import { useSay } from "@/text/language";
import css from "./panels.module.css";

/** Copies the sentence the panel speaks of. */
export function CopyIcon({ text }: { text: string }) {
  const say = useSay(), copy = useCopy();
  return <IconButton icon="copy" className={css.copy} label={say({ hi: "वाक्य कॉपी करें", en: "Copy the sentence" })} onClick={() => void copy(text)} />;
}
