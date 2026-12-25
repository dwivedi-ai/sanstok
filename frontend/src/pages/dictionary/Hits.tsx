/** The words that were found, and what stands there when nothing was. */
import type { ReactNode } from "react";
import { Link } from "wouter";
import type { Bi, Hit, Sa } from "@/api/shapes";
import { useGet } from "@/api/useGet";
import { Button } from "@/parts/Button";
import { Icon } from "@/parts/Icon";
import { Sanskrit } from "@/parts/Sanskrit";
import { State } from "@/parts/States";
import { fill, useSay } from "@/text/language";
import type { WordRef } from "@/word/word";
import { piecesAt } from "../words/find";
import { Both } from "../words/Said";
import { kindOf, senseFor } from "./found";
import css from "./Dictionary.module.css";

interface LineProps { lemma: Sa; meaning: ReactNode; kind: Bi; to?: string; onClick?: () => void }
/** One word of a list: the word, its meaning, what kind it is. */
export function WordLine({ lemma, meaning, kind, to, onClick }: LineProps) {
  const say = useSay();
  const inside = (
    <>
      <Sanskrit of={lemma} size="form" className={css.lineWord} />
      <span className={css.lineText}><span className={css.lineMeaning}>{meaning}</span><small>{say(kind)}</small></span>
      <Icon name="next" size={20} className={css.lineAfter} />
    </>
  );
  return <li>{to ? <Link href={to} className={css.line} onClick={onClick}>{inside}</Link> : <button type="button" className={css.line} onClick={onClick}>{inside}</button>}</li>;
}
/** `to` gives the address of a word, `onPick` hears that it was chosen; one of them is enough. */
export function HitLine({ hit, query, to, onPick }: { hit: Hit; query: string; to?: string; onPick?: (hit: Hit) => void }) {
  const sense = senseFor(hit, query);
  return <WordLine lemma={hit.entry.lemma} kind={kindOf(hit.entry)} meaning={<Both hi={sense?.hi ?? ""} en={sense?.en ?? ""} />} to={to} onClick={onPick && (() => onPick(hit))} />;
}
export function IsAForm({ hit }: { hit: Hit }) {
  const say = useSay(), form = hit.form!.text.deva, lemma = hit.entry.lemma.deva;
  const [before, between, after] = say({ hi: "{form}, {lemma} का एक रूप है।", en: "{form} is a form of {lemma}." }).split(/\{\w+\}/);
  return <p>{before}<span lang="sa" className="within">{form}</span>{between}<span lang="sa" className="within">{lemma}</span>{after}</p>;
}

/** Nothing was found: the nearest spelling, or the words that were joined into one, as in गच्छतीति. */
export function Nothing({ query, spelling, onTry, onClear, onOpen, small }: { query: string; spelling?: Sa; onTry: (text: string) => void; onClear: () => void; onOpen: (word: WordRef) => void; small?: boolean }) {
  const say = useSay();
  const read = useGet(!spelling && !/\s/.test(query) ? "/words/find" : null, { query: { q: query } });
  const pieces = read.data ? piecesAt(read.data.sentences, 0, Infinity)[0] : undefined;
  const joined = pieces?.length && pieces.every(p => p.meanings.some(m => m.id && m.sure)) ? pieces.map(p => p.text.deva).join(" + ") : undefined;
  const text = spelling ? fill({ hi: "“{q}” नहीं मिला। “{s}” खोजना चाहेंगे?", en: "No results for “{q}”. Try “{s}” instead?" }, { q: query, s: spelling.deva })
    : joined ? fill({ hi: "“{q}” कई शब्दों के जुड़ने से बना हो सकता है: {j}", en: "“{q}” may be several words joined: {j}" }, { q: query, j: joined })
    : fill({ hi: "“{q}” नहीं मिला। दूसरी वर्तनी या हिन्दी अर्थ लिखकर देखें।", en: "No results for “{q}”. Try another spelling, or its meaning in Hindi or English." }, { q: query });
  return (
    <State small={small} icon="search" title={{ hi: "कोई परिणाम नहीं", en: "No matches" }} text={text}>
      {spelling && <Button kind="main" onClick={() => onTry(spelling.deva)}>{say({ hi: "खोजें: ", en: "Search " })}<span lang="sa" className="within">{spelling.deva}</span></Button>}
      {joined && <Button kind="main" icon="split" onClick={() => onOpen({ text: query })}>{say({ hi: "शब्द अलग करके देखें", en: "Show the words" })}</Button>}
      <Button kind="quiet" onClick={onClear}>{say({ hi: "खोज साफ़ करें", en: "Clear search" })}</Button>
    </State>
  );
}
