/** What the exercise shows, and later what the person answered, in the colour of the result. Words open their details only once the
    answer is in: before that the tables would give it away. The sentence around a gap may be looked into at any time. */
import type { ExerciseCard, Graded, GradeResult, Sa } from "@/api/shapes";
import { useGet } from "@/api/useGet";
import { moveAlong } from "@/parts/roving";
import { Line, Sanskrit, SanskritWord, wordsOf } from "@/parts/Sanskrit";
import { hasDevanagari } from "@/text/iast";
import css from "./Exercise.module.css";
import { cut, filled } from "./logic";

const LONG = 40;
const look = (text: string) => `${css.sanskrit} ${text.length > LONG ? css.smaller : ""}`;
/** A gap is one stroke of the same length everywhere. */
const drawn = (of: Sa): Sa => ({ ...of, deva: of.deva.replace(/_+/g, "_____"), iast: of.iast.replace(/_+/g, "_____") });

export function Question({ card: { kind, show }, open }: { card: Pick<ExerciseCard, "kind" | "show">; open: boolean }) {
  if (!show) return null;
  const className = `${look(show.deva)} ${kind === "fix" ? css.not_yet : ""}`;
  return kind === "fill" || open ? <Line of={drawn(show)} className={className} /> : <Sanskrit as="p" of={kind === "letter" ? show : drawn(show)} size="editor" className={className} />;
}

export function Given({ card, answer, result: { graded, outcome } }: { card: ExerciseCard; answer: string; result: GradeResult }) {
  const tone = css[outcome]!;
  if (card.kind === "from_sanskrit")
    return (
      <>
        <Question card={card} open />
        <p className={`${css.meaning} ${tone}`}>{answer}</p>
      </>
    );
  const whole = card.kind === "fill" && card.show && hasDevanagari(answer) ? filled(card.show.deva, answer) : null;
  if (whole)
    return (
      <p lang="sa" className={look(whole.line)} onKeyDown={moveAlong}>
        {wordsOf(whole.line).map(({ shown, text, at }, i) => (
          <span key={at}>
            {i > 0 && " "}
            {text ? <SanskritWord word={{ text, line: whole.line, at }} alone={i === 0} className={whole.places.some(([a, b]) => at >= a && at < b) ? tone : ""}>{shown}</SanskritWord> : shown}
          </span>
        ))}
      </p>
    );
  if (card.kind === "free_write") return <Typed text={answer} graded={graded} outcome={outcome} className={css.prose!} />;
  return hasDevanagari(answer) ? <Typed text={answer} graded={graded} outcome={outcome} className={`${look(answer)} ${tone}`} /> : <Roman text={answer} tone={tone} />;
}
/** What was typed, with the places to look at marked. What is only "another word than ours" is no mistake. */
function Typed({ text, graded, outcome, className }: { text: string; graded: Graded; outcome: GradeResult["outcome"]; className: string }) {
  const marks = outcome === "nearly" || outcome === "not_yet" ? graded.diagnostics.filter(d => d.level === "error") : [];
  return <p lang={hasDevanagari(text) ? "sa" : "sa-Latn"} className={className}>{cut(text, marks).map((part, i) => (part.marked ? <mark key={i} className={css.mark}>{part.text}</mark> : part.text))}</p>;
}
/** Latin letters are shown in Devanagari where they can mean only one thing, with what was typed below. */
function Roman({ text, tone }: { text: string; tone: string }) {
  const { data } = useGet("/text/readings", { query: { q: text.trim() } });
  const read = data && (data.script !== "plain" || data.readings.length === 1) ? data.readings[0] : undefined;
  if (!read) return <p lang="sa-Latn" className={`${look(text)} ${tone}`}>{text}</p>;
  return <div><Line of={read} latin="no" className={`${look(read.deva)} ${tone}`} /><p lang="sa-Latn" className={css.typed}>{text}</p></div>;
}
