/** A question in the middle of the page, for what cannot be undone or needs an answer first. */
import { useEffect, useId, useRef, type ReactNode } from "react";
import type { Bi } from "@/api/shapes";
import { useSay } from "@/text/language";
import css from "./Dialog.module.css";

export function Dialog({ title, onClose, buttons, children }: { title: Bi; onClose: () => void; buttons: ReactNode; children?: ReactNode }) {
  const say = useSay(), name = useId(), box = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    const dialog = box.current!;
    dialog.showModal();
    return () => dialog.close();
  }, []);
  return (
    <dialog ref={box} className={css.dialog} aria-labelledby={name} onCancel={e => (e.preventDefault(), onClose())} onKeyDown={e => e.key === "Escape" && (e.preventDefault(), e.stopPropagation(), onClose())} onClick={e => e.target === box.current && onClose()}>
      <div className={css.inside}>
        <h2 id={name} className={css.title}>{say(title)}</h2>
        {children}
        <div className={css.buttons}>{buttons}</div>
      </div>
    </dialog>
  );
}
