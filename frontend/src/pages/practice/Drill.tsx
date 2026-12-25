/** Questions on one topic or one word, ten at a time. */
import { useEffect, useRef, useState } from "react";
import { api, asProblem, type Problem } from "@/api/client";
import type { Bi, GradeResult } from "@/api/shapes";
import { forget, useGet } from "@/api/useGet";
import { Exercise } from "@/pages/learn/exercise/Exercise";
import { Foot } from "@/pages/learn/exercise/Foot";
import { Sheet } from "@/pages/learn/Sheet";
import { Button, ButtonLink } from "@/parts/Button";
import { Chip } from "@/parts/Choice";
import { Row, Rows } from "@/parts/Rows";
import { Sanskrit } from "@/parts/Sanskrit";
import { SideCard } from "@/parts/SideCard";
import { Loading, State, Trouble } from "@/parts/States";
import { useTell } from "@/parts/Toast";
import { usePhone } from "@/parts/usePhone";
import { Page } from "@/shell/Page";
import { LEARN } from "@/shell/sections";
import { fill, useSay } from "@/text/language";
import { keepSet, readSet, type DrillSet } from "./drill";
import css from "./Practice.module.css";
import { TopicRow } from "./TopicRow";
import { capital, lessonOf, suggested } from "./topics";

const ASKED = 10;
export function Drill({ skill }: { skill: string }) {
  const say = useSay(), phone = usePhone(), { tell } = useTell();
  const [set, setSet] = useState<DrillSet | null>(() => readSet(skill));
  const [problem, setProblem] = useState<Problem | null>(null);
  const [round, setRound] = useState(0), [moved, setMoved] = useState(false);
  const missing = !set;
  useEffect(() => {
    if (!missing) return;
    const stop = new AbortController();
    setProblem(null);
    api.get("/drills", { query: { skill, n: ASKED }, signal: stop.signal }).then(
      cards => change({ skill, cards, at: 0, right: 0 }),
      (e: unknown) => stop.signal.aborted || setProblem(asProblem(e)),
    );
    return () => stop.abort();
  }, [missing, skill, round]);
  const change = (next: DrillSet) => {
    keepSet(next);
    setSet(next);
  };
  const another = () => {
    setMoved(true);
    setSet(null);
  };
  return (
    <Page title={LEARN.name} back="/practice">
      <div className={css.head}>
        <h1 className="display">{say({ hi: "अतिरिक्त अभ्यास", en: "Extra practice" })}</h1>
        {set && set.at < set.cards.length && <Chip>{set.at + 1} / {set.cards.length}</Chip>}
      </div>
      <div className="columns">
        {set ? <Questions key={set.cards[0]?.id} set={set} moved={moved} focus={moved && !phone} onChange={next => (setMoved(true), change(next))} onDraft={draft => keepSet({ ...set, draft })} onAnother={another} onGone={say => (tell(say), another())} />
          : problem?.status === 404 ? <State icon="search" title={{ hi: "इस विषय के प्रश्न नहीं मिले", en: "No questions on this topic" }} text={problem.say}><ButtonLink to="/practice" kind="main">{say({ hi: "सारे विषय", en: "All topics" })}</ButtonLink></State>
          : problem ? <Trouble problem={problem} onRetry={() => setRound(round + 1)} /> : <Loading />}
        <Beside skill={skill} />
      </div>
    </Page>
  );
}

interface QuestionsProps {
  set: DrillSet;
  moved: boolean;
  focus: boolean;
  onChange: (next: DrillSet) => void;
  onDraft: (draft: unknown) => void;
  onAnother: () => void;
  /** The program was started again and has forgotten these questions. */
  onGone: (say: Bi) => void;
}
function Questions({ set, moved, focus, onChange, onDraft, onAnother, onGone }: QuestionsProps) {
  const say = useSay(), { cards, at, right, skill } = set, card = cards[at];
  // Whether the first answer to this question was right, and without help.
  const first = useRef<boolean | null>(null);
  const known = async (work: Promise<GradeResult>, help: number) => {
    try {
      const result = await work;
      if (result.outcome !== "you_decide") first.current ??= result.outcome === "right" && help === 0;
      return result;
    } catch (e) {
      const problem = asProblem(e);
      if (problem.code === "exercise.not_found") onGone(problem.say);
      throw problem;
    }
  };
  const next = () => {
    const now = { ...set, at: at + 1, right: right + (first.current ? 1 : 0), draft: undefined };
    first.current = null;
    if (now.at === cards.length) forget("/drills/topics", "/progress", "/home");
    onChange(now);
  };
  if (!card)
    return (
      <Sheet icon="review" name={<Subject skill={skill} />} arrived={moved} plain>
        <div className={css.end}>
          <h2>{say({ hi: "यह अभ्यास पूरा हुआ", en: "This practice is done" })}</h2>
          <p>{say(fill({ hi: "{all} में से {n} पहली बार में सही", en: "{n} of {all} right at the first try" }, { all: cards.length, n: right }))}</p>
        </div>
        <Foot left={<ButtonLink to="/practice" kind="quiet" icon="back">{say({ hi: "सारे विषय", en: "All topics" })}</ButtonLink>}>
          <Button kind="main" after="arrow" data-main onClick={onAnother}>{say({ hi: "नए प्रश्न", en: "New questions" })}</Button>
        </Foot>
      </Sheet>
    );
  return (
    <Sheet key={card.id} icon="layers" name={<><Subject skill={skill} />{card.id.startsWith("drill:") && <> · {say({ hi: "नया प्रश्न", en: "New question" })}</>}</>} arrived={moved}>
      <Exercise
        card={card}
        grade={(answer, how) => known(api.post("/exercises/grade", { body: { exercise_id: card.id, answer, ...how, record: true } }), how.help)}
        settle={(graded, same, help) => known(api.post("/exercises/settle", { body: { exercise_id: card.id, graded, same, help } }), help)}
        draft={set.draft}
        onDraft={onDraft}
        focus={focus}
        onNext={next}
      />
    </Sheet>
  );
}

/** What is practised: the topic, or the word. Its meaning may be what is asked. */
function Subject({ skill }: { skill: string }) {
  const say = useSay(), word = skill.startsWith("word:") ? skill.slice(5) : null;
  const topics = useGet(word ? null : "/drills/topics"), words = useGet(word ? "/words" : null, { query: { id: [word] } });
  if (word) {
    const found = words.data?.[0];
    return found ? <Sanskrit of={found.lemma} latin="no" /> : <>{say({ hi: "एक शब्द", en: "One word" })}</>;
  }
  const topic = topics.data?.find(t => t.id === skill);
  return <>{topic ? capital(say(topic.title)) : say({ hi: "अभ्यास", en: "Practice" })}</>;
}

/** The lesson that teaches it, and two other topics. */
function Beside({ skill }: { skill: string }) {
  const say = useSay(), topics = useGet("/drills/topics"), course = useGet("/lessons");
  const taught = lessonOf(course.data), from = taught.get(skill);
  return (
    <SideCard title={say({ hi: "अभ्यास", en: "Practice" })} picture>
      <Rows lines>
        {from && <Row icon="book" title={say(from.lesson.title)} more={say(fill({ hi: "यह पाठ {n} में सिखाया गया है", en: "Taught in lesson {n}" }, { n: `${from.stage}${from.n}` }))} to={`/learn/${from.lesson.id}`} />}
        {suggested(topics.data?.filter(t => t.id !== skill) ?? [], taught, 2).map(t => <TopicRow key={t.id} topic={t} taught={taught.get(t.id)} />)}
      </Rows>
    </SideCard>
  );
}
