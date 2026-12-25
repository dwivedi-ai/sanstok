/** One word of the dictionary: all it means, how it is used, its forms, and the words near it. */
import { useEffect, useState, type ReactNode } from "react";
import type { Bi, Entry, Example, Frame, Sense, WordBrief, WordPanel as PanelData } from "@/api/shapes";
import { useGet } from "@/api/useGet";
import { Button, IconButton } from "@/parts/Button";
import { Chip } from "@/parts/Choice";
import { useCopy } from "@/parts/Copy";
import { Row, Rows } from "@/parts/Rows";
import { Line, Sanskrit, SanskritWord } from "@/parts/Sanskrit";
import { SideCard } from "@/parts/SideCard";
import { Await } from "@/parts/States";
import { count, fill, useSay } from "@/text/language";
import { useDockedWord, useWord } from "@/word/word";
import { CASES, mainTiles, tileTitle } from "../words/forms";
import { Both, Brief, DifferentInHindi, HindiMissing } from "../words/Said";
import { Tiles } from "../words/Tiles";
import { usePractice } from "../words/usePractice";
import WordPanel from "../words/WordPanel";
import list from "./Dictionary.module.css";
import css from "./Entry.module.css";
import { remember } from "./recent";
import { searchOf } from "./useFound";
import { useRoom } from "./useRoom";

export function EntryPage({ id, query }: { id: string; query: string }) {
  const panel = useGet("/words/{entry_id}", { path: { entry_id: id } }), [room, wide] = useRoom();
  const entry = panel.data?.entry;
  useEffect(() => void (entry && remember(entry)), [entry]);
  return (
    <div ref={room} className={`${list.room} ${css.page}`}>
      <Await of={panel}>
        {data => (
          <div className="columns">
            <Whole data={data} query={query} />
            {wide ? <Docked data={data} /> : <Beside data={data} />}
          </div>
        )}
      </Await>
    </div>
  );
}

const USAGE: Partial<Record<NonNullable<Sense["usage"]>, Bi>> = {
  modern: { hi: "आधुनिक", en: "Modern" },
  vedic: { hi: "वैदिक", en: "Vedic" },
  disputed: { hi: "इस पर मतभेद है", en: "Disputed" },
  technical: { hi: "शास्त्र का शब्द", en: "Technical" },
};
const FIRST_SENSES = 4;

function Whole({ data, query }: { data: PanelData; query: string }) {
  const say = useSay(), copy = useCopy(), { open } = useWord(), { entry, family } = data;
  const [all, setAll] = useState(false);
  const [first, ...rest] = entry.senses, friend = useGet(entry.false_friend ? "/library/false-friends" : null, { query: { word: entry.lemma.deva } }).data?.[0];
  const shown = all ? rest : rest.slice(0, FIRST_SENSES - 1);
  const details = () => open({ text: entry.lemma.deva, id: entry.id });
  return (
    <article className={`card ${css.entry}`} aria-label={entry.lemma.deva}>
      <header>
        <div className={css.top}>
          <h1 className={css.word}><Sanskrit of={entry.lemma} size="headword" /></h1>
          <IconButton icon="copy" label={say({ hi: "कॉपी करें", en: "Copy" })} className={css.copy} onClick={() => void copy(entry.lemma.deva)} />
          <span className={css.kind}><Chip>{say(data.kind)}</Chip></span>
        </div>
        {first && <p className={css.meaning}><Both hi={first.hi ?? ""} en={first.en} /></p>}
        <FormNote entry={entry} query={query} />
        {data.hindi_missing && <HindiMissing />}
      </header>
      {entry.false_friend && <DifferentInHindi text={friend?.say ?? entry.false_friend} />}
      {friend?.instead?.length ? <p className={css.instead}>{say({ hi: "इसकी जगह: ", en: "Write instead: " })}{friend.instead.map((w, i) => <span key={w.slp1}>{i > 0 && ", "}<SanskritWord word={{ text: w.deva }} /></span>)}</p> : null}
      {first && <Usage sense={first} />}
      {rest.length > 0 && (
        <section className={css.part}>
          <h2 className="heading">{say({ hi: "और अर्थ", en: "Other meanings" })}</h2>
          <ol className={css.senses} start={2}>
            {shown.map(s => (
              <li key={s.id}>
                <p className={css.sense}><Both hi={s.hi ?? ""} en={s.en} />{s.usage && USAGE[s.usage] && <> <Chip tone="calm">{say(USAGE[s.usage]!)}</Chip></>}</p>
                <Usage sense={s} small />
              </li>
            ))}
          </ol>
          {rest.length > shown.length || all ? <Button kind="quiet" className={css.moreSenses} onClick={() => setAll(!all)} aria-expanded={all}>{say(all ? { hi: "कम अर्थ दिखाएँ", en: "Show fewer meanings" } : count(rest.length - shown.length, { hi: "और {n} अर्थ", en: "{n} more meanings" }, { hi: "एक और अर्थ", en: "1 more meaning" }))}</Button> : null}
        </section>
      )}
      <Forms data={data} />
      <Button kind="soft" icon="book" wide onClick={details}>{say(family.transformations.length > 1 ? { hi: "शब्द परिचय और रूप", en: "Word details and forms" } : { hi: "शब्द परिचय", en: "Word details" })}</Button>
      <Near entry={entry} />
    </article>
  );
}
/** "गच्छति is a form of this verb", when the page was opened from a search for a form. */
function FormNote({ entry, query }: { entry: Entry; query: string }) {
  const say = useSay();
  const found = useGet(query ? "/dictionary/search" : null, searchOf(query)).data;
  const form = found?.hits.find(h => h.entry.id === entry.id && h.matched === "form")?.form;
  if (!form || form.text.deva === entry.lemma.deva) return null;
  const [before, after] = say(entry.verb ? { hi: "{form} इसी धातु का रूप है।", en: "{form} is a form of this verb." } : { hi: "{form} इसी शब्द का रूप है।", en: "{form} is a form of this word." }).split("{form}");
  return <p className="muted">{before}<span lang="sa" className="within">{form.text.deva}</span>{after}</p>;
}
const STATUS: Partial<Record<NonNullable<Frame["status"]>, Bi>> = {
  attested: { hi: "मिलता है, पर नियम नहीं", en: "found, but not the rule" },
  disputed: { hi: "इस पर मतभेद है", en: "disputed" },
};
/** How a meaning is used: what goes with it and in which case, a note, examples. */
function Usage({ sense, small = false }: { sense: Sense; small?: boolean }) {
  const say = useSay(), frames = sense.frames ?? [], examples = sense.examples ?? [];
  if (!frames.length && !examples.length && !sense.note && !sense.case_note) return null;
  return (
    <section className={small ? css.usageSmall : css.usage}>
      {sense.note && <p>{say(sense.note)}</p>}
      {frames.length > 0 && (
        <>
          <h3 className={css.title}>{say({ hi: "कैसे इस्तेमाल करें", en: "How it is used" })}</h3>
          <ul className={css.frames}>
            {frames.map((f, i) => (
              <li key={i}>
                <strong>{say(f.question)}</strong>
                <span className={css.cases}>{f.cases.map(c => <Chip key={c} tone="calm">{say(CASES[c]!.short)}</Chip>)}</span>
                {f.note && <small>{say(f.note)}</small>}
                {STATUS[f.status ?? "rule"] && !f.note && <small>{say(STATUS[f.status!]!)}</small>}
              </li>
            ))}
          </ul>
        </>
      )}
      {sense.case_note && <p className="muted">{say(sense.case_note)}</p>}
      {examples.map((e, i) => <OneExample key={i} example={e} />)}
    </section>
  );
}
function OneExample({ example }: { example: Example }) {
  const say = useSay(), copy = useCopy();
  const source = example.source ? fill({ hi: "स्रोत: {s}", en: "Source: {s}" }, { s: example.source.where || example.source.id }) : { hi: "सीखने के लिए बनाया गया वाक्य", en: "A sentence made for learners" };
  return (
    <div className={css.example}>
      <div className={css.exampleTop}>
        <Line of={example.text} size="emphasis" className={css.sentence} />
        <IconButton icon="copy" label={say({ hi: "वाक्य कॉपी करें", en: "Copy the sentence" })} className={css.copy} onClick={() => void copy(example.text.deva)} />
      </div>
      {(example.meaning.hi || example.meaning.en) && <p>{say(example.meaning)}</p>}
      <p className="small muted">{say(source)}</p>
    </div>
  );
}
function Forms({ data }: { data: PanelData }) {
  const say = useSay(), { open } = useWord(), { entry, family } = data, [all, setAll] = useState(false);
  const wider = useGet(all && data.more ? "/words/{entry_id}/family" : null, { path: { entry_id: entry.id }, query: { upto: 5 } });
  const forms = wider.data?.transformations ?? family.transformations;
  if (forms.length < 2) return null;
  const tiles = mainTiles(forms, entry);
  return (
    <section className={css.part}>
      <div className={css.partHead}>
        <h2 className="heading">{say({ hi: "रूप", en: "Forms" })}</h2>
        {(forms.length > tiles.length || data.more) && <Button kind="quiet" aria-expanded={all} onClick={() => setAll(!all)}>{say(all ? { hi: "मुख्य रूप", en: "Main forms" } : { hi: "और रूप", en: "More forms" })}</Button>}
      </div>
      <Tiles all={all ? forms : family.transformations} entry={entry} open={all} onPick={t => open({ text: t.sample.text.deva, id: entry.id, features: t.sample.features, show: { form: t.id } })} />
    </section>
  );
}
/** Synonyms with what sets them apart, the parts of a compound, and words from the same root. */
function Near({ entry }: { entry: Entry }) {
  const say = useSay(), near = entry.near ?? [];
  const similar = [...new Set([...near.map(n => n.entry_id), ...(entry.synonyms ?? [])])], parts = entry.parts ?? [], related = (entry.related ?? []).slice(0, 12);
  const ids = [...new Set([...similar, ...parts, ...related])];
  const words = useGet(ids.length ? "/words" : null, { query: { id: ids } }).data;
  if (!ids.length) return null;
  const list = (title: Bi, those: string[], note?: (id: string) => ReactNode) => {
    const known = those.map(id => words?.find(w => w.id === id)).filter((w): w is WordBrief => !!w);
    return known.length > 0 && (
      <div>
        <h3 className={css.title}>{say(title)}</h3>
        <ul className={css.near}>{known.map(w => <li key={w.id}><SanskritWord word={{ text: w.lemma.deva, id: w.id }} /> <Brief word={w} />{note?.(w.id)}</li>)}</ul>
      </div>
    );
  };
  return (
    <section className={css.part}>
      {list({ hi: "समान अर्थ", en: "Similar" }, similar, id => { const d = near.find(n => n.entry_id === id)?.difference; return d && <small>{say(d)}</small>; })}
      {list({ hi: "इनसे बना है", en: "Made of" }, parts)}
      {list({ hi: "संबंधित शब्द", en: "Related" }, related)}
    </section>
  );
}

/** On a wide screen the word panel takes the place of the narrow column. */
function Docked({ data }: { data: PanelData }) {
  const { word, close } = useDockedWord();
  return word ? <div className={css.docked}><WordPanel word={word} onClose={close} /></div> : <Beside data={data} />;
}
function Beside({ data }: { data: PanelData }) {
  const say = useSay(), { open } = useWord(), { entry, family } = data, practice = usePractice(data);
  const two = mainTiles(family.transformations, entry).filter(t => t.id !== "dual").slice(0, family.transformations.length > 1 ? 2 : 0);
  return (
    <SideCard title={say({ hi: "इस शब्द के साथ", en: "Explore this word" })} picture>
      <Rows lines>
        {two.map(t => (
          <Row key={t.id} icon="layers" title={<span lang="sa" className={css.rowWord}>{t.sample.text.deva}</span>} more={say(tileTitle(t))} onClick={() => open({ text: t.sample.text.deva, id: entry.id, features: t.sample.features, show: { form: t.id } })} />
        ))}
        <Row icon={practice.saved ? "check" : "save"} tone={practice.saved ? "good" : "accent"} title={say(practice.saved ? { hi: "सहेजा हुआ है", en: "Saved" } : { hi: "शब्द सहेजें", en: "Save word" })} more={say(practice.saved ? { hi: "हटाने के लिए दबाएँ", en: "Press to remove" } : { hi: "अभ्यास के लिए", en: "For practice" })} onClick={practice.toggle} />
      </Rows>
    </SideCard>
  );
}
