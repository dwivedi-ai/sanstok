import { useId, useState } from "react";
import type { Hit } from "@/api/shapes";
import { Panel } from "@/parts/Panel";
import { Sanskrit } from "@/parts/Sanskrit";
import { Search } from "@/parts/Search";
import { Loading, Trouble } from "@/parts/States";
import { useSay } from "@/text/language";
import type { WordRef } from "@/word/word";
import { Both, PanelRow } from "../words/Said";
import css from "./Dictionary.module.css";
import { formHit, senseFor } from "./found";
import { HitLine, IsAForm, Nothing } from "./Hits";
import { useRecent } from "./recent";
import { useFound } from "./useFound";

export interface SideDictionaryProps {
  onClose: () => void;
  onBack?: () => void;
  /** A word was picked: the page opens its details. */
  onPick: (word: WordRef) => void;
}
/** The form that was typed is the one the details open with. */
const wordOf = ({ entry, form }: Hit): WordRef => (form ? { id: entry.id, text: form.text.deva, features: form.features } : { id: entry.id, text: entry.lemma.deva });

/** The dictionary in the panel beside a text. */
export default function SideDictionary({ onClose, onBack, onPick }: SideDictionaryProps) {
  const say = useSay(), hint = useId(), [text, setText] = useState("");
  const { query, found, old, problem, retry } = useFound(text), first = found?.hits[0];
  const form = found && formHit(found.hits), sense = first && senseFor(first, query);
  return (
    <Panel title={{ hi: "शब्दकोश", en: "Dictionary" }} icon="dictionary" onClose={onClose} onBack={onBack}>
      <div className={css.side}>
        <Search label={{ hi: "शब्द खोजें", en: "Find a word" }} value={text} onType={setText} hint={hint} autoFocus className={css.sa} />
        <p id={hint} className={css.hint}>{say(HINT)}</p>
        {problem ? <Trouble problem={problem} onRetry={retry} small /> : !text.trim() ? <Looked onPick={onPick} /> : !found ? <Loading /> : !first ? (
          !old && <Nothing small query={query} spelling={found.spelling} onTry={setText} onOpen={onPick} onClear={() => setText("")} />
        ) : (
          <div aria-busy={old} className={css.side}>
            {form && <div className={css.sideForm}><IsAForm hit={form} /></div>}
            <button type="button" className={css.sideFirst} onClick={() => onPick(wordOf(first))}>
              <Sanskrit of={first.entry.lemma} size="title" />
              <span className={css.sideMeaning}><Both hi={sense?.hi ?? ""} en={sense?.en ?? ""} /></span>
            </button>
            <div>
              <PanelRow icon="book" onClick={() => onPick(wordOf(first))}>{say({ hi: "शब्द परिचय", en: "Word details" })}</PanelRow>
              <PanelRow icon="layers" onClick={() => onPick({ ...wordOf(first), show: "forms" })}>{say({ hi: "सभी रूप", en: "All forms" })}</PanelRow>
              <PanelRow icon="write" onClick={() => onPick({ ...wordOf(first), show: "examples" })}>{say({ hi: "उदाहरण", en: "Examples" })}</PanelRow>
              <PanelRow icon="dictionary" to={`/dictionary/${encodeURIComponent(first.entry.id)}?q=${encodeURIComponent(query)}`}>{say({ hi: "पूरा शब्द देखें", en: "Open full entry" })}</PanelRow>
            </div>
            {found.hits.length > 1 && (
              <section className={css.sideMore} aria-label={say({ hi: "और शब्द", en: "More words" })}>
                <h3 className="heading">{say({ hi: "और शब्द", en: "More words" })}</h3>
                <ul className={css.lines}>{found.hits.slice(1, 12).map(hit => <HitLine key={hit.entry.id} hit={hit} query={query} onPick={h => onPick(wordOf(h))} />)}</ul>
              </section>
            )}
          </div>
        )}
      </div>
    </Panel>
  );
}
/** Until something is typed, the words that were looked up last. */
function Looked({ onPick }: Pick<SideDictionaryProps, "onPick">) {
  const say = useSay(), recent = useRecent();
  return recent.length > 0 && (
    <section className={css.sideMore}>
      <h3 className="heading">{say({ hi: "हाल की खोजें", en: "Recent searches" })}</h3>
      <div>{recent.map(r => <PanelRow key={r.id} icon="review" more={<Both {...r.meaning} />} onClick={() => onPick({ id: r.id, text: r.lemma.deva })}><span lang="sa" className={css.rowWord}>{r.lemma.deva}</span></PanelRow>)}</div>
    </section>
  );
}
export const HINT = { hi: "संस्कृत, हिन्दी या English · किसी भी लिपि या रूप में", en: "Sanskrit, Hindi or English · Any script or form" };
