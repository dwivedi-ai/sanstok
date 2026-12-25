/** One of a few. Real radio buttons, so the arrow keys work by themselves; the digits pick as well. */
import { useId } from "react";
import type { GradeResult, Option } from "@/api/shapes";
import { Icon } from "@/parts/Icon";
import { RichLine, unmixed } from "@/parts/RichText";
import { useSay } from "@/text/language";
import css from "./Exercise.module.css";

interface ChooseProps {
  options: Option[];
  label: string;
  /** The number of the option as text, "" for none. */
  chosen: string;
  onChoose: (option: string) => void;
  /** How it was, once the answer is in. */
  tone?: GradeResult["outcome"];
  /** Nothing can be changed any more. */
  locked: boolean;
}
export function Choose({ options, label, chosen, onChoose, tone, locked }: ChooseProps) {
  const say = useSay(), name = useId();
  // One size for all of them: the large letters only where no answer mixes Sanskrit with other words.
  const within = !options.every(o => unmixed(say(o.text)));
  return (
    <div role="radiogroup" aria-label={label} className={css.options}>
      {options.map((o, i) => {
        const here = chosen === String(i);
        return (
          <label key={i} className={`${css.option} ${here ? css.chosen : ""} ${here && tone ? css[tone] : ""}`}>
            <input type="radio" name={name} data-pick data-answer={here || (!chosen && i === 0) || undefined} checked={here} disabled={locked} onChange={() => onChoose(String(i))} />
            {!locked && !(here && tone) && <Digit n={i + 1} />}
            <span><RichLine text={say(o.text)} plain within={within} /></span>
            {here && <Icon name={tone && tone !== "right" ? "close" : "check"} size={18} className={css.tick} />}
          </label>
        );
      })}
    </div>
  );
}
/** The key that picks it. Shown where there is a keyboard. */
export const Digit = ({ n }: { n: number }) => (n < 10 ? <kbd className={css.digit} aria-hidden="true">{n}</kbd> : null);
