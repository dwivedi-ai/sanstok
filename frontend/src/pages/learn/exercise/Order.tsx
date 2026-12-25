/** Words into a sentence: picking one puts it at the end, picking it again takes it out. */
import type { GradeResult, Option } from "@/api/shapes";
import { Button } from "@/parts/Button";
import { Icon } from "@/parts/Icon";
import { Line } from "@/parts/Sanskrit";
import { fill, useSay } from "@/text/language";
import { Digit } from "./Choose";
import css from "./Exercise.module.css";
import { turn } from "./logic";

interface OrderProps {
  options: Option[];
  /** The numbers of the words in the chosen order. */
  chosen: number[];
  onChosen: (chosen: (number | null)[]) => void;
  tone?: GradeResult["outcome"];
  locked: boolean;
}
export function Order({ options, chosen, onChosen, tone, locked }: OrderProps) {
  const say = useSay();
  const words = chosen.map(n => options[n]!.text.hi);
  if (tone && locked) return <Line of={`${words.join(" ")}।`} className={`${css.sanskrit} ${words.length > 5 ? css.smaller : ""} ${css[tone]}`} />;
  return (
    <>
      <p lang="sa" className={`${css.sanskrit} ${css.blanks} ${options.length > 5 ? css.smaller : ""} ${tone ? css[tone] : ""}`}>
        <span className="sr-only">{words.length ? words.join(" ") : say({ hi: "अभी कोई शब्द नहीं", en: "No word yet" })}</span>
        {options.map((_, i) => <span key={i} aria-hidden="true" className={i < words.length ? "" : css.blank}>{words[i]}</span>)}
        <span aria-hidden="true">।</span>
      </p>
      <div role="group" aria-label={say({ hi: "शब्द", en: "Words" })} className={css.tiles}>
        {options.map((o, n) => {
          const at = chosen.indexOf(n);
          return (
            <button key={n} type="button" data-pick data-answer={n === 0 || undefined} className={`${css.option} ${at >= 0 ? css.chosen : ""}`} aria-pressed={at >= 0} onClick={() => onChosen(turn(chosen, n))}>
              {at < 0 && <Digit n={n + 1} />}
              <span lang="sa" className={css.word}>{o.text.hi}</span>
              {at >= 0 && <><Icon name="check" size={16} className={css.tick} /><span className="sr-only">{say(fill({ hi: "{n}वें स्थान पर", en: "place {n}" }, { n: at + 1 }))}</span></>}
            </button>
          );
        })}
      </div>
      <Button kind="quiet" icon="undo" className={css.undo} disabled={!chosen.length} onClick={() => onChosen(chosen.slice(0, -1))}>{say({ hi: "पीछे जाएँ", en: "Undo" })}</Button>
    </>
  );
}
