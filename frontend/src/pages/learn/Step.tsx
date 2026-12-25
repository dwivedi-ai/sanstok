/** The steps of a lesson: explanation, example, table, rule, reading, and those with an exercise. */
import { useState, type ReactNode } from "react";
import river from "@/assets/art/river.webp";
import { api } from "@/api/client";
import type { Bi, Example, LessonPage, LessonStep } from "@/api/shapes";
import { useGet } from "@/api/useGet";
import { FormTable } from "@/pages/words/FormTable";
import { Button, ButtonLink } from "@/parts/Button";
import type { IconName } from "@/parts/Icon";
import { RichText } from "@/parts/RichText";
import { Line } from "@/parts/Sanskrit";
import { Await } from "@/parts/States";
import { useSay } from "@/text/language";
import { useWord } from "@/word/word";
import { Exercise } from "./exercise/Exercise";
import { Foot } from "./exercise/Foot";
import { KINDS } from "./exercise/kinds";
import type { Draft } from "./exercise/logic";
import css from "./Lesson.module.css";
import { Sheet } from "./Sheet";

interface StepProps {
  lesson: LessonPage;
  step: LessonStep;
  at: number;
  /** The person has come here from another step, not by opening the page. */
  moved: boolean;
  /** The field of an exercise takes the cursor at once. */
  focus: boolean;
  draft: Draft | undefined;
  onDraft: (draft: Draft) => void;
  onNext: () => void;
  onBack?: () => void;
}
const NAMES: Record<Exclude<LessonStep["kind"], "exercise" | "write">, Bi> = {
  explain: { hi: "परिचय", en: "Introduction" },
  example: { hi: "उदाहरण", en: "Example" },
  table: { hi: "रूप", en: "Forms" },
  rule: { hi: "नियम", en: "Rule" },
  read: { hi: "पठन", en: "Reading" },
};
export function Step(props: StepProps) {
  const say = useSay(), { step, moved, focus, draft, onDraft, onNext, onBack } = props;
  const sheet = (icon: IconName, name: Bi, copy: string | undefined, children: ReactNode) => <Sheet icon={icon} name={say(name)} copy={copy} arrived={moved}>{children}</Sheet>;
  const { exercise } = step;
  if (exercise)
    return sheet("write", step.kind === "write" ? { hi: "लेखन", en: "Writing" } : KINDS[exercise.kind].name, exercise.kind === "from_sanskrit" ? exercise.show?.deva : undefined, (
      <Exercise
        card={exercise}
        about={step.kind === "write" ? step.text ?? undefined : undefined}
        grade={(answer, how) => api.post("/exercises/grade", { body: { exercise_id: exercise.id, answer, ...how, record: true } })}
        settle={(graded, same, help) => api.post("/exercises/settle", { body: { exercise_id: exercise.id, graded, same, help } })}
        draft={draft}
        onDraft={onDraft}
        focus={focus}
        onNext={onNext}
        onBack={onBack}
      />
    ));
  const kind = step.kind as keyof typeof NAMES;
  return sheet("book", NAMES[kind], step.example?.text.deva, (
    <>
      <div className={css.step}><Content {...props} /></div>
      <Foot left={onBack && <Button kind="quiet" icon="back" onClick={onBack}>{say({ hi: "पीछे", en: "Back" })}</Button>}>
        <Button kind="main" after="arrow" data-main onClick={onNext}>{say({ hi: "आगे", en: "Continue" })}</Button>
      </Foot>
    </>
  ));
}

function Content({ lesson, step, at }: StepProps) {
  const say = useSay();
  const { heading, rest } = lifted(step.text);
  const title = heading && <h2 className={css.stepTitle}>{say(heading)}</h2>, text = rest && <RichText text={rest} />;
  if (step.kind === "example" && step.example) return <><h2 className={css.stepTitle}>{say({ hi: "इसे पढ़ें", en: "Read this" })}</h2>{text ?? <Look />}<Sentence of={step.example} /></>;
  if (step.kind === "read" && step.example) return <><h2 className={css.stepTitle}>{say({ hi: "पढ़ने के लिए", en: "Something to read" })}</h2>{text}<Look /><Sentence of={step.example} hidden /></>;
  if (step.kind === "table" && step.table) return <>{title}{text}<Forms {...(step.table as unknown as Named)} /></>;
  if (step.kind === "rule" && step.rule) return <Rule id={step.rule} />;
  if (at > 0) return <>{title}{text}</>;
  return (
    <>
      <h2 className={css.stepTitle}>{say(lesson.title)}</h2>
      <p className={css.lead}>{say(lesson.goal)}</p>
      <img src={river} alt="" className={css.river} />
      {title}
      {text}
    </>
  );
}
/** A heading at the beginning of the text becomes the title of the step. */
function lifted(text: Bi | null | undefined): { heading?: Bi; rest?: Bi } {
  if (!text) return {};
  const hi = /^#+ (.+)\n*/.exec(text.hi), en = /^#+ (.+)\n*/.exec(text.en);
  return hi && en ? { heading: { hi: hi[1]!, en: en[1]! }, rest: { hi: text.hi.slice(hi[0].length), en: text.en.slice(en[0].length) } } : { rest: text };
}
function Look() {
  const say = useSay();
  return <p className={css.lead}>{say({ hi: "अर्थ जानने के लिए कोई भी शब्द चुनें।", en: "Select any word to see its meaning." })}</p>;
}

const LONG = 60;
/** A sentence or a small text with its meaning; `hidden` until the person asks for it. */
function Sentence({ of: { text, meaning, source }, hidden = false }: { of: Example; hidden?: boolean }) {
  const say = useSay(), [shown, setShown] = useState(!hidden);
  const long = text.deva.length > LONG;
  return (
    <div className={`${css.sentence} ${long ? css.long : ""}`}>
      {!long && <img src={river} alt="" className={css.river} />}
      <Line of={text} className={css.sanskrit} />
      <div aria-live="polite">
        {meaning && (shown ? <p className={css.meaning}>{say(meaning)}</p> : <Button kind="quiet" icon="eye" className={css.translation} onClick={() => setShown(true)}>{say({ hi: "अनुवाद दिखाएँ", en: "Show translation" })}</Button>)}
      </div>
      {source && (source.url ? <a className={css.source} href={source.url} target="_blank" rel="noreferrer">{source.where}</a> : <p className={css.source}>{source.where}</p>)}
    </div>
  );
}

/** The program describes it only as "an object". */
interface Named { entry: string; table: string; only?: Record<string, number[]> }
/** The table, or the part of it the lesson has come to. */
function Forms({ entry, table, only }: Named) {
  const { open } = useWord();
  const found = useGet("/words/{entry_id}/tables/{table_id}", { path: { entry_id: entry, table_id: table }, query: only });
  return <Await of={found} small>{data => <FormTable table={data} onChoose={form => open({ text: form.text.deva, id: entry, features: form.features })} />}</Await>;
}

function Rule({ id }: { id: string }) {
  const rule = useGet("/library/rules/{rule_id}", { path: { rule_id: id } });
  const say = useSay();
  return (
    <Await of={rule} small>
      {({ title, say: text, detail, examples, wrong }) => (
        <>
          <h2 className={css.stepTitle}>{say(title)}</h2>
          <RichText text={text} className={css.lead} />
          <dl className={css.examples}>
            {examples.map((e, i) => <div key={i}><dt>{e.meaning && say(e.meaning)}</dt><dd><Line of={e.text} size="emphasis" className={css.shown} /></dd></div>)}
            {wrong.map((e, i) => <div key={i} className={css.wrong}><dt>{e.meaning && say(e.meaning)}</dt><dd><Line of={e.text} size="emphasis" className={css.shown} /></dd></div>)}
          </dl>
          {detail && <RichText text={detail} />}
          <ButtonLink to={`/library/rules/${encodeURIComponent(id)}`} kind="quiet" icon="library" className={css.more}>{say({ hi: "पुस्तकालय में यह नियम", en: "This rule in the library" })}</ButtonLink>
        </>
      )}
    </Await>
  );
}
