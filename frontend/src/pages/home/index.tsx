/** Where a person begins each day: the next step, then what else is waiting. */
import type { ReactNode } from "react";
import { Link } from "wouter";
import type { Bi, Home as HomeShape, NextStep } from "@/api/shapes";
import { useGet } from "@/api/useGet";
import { isBegun } from "@/pages/learn/place";
import { isKind, KINDS } from "@/pages/write/kinds";
import { ButtonLink } from "@/parts/Button";
import { Icon, type IconName } from "@/parts/Icon";
import { Await } from "@/parts/States";
import { usePhone } from "@/parts/usePhone";
import { Page } from "@/shell/Page";
import { HOME } from "@/shell/sections";
import { hasDevanagari } from "@/text/iast";
import { count, fill, useDate, useSay } from "@/text/language";
import { Hero } from "./Hero";
import css from "./Home.module.css";

export default function Home() {
  const say = useSay(), home = useGet("/home");
  return (
    <Page title={HOME.name}>
      <h1 className={`display ${css.hello}`}>{say({ hi: "नमस्ते, आज क्या सीखें?", en: "What shall we learn today?" })}</h1>
      <Await of={home}>
        {data => (
          <div className={css.home}>
            <Next step={data.next_step} />
            <div className={css.cards}>
              <Writing piece={data.continue_piece} />
              <Reviewing due={data.due} />
              <Alone home={data} />
            </div>
          </div>
        )}
      </Await>
    </Page>
  );
}

const STEPS: Record<NextStep["kind"], Bi> = {
  first_start: { hi: "शुरू करें", en: "Begin" },
  sample_running: { hi: "लिखना जारी रखें", en: "Go on writing" },
  review: { hi: "दोहराएँ", en: "Begin review" },
  lesson: { hi: "पाठ शुरू करें", en: "Start lesson" },
  write: { hi: "लिखें", en: "Write" },
};
function placeOf({ kind, target }: NextStep): string {
  if (kind === "first_start") return "/start";
  if (kind === "review") return "/review";
  if (kind === "lesson") return `/learn/${target}`;
  return target ? `/write/${target}` : "/write";
}
function Next({ step }: { step: NextStep }) {
  const say = useSay(), { kind, target } = step, lesson = kind === "lesson" && target ? target : null;
  // "A01" is the first lesson of stage A.
  const chip = lesson && say(fill({ hi: "स्तर {stage}  /  पाठ {n}", en: "Stage {stage}  /  Lesson {n}" }, { stage: lesson[0]!, n: Number(lesson.slice(1)) }));
  return (
    <Hero chip={chip} title={say(step.title)} text={lesson ? undefined : say(step.say)}>
      <ButtonLink to={placeOf(step)} kind="main" after="arrow">{say(lesson && isBegun(lesson) ? { hi: "पाठ जारी रखें", en: "Go on with it" } : STEPS[kind])}</ButtonLink>
    </Hero>
  );
}

function Writing({ piece }: { piece: HomeShape["continue_piece"] }) {
  const say = useSay();
  if (!piece) return <Card icon="write" name={{ hi: "लिखें", en: "Write" }} big={say({ hi: "नई रचना", en: "A new piece" })} more={say({ hi: "एक वाक्य से शुरू करें", en: "Begin with one sentence" })} action={{ hi: "लिखना शुरू करें", en: "Start writing" }} to="/write" />;
  const title = piece.title || piece.start || say({ hi: "बिना शीर्षक", en: "Untitled" });
  const kind = say(isKind(piece.kind) ? KINDS[piece.kind] : { hi: "अकेले लिखा", en: "Written alone" });
  const words = say(count(piece.words, { hi: "{n} शब्द", en: "{n} words" }, { hi: "1 शब्द", en: "1 word" }));
  return <Card icon="write" name={{ hi: "लिखना जारी रखें", en: "Continue writing" }} big={hasDevanagari(title) ? <span lang="sa" className={css.sanskrit}>{title}</span> : title} more={`${kind} · ${words}`} short={kind} action={{ hi: "रचना खोलें", en: "Open draft" }} to={`/write/${piece.id}`} />;
}

const REVIEW: Bi = { hi: "आज दोहराएँ", en: "Review today" };
function Reviewing({ due }: { due: number }) {
  const say = useSay();
  if (!due) return <Card icon="review" name={REVIEW} big={say({ hi: "कुछ बाकी नहीं", en: "Nothing due" })} more={say({ hi: "चाहें तो और अभ्यास करें", en: "Practise more if you like" })} action={{ hi: "अतिरिक्त अभ्यास", en: "Extra practice" }} to="/practice" />;
  const minutes = Math.ceil(due / 2);
  return <Card icon="review" name={REVIEW} big={say(count(due, { hi: "{n} सवाल", en: "{n} cards" }, { hi: "1 सवाल", en: "1 card" }))} more={say(count(minutes, { hi: "लगभग {n} मिनट", en: "About {n} minutes" }, { hi: "लगभग 1 मिनट", en: "About 1 minute" }))} action={{ hi: "दोहराएँ", en: "Begin review" }} to="/review" />;
}

const DAYS_BETWEEN = 14;
function Alone({ home: { next_step, sample_due, last_sample } }: { home: HomeShape }) {
  const say = useSay(), date = useDate();
  const running = next_step.kind === "sample_running";
  const next = last_sample && !sample_due ? new Date(Date.parse(last_sample) + DAYS_BETWEEN * 86_400_000).toISOString() : null;
  const more = running ? { hi: "अभी चल रहा है", en: "Running now" } : next ? fill({ hi: "अगली बार {day} को", en: "Next time on {day}" }, { day: date(next, { day: "numeric", month: "long" }) }) : last_sample ? { hi: "पिछले सत्र को 2 हफ़्ते हुए", en: "Two weeks since your last session" } : { hi: "हर दो हफ़्ते", en: "Every two weeks" };
  return <Card icon="timer" name={{ hi: "अकेले लिखें", en: "Write alone" }} big={say({ hi: "15 मिनट", en: "15 minutes" })} more={say(more)} action={running ? STEPS.sample_running : { hi: "सत्र शुरू करें", en: "Start session" }} to={running ? placeOf(next_step) : "/write?alone=1"} />;
}

interface CardProps {
  icon: IconName;
  name: Bi;
  /** What is waiting, in large letters. */
  big: ReactNode;
  more: string;
  /** In place of `more` on a phone, where it stands in one line with `big`. */
  short?: string;
  action: Bi;
  to: string;
}
function Card({ icon, name, big, more, short = more, action, to }: CardProps) {
  const say = useSay(), phone = usePhone();
  return (
    <Link href={to} className={css.card}>
      <span className={css.icon}><Icon name={icon} size={phone ? 22 : 24} /></span>
      <span className={css.name}>{say(name)}</span>
      {phone ? <span className={css.line}><span className={css.first}>{big}</span> · {short}</span> : <><span className={css.big}>{big}</span><span className={css.more}>{more}</span></>}
      <span className={css.action}>{!phone && say(action)}<Icon name={phone ? "next" : "arrow"} size={phone ? 22 : 20} /></span>
    </Link>
  );
}
