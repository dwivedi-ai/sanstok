/** Small controls: a switch, a choice between a few, and a label for what a thing is. */
import { useId, type ReactNode } from "react";
import css from "./Choice.module.css";

/** On or off. */
export function Toggle({ on, onChange, children, className = "" }: { on: boolean; onChange: (on: boolean) => void; children: ReactNode; className?: string }) {
  return (
    <button type="button" role="switch" aria-checked={on} className={`${css.toggle} ${className}`} onClick={() => onChange(!on)}>
      <span className={css.toggleText}>{children}</span>
      <span className={css.track} aria-hidden="true"><span className={css.thumb} /></span>
    </button>
  );
}
export interface Option<T extends string> { value: T; label: ReactNode; lang?: string; disabled?: boolean }
interface ChoiceProps<T extends string> {
  label: string;
  value: T | null | undefined;
  options: readonly Option<T>[];
  onChange: (value: T) => void;
  /** `bar` is one joined bar, `chips` are separate buttons that wrap, `lines` have a line under the chosen one. */
  look?: "bar" | "chips" | "lines";
}
/** One of a few. Real radio buttons, so the arrow keys work by themselves. */
export function Choice<T extends string>({ label, value, options, onChange, look = "bar" }: ChoiceProps<T>) {
  const name = useId();
  return (
    <div role="radiogroup" aria-label={label} className={`${css.choice} ${css[look]}`}>
      {options.map(o => (
        <label key={o.value} className={css.option} lang={o.lang}>
          <input type="radio" name={name} value={o.value} checked={o.value === value} disabled={o.disabled} onChange={() => onChange(o.value)} />
          <span>{o.label}</span>
        </label>
      ))}
    </div>
  );
}
export type Tone = "accent" | "good" | "check" | "error" | "calm";
export const Chip = ({ tone = "accent", children }: { tone?: Tone; children: ReactNode }) => <span className={`${css.chip} ${css[tone]}`}>{children}</span>;
