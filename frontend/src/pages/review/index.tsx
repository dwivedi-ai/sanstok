/** What comes back today, one card after another, until it is done. */
import { useEffect, useRef, useState } from "react";
import { api, asProblem, isAborted, type Problem } from "@/api/client";
import type { Graded, ReviewCard, ReviewList } from "@/api/shapes";
import { forget, useGet } from "@/api/useGet";
import { Hero } from "@/pages/home/Hero";
import { Exercise, type ExerciseProps } from "@/pages/learn/exercise/Exercise";
import { Sheet } from "@/pages/learn/Sheet";
import { lessonOf } from "@/pages/practice/topics";
import { ButtonLink } from "@/parts/Button";
import { Chip } from "@/parts/Choice";
import { Row, Rows } from "@/parts/Rows";
import { SideCard } from "@/parts/SideCard";
import { Loading, State, Trouble } from "@/parts/States";
import { usePhone } from "@/parts/usePhone";
import { Page } from "@/shell/Page";
import { REVIEW } from "@/shell/sections";
import { count, fill, useSay } from "@/text/language";
import { Recall } from "./Recall";
import css from "./Review.module.css";
import { keepToday, ORIGINS, position, readToday, wordAsked } from "./today";

/** The card on the screen and what the list beside it names. */
const AHEAD = 3;
const load = (signal?: AbortSignal) => api.get("/review", { query: { n: AHEAD }, signal });

export default function Review() {
  const say = useSay(), phone = usePhone();
  const [list, setList] = useState<ReviewList | null>(null), [problem, setProblem] = useState<Problem | null>(null);
  const [round, setRound] = useState(0), [today, setToday] = useState(readToday);
  // The answer to the card on the screen has been counted; what is tried after that is for practice only.
  const [counted, setCounted] = useState(false);
  useEffect(() => {
    const stop = new AbortController();
    setProblem(null);
    load(stop.signal).then(next => (setCounted(false), setList(next)), (e: unknown) => isAborted(e) || setProblem(asProblem(e)));
    return () => stop.abort();
  }, [round]);

  const card = list?.cards[0], due = list?.due ?? 0;
  if (list && !card)
    return (
      <Page title={REVIEW.name}>
        {today.done ? (
          <div className={css.done}>
            <h1 className="display">{say({ hi: "आज का अभ्यास पूरा हुआ", en: "Done for today" })}</h1>
            <Hero chip={<>{today.done} / {today.done} · {say({ hi: "पूरे हुए", en: "Reviewed" })}</>} title={say({ hi: "फिर मिलेंगे।", en: "See you next time." })}>
              <ButtonLink to="/" kind="main" after="arrow">{say({ hi: "मुखपृष्ठ", en: "Go home" })}</ButtonLink>
            </Hero>
            <p className="muted">{say({ hi: "आपके सहेजे शब्द अगली बार फिर मिलेंगे।", en: "Your saved words will return in a future review." })}</p>
          </div>
        ) : (
          <State icon="save" title={{ hi: "आज कुछ बाकी नहीं", en: "Nothing due today" }} text={{ hi: "अगली बार दोहराने के लिए कोई शब्द सहेजें।", en: "Save a word to revisit next time." }}>
            <ButtonLink to="/dictionary" kind="main">{say({ hi: "शब्दकोश खोलें", en: "Open dictionary" })}</ButtonLink>
          </State>
        )}
      </Page>
    );
  const place = position(today.done, due, counted);
  const change = (next: typeof today) => {
    keepToday(next);
    setToday(next);
  };
  return (
    <Page title={REVIEW.name}>
      <div className={css.head}>
        <h1 className="display">{say({ hi: "आज दोहराएँ", en: "Daily review" })}</h1>
        {card && !problem && <Chip><span className="sr-only">{say({ hi: "सवाल ", en: "Card " })}</span>{place.at} / {place.all}</Chip>}
      </div>
      {problem ? <Trouble problem={problem} onRetry={() => setRound(round + 1)} /> : !card ? <Loading /> : (
        <div className="columns">
          <Card
            key={`${card.id} ${card.exercise.id}`}
            card={card}
            place={place}
            moved={today.done > 0}
            counted={counted}
            draft={today.draft?.exercise === card.exercise.id ? today.draft.value : undefined}
            onDraft={value => keepToday({ ...today, draft: { exercise: card.exercise.id, value } })}
            onCounted={left => {
              setCounted(true);
              setList({ ...list!, due: left ?? Math.max(due - 1, 0) });
              change({ day: today.day, done: today.done + 1 });
              forget("/home", "/progress", "/drills/topics");
            }}
            onNext={() => setRound(round + 1)}
          />
          {!phone && <Beside cards={list!.cards} all={place.all} left={due - (counted ? 0 : 1)} />}
        </div>
      )}
    </Page>
  );
}

interface CardProps {
  card: ReviewCard;
  place: { at: number; all: number };
  /** Another card stood here before. */
  moved: boolean;
  counted: boolean;
  draft: unknown;
  onDraft: (draft: unknown) => void;
  /** Told once, with how many are left, or null when that is not known. */
  onCounted: (left: number | null) => void;
  onNext: () => void;
}
function Card({ card, place, moved, counted, draft, onDraft, onCounted, onNext }: CardProps) {
  const say = useSay(), phone = usePhone(), course = useGet("/lessons");
  const done = useRef(counted), { exercise } = card;
  const path = { card_id: card.id }, exercise_id = exercise.id;
  const note = (left: number | null) => {
    if (done.current) return;
    done.current = true;
    onCounted(left);
  };
  /** Sends what counts. A program that was started again learns the question anew from the list; a card done in another window is done. */
  const send = async <T extends { recorded: boolean; due: number }>(work: () => Promise<T>, tries = 2): Promise<T | null> => {
    try {
      const result = await work();
      if (result.recorded) note(result.due);
      return result;
    } catch (e) {
      const { code } = asProblem(e);
      if (code === "card.not_due" || code === "card.not_found") return note(null), null;
      if (code === "exercise.not_found" && tries > 1) return await load(), send(work, tries - 1);
      throw e;
    }
  };
  const judge = (same: boolean) => {
    const graded: Graded = { correct: same, close: false, verdict: same ? "right" : "wrong", message: { hi: "", en: "" }, expected: [], diagnostics: [] };
    return send(() => api.post("/review/{card_id}/settle", { path, body: { exercise_id, graded, same, help: 0 } }));
  };
  const grade: ExerciseProps["grade"] = async (answer, how) => {
    const first = done.current ? null : await send(() => api.post("/review/{card_id}", { path, body: { exercise_id, answer, ...how } }));
    return first ?? api.post("/exercises/grade", { body: { exercise_id, answer, ...how, record: false } });
  };
  const settle: ExerciseProps["settle"] = async (graded, same, help) => {
    const first = done.current ? null : await send(() => api.post("/review/{card_id}/settle", { path, body: { exercise_id, graded, same, help } }));
    return first ?? { graded: { ...graded, correct: same }, outcome: same ? "right" : "not_yet", recorded: false };
  };

  const { icon, name } = ORIGINS[card.origin], word = wordAsked(card);
  const from = card.origin === "lesson" ? lessonOf(course.data).get(card.id.replace(/^skill:/, "")) : undefined;
  const origin = say(from ? fill({ hi: "पाठ {n} से", en: "From lesson {n}" }, { n: `${from.stage}${from.n}` }) : name);
  if (word) return <Recall card={exercise} word={word} origin={origin} place={place} arrived={moved} onJudge={async same => (await judge(same), onNext())} />;
  return (
    <Sheet icon={icon} name={origin} arrived={moved}>
      <Exercise card={exercise} grade={grade} settle={settle} draft={draft} onDraft={onDraft} focus={moved && !phone} onNext={onNext}
        // Whoever looks at the answer first has not remembered it.
        onSettled={result => void (!result && !done.current && judge(false).catch(() => undefined))} />
    </Sheet>
  );
}

/** What is asked now and after that. */
function Beside({ cards, all, left }: { cards: ReviewCard[]; all: number; left: number }) {
  const say = useSay(), more = left - (cards.length - 1);
  const when = (i: number) => (i === 0 ? { hi: "अभी", en: "Current" } : i === left ? { hi: "अंतिम", en: "Last" } : i === 1 ? { hi: "अगला", en: "Next" } : { hi: "उसके बाद", en: "After that" });
  return (
    <SideCard title={say(all === 3 ? { hi: "आज के 3 सवाल", en: "Today’s three cards" } : count(all, { hi: "आज के {n} सवाल", en: "Today’s {n} cards" }, { hi: "आज का सवाल", en: "Today’s card" }))} picture>
      <Rows lines>{cards.map((c, i) => <Row key={c.id} icon={ORIGINS[c.origin].icon} title={say(ORIGINS[c.origin].name)} more={say(when(i))} />)}</Rows>
      {more > 0 && <p className="small muted">{say(count(more, { hi: "और {n} बाकी", en: "{n} more" }, { hi: "और 1 बाकी", en: "1 more" }))}</p>}
    </SideCard>
  );
}
