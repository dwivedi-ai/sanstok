/** Sentences the word stands in: short ones made for learners, then lines of old texts, each with its source. */
import { useState } from "react";
import type { CorpusLine, Entry, Example } from "@/api/shapes";
import { useGet } from "@/api/useGet";
import { Button } from "@/parts/Button";
import { Latin, SanskritWord, wordsOf } from "@/parts/Sanskrit";
import { moveAlong } from "@/parts/roving";
import { Await, State } from "@/parts/States";
import { useSettings } from "@/settings/settings";
import { useSay } from "@/text/language";
import css from "./Examples.module.css";

export function Examples({ entry }: { entry: Entry }) {
  const say = useSay(), [limit, setLimit] = useState(5);
  const lines = useGet("/words/{entry_id}/examples", { path: { entry_id: entry.id }, query: { limit } });
  const composed = entry.senses.flatMap(s => s.examples ?? []);
  return (
    <Await of={lines} small>
      {found => !found.length && !composed.length ? (
        <State small icon="book" title={{ hi: "अभी कोई उदाहरण नहीं", en: "No examples yet" }} />
      ) : (
        <>
          {composed.length > 0 && (
            <section className={css.part}>
              <h3 className="heading">{say({ hi: "सरल वाक्य", en: "Simple sentences" })}</h3>
              {composed.map((e, i) => <Composed key={i} example={e} />)}
            </section>
          )}
          {found.length > 0 && (
            <section className={css.part}>
              <h3 className="heading">{say({ hi: "पुराने ग्रंथों से", en: "From old texts" })}</h3>
              {found.map((line, i) => <Quoted key={i} line={line} />)}
              {found.length >= limit && limit < 20 && <Button kind="quiet" onClick={() => setLimit(20)}>{say({ hi: "और दिखाएँ", en: "Show more" })}</Button>}
            </section>
          )}
        </>
      )}
    </Await>
  );
}
function Composed({ example }: { example: Example }) {
  const say = useSay();
  return (
    <div className={css.example}>
      <Text deva={example.text.deva} iast={example.text.iast} hits={new Set()} />
      {(example.meaning.hi || example.meaning.en) && <p>{say(example.meaning)}</p>}
      <p className={css.source}>{say(example.source ? { hi: `स्रोत: ${example.source.where ?? example.source.id}`, en: `Source: ${example.source.where ?? example.source.id}` } : { hi: "सीखने के लिए बनाया गया वाक्य", en: "A sentence made for learners" })}</p>
    </div>
  );
}
function Quoted({ line }: { line: CorpusLine }) {
  const say = useSay();
  // `hits` are places in the SLP1 text, where each word stands between the same spaces as in Devanagari.
  const hits = new Set((line.hits as [number, number][]).map(([from]) => line.text.slp1.slice(0, from).split(" ").length - 1));
  const source = [line.author ? `${say(line.author)}, ${say(line.work)}` : say(line.work), line.location].filter(Boolean).join(" · ");
  return (
    <div className={css.example}>
      <Text deva={line.text.deva} iast={line.text.iast} hits={hits} />
      <p className={css.source}>{source}</p>
    </div>
  );
}
function Text({ deva, iast, hits }: { deva: string; iast: string; hits: ReadonlySet<number> }) {
  const { settings } = useSettings();
  return (
    <div>
      <p lang="sa" className={css.text} onKeyDown={moveAlong}>
        {wordsOf(deva).map(({ shown, text, at }, i) => (
          <span key={at}>{i > 0 && " "}{text ? <SanskritWord word={{ text, line: deva, at }} alone={i === 0} className={hits.has(i) ? css.hit : ""}>{shown}</SanskritWord> : shown}</span>
        ))}
      </p>
      {settings.latin && <Latin>{iast}</Latin>}
    </div>
  );
}
