/** The end of a lesson: what was done, and where to go from here. */
import river from "@/assets/art/river.webp";
import type { Problem } from "@/api/client";
import type { LessonPage } from "@/api/shapes";
import { useGet } from "@/api/useGet";
import { Button, ButtonLink } from "@/parts/Button";
import { Notice } from "@/parts/Notice";
import { count, fill, useSay } from "@/text/language";
import { Foot } from "./exercise/Foot";
import css from "./Lesson.module.css";
import { Sheet } from "./Sheet";

interface CompleteProps {
  lesson: LessonPage;
  moved: boolean;
  /** It could not be written down that the lesson is done. */
  problem: Problem | null;
  onRetry: () => void;
  onBack: () => void;
  onAgain: () => void;
}
export function Complete({ lesson, moved, problem, onRetry, onBack, onAgain }: CompleteProps) {
  const say = useSay(), topics = useGet("/drills/topics");
  const exercises = lesson.steps.filter(s => s.exercise).length, texts = lesson.steps.filter(s => s.kind === "read").length;
  // The first topic of the lesson with new questions, else one that repeats those of the lessons.
  const own = topics.data?.filter(t => lesson.skills.includes(t.id)) ?? [], topic = own.find(t => t.fresh) ?? own[0];
  const did = [count(exercises, { hi: "{n} अभ्यास", en: "{n} exercises" }, { hi: "1 अभ्यास", en: "1 exercise" }), ...(texts ? [count(texts, { hi: "पढ़ने के {n} पाठ", en: "{n} texts read" }, { hi: "1 पाठ पढ़ा", en: "1 text read" })] : [])];
  return (
    <Sheet icon="book" name={say({ hi: "पाठ पूरा", en: "Complete" })} arrived={moved} plain>
      <div className={css.step}>
        <h2 className={css.stepTitle}>{say(fill({ hi: "आपने पाठ {n} पूरा किया।", en: "You finished lesson {n}." }, { n: lesson.order }))}</h2>
        <p className={css.lead}>{say(lesson.goal)}</p>
        <img src={river} alt="" className={css.river} />
        <p className={css.did}>{did.map(say).join("  ·  ")}</p>
        {problem && <Notice tone="check"><p>{say(problem.say)}</p><Button kind="quiet" icon="review" onClick={onRetry}>{say({ hi: "फिर कोशिश करें", en: "Try again" })}</Button></Notice>}
        <ButtonLink to={topic ? `/practice/${encodeURIComponent(topic.id)}` : "/practice"} kind="soft" icon="review" wide>{say({ hi: "इसी विषय पर और अभ्यास", en: "Extra practice" })}</ButtonLink>
        <Button kind="quiet" icon="undo" className={css.more} onClick={onAgain}>{say({ hi: "पाठ फिर से करें", en: "Go through it again" })}</Button>
      </div>
      <Foot left={<Button kind="quiet" icon="back" onClick={onBack}>{say({ hi: "पीछे", en: "Back" })}</Button>}>
        <ButtonLink to="/" kind="main" after="arrow">{say({ hi: "मुखपृष्ठ", en: "Go home" })}</ButtonLink>
      </Foot>
    </Sheet>
  );
}
