/** Short messages at the foot of the page, and the one place that speaks to screen readers. */
import { createContext, useCallback, useContext, useMemo, useRef, useState, type ReactNode } from "react";
import type { Bi } from "@/api/shapes";
import { useSay } from "@/text/language";
import { Button } from "./Button";
import { Icon } from "./Icon";
import css from "./Toast.module.css";

interface Note { id: number; text: Bi; more?: Bi; bad?: boolean; action?: { label: Bi; run: () => void } }
interface Teller {
  /** Shows a message for some seconds and reads it out. One with an action or trouble stays until it is closed. */
  tell: (text: Bi, more?: Omit<Note, "id" | "text">) => void;
  /** Reads something out without showing it, such as "3 marks". */
  announce: (text: Bi) => void;
}
const Context = createContext<Teller>({ tell: () => {}, announce: () => {} });
export const useTell = (): Teller => useContext(Context);

export function Toaster({ children }: { children: ReactNode }) {
  const say = useSay();
  const [note, setNote] = useState<Note | null>(null);
  const [spoken, setSpoken] = useState<{ id: number; text: Bi } | null>(null);
  const timer = useRef(0), ids = useRef(0);
  const announce = useCallback((text: Bi) => setSpoken({ id: ++ids.current, text }), []);
  const tell = useCallback<Teller["tell"]>((text, more) => {
    clearTimeout(timer.current);
    const id = ++ids.current;
    setNote({ id, text, ...more });
    if (!more?.bad && !more?.action) timer.current = window.setTimeout(() => setNote(old => (old?.id === id ? null : old)), 4000);
  }, []);
  const teller = useMemo(() => ({ tell, announce }), [tell, announce]);
  return (
    <Context value={teller}>
      {children}
      <div className="sr-only" role="status" aria-live="polite">{spoken && <span key={spoken.id}>{say(spoken.text)}</span>}</div>
      <div className={css.place} role="status" aria-live="polite">
        {note && (
          <div className={css.toast} key={note.id}>
            <Icon name={note.bad ? "error" : "check"} size={20} />
            <span className={css.text}>{say(note.text)}</span>
            <button type="button" className={css.close} onClick={() => setNote(null)} aria-label={say({ hi: "बंद करें", en: "Close" })}><Icon name="close" size={22} /></button>
            {note.more && <p className={css.more}>{say(note.more)}</p>}
            {note.action && <Button className={css.action} wide onClick={() => (note.action!.run(), setNote(null))}>{say(note.action.label)}</Button>}
          </div>
        )}
      </div>
    </Context>
  );
}
