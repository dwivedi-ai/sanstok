/** The pages of what helps while writing: figures of speech, faults of style, false friends of Hindi. */
import type { FalseFriend, Fault, Figure } from "@/api/shapes";
import { useGet } from "@/api/useGet";
import { Chip } from "@/parts/Choice";
import { CopyAs } from "@/parts/CopyAs";
import { Notice } from "@/parts/Notice";
import { Line, Sanskrit } from "@/parts/Sanskrit";
import { useSay } from "@/text/language";
import { COLLECTIONS } from "./collections";
import { Detail, Origin, Part, Quoted, SaveLine, Unchecked, UseLine } from "./Detail";
import css from "./Library.module.css";
import { one } from "./Line";

const collection = (key: string) => COLLECTIONS.find(c => c.key === key)!;

export function FigurePage({ id }: { id: string }) {
  const say = useSay();
  return (
    <Detail of={collection("figures")} loaded={one<Figure>(useGet("/library/figures"), f => f.id === id)}>
      {f => (
        <article className={`card ${css.detail}`}>
          <div className={css.top}><Unchecked check={f.check} /><CopyAs text={f.example.text.deva} className={css.end} /></div>
          <Sanskrit of={f.name} size="emphasis" as="h2" className={`${css.big} ${css.strong} ${css.accent}`} />
          <p>{say(f.does)}</p>
          <Part name={{ hi: "कैसे बनता है", en: "How it is made" }}><p>{say(f.how)}</p></Part>
          <Part name={{ hi: "उदाहरण", en: "Example" }}><Quoted example={f.example} /></Part>
          <Notice tone="calm" icon="write" title={{ hi: "आप लिखकर देखें", en: "Try it yourself" }}><p>{say(f.try_it)}</p></Notice>
          <div className={css.buttons}>
            <UseLine text={f.example.text.deva} />
            <SaveLine line={{ place: `/library/figures/${encodeURIComponent(f.id)}`, name: f.name, about: f.does }} />
          </div>
        </article>
      )}
    </Detail>
  );
}
export function FaultPage({ id }: { id: string }) {
  const say = useSay();
  return (
    <Detail of={collection("faults")} loaded={one<Fault>(useGet("/library/faults"), f => f.id === id)}>
      {f => (
        <article className={`card ${css.detail}`}>
          <Unchecked check={f.check} />
          <h2 className={css.question}>{say(f.question)}</h2>
          <Notice tone="check" title={{ hi: "कमज़ोर", en: "Weak" }}><Quoted example={f.weak} /></Notice>
          <p>{say(f.why)}</p>
          {f.better && <Notice tone="good" title={{ hi: "बेहतर", en: "Better" }}><Quoted example={f.better} /></Notice>}
        </article>
      )}
    </Detail>
  );
}
/** A dictionary is quoted by its headword, which comes in the code of the program and not in letters for the eye. */
const shown = (where: string, { word, instead }: FalseFriend) => [word, ...instead].find(w => w.slp1 === where)?.iast ?? where;

/** One word can differ from Hindi twice, in its meaning and in its gender. */
export function FalseFriendPage({ id }: { id: string }) {
  const say = useSay(), loaded = useGet("/library/false-friends");
  const same = loaded.data?.filter(f => f.word.iast === id);
  return (
    <Detail of={collection("false-friends")} loaded={{ ...loaded, data: same && (same.length ? same : null) }}>
      {all => (
        <article className={`card ${css.detail}`}>
          <Line of={all[0]!.word} size="emphasis" className={`${css.big} ${css.strong} ${css.accent}`} />
          {all.map(f => (
            <section key={f.kind} className={css.examples}>
              <p><Chip tone="check">{say(f.kind === "gender" ? { hi: "लिंग अलग है", en: "Different gender" } : { hi: "अर्थ अलग है", en: "Different meaning" })}</Chip></p>
              <dl className={css.pairs}>
                <div><dt className={css.name}>{say({ hi: "हिन्दी में", en: "In Hindi" })}</dt><dd>{say(f.hindi)}</dd></div>
                <div><dt className={css.name}>{say({ hi: "संस्कृत में", en: "In Sanskrit" })}</dt><dd>{say(f.sanskrit)}</dd></div>
              </dl>
              <p>{say(f.say)}</p>
              {f.instead.length > 0 && (
                <Part name={{ hi: "इसकी जगह लिखें", en: "Write instead" }}>
                  {f.instead.map(w => <Line key={w.iast} of={w} size="form" className={css.line} />)}
                </Part>
              )}
              <Origin sources={f.sources.map(s => ({ ...s, where: shown(s.where, f) }))} />
            </section>
          ))}
        </article>
      )}
    </Detail>
  );
}
