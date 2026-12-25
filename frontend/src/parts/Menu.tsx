/** A button that opens a small list. The arrow keys move in it, Escape closes it. */
import { useEffect, useId, useRef, useState, type KeyboardEvent, type ReactNode } from "react";
import { useSay } from "@/text/language";
import { IconButton } from "./Button";
import { Icon, type IconName } from "./Icon";
import css from "./Menu.module.css";

export interface MenuItem {
  key: string;
  label: ReactNode;
  icon?: IconName;
  /** An icon after the label, for what the line does. */
  after?: IconName;
  /** A choice of several: true for the one that holds now. */
  chosen?: boolean;
  /** The language of the label when it is not the page's. */
  lang?: string;
  disabled?: boolean;
  run: () => void;
}
interface MenuProps {
  /** The button; it gets what makes it open the list. */
  trigger: (open: { "aria-haspopup": "menu"; "aria-expanded": boolean; "aria-controls": string; onClick: () => void; onKeyDown: (e: KeyboardEvent) => void }) => ReactNode;
  label: string;
  /** Shows the label above the list, with a button to close it. */
  titled?: boolean;
  items: readonly (MenuItem | "line")[];
  align?: "start" | "end";
  up?: boolean;
}
export function Menu({ trigger, label, titled = false, items, align = "end", up = false }: MenuProps) {
  const say = useSay();
  const [open, setOpen] = useState(false);
  const id = useId(), place = useRef<HTMLDivElement>(null);
  const shut = (focus = true) => {
    setOpen(false);
    if (focus) place.current?.querySelector<HTMLElement>("[aria-haspopup]")?.focus();
  };
  useEffect(() => {
    if (!open) return;
    const list = place.current!.querySelector<HTMLElement>("[role=menu]")!;
    (list.querySelector<HTMLElement>("[aria-checked=true]") ?? list.querySelector<HTMLElement>("button:not(:disabled)"))?.focus();
    const outside = (e: PointerEvent) => !place.current?.contains(e.target as Node) && shut(false);
    document.addEventListener("pointerdown", outside);
    return () => document.removeEventListener("pointerdown", outside);
  }, [open]);
  const keys = (e: KeyboardEvent) => {
    const all = [...place.current!.querySelectorAll<HTMLElement>("[role=menu] button:not(:disabled)")], at = all.indexOf(document.activeElement as HTMLElement);
    const to = { ArrowDown: (at + 1) % all.length, ArrowUp: (at - 1 + all.length) % all.length, Home: 0, End: all.length - 1 }[e.key];
    if (to !== undefined) (e.preventDefault(), all[to]?.focus());
    else if (e.key === "Escape") (e.preventDefault(), e.stopPropagation(), e.nativeEvent.stopImmediatePropagation(), shut());
    else if (e.key === "Tab") shut(false);
  };
  return (
    <div className={css.place} ref={place}>
      {trigger({ "aria-haspopup": "menu", "aria-expanded": open, "aria-controls": id, onClick: () => setOpen(!open), onKeyDown: e => e.key === "ArrowDown" && !open && (e.preventDefault(), setOpen(true)) })}
      {open && (
        <div className={`${css.menu} ${css[align]} ${up ? css.up : ""} ${titled ? css.titled : ""}`} onKeyDown={keys}>
          {titled && <div className={css.head}><span aria-hidden="true">{label}</span><IconButton icon="close" size={20} label={say({ hi: "बंद करें", en: "Close" })} onClick={() => shut()} /></div>}
          <div role="menu" id={id} aria-label={label}>
            {items.map((item, i) =>
              item === "line" ? <hr key={i} /> : (
                <button key={item.key} type="button" lang={item.lang} role={item.chosen === undefined ? "menuitem" : "menuitemradio"} aria-checked={item.chosen} disabled={item.disabled} tabIndex={-1} className={css.item} onClick={() => (shut(), item.run())}>
                  {item.icon && <Icon name={item.icon} size={21} />}
                  <span>{item.label}</span>
                  {item.after && <Icon name={item.after} size={21} />}
                  {item.chosen && <Icon name="check" size={18} className={css.tick} />}
                </button>
              ),
            )}
          </div>
        </div>
      )}
    </div>
  );
}
