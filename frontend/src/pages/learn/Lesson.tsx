/** One lesson, step by step. The place and everything typed are kept in the browser. */
import { useCallback, useEffect, useState } from "react";
import { useLocation } from "wouter";
import { api, asProblem, type Problem } from "@/api/client";
import type { Bi, LessonPage } from "@/api/shapes";
import { forget, useGet } from "@/api/useGet";
import { IconButton } from "@/parts/Button";
import { Await } from "@/parts/States";
import { usePhone } from "@/parts/usePhone";
import { Page } from "@/shell/Page";
import { LEARN } from "@/shell/sections";
import { fill, useSay } from "@/text/language";
import { Complete } from "./Complete";
import css from "./Lesson.module.css";
import { Outline } from "./Outline";
import { afresh, goTo, keepPlace, partsOf, readPlace, type Place } from "./place";
import { Step } from "./Step";

export function Lesson({ id }: { id: string }) {
  const lesson = useGet("/lessons/{lesson_id}", { path: { lesson_id: id } }), course = useGet("/lessons");
  // Whether it is done decides how far one may go at once; without the course the lesson opens all the same.
  const known = course.data ?? course.problem;
  return (
    <Page title={LEARN.name} back="/learn">
      <Await of={lesson}>
        {page => known && <Steps key={page.id} lesson={page} done={!!course.data?.stages.some(s => s.lessons.some(l => l.id === id && l.state === "done"))} />}
      </Await>
    </Page>
  );
}

const TITLE: Bi = { hi: "पाठ {n}", en: "Lesson {n}" };
function Steps({ lesson, done }: { lesson: LessonPage; done: boolean }) {
  const say = useSay(), phone = usePhone();
  const [, go] = useLocation();
  const { id, steps } = lesson, last = steps.length;
  const [place, setPlace] = useState(() => {
    const kept = readPlace(id, last);
    return done ? { ...kept, far: last } : kept;
  });
  const [moved, setMoved] = useState(false);
  const [problem, setProblem] = useState<Problem | null>(null);
  const change = (next: (old: Place) => Place) =>
    setPlace(old => {
      const now = next(old);
      keepPlace(id, now);
      return now;
    });
  const open = (step: number) => {
    setMoved(true);
    change(old => goTo(old, step, last));
  };

  const { at, far, drafts } = place, ended = at === last;
  const complete = useCallback(async () => {
    setProblem(null);
    try {
      await api.post("/lessons/{lesson_id}/complete", { path: { lesson_id: id } });
      forget("/home", "/lessons", "/progress", "/review", "/drills/topics");
    } catch (e) {
      setProblem(asProblem(e));
    }
  }, [id]);
  useEffect(() => {
    if (ended && !done) void complete();
  }, [ended, done, complete]);

  const step = steps[at];
  return (
    <>
      <div className={css.head}>
        <h1 className={css.title}><span>{say(fill(TITLE, { n: lesson.order }))}</span><span aria-hidden="true">/</span><span>{say(lesson.title)}</span></h1>
        <div className={css.count}>
          <IconButton icon="back" size={18} label={say({ hi: "पिछला चरण", en: "Previous step" })} disabled={at === 0} onClick={() => open(at - 1)} />
          <span aria-label={say(fill({ hi: "{total} में से चरण {n}", en: "Step {n} of {total}" }, { n: Math.min(at + 1, last), total: last }))}>{Math.min(at + 1, last)} / {last}</span>
          <IconButton icon="next" size={18} label={say({ hi: "अगला चरण", en: "Next step" })} disabled={at >= far} onClick={() => open(at + 1)} />
        </div>
        <div className={css.track} aria-hidden="true"><span style={{ width: `${(Math.min(at + 1, last) / last) * 100}%` }} /></div>
      </div>
      <div className={css.columns}>
        {step ? (
          <Step key={at} lesson={lesson} step={step} at={at} moved={moved} focus={moved && !phone} draft={step.exercise ? drafts[step.exercise.id] : undefined} onDraft={draft => change(old => ({ ...old, drafts: { ...old.drafts, [step.exercise!.id]: draft } }))} onNext={() => open(at + 1)} onBack={at > 0 ? () => open(at - 1) : undefined} />
        ) : (
          <Complete lesson={lesson} moved={moved} problem={problem} onRetry={() => void complete()} onBack={() => open(last - 1)} onAgain={() => (setMoved(true), change(old => afresh(old, steps)))} />
        )}
        {!phone && <Outline parts={partsOf(steps)} at={at} far={far} onOpen={open} onLeave={() => go("/learn")} />}
      </div>
    </>
  );
}
