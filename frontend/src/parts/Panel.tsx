/** The panel beside the page on a wide screen. On a phone it is a sheet from the bottom over the page. */
import { useEffect, useId, useRef, type ReactNode } from "react";
import type { Bi } from "@/api/shapes";
import { useSay } from "@/text/language";
import { IconButton } from "./Button";
import { Icon, type IconName } from "./Icon";
import css from "./Panel.module.css";
import { usePhone } from "./usePhone";

interface PanelProps {
  title: Bi;
  icon?: IconName;
  /** Beside the close button, such as "Copy". */
  actions?: ReactNode;
  /** Stays in view below while the rest scrolls. */
  footer?: ReactNode;
  onClose?: () => void;
  /** Goes back within the panel. */
  onBack?: () => void;
  /** `word` has the deeper tint of the word details, `tools` the lighter one. */
  look?: "word" | "tools";
  /** Lies over the page on a wide screen too, at the right edge. */
  over?: boolean;
  /** Stays in the page on a phone too. */
  inPage?: boolean;
  children: ReactNode;
}
const CLOSE: Bi = { hi: "बंद करें", en: "Close" };
const BACK: Bi = { hi: "वापस", en: "Back" };

export function Panel({ title, icon, actions, footer, onClose, onBack, look = "tools", over = false, inPage = false, children }: PanelProps) {
  const say = useSay(), phone = usePhone(), name = useId();
  const panel = useRef<HTMLElement>(null), cameFrom = useRef<Element | null>(null), closing = useRef(onClose);
  closing.current = onClose;
  const sheet = !inPage && (phone || over);

  // A sheet takes the focus and gives it back when it closes.
  useEffect(() => {
    if (!sheet) return;
    cameFrom.current = document.activeElement;
    panel.current?.focus({ preventScroll: true });
    return () => {
      const back = cameFrom.current;
      if (back instanceof HTMLElement && back.isConnected && (document.activeElement === document.body || panel.current?.contains(document.activeElement))) back.focus({ preventScroll: true });
    };
  }, [sheet]);
  useEffect(() => {
    const key = (e: KeyboardEvent) => {
      if (e.key !== "Escape" || e.defaultPrevented || !closing.current) return;
      e.preventDefault();
      closing.current();
    };
    document.addEventListener("keydown", key);
    return () => document.removeEventListener("keydown", key);
  }, []);

  return (
    <>
      {sheet && <div className={css.veil} onClick={onClose} />}
      <section ref={panel} className={`${css.panel} ${css[look]} ${sheet ? css.sheet : ""}`} aria-labelledby={name} tabIndex={-1} role={sheet ? "dialog" : "region"}>
        {sheet && phone && <span className={css.handle} aria-hidden="true" />}
        <header className={css.head}>
          {onBack ? <IconButton icon="back" label={say(BACK)} onClick={onBack} size={20} className={css.backwards} /> : icon && <Icon name={icon} />}
          <h2 id={name} className={css.title}>{say(title)}</h2>
          {actions}
          {onClose && <IconButton icon="close" label={say(CLOSE)} onClick={onClose} size={20} />}
        </header>
        <div className={css.body}>{children}</div>
        {footer && <footer className={css.foot}>{footer}</footer>}
      </section>
    </>
  );
}
