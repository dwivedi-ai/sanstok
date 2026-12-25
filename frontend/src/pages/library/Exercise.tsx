/** After a passage: a few exercises on its words, then its own task for writing. */
import { useEffect, useMemo, useState } from "react";
import { useLocation } from "wouter";
import { api, asProblem, type Problem } from "@/api/client";
import { startPiece } from "@/api/pieces";
import type { ExerciseCard, GlossWord, Passage } from "@/api/shapes";
import { Exercise } from "@/pages/learn/exercise/Exercise";
import { Button, ButtonLink } from "@/parts/Button";
import { Chip } from "@/parts/Choice";
import { Notice } from "@/parts/Notice";
import { Row, Rows } from "@/parts/Rows";
import { SideCard } from "@/parts/SideCard";
import { Await, Loading, State, Trouble } from "@/parts/States";
import { Page } from "@/shell/Page";
import { LIBRARY } from "@/shell/sections";
import { fill, useSay } from "@/text/language";
import css from "./Library.module.css";
import { levelName } from "./levels";
import { entryOf, placeOfPassage, usePassage } from "./Passage";

const ASKED = 4;
/** The nouns and verbs that carry the passage, each once, spread over its length. */
export function toPractise(words: readonly GlossWord[], n = ASKED): GlossWord[] {
  const seen = new Set<string>();
  const all = words.filter(w => w.features && ["n", "adj", "v"].includes(w.features.pos) && !seen.has(w.lemma.slp1) && seen.add(w.lemma.slp1));
  return all.length <= n ? all : Array.from({ length: n }, (_, i) => all[Math.floor((i * all.length) / n)]!);
}
/** One exercise for each word; a word the program has none for is left out. */
async function exercisesOn(words: readonly GlossWord[]): Promise<ExerciseCard[]> {
  const cards = await Promise.all(words.map(async word => {
    const id = await entryOf(word);
    if (!id) return [];
    return api.get("/drills", { query: { skill: `word:${id}`, n: 1 } }).catch((e: unknown) => {
      if (asProblem(e).status === 404) return [];
      throw e;
    });
  }));
  return cards.flat();
}

export function ExercisePage({ id }: { id: string }) {
  const say = useSay(), passage = usePassage(id), place = placeOfPassage(id);
  return (
    <Page title={LIBRARY.name} back={place}>
      <h1 className={`display ${css.title}`}>{say({ hi: "अंश का अभ्यास", en: "Passage exercise" })}</h1>
      <div className="columns">
        <Await of={passage}>
          {p => (p ? <Steps key={p.id} passage={p} /> : <State icon="search" title={{ hi: "यह अंश नहीं मिला", en: "This passage was not found" }} />)}
        </Await>
        <SideCard title={say({ hi: "अभ्यास", en: "Practice" })} picture>
          <Rows lines>
            <Row icon="book" title={say({ hi: "अंश फिर पढ़ें", en: "Read the passage again" })} more={passage.data ? say(passage.data.title) : undefined} to={place} />
            <Row icon="dictionary" title={say({ hi: "शब्दार्थ", en: "Word meanings" })} more={say({ hi: "हर शब्द का अर्थ और रूप", en: "Every word and its form" })} to={`${place}/words`} />
          </Rows>
        </SideCard>
      </div>
    </Page>
  );
}
function Steps({ passage: p }: { passage: Passage }) {
  const say = useSay(), words = useMemo(() => toPractise(p.words), [p]);
  const [cards, setCards] = useState<ExerciseCard[]>(), [problem, setProblem] = useState<Problem>(), [round, setRound] = useState(0);
  const [step, setStep] = useState(0);
  useEffect(() => {
    let there = true;
    setProblem(undefined);
    exercisesOn(words).then(found => there && setCards(found), (e: unknown) => there && setProblem(asProblem(e)));
    return () => void (there = false);
  }, [words, round]);
  const card = cards?.[step];
  return (
    <section className={`card ${css.detail}`}>
      <div className={css.top}>
        <Chip>{say(p.title)} · {say(levelName(p.level))}</Chip>
        {cards && <span className={`small muted ${css.end}`}>{say(fill({ hi: "{n} / {all}", en: "{n} / {all}" }, { n: Math.min(step, cards.length) + 1, all: cards.length + 1 }))}</span>}
      </div>
      {problem ? <Trouble problem={problem} small onRetry={() => setRound(round + 1)} /> : !cards ? <Loading /> : card ? (
        <Exercise card={card} grade={(answer, { lang, help }) => api.post("/exercises/grade", { body: { exercise_id: card.id, answer, lang, help, record: true } })}
          settle={(graded, same, help) => api.post("/exercises/settle", { body: { exercise_id: card.id, graded, same, help } })}
          onNext={() => setStep(step + 1)} />
      ) : <Write passage={p} />}
      {card && <Button kind="quiet" after="next" onClick={() => setStep(cards!.length)}>{say({ hi: "सीधे लिखने पर जाएँ", en: "Go straight to the writing" })}</Button>}
    </section>
  );
}
/** The passage's own task. It is written at the desk, in a piece of its own that remembers what it was for. */
function Write({ passage: p }: { passage: Passage }) {
  const say = useSay(), [, go] = useLocation();
  const [busy, setBusy] = useState(false), [problem, setProblem] = useState<Problem>();
  const start = async () => {
    setBusy(true);
    setProblem(undefined);
    try {
      const purpose = say(fill({ hi: "“{title}” पढ़कर अभ्यास: {task}", en: "Exercise after reading “{title}”: {task}" }, { title: say(p.title), task: say(p.exercise) }));
      const { id } = await startPiece({ kind: "journal", purpose });
      go(`/write/${id}`);
    } catch (e) {
      setProblem(asProblem(e));
      setBusy(false);
    }
  };
  return (
    <>
      <h2 className="heading">{say({ hi: "अब आप लिखें", en: "Now you write" })}</h2>
      <p className={css.task}>{say(p.exercise)}</p>
      {problem && <Notice tone="error" live>{say(problem.say)}</Notice>}
      <div className={css.buttons}>
        <ButtonLink to={placeOfPassage(p.id)}>{say({ hi: "अंश फिर पढ़ें", en: "Read the passage again" })}</ButtonLink>
        <Button kind="main" icon="write" busy={busy} onClick={() => void start()}>{say({ hi: "लिखना शुरू करें", en: "Start writing" })}</Button>
      </div>
    </>
  );
}
