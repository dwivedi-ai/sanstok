import { useMemo, useState } from "react";
import { Link } from "wouter";
import type { Pattern } from "@/api/shapes";
import { useGet } from "@/api/useGet";
import { Chip } from "@/parts/Choice";
import { RichText } from "@/parts/RichText";
import { Sanskrit } from "@/parts/Sanskrit";
import { SanskritField } from "@/parts/SanskritField";
import { fill, useSay } from "@/text/language";
import { PATTERNS } from "./collections";
import { CopyLine, Detail, Part, Quoted, SaveLine, Unchecked, UseLine } from "./Detail";
import { filled, partsOf } from "./frame";
import css from "./Library.module.css";
import { levelName } from "./levels";
import { one } from "./Line";

export function PatternPage({ id }: { id: string }) {
  return (
    <Detail of={PATTERNS} title={{ hi: "वाक्य का ढाँचा", en: "Sentence pattern" }} loaded={one<Pattern>(useGet("/library/patterns"), p => p.id === id)}>
      {pattern => <Card key={pattern.id} pattern={pattern} />}
    </Detail>
  );
}
function Card({ pattern: p }: { pattern: Pattern }) {
  const say = useSay();
  return (
    <article className={`card ${css.detail}`}>
      <div className={css.head}>
        <h2 className={css.question}>{say(p.title)}</h2>
        <SaveLine small line={{ place: `/library/patterns/${encodeURIComponent(p.id)}`, name: p.title, about: PATTERNS.name }} />
        <CopyLine text={p.example.text.deva} />
      </div>
      <div className={css.top}><Chip>{say(levelName(p.level))}</Chip><Unchecked check={p.check} /></div>
      <div>
        <Sanskrit of={p.frame} size="emphasis" as="p" className={`${css.big} ${css.strong} ${css.accent}`} />
      </div>
      <RichText text={p.how} />
      <Part name={{ hi: "कहाँ काम आता है", en: "Where it helps" }}><p>{say(p.use)}</p></Part>
      <Part name={{ hi: "उदाहरण", en: "Example" }}>
        <Quoted example={p.example} />
        {p.passage && <p><Link href={`/library/passages/${encodeURIComponent(p.passage)}`} className={css.link}>{say({ hi: "यह वाक्य जिस अंश का है, उसे पढ़ें", en: "Read the passage this is from" })}</Link></p>}
      </Part>
      <hr />
      <Make pattern={p} />
    </article>
  );
}
/** The person's own sentence on the same frame. */
function Make({ pattern: p }: { pattern: Pattern }) {
  const say = useSay(), parts = useMemo(() => partsOf(p.frame.deva), [p.frame.deva]);
  const [values, setValues] = useState<string[]>([]);
  const gaps = parts.filter(x => typeof x !== "string").length;
  const result = filled(parts, values), done = !result.includes("…");
  const type = (at: number, text: string) => setValues(old => Array.from({ length: gaps }, (_, i) => (i === at ? text : (old[i] ?? ""))));
  let n = 0;
  return (
    <section className={css.main}>
      <div>
        <h2 className="heading">{say({ hi: "अपना वाक्य बनाएँ", en: "Make your own sentence" })}</h2>
        <p className="muted">{say(p.try_it)}</p>
      </div>
      <div className={css.gaps}>
        {parts.map((part, i) => {
          if (typeof part === "string") return <span key={i} lang="sa" className={css.fixed}>{part}</span>;
          const at = n++, label = fill({ hi: "जगह {n}", en: "Place {n}" }, { n: at + 1 }), edge = part.ending || part.start;
          return (
            <div key={i} className={css.gap}>
              <SanskritField label={edge ? `${say(label)} · ${part.start}…${part.ending}` : say(label)} value={values[at] ?? ""} onType={text => type(at, text)} />
            </div>
          );
        })}
      </div>
      <div className={css.result}>
        <p lang="sa" className={css.made} role="status">{result}</p>
        {done && <CopyLine text={result} />}
      </div>
      {done && <p className="small muted">{say({ hi: "शब्द अभी अलग-अलग रखे हैं और वाक्य जाँचा नहीं गया है। लिखने की मेज़ पर इसे जाँच लें।", en: "The words stand side by side and the sentence is not checked yet. Check it at the writing desk." })}</p>}
      <UseLine text={result} disabled={!done} wide />
    </section>
  );
}
