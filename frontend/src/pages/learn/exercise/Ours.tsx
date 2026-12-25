/** "Show me the answer": one of ours, or the few that are equally good. */
import type { ExerciseCard, ShownAnswer } from "@/api/shapes";
import { RichLine } from "@/parts/RichText";
import { Line } from "@/parts/Sanskrit";
import { useSay } from "@/text/language";
import css from "./Exercise.module.css";
import { Question } from "./Given";

export function Ours({ card, answer: { sanskrit, options, pairs, meanings } }: { card: ExerciseCard; answer: ShownAnswer }) {
  const say = useSay();
  return (
    <div className={css.ours}>
      {(card.kind === "from_sanskrit" || card.kind === "choose") && <Question card={card} open />}
      <p className={css.label}>{sanskrit.length > 1 ? say({ hi: "इनमें से कोई भी", en: "Any of these" }) : say({ hi: "हमारा उत्तर", en: "Our answer" })}</p>
      {sanskrit.map(s => <Line key={s.deva} of={s} className={`${css.sanskrit} ${sanskrit.length > 1 || s.deva.length > 40 ? css.smaller : ""} ${css.right}`} />)}
      {options.map(n => <p key={n} className={`${css.meaning} ${css.right}`}><RichLine text={say(card.options[n]!.text)} /></p>)}
      {meanings && <p className={`${css.meaning} ${css.right}`}>{say(meanings)}</p>}
      {pairs.length > 0 && (
        <dl className={css.pairs}>
          {pairs.map((p, i) => <div key={i}><dt>{p.left && <RichLine text={say(p.left)} />}</dt><dd><RichLine text={say(p.text)} /></dd></div>)}
        </dl>
      )}
    </div>
  );
}
