/** The card a step of a lesson, a drill or a review lies on: a label with what it is, a button to copy its Sanskrit, and the step. */
import { useEffect, useId, useRef, type KeyboardEvent, type ReactNode } from "react";
import { IconButton } from "@/parts/Button";
import { CopyButton, useCopy } from "@/parts/Copy";
import { Icon, type IconName } from "@/parts/Icon";
import { usePhone } from "@/parts/usePhone";
import { useSay } from "@/text/language";
import css from "./Sheet.module.css";

interface SheetProps {
  icon: IconName;
  name: ReactNode;
  /** Sanskrit to copy. */
  copy?: string;
  /** It has taken the place of another one: it is brought into sight and read out from its beginning. */
  arrived?: boolean;
  /** White, for the end of something. */
  plain?: boolean;
  children: ReactNode;
}
export function Sheet({ icon, name, copy, arrived = false, plain = false, children }: SheetProps) {
  const say = useSay(), phone = usePhone(), copyText = useCopy(), id = useId();
  const root = useRef<HTMLElement>(null);
  useEffect(() => {
    if (!arrived) return;
    window.scrollTo({ top: 0 });
    if (!root.current!.contains(document.activeElement)) root.current!.focus({ preventScroll: true });
  }, [arrived]);
  // The new step has the focus, so Enter goes on from there.
  const enter = (e: KeyboardEvent<HTMLElement>) => {
    const on = e.key === "Enter" && e.target === e.currentTarget && e.currentTarget.querySelector<HTMLElement>("[data-main]");
    if (on) (e.preventDefault(), on.click());
  };
  return (
    <section ref={root} tabIndex={-1} aria-labelledby={id} className={`${css.sheet} ${plain ? css.plain : ""}`} onKeyDown={enter}>
      <div className={css.top}>
        <p id={id} className={css.chip}><Icon name={icon} size={16} /><span>{name}</span></p>
        {copy && (phone ? <IconButton icon="copy" label={say({ hi: "कॉपी करें", en: "Copy" })} className={css.copy} onClick={() => void copyText(copy)} /> : <CopyButton text={copy} label={{ hi: "कॉपी", en: "Copy" }} />)}
      </div>
      {children}
    </section>
  );
}
