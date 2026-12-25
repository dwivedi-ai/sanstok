/** The placement check: one sentence after another, never marked wrong to the face, ended early when the rest would be too hard. */
import { useEffect, useRef, useState } from "react";
import { useLocation } from "wouter";
import { api, asProblem, type Problem } from "@/api/client";
import type { PlacementPage, StartHere } from "@/api/shapes";
import { forget, useGet } from "@/api/useGet";
import { Button } from "@/parts/Button";
import { Row, Rows } from "@/parts/Rows";
import { Sanskrit } from "@/parts/Sanskrit";
import { Await } from "@/parts/States";
import { useTell } from "@/parts/Toast";
import { useSettings } from "@/settings/settings";
import { fill, useSay } from "@/text/language";
import { Frame } from "./Frame";
import css from "./Start.module.css";
import { enough, type Results } from "./enough";

const TITLE = { hi: "अपना स्तर जानें", en: "Find your level" };
export function Level() {
  const page = useGet("/placement");
  if (!page.data) return <Frame title={TITLE}><Await of={page} small>{() => null}</Await></Frame>;
  return <Check page={page.data} />;
}

type Step = "intro" | "items" | "piece" | "result";
function Check({ page }: { page: PlacementPage }) {
  const say = useSay(), { settings, change } = useSettings(), { tell } = useTell();
  const [, go] = useLocation();
  const items = page.items.filter(i => i.scored);
  const [step, setStep] = useState<Step>("intro");
  const [at, setAt] = useState(0);
  const [results, setResults] = useState<Results>({});
  const [answer, setAnswer] = useState("");
  const [begin, setBegin] = useState<StartHere | null>(null);
  const [busy, setBusy] = useState(false);
  const field = useRef<HTMLTextAreaElement>(null);
  const heading = useRef<HTMLParagraphElement>(null);
  useEffect(() => {
    if (step === "items") field.current?.focus();
    else if (step !== "intro") heading.current?.focus();
  }, [step, at]);

  const during = async (work: () => Promise<void>) => {
    setBusy(true);
    try {
      await work();
    } catch (e) {
      const problem: Problem = asProblem(e);
      tell({ hi: "यह नहीं हो पाया", en: "That did not work" }, { bad: true, more: problem.say });
    } finally {
      setBusy(false);
    }
  };
  const suggest = async (all: Results, level: number | null) => {
    setBegin(await api.post("/placement/suggest", { body: { results: all, level } }));
    setStep("result");
  };
  const next = (known: boolean) =>
    during(async () => {
      const { id } = items[at]!.exercise;
      const text = answer.trim();
      const right = known && text !== "" && (await api.post("/placement/grade", { body: { item_id: id, answer: text, lang: settings.language } })).graded.correct;
      const all = { ...results, [id]: right };
      setResults(all);
      setAnswer("");
      if (enough(items.map(i => all[i.exercise.id]))) await suggest(all, null);
      else if (at + 1 < items.length) setAt(at + 1);
      else setStep("piece");
    });
  const start = (lesson: string) =>
    during(async () => {
      await api.post("/placement/begin", { body: { lesson } });
      forget("/home", "/learn", "/progress", "/lessons");
      if (!settings.started) await change({ started: true });
      go(`/learn/${lesson}`);
    });

  if (step === "intro")
    return (
      <Frame title={TITLE} text={say(page.intro)}>
        <div className={css.ways}>
          <Button kind="main" after="arrow" wide onClick={() => setStep("items")}>{say({ hi: "शुरू करें", en: "Begin" })}</Button>
          <Button icon="learn" wide busy={busy} onClick={() => void start("A01")}>{say({ hi: "पाठ 1 से शुरू करें", en: "Start lesson 1" })}</Button>
        </div>
      </Frame>
    );
  if (step === "items") {
    const { exercise } = items[at]!;
    const toHome = exercise.kind === "from_sanskrit";
    return (
      <Frame title={TITLE} text={<p className={css.count}>{say(fill({ hi: "{total} में से {n}", en: "{n} of {total}" }, { n: at + 1, total: items.length }))}</p>}>
        <form className={css.item} onSubmit={e => (e.preventDefault(), void next(true))}>
          <label htmlFor="placement" className={css.prompt}>{say(exercise.prompt)}</label>
          {exercise.show && <Sanskrit of={exercise.show} size="emphasis" as="p" />}
          <textarea key={exercise.id} id="placement" ref={field} rows={2} className={css.answer} lang={toHome ? settings.language : "sa"} value={answer} spellCheck={false} aria-describedby="placement-help" onChange={e => setAnswer(e.target.value)} onKeyDown={e => e.key === "Enter" && !e.shiftKey && !e.nativeEvent.isComposing && (e.preventDefault(), answer.trim() && void next(true))} />
          <p id="placement-help" className={css.small}>{toHome ? say({ hi: "अपने शब्दों में अर्थ लिखें।", en: "Give the meaning in your own words." }) : say({ hi: "देवनागरी में लिखें, या रोमन (IAST) में।", en: "Write in Devanagari or in Roman letters (IAST)." })}</p>
          <Button type="submit" kind="main" after="arrow" wide busy={busy} disabled={!answer.trim()}>{say({ hi: "आगे", en: "Next" })}</Button>
          <Button kind="quiet" wide disabled={busy} onClick={() => void next(false)}>{say({ hi: "अभी नहीं पता", en: "I don’t know yet" })}</Button>
        </form>
      </Frame>
    );
  }
  if (step === "piece")
    return (
      <Frame title={TITLE} text={<p ref={heading} tabIndex={-1} className={css.said}>{say({ hi: "जब आप संस्कृत में अपने मन से लिखते हैं, तो इनमें से क्या सबसे सही है?", en: "When you write in Sanskrit on your own, which of these fits best?" })}</p>}>
        <Rows lines>
          {page.levels.map((l, i) => <Row key={l.en} title={say(l)} onClick={() => !busy && void during(() => suggest(results, i))} />)}
        </Rows>
        <Button kind="quiet" wide disabled={busy} onClick={() => void during(() => suggest(results, null))}>{say({ hi: "पता नहीं", en: "I can’t say" })}</Button>
      </Frame>
    );
  return (
    <Frame title={fill({ hi: "पाठ {id} से शुरू करें", en: "Begin with lesson {id}" }, { id: begin!.lesson })} text={<p ref={heading} tabIndex={-1} className={css.said}>{say(begin!.reason)}</p>}>
      <div className={css.ways}>
        <Button kind="main" icon="learn" wide busy={busy} onClick={() => void start(begin!.lesson)}>{say(fill({ hi: "पाठ {id} खोलें", en: "Open lesson {id}" }, { id: begin!.lesson }))}</Button>
        {begin!.lesson !== "A01" && <Button wide disabled={busy} onClick={() => void start("A01")}>{say({ hi: "नहीं, पाठ 1 से", en: "No, start with lesson 1" })}</Button>}
      </div>
      <p className={css.small}>{say({ hi: "पहले के सारे पाठ खुले रहेंगे।", en: "All earlier lessons stay open." })}</p>
    </Frame>
  );
}
