/** The course: five stages, each opening to its lessons, and extra practice beside it. No lesson is locked. */
import { useState } from "react";
import { Link } from "wouter";
import type { Bi, Course as CourseShape, LessonCard, Stage } from "@/api/shapes";
import { useGet } from "@/api/useGet";
import { TopicRow } from "@/pages/practice/TopicRow";
import { lessonOf, suggested } from "@/pages/practice/topics";
import { ButtonLink } from "@/parts/Button";
import { Icon } from "@/parts/Icon";
import { Rows } from "@/parts/Rows";
import { SideCard } from "@/parts/SideCard";
import { Await } from "@/parts/States";
import { usePhone } from "@/parts/usePhone";
import { Page } from "@/shell/Page";
import { LEARN } from "@/shell/sections";
import { count, fill, useSay } from "@/text/language";
import css from "./Course.module.css";
import { isBegun } from "./place";

export function Course() {
  const say = useSay(), phone = usePhone(), course = useGet("/lessons");
  return (
    <Page title={LEARN.name}>
      <div className={css.head}>
        <h1 className="display">{say({ hi: "आपका पाठ्यक्रम", en: "Your course" })}</h1>
        <ButtonLink to="/start/level" icon="learn" className={css.placement}>{say({ hi: "स्तर जाँचें", en: "Placement" })}</ButtonLink>
      </div>
      <div className="columns">
        <Await of={course}>{data => <Stages course={data} />}</Await>
        {phone ? <ButtonLink to="/practice" kind="soft" icon="layers" wide>{say({ hi: "और अभ्यास करें", en: "Extra practice" })}</ButtonLink> : <Extra course={course.data} />}
      </div>
    </Page>
  );
}

function Extra({ course }: { course: CourseShape | undefined }) {
  const say = useSay(), topics = useGet("/drills/topics"), taught = lessonOf(course);
  return (
    <SideCard title={say({ hi: "अतिरिक्त अभ्यास", en: "Extra practice" })} picture>
      <Await of={topics} small>{all => <Rows lines>{suggested(all, taught, 3).map(t => <TopicRow key={t.id} topic={t} taught={taught.get(t.id)} />)}</Rows>}</Await>
      <ButtonLink to="/practice" kind="quiet" after="arrow" className={css.topics}>{say({ hi: "सारे विषय", en: "All topics" })}</ButtonLink>
    </SideCard>
  );
}

function Stages({ course }: { course: CourseShape }) {
  const [open, setOpen] = useState<string | null>(null);
  const current = course.stages.find(s => s.lessons.some(l => l.id === course.next_lesson))?.id;
  return (
    <ol className={`card ${css.stages}`}>
      {course.stages.map(s => <StageRow key={s.id} stage={s} current={s.id === current} open={open === s.id} onOpen={() => setOpen(open === s.id ? null : s.id)} />)}
    </ol>
  );
}

const LESSONS: [Bi, Bi] = [{ hi: "{n} पाठ", en: "{n} lessons" }, { hi: "1 पाठ", en: "1 lesson" }];
const DONE: [Bi, Bi] = [{ hi: "{n} पाठ पूरे", en: "{n} lessons done" }, { hi: "1 पाठ पूरा", en: "1 lesson done" }];
function StageRow({ stage: { id, title, goal, done, lessons }, current, open, onOpen }: { stage: Stage; current: boolean; open: boolean; onOpen: () => void }) {
  const say = useSay(), all = done === lessons.length, next = lessons.find(l => l.state === "next");
  return (
    <li className={`${css.stage} ${all ? css.all : current ? css.current : ""}`}>
      <div className={css.row}>
        <button type="button" className={css.open} aria-expanded={open} onClick={onOpen}>
          <span className={css.letter} aria-hidden="true">{id}</span>
          <span className={css.text}>
            <span className={css.name}><span className="sr-only">{say(fill({ hi: "स्तर {id}: ", en: "Stage {id}: " }, { id }))}</span>{say(title)}</span>
            <span className={css.sub}>{next ? <>{say({ hi: "अगला", en: "Next" })} · {say(next.title)}</> : done ? say(count(done, ...DONE)) : say(count(lessons.length, ...LESSONS))}</span>
          </span>
          {!next && <Icon name={all ? "done" : "down"} size={all ? 22 : 28} className={css.mark} />}
        </button>
        {next && <Link href={`/learn/${next.id}`} className={css.go} aria-label={say(fill({ hi: "पाठ शुरू करें: {title}", en: "Start lesson: {title}" }, { title: say(next.title) }))}><Icon name="arrow" size={24} /></Link>}
      </div>
      {open && (
        <div className={css.inside}>
          <p className={css.goal}>{say(goal)}</p>
          <ol>{lessons.map((l, i) => <LessonRow key={l.id} lesson={l} n={i + 1} />)}</ol>
        </div>
      )}
    </li>
  );
}
function LessonRow({ lesson: { id, title, goal, minutes, state }, n }: { lesson: LessonCard; n: number }) {
  const say = useSay(), coming = state === "coming", begun = state !== "done" && isBegun(id);
  const about = [fill({ hi: "{n} मिनट", en: "{n} minutes" }, { n: minutes }), ...(coming ? [{ hi: "अभी लिखा जा रहा है", en: "Still being written" }] : begun ? [{ hi: "आप बीच में हैं", en: "You are in the middle of it" }] : [])];
  const inside = (
    <>
      <span className={css.number}>{n}</span>
      <span className={css.text}>
        <span className={css.lessonName}>{say(title)}</span>
        <span className={css.sub}>{say(goal)}</span>
        <span className={css.about}>{about.map(say).join(" · ")}</span>
      </span>
      {state === "done" ? <><Icon name="done" size={20} className={css.did} /><span className="sr-only">{say({ hi: "पूरा", en: "done" })}</span></> : !coming && <Icon name={state === "next" ? "arrow" : "next"} size={20} className={css.mark} />}
    </>
  );
  return <li>{coming ? <div className={css.lesson}>{inside}</div> : <Link href={`/learn/${id}`} className={`${css.lesson} ${state === "next" ? css.isNext : ""}`}>{inside}</Link>}</li>;
}
