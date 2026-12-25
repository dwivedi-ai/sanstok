/** A passage to read, its words one by one, and what to do with it afterwards. */
import { useMemo, useState, type ReactNode } from "react";
import { api } from "@/api/client";
import type { Bi, GlossWord, Passage } from "@/api/shapes";
import { useGet, type Loaded } from "@/api/useGet";
import river from "@/assets/art/river.webp";
import { Button, ButtonLink } from "@/parts/Button";
import { Chip, Choice } from "@/parts/Choice";
import { CopyAs } from "@/parts/CopyAs";
import { Notice } from "@/parts/Notice";
import { Line, Sanskrit, SanskritWord, wordsOf } from "@/parts/Sanskrit";
import { fill, useSay } from "@/text/language";
import { useWord, type WordRef } from "@/word/word";
import { PASSAGES } from "./collections";
import { Detail, Proof, SaveLine, Unchecked } from "./Detail";
import css from "./Library.module.css";
import { levelName } from "./levels";
import { bySentence, sentencesOf } from "./sentences";

export const placeOfPassage = (id: string) => `/library/passages/${encodeURIComponent(id)}`;
export function usePassage(id: string): Loaded<Passage | null> {
  const loaded = useGet("/library/passages/{passage_id}", { path: { passage_id: id } });
  return loaded.problem?.status === 404 ? { ...loaded, data: null, problem: undefined } : loaded;
}
/** The dictionary entry of an explained word: the one of its kind (`.n`, `.v1`) comes before others spelt the same. */
export async function entryOf({ lemma, features }: Pick<GlossWord, "lemma" | "features">): Promise<string | undefined> {
  const found = await api.get("/words/by-lemma", { query: { q: lemma.slp1 } });
  const kind = features ? `.${features.pos}` : "";
  return (found.find(w => w.id.includes(kind)) ?? found[0])?.id;
}
/** Opens a word as the passage explains it. When its entry cannot be found, the panel looks the word up itself. */
function useOpenExplained() {
  const { open } = useWord();
  return (ref: WordRef, word?: GlossWord) => {
    if (!word) return open(ref);
    entryOf(word).then(id => open({ ...ref, id, features: word.features ?? undefined }), () => open(ref));
  };
}

export function PassagePage({ id }: { id: string }) {
  return (
    <Frame id={id} title={{ hi: "आदर्श अंश", en: "Model passage" }} back="/library/passages">
      {p => <Reading passage={p} />}
    </Frame>
  );
}
export function WordsPage({ id }: { id: string }) {
  return (
    <Frame id={id} title={{ hi: "शब्दार्थ", en: "Word meanings" }} back={placeOfPassage(id)}>
      {p => <Meanings passage={p} />}
    </Frame>
  );
}
function Frame({ id, title, back, children }: { id: string; title: Bi; back: string; children: (p: Passage) => ReactNode }) {
  return <Detail of={PASSAGES} title={title} back={back} loaded={usePassage(id)}>{p => <article key={p.id} className={`card ${css.detail}`}>{children(p)}</article>}</Detail>;
}

function Text({ passage: p, sentences, explained }: { passage: Passage; sentences: string[]; explained: GlossWord[][] }) {
  const say = useSay(), openWord = useOpenExplained();
  const [translated, setTranslated] = useState(false);
  const open = (i: number) => (ref: WordRef) => {
    const here = explained[i]!.filter(w => wordsOf(w.at)[0]?.text === ref.text);
    openWord(ref, new Set(here.map(w => w.lemma.slp1)).size === 1 ? here[0] : undefined);
  };
  return (
    <>
      <img src={river} alt="" className={css.river} />
      <div className={css.top}>
        <Chip>{say(levelName(p.level))}</Chip>
        <Unchecked check={p.check} />
        <SaveLine small line={{ place: placeOfPassage(p.id), name: p.title, about: PASSAGES.name }} />
        <CopyAs short text={sentences.join("\n")} />
        <Button kind="quiet" icon="eye" className={`${css.end} ${css.accent}`} aria-expanded={translated} onClick={() => setTranslated(!translated)}>{translated ? say({ hi: "अनुवाद छिपाएँ", en: "Hide translation" }) : say({ hi: "अनुवाद दिखाएँ", en: "Show translation" })}</Button>
      </div>
      <h2 className="heading">{say(p.title)}</h2>
      <div className={css.sentences}>{sentences.map((s, i) => <Line key={i} of={s} size="emphasis" className={`${css.big} ${css.strong}`} onWord={open(i)} />)}</div>
      {translated && <p className="muted">{say(p.translation)}</p>}
    </>
  );
}
function useSentences(p: Passage) {
  return useMemo(() => {
    const sentences = sentencesOf(p.text.deva);
    return { sentences, explained: bySentence(sentences, p.words) };
  }, [p]);
}

function Reading({ passage: p }: { passage: Passage }) {
  const say = useSay(), { sentences, explained } = useSentences(p), place = placeOfPassage(p.id);
  return (
    <>
      <Text passage={p} sentences={sentences} explained={explained} />
      <hr />
      {p.works.length > 0 && (
        <section className={css.part}>
          <h2 className="heading">{say({ hi: "यह क्यों अच्छा लगता है?", en: "Why it works" })}</h2>
          <ul className={css.works}>{p.works.map((w, i) => <li key={i}>{say(w)}</li>)}</ul>
        </section>
      )}
      <Notice tone="calm" icon="write" title={{ hi: "अब आप लिखें", en: "Now you write" }}><p>{say(p.exercise)}</p></Notice>
      <div className={css.buttons}>
        <ButtonLink to={`${place}/words`}>{say({ hi: "शब्दार्थ", en: "Word meanings" })}</ButtonLink>
        <ButtonLink to={`${place}/exercise`} kind="main" icon="write">{say({ hi: "अभ्यास", en: "Exercise" })}</ButtonLink>
      </div>
      <Proof sources={p.source ? [p.source] : []} composed={p.composed} note={p.note}>
        {!p.composed && <p>{say(p.author)} · {say(p.work)}{p.location && ` ${p.location}`}</p>}
      </Proof>
    </>
  );
}

const BAR = 4;
function Meanings({ passage: p }: { passage: Passage }) {
  const say = useSay(), { sentences, explained } = useSentences(p), openWord = useOpenExplained();
  const [chosen, setChosen] = useState("0"), at = Number(chosen);
  return (
    <>
      <Text passage={p} sentences={sentences} explained={explained} />
      {sentences.length > 1 && (
        <Choice look={sentences.length > BAR ? "lines" : "bar"} label={say({ hi: "वाक्य", en: "Sentence" })} value={chosen} onChange={setChosen}
          options={sentences.map((_, i) => ({ value: String(i), label: say(fill({ hi: "वाक्य {n}", en: "Sentence {n}" }, { n: i + 1 })) }))} />
      )}
      <dl className={css.words}>
        {explained[at]!.map((w, i) => (
          <div key={i} className={css.word}>
            <dt>
              <SanskritWord word={{ text: w.word.deva, line: sentences[at], features: w.features ?? undefined }} onOpen={ref => openWord(ref, w)} className={css.explained}><Sanskrit of={w.word} size="form" /></SanskritWord>
              {w.parts.length > 0 && <p lang="sa" className={css.parts}>{w.parts.map(x => x.deva).join(" + ")}</p>}
            </dt>
            <dd><p>{say(w.meaning)}</p>{w.form && <p className="small muted">{say(w.form)}</p>}</dd>
          </div>
        ))}
      </dl>
      <ButtonLink to={`${placeOfPassage(p.id)}/exercise`} kind="soft" icon="write" wide>{say({ hi: "अभ्यास करें", en: "Try the exercise" })}</ButtonLink>
    </>
  );
}
