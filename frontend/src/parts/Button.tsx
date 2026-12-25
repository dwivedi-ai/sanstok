import type { ButtonHTMLAttributes, ReactNode } from "react";
import { Link } from "wouter";
import css from "./Button.module.css";
import { Icon, type IconName } from "./Icon";

/** `main` is the one thing to do on a page, `plain` has a border, `soft` a tint, `quiet` nothing but its text. */
export type ButtonKind = "main" | "plain" | "soft" | "quiet";
interface Look {
  kind?: ButtonKind;
  icon?: IconName;
  /** An icon after the text: an arrow for "go on", `down` for a menu. */
  after?: IconName;
  /** Fills the width of its place. */
  wide?: boolean;
  children?: ReactNode;
}
const inside = ({ icon, after, children }: Look) => (
  <>
    {icon && <Icon name={icon} size={19} />}
    {children !== undefined && <span className={css.label}>{children}</span>}
    {after && <Icon name={after} size={after === "arrow" ? 16 : 18} />}
  </>
);
const look = ({ kind = "plain", wide }: Look, more = "") => `${css.button} ${css[kind]} ${wide ? css.wide : ""} ${more}`;

export function Button({ kind, icon, after, wide, children, className, busy, disabled, ...rest }: Look & { busy?: boolean } & ButtonHTMLAttributes<HTMLButtonElement>) {
  return (
    <button type="button" className={look({ kind, wide }, className)} disabled={disabled || busy} aria-busy={busy || undefined} {...rest}>
      {inside({ icon, after, children })}
    </button>
  );
}
/** Goes to another page of the program. */
export function ButtonLink({ to, kind, icon, after, wide, children, className }: Look & { to: string; className?: string }) {
  return (
    <Link href={to} className={look({ kind, wide }, className)}>
      {inside({ icon, after, children })}
    </Link>
  );
}
/** A button with only a picture; `label` is read out and shown as a tooltip. */
export function IconButton({ icon, label, size = 22, className = "", ...rest }: { icon: IconName; label: string; size?: number } & Omit<ButtonHTMLAttributes<HTMLButtonElement>, "aria-label">) {
  return (
    <button type="button" className={`${css.icon} ${className}`} aria-label={label} title={label} {...rest}>
      <Icon name={icon} size={size} />
    </button>
  );
}
