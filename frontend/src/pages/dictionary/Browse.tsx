/** Looking through the dictionary when nothing is typed: by level and by topic, the commonest words first. */
import { useState } from "react";
import type { Topic, WordBrief } from "@/api/shapes";
import { useGet } from "@/api/useGet";
import { Button } from "@/parts/Button";
import { Await, State } from "@/parts/States";
import { fill, useSay } from "@/text/language";
import { levelName } from "../library/levels";
import { Brief } from "../words/Said";
import css from "./Dictionary.module.css";
import { WordLine } from "./Hits";

const PART = 30;
export const placeOf = (id: string, query = "") => `/dictionary/${encodeURIComponent(id)}${query && `?q=${encodeURIComponent(query)}`}`;
/** How far each list was opened, so that coming back from a word finds it as it was. */
const opened = new Map<string, number>();

export function Browse({ level, topic }: { level?: number; topic?: Topic }) {
  const say = useSay(), key = `${level ?? ""} ${topic?.id ?? ""}`;
  const [, again] = useState(0), parts = opened.get(key) ?? 1;
  const more = () => (opened.set(key, parts + 1), again(n => n + 1));
  const title = topic ? topic.title : level ? { hi: "इस स्तर के शब्द", en: "Words of this level" } : { hi: "सबसे काम के शब्द", en: "The most useful words" };
  return (
    <section className="card">
      <h2 className="heading">{say(title)}{topic && level ? ` · ${say(levelName(level))}` : ""}</h2>
      <ul className={css.lines}>
        {Array.from({ length: parts }, (_, i) => <Part key={`${key} ${i}`} level={level} topic={topic?.id} from={i * PART} onMore={i === parts - 1 ? more : undefined} />)}
      </ul>
    </section>
  );
}
function Part({ level, topic, from, onMore }: { level?: number; topic?: string; from: number; onMore?: () => void }) {
  const say = useSay();
  const page = useGet("/dictionary/browse", { query: { level, topic, offset: from, limit: PART } });
  if (!page.data) return <li><Await of={page} small>{() => null}</Await></li>;
  if (!from && !page.data.words.length) return <li><State small icon="search" title={{ hi: "यहाँ अभी कोई शब्द नहीं", en: "No words here yet" }} text={{ hi: "दूसरा स्तर या विषय चुनें।", en: "Choose another level or topic." }} /></li>;
  return (
    <>
      {page.data.words.map(word => <BriefLine key={word.id} word={word} />)}
      {onMore && page.data.more && <li><Button kind="soft" wide after="down" onClick={onMore}>{say(fill({ hi: "और {n} दिखाएँ", en: "Show {n} more" }, { n: PART }))}</Button></li>}
    </>
  );
}
export const BriefLine = ({ word }: { word: WordBrief }) => <WordLine lemma={word.lemma} kind={word.kind} meaning={<Brief word={word} />} to={placeOf(word.id)} />;
