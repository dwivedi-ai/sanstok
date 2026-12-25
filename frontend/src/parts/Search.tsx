/** The field to search in. `onType` hears every letter; Escape empties it. `onDown` hears the arrow down and Enter, to go to what was found. */
import { useRef, type KeyboardEvent } from "react";
import type { Bi } from "@/api/shapes";
import { useSay } from "@/text/language";
import { IconButton } from "./Button";
import { Icon } from "./Icon";
import css from "./Search.module.css";

interface SearchProps { label: Bi; value: string; onType: (text: string) => void; onDown?: () => void; hint?: string; autoFocus?: boolean; className?: string }
export function Search({ label, value, onType, onDown, hint, autoFocus, className = "" }: SearchProps) {
  const say = useSay(), field = useRef<HTMLInputElement>(null);
  const keys = (e: KeyboardEvent) => {
    if (e.key === "Escape" && value) (e.preventDefault(), empty());
    else if ((e.key === "ArrowDown" || (e.key === "Enter" && !e.nativeEvent.isComposing)) && onDown) (e.preventDefault(), onDown());
  };
  const empty = () => (onType(""), field.current?.focus());
  return (
    <div className={`${css.search} ${className}`} role="search">
      <Icon name="search" size={20} className={css.lens} />
      <input ref={field} type="text" inputMode="search" className={css.input} value={value} aria-label={say(label)} placeholder={say(label)} spellCheck={false} autoComplete="off" aria-describedby={hint} autoFocus={autoFocus} onChange={e => onType(e.target.value)} onKeyDown={keys} />
      {value && <IconButton icon="close" size={18} label={say({ hi: "खोज मिटाएँ", en: "Clear search" })} onClick={empty} />}
    </div>
  );
}
