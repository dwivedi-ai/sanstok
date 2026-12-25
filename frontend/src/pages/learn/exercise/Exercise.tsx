/** One exercise of any kind: the question, the answer, how it was, and the way on. It knows nothing of lessons, reviews or
    drills: whoever shows it gives the card and says how an answer is sent. It fills the height of its place and draws no frame. */
import { useEffect, useRef, useState, type FormEvent, type ReactNode } from "react";
import { api, asProblem, type Problem } from "@/api/client";
import type { Bi, ExerciseCard, Graded, GradeResult, ShownAnswer } from "@/api/shapes";
import { Button } from "@/parts/Button";
import { Notice } from "@/parts/Notice";
import { RichLine, RichText } from "@/parts/RichText";
import { useTell } from "@/parts/Toast";
import { useHints } from "@/settings/settings";
import { useSay } from "@/text/language";
import { Choose } from "./Choose";
import css from "./Exercise.module.css";
import { Foot } from "./Foot";
import { Given, Question } from "./Given";
import { useKeys } from "./keys";
import { KINDS } from "./kinds";
import { answerOf, emptyDraft, fits, isTyped, languageOf, type Answer, type Draft } from "./logic";
import { Match } from "./Match";
import { Order } from "./Order";
import { Ours } from "./Ours";
import { announced, Result } from "./Result";
import { Writing } from "./Writing";

export interface ExerciseProps {
  card: ExerciseCard;
  /** Sends the answer. `lang` is the language of a typed meaning, `help` how much help was taken. When it throws, the person is told
      and nothing typed is lost. */
  grade: (answer: Answer, how: { lang: "hi" | "en"; help: number }) => Promise<GradeResult>;
  /** Sends what the person decided where the program could not tell. Without it they compare for themselves and go on. */
  settle?: (graded: Graded, same: boolean, help: number) => Promise<GradeResult>;
  /** Told when nothing is left to do: the answer was right, written down or decided, or (null) the person has looked at ours.
      May come again if they try once more. */
  onSettled?: (result: GradeResult | null) => void;
  /** "Continue", once it is settled. Without it there is no such button. */
  onNext?: () => void;
  onBack?: () => void;
  /** More about what to do, in place of the usual line under the question. */
  about?: Bi;
  /** What was typed or put together before, and the place to keep it. */
  draft?: unknown;
  onDraft?: (draft: Draft) => void;
  /** Puts the cursor into the field at once. */
  focus?: boolean;
}
/** Another card is another exercise: nothing of the last one stays. */
export const Exercise = (props: ExerciseProps) => <One key={props.card.id} {...props} />;

const HINT: Bi = { hi: "संकेत", en: "Hint" };
const REMEMBER: Bi = { hi: "याद रखें", en: "Remember" };
const AGAIN = { typed: { hi: "फिर लिखें", en: "Try again" }, picked: { hi: "फिर चुनें", en: "Try again" } } satisfies Record<string, Bi>;
const LONG = 64;

function One({ card, grade, settle, onSettled, onNext, onBack, about, draft: before, onDraft, focus }: ExerciseProps) {
  const say = useSay(), { announce } = useTell(), wanted = useHints();
  const [draft, setDraft] = useState<Draft>(() => (fits(card, before) ? before : emptyDraft(card)));
  const [hints, setHints] = useState(0);
  const [sent, setSent] = useState<{ draft: Draft; answer: Answer; result: GradeResult; decided?: boolean } | null>(null);
  const [ours, setOurs] = useState<ShownAnswer | null>(null);
  const [seen, setSeen] = useState(false);
  const [busy, setBusy] = useState(false);
  const [problem, setProblem] = useState<Problem | null>(null);
  const form = useRef<HTMLFormElement>(null), again = useRef(false);

  /** After a wrong answer the choices stay open: picking another one begins the next try by itself. */
  const change = (next: Draft) => {
    setSent(null);
    setDraft(next);
    setProblem(null);
    onDraft?.(next);
  };
  const typed = isTyped(card.kind), free = card.kind === "free_write";
  const answer = answerOf(card, draft), result = sent?.result, outcome = result?.outcome;
  // Letters typed without marks agree, but the difference can only be seen beside the right spelling.
  const compare = outcome === "nearly" && typed && !result!.graded.diagnostics.length && result!.graded.expected.length > 0;
  const open = !!ours || !!sent;
  const settled = !!ours || outcome === "right" || outcome === "saved" || compare || sent?.decided === false || (outcome === "you_decide" && !settle);
  const help = hints + (seen ? 1 : 0);
  // Hints come first, as many as the person wants before an answer; no exercise is without a way out.
  const mayShow = !free && hints >= Math.min(wanted, card.hints.length);

  const during = async (work: () => Promise<void>) => {
    setBusy(true);
    setProblem(null);
    try {
      await work();
    } catch (e) {
      const met = asProblem(e);
      setProblem(met);
      announce(met.say);
    } finally {
      setBusy(false);
    }
  };
  const take = (next: GradeResult, decided?: boolean) => {
    setSent(old => ({ draft: old?.draft ?? draft, answer: old?.answer ?? answer!, result: next, decided }));
    announce(announced(next, free, decided));
    if (decided !== undefined || next.outcome === "right" || next.outcome === "saved") onSettled?.(next);
  };
  const check = () => answer !== null && !busy && void during(async () => take(await grade(answer, { lang: typeof answer === "string" ? languageOf(answer) : "hi", help })));
  const decide = (same: boolean) => void during(async () => take(await settle!(result!.graded, same, help), same));
  const show = () =>
    void during(async () => {
      setOurs(await api.get("/exercises/answer", { query: { exercise_id: card.id } }));
      setSeen(true);
      onSettled?.(null);
    });
  const retry = () => {
    again.current = true;
    setSent(null);
    setOurs(null);
    // The wrong choice is not picked again for the person; pairs and sentences stay, so that only the slip needs changing.
    if (card.kind === "choose") change(emptyDraft(card));
  };
  const hint = () => {
    announce(card.hints[hints]!);
    setHints(hints + 1);
  };

  // After an answer the next thing to press has the focus, so that Enter goes on; after "try again" the answer has it.
  const phase = ours ? "ours" : sent ? `${sent.result.outcome}${sent.decided ?? ""}` : "";
  useEffect(() => {
    if (phase) form.current?.querySelector<HTMLElement>("[data-main]")?.focus({ preventScroll: true });
    else if (again.current || focus) form.current?.querySelector<HTMLElement>("[data-answer]")?.focus();
  }, [phase, focus]);

  useKeys(form);

  const submit = (e: FormEvent) => {
    e.preventDefault();
    if (!open) check();
  };
  const long = say(card.prompt).length > LONG;
  const showAnswer = (label: Bi, className?: string) => <Button kind="quiet" icon="eye" className={className} busy={busy} onClick={show}>{say(label)}</Button>;
  const giveHint = <Button kind="quiet" icon="bulb" onClick={hint}>{say(HINT)}</Button>;
  const goOn = onNext && <Button kind="main" after="arrow" data-main onClick={onNext}>{say({ hi: "आगे", en: "Continue" })}</Button>;
  const back = onBack && <Button kind="quiet" icon="back" onClick={onBack}>{say({ hi: "पीछे", en: "Back" })}</Button>;

  let left: ReactNode, right: ReactNode;
  if (!open) {
    left = hints < card.hints.length ? giveHint : back;
    right = <Button type="submit" kind="main" after="check" busy={busy} disabled={answer === null}>{say({ hi: "जाँचें", en: "Check" })}</Button>;
  } else if (outcome === "you_decide" && !settled) {
    left = <Button busy={busy} onClick={() => decide(false)}>{say({ hi: "अर्थ अलग है", en: "It differs" })}</Button>;
    right = <Button kind="main" busy={busy} data-main onClick={() => decide(true)}>{say({ hi: "अर्थ वही है", en: "Same meaning" })}</Button>;
  } else if (settled) {
    left = outcome === "right" || outcome === "saved" ? back : <Button kind="quiet" icon="undo" onClick={retry}>{say(AGAIN[typed ? "typed" : "picked"])}</Button>;
    right = goOn;
  } else {
    left = free ? onNext && <Button kind="quiet" onClick={onNext}>{say({ hi: "ऐसे ही रहने दें", en: "Leave it so" })}</Button> : mayShow ? showAnswer({ hi: "उत्तर देखें", en: "Answer" }) : giveHint;
    right = <Button kind="main" after="arrow" data-main onClick={retry}>{say(AGAIN[typed ? "typed" : "picked"])}</Button>;
  }

  const put = sent?.draft ?? draft, tone = sent ? outcome : undefined;
  return (
    <form ref={form} className={css.exercise} data-exercise noValidate onSubmit={submit}>
      <h2 className={`${css.prompt} ${long ? css.long : ""}`}><RichLine text={say(card.prompt)} plain={!open} /></h2>
      {about ? <RichText text={about} className={css.todo} /> : !open && <p className={css.todo}>{say(KINDS[card.kind].todo)}</p>}
      <div className={css.body}>
        {!open && <Question card={card} open={false} />}
        {!open && typed && <Writing card={card} value={draft as string} label={say(card.prompt)} onChange={change} onSubmit={check} />}
        {!ours && card.kind === "choose" && <Choose options={card.options} label={say(KINDS.choose.todo)} chosen={put as string} onChoose={change} tone={tone} locked={settled} />}
        {!ours && card.kind === "match" && <Match card={card} pairs={put as (number | null)[]} onPairs={change} tone={tone} locked={settled} />}
        {!ours && card.kind === "order" && <Order options={card.options} chosen={put as number[]} onChosen={change} tone={tone} locked={settled} />}
        {!ours && sent && typed && <Given card={card} answer={sent.answer as string} result={sent.result} />}
        {!ours && sent && <Result result={sent.result} free={free} decided={sent.decided} compare={compare} />}
        {ours && <Ours card={card} answer={ours} />}
        {!settled && card.hints.slice(0, hints).map((h, i) => <Aside key={i} label={HINT} text={h} />)}
        {!open && mayShow && showAnswer({ hi: "उत्तर दिखाएँ", en: "Show answer" }, css.show)}
        {ours?.explain && <Aside label={REMEMBER} text={ours.explain} open />}
        {problem && <Notice tone="check"><p>{say(problem.say)}</p></Notice>}
      </div>
      <Foot left={left}>{right}</Foot>
    </form>
  );
}
/** A line in the colour of the accent: "Hint · …", "Remember · …". */
function Aside({ label, text, open = false }: { label: Bi; text: Bi; open?: boolean }) {
  const say = useSay();
  return <p className={css.aside}>{say(label)}<span aria-hidden="true"> · </span><RichLine text={say(text)} plain={!open} /></p>;
}
