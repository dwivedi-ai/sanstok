/** Lines that lead somewhere: a picture, a title, a word more, an arrow. */
import type { ReactNode } from "react";
import { Link } from "wouter";
import { Icon, type IconName } from "./Icon";
import css from "./Rows.module.css";

interface RowProps {
  icon?: IconName;
  tone?: "accent" | "good" | "check";
  title: ReactNode;
  more?: ReactNode;
  /** An arrow for "start this", an angle for "open this". */
  after?: IconName;
  to?: string;
  onClick?: () => void;
  /** For a row that is chosen instead of opened: whether it is the chosen one. */
  chosen?: boolean;
}
export const Rows = ({ children, lines = false }: { children: ReactNode; lines?: boolean }) => <ul className={`${css.rows} ${lines ? css.lines : ""}`}>{children}</ul>;
export function Row({ icon, tone = "accent", title, more, after = "next", to, onClick, chosen }: RowProps) {
  const inside = (
    <>
      {icon && <span className={`${css.icon} ${css[tone]}`}><Icon name={icon} /></span>}
      <span className={css.text}>
        <span className={css.title}>{title}</span>
        {more && <span className={css.more}>{more}</span>}
      </span>
      {(to || onClick) && <Icon name={chosen ? "done" : after} size={20} className={css.after} />}
    </>
  );
  return (
    <li>
      {to ? <Link href={to} className={css.row}>{inside}</Link> : onClick ? <button type="button" className={css.row} aria-pressed={chosen} onClick={onClick}>{inside}</button> : <div className={css.row}>{inside}</div>}
    </li>
  );
}
