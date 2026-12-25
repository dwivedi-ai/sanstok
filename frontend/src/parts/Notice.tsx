/** Something to know, in a tinted box: its picture stands before the text, or before the title where it has one. */
import type { ReactNode } from "react";
import type { Bi } from "@/api/shapes";
import { useSay } from "@/text/language";
import { Icon, type IconName } from "./Icon";
import css from "./Notice.module.css";

const ICONS: Record<"good" | "check" | "error" | "calm", IconName> = { good: "done", check: "warn", error: "error", calm: "bulb" };
interface NoticeProps {
  tone: keyof typeof ICONS;
  icon?: IconName;
  title?: Bi;
  /** Reads it out when it appears. */
  live?: boolean;
  children?: ReactNode;
}
export function Notice({ tone, icon = ICONS[tone], title, live = false, children }: NoticeProps) {
  const say = useSay(), picture = <Icon name={icon} size={21} className={css.icon} />;
  return (
    <div className={`${css.notice} ${css[tone]} ${title ? css.titled : ""}`} role={live ? "status" : undefined}>
      {title ? <h3 className={css.title}>{picture}{say(title)}</h3> : picture}
      {children && <div className={css.inside}>{children}</div>}
    </div>
  );
}
