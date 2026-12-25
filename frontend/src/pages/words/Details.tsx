/** The first page of the word panel: what the word is, what its form says, and its forms. */
import { useLayoutEffect, useRef, useState } from "react";
import { useLocation } from "wouter";
import type { Transformation, WordPanel } from "@/api/shapes";
import { useGet } from "@/api/useGet";
import { Button, ButtonLink } from "@/parts/Button";
import { Chip, Choice } from "@/parts/Choice";
import { LotusRule } from "@/parts/Ornament";
import { Latin, Line, Sanskrit, SanskritWord } from "@/parts/Sanskrit";
import { State } from "@/parts/States";
import { fill, useSay } from "@/text/language";
import { useWord } from "@/word/word";
import css from "./Details.module.css";
import { inPlainWords, sameForm, tileOf } from "./forms";
import { Both, Brief, DifferentInHindi, HindiMissing, PanelRow } from "./Said";
import { Tiles } from "./Tiles";
import type { OpenWord, Picked } from "./useOpenWord";
import type { View } from "./useTrail";

interface DetailsProps {
  word: OpenWord;
  /** All forms of the word; the first of them until the rest has been loaded. */
  forms: readonly Transformation[];
  /** Whether every form is shown instead of the first four. */
  all: boolean;
  go: (view: View) => void;
  show: (view: View) => void;
  change: (picked: Partial<Picked>) => void;
}
export function Details({ word, forms, all, go, show, change }: DetailsProps) {
  const say = useSay(), { picked, piece, own, panel } = word, data = panel.data!, { entry } = data;
  const first = forms[0]?.sample;
  // A word that is only named stands there as the dictionary has it, unless that is one of its forms too, as नदी.
  const shown = picked.form ?? own ?? (first?.text.deva === entry.lemma.deva ? first : null);
  const text = shown?.text ?? entry.lemma, tile = tileOf(forms, shown);
  const sense = entry.senses[0], changes = forms.length > 1;
  const here = shown && forms.length ? shown : null;
  // नदीतीरम् has the entry of its last word तीर, so the meanings of all its words stand in place of that one's.
  const compound = !!piece?.members.length && !picked.form;
  const joined = (word.ways[picked.way]?.length ?? 0) > 1, written = joined ? picked.ref.text : piece && piece.surface !== piece.text.deva ? piece.surface : undefined;
  const [place] = useLocation(), entryPlace = `/dictionary/${encodeURIComponent(entry.id)}`;
  // "All forms" elsewhere leads straight to them. Coming back from a form keeps the place it was left at.
  const head = useRef<HTMLDivElement>(null), toForms = picked.ref.show === "forms";
  useLayoutEffect(() => void (toForms && head.current?.scrollIntoView({ block: "start" })), [toForms]);
  return (
    <>
      <Splits word={word} change={change} />
      <div>
        <div className={css.top}>
          <Sanskrit of={text} size="headword" as="h3" latin="no" className={css.word} />
          <Chip>{say(data.kind)}</Chip>
        </div>
        <Latin>{text.iast}</Latin>
      </div>
      {written && !picked.form && <p className={css.note}>{say({ hi: "यहाँ ऐसे लिखा है: ", en: "Written here as " })}<span lang="sa" className="within">{written}</span></p>}
      {compound ? <Members word={word} data={data} /> : sense && <p className={css.meaning}><Both hi={sense.hi ?? ""} en={sense.en} /></p>}
      {data.hindi_missing && <HindiMissing />}
      {here && changes && !compound && here.text.deva !== entry.lemma.deva && <p className={css.note}>{say({ hi: "मूल शब्द: ", en: "Basic form: " })}<span lang="sa" className="within">{entry.lemma.deva}</span></p>}
      <p className={css.plain}>{say(inPlainWords(here, tile))}</p>
      {here?.note && <p className={css.note}>{say(here.note)}</p>}
      {own && picked.form && !sameForm(own, picked.form) && <Button kind="soft" icon="undo" className={css.own} onClick={() => change({ form: undefined })}>{say(picked.ref.line ? { hi: "आपके वाक्य में: ", en: "In your text: " } : { hi: "वापस: ", en: "Back to " })}<span lang="sa" className="within">{own.text.deva}</span></Button>}
      <Others word={word} change={change} />
      {entry.false_friend && <DifferentInHindi text={entry.false_friend} />}
      {!compound && <Members word={word} data={data} />}
      <LotusRule small />
      {changes ? (
        <>
          <div ref={head} className={css.formsHead}>
            <h3 className="heading">{say(fill({ hi: "{word} के रूप", en: "Forms of {iast}" }, { word: entry.lemma.deva, iast: entry.lemma.iast }))}</h3>
            {forms.length > 4 && <button type="button" className={css.more} aria-expanded={all} onClick={() => show({ at: "word", all: !all })}>{say(all ? { hi: "मुख्य रूप", en: "Main forms" } : { hi: "और रूप", en: "More forms" })}</button>}
          </div>
          <Tiles all={forms} entry={entry} open={all} now={tile?.id} onPick={t => go({ at: "form", tile: t.id })} />
        </>
      ) : <Usage data={data} />}
      <div>
        {changes && here && <PanelRow icon="layers" onClick={() => go({ at: "made" })}>{say({ hi: "यह रूप कैसे बना?", en: "How was it made?" })}</PanelRow>}
        <PanelRow icon="book" onClick={() => go({ at: "examples" })}>{say({ hi: "उदाहरण", en: "Examples" })}</PanelRow>
        {place !== entryPlace && <PanelRow icon="dictionary" to={`${entryPlace}?q=${encodeURIComponent(text.deva)}`}>{say({ hi: "शब्दकोश में देखें", en: "View in dictionary" })}</PanelRow>}
      </div>
    </>
  );
}

/** A word that is several joined words, such as नास्ति, or that can be split in more than one way. */
function Splits({ word: { ways, picked, piece }, change }: Pick<DetailsProps, "word" | "change">) {
  const say = useSay(), pieces = ways[picked.way] ?? [];
  if (ways.length < 2 && pieces.length < 2) return null;
  return (
    <div className={css.splits}>
      {ways.length > 1 && (
        <Choice look="chips" label={say({ hi: "शब्द कैसे टूटता है", en: "How the word splits" })} value={String(picked.way)}
          options={ways.slice(0, 6).map((way, i) => ({ value: String(i), lang: "sa", label: way.map(p => p.text.deva).join(" + ") }))}
          onChange={i => change({ way: Number(i), piece: 0, meaning: null, form: undefined })} />
      )}
      {pieces.length > 1 && (
        <>
          <p className={css.note}>{say({ hi: "यहाँ कई शब्द जुड़े हैं। एक चुनें:", en: "Several words are joined here. Choose one:" })}</p>
          <Choice look="lines" label={say({ hi: "जुड़े हुए शब्द", en: "Joined words" })} value={String(pieces.indexOf(piece!))}
            options={pieces.map((p, i) => ({ value: String(i), lang: "sa", label: p.text.deva }))}
            onChange={i => change({ piece: Number(i), meaning: null, form: undefined })} />
        </>
      )}
    </div>
  );
}

/** What else the word could be: another word, or another form of the same one. Where the program is sure of the first, they wait behind a button. */
function Others({ word: { piece, at, meaning: now }, change }: Pick<DetailsProps, "word" | "change">) {
  const say = useSay(), others = piece?.meanings.map((meaning, i) => ({ meaning, i })).filter(({ i }) => i !== at) ?? [];
  const [open, setOpen] = useState<boolean>(), shown = open ? others : now?.sure || open === false ? [] : others.slice(0, 3);
  if (!others.length) return null;
  return (
    <section className={css.others}>
      {shown.length > 0 && (
        <>
          <h4 className={css.othersTitle}>{say({ hi: "यह भी हो सकता है:", en: "It can also be:" })}</h4>
          <ul>
            {shown.map(({ meaning, i }) => (
              <li key={i}>
                <button type="button" className={css.other} onClick={() => change({ meaning: i, form: undefined })}>
                  <span className={css.otherTop}><span lang="sa">{meaning.lemma.deva}</span>{meaning.word && <span><Brief word={meaning.word} /></span>}</span>
                  {meaning.form && <small>{say(meaning.form)}</small>}
                </button>
              </li>
            ))}
          </ul>
        </>
      )}
      {(open || others.length > shown.length) && <button type="button" className={css.more} aria-expanded={!!open} onClick={() => setOpen(!open)}>{say(open ? { hi: "कम दिखाएँ", en: "Show fewer" } : fill({ hi: "यह और क्या हो सकता है ({n})", en: "What else it can be ({n})" }, { n: others.length - shown.length }))}</button>}
    </section>
  );
}

/** The words a compound is made of, each to be opened: those the reader found, or those the dictionary names. */
function Members({ word: { piece }, data: { entry } }: { word: OpenWord; data: WordPanel }) {
  const say = useSay(), read = piece?.members ?? [], parts = read.length ? [] : (entry.parts ?? []);
  const known = useGet(parts.length ? "/words" : null, { query: { id: parts } }).data ?? [];
  if (!read.length && !known.length) return null;
  const [last] = entry.senses;
  return (
    <section className={css.members}>
      <h4 className={css.othersTitle}>{say({ hi: "यह इनसे बना है:", en: "Made of:" })}</h4>
      <ul>
        {read.map((m, i) => <Member key={i} text={m.deva} />)}
        {read.length > 0 && <li><SanskritWord word={{ text: entry.lemma.deva, id: entry.id }} /> <Both hi={last?.hi ?? ""} en={last?.en ?? ""} /></li>}
        {known.map(brief => <li key={brief.id}><SanskritWord word={{ text: brief.lemma.deva, id: brief.id }} /> <Brief word={brief} /></li>)}
      </ul>
    </section>
  );
}
function Member({ text }: { text: string }) {
  const found = useGet("/words/by-lemma", { query: { q: text } }), brief = found.data?.[0];
  return <li><SanskritWord word={{ text, id: brief?.id }} />{brief && <> <Brief word={brief} /></>}</li>;
}

/** A word that never changes has no forms to show, so its use stands there instead. */
function Usage({ data }: { data: WordPanel }) {
  const say = useSay(), example = data.entry.senses.flatMap(s => s.examples ?? [])[0];
  if (!example) return null;
  return (
    <section className={css.usage}>
      <h3 className="heading">{say({ hi: "उदाहरण", en: "Example" })}</h3>
      <Line of={example.text} size="form" />
      <p>{say(example.meaning)}</p>
    </section>
  );
}

/** A word the program cannot place. The nearest words of the dictionary are offered instead. */
export function NotFound({ text }: { text: string }) {
  const say = useSay(), { open } = useWord();
  const near = useGet(text ? "/dictionary/search" : null, { query: { q: text, limit: 4 } });
  const words = near.data?.hits.map(h => h.entry) ?? [];
  return (
    <>
      <State small icon="unknown" title={{ hi: "यह शब्द नहीं पहचाना गया", en: "This word is not recognised" }} text={{ hi: "वर्तनी जाँचें। यह गलत हो, ज़रूरी नहीं: कोई नाम या दुर्लभ शब्द भी हो सकता है।", en: "Check the spelling. It need not be a mistake: it may be a name or a rare word." }}>
        <ButtonLink to={`/dictionary?q=${encodeURIComponent(text)}`} kind="main" icon="search">{say({ hi: "शब्दकोश में खोजें", en: "Search the dictionary" })}</ButtonLink>
      </State>
      {words.length > 0 && (
        <section className={css.others} aria-label={say({ hi: "मिलते-जुलते शब्द", en: "Similar words" })}>
          <h4 className={css.othersTitle}>{say({ hi: "मिलते-जुलते शब्द", en: "Similar words" })}</h4>
          <ul>
            {words.map(entry => (
              <li key={entry.id}>
                <button type="button" className={css.other} onClick={() => open({ text: entry.lemma.deva, id: entry.id })}>
                  <span className={css.otherTop}><span lang="sa">{entry.lemma.deva}</span><span><Both hi={entry.senses[0]?.hi ?? ""} en={entry.senses[0]?.en ?? ""} /></span></span>
                </button>
              </li>
            ))}
          </ul>
        </section>
      )}
    </>
  );
}
