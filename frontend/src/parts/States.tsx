/** What a page shows while it has nothing to show: loading, empty, nothing found, trouble. The frame stays; only the part that waits changes. */
import { useEffect, useState, type ReactNode } from "react";
import type { Bi } from "@/api/shapes";
import type { Problem } from "@/api/client";
import type { Loaded } from "@/api/useGet";
import { useSay } from "@/text/language";
import { Button } from "./Button";
import { Icon, type IconName } from "./Icon";
import { LotusRule } from "./Ornament";
import css from "./States.module.css";

interface StateProps {
  icon: IconName;
  title: Bi;
  text?: Bi;
  /** The buttons below. */
  children?: ReactNode;
  tone?: "accent" | "check";
  /** Without the frame, for a part of a page. */
  small?: boolean;
}
export function State({ icon, title, text, children, tone = "accent", small = false }: StateProps) {
  const say = useSay();
  return (
    <div className={`${css.state} ${small ? css.small : css.card}`}>
      <span className={`${css.icon} ${css[tone]}`}><Icon name={icon} size={small ? 22 : 30} /></span>
      {!small && <LotusRule small className={css.rule} />}
      <h2 className={css.title}>{say(title)}</h2>
      {text && <p className={css.text}>{say(text)}</p>}
      {children && <div className={css.buttons}>{children}</div>}
    </div>
  );
}

const LOADING: Bi = { hi: "खुल रहा है…", en: "Loading…" };
/** Appears only when the wait is long enough to notice. */
export function Loading({ text = LOADING, lines = 3 }: { text?: Bi; lines?: number }) {
  const say = useSay();
  const [slow, setSlow] = useState(false);
  useEffect(() => {
    const timer = window.setTimeout(() => setSlow(true), 250);
    return () => clearTimeout(timer);
  }, []);
  return (
    <div className={css.loading} role="status" data-loading>
      {slow && (
        <>
          <p className={css.text}>{say(text)}</p>
          {Array.from({ length: lines }, (_, i) => <span key={i} className={css.bar} style={{ width: `${[62, 88, 48, 74][i % 4]}%` }} />)}
        </>
      )}
    </div>
  );
}

const AGAIN: Bi = { hi: "फिर कोशिश करें", en: "Try again" };
export function Trouble({ problem, onRetry, small }: { problem: Problem; onRetry?: () => void; small?: boolean }) {
  const say = useSay();
  const retry = onRetry && <Button kind="main" icon="review" onClick={onRetry}>{say(AGAIN)}</Button>;
  if (problem.code === "offline")
    return <State small={small} icon="warn" tone="check" title={{ hi: "स्थानीय सेवा बंद है", en: "Local service unavailable" }} text={{ hi: "संस्तोक की सेवा शुरू करें और फिर कोशिश करें। आपका लिखा यहीं रहेगा।", en: "Start the local Sanstok service and retry. Your text will stay here." }}>{retry}</State>;
  if (problem.code === "data.missing")
    return <State small={small} icon="download" tone="check" title={{ hi: "भाषा का डेटा नहीं मिला", en: "The language data is missing" }} text={problem.say}>{retry}</State>;
  return <State small={small} icon="warn" tone="check" title={{ hi: "यह नहीं हो पाया", en: "That did not work" }} text={problem.say}>{problem.status >= 500 && retry}</State>;
}

/** Shows what was loaded, or how the loading stands. */
export function Await<T>({ of, loading, small, children }: { of: Loaded<T>; loading?: Bi; small?: boolean; children: (data: T) => ReactNode }) {
  if (of.data !== undefined) return children(of.data);
  if (of.problem) return <Trouble problem={of.problem} onRetry={of.reload} small={small} />;
  return <Loading text={loading} />;
}
