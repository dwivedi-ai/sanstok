/** The pages of single lines: sayings with their misquotations, idioms and maxims. */
import type { ReactNode } from "react";
import type { Bi, Example, Idiom, Maxim, Sa, Saying, Source } from "@/api/shapes";
import { useGet, type Loaded } from "@/api/useGet";
import lotus from "@/assets/art/lotus.webp";
import { Chip } from "@/parts/Choice";
import { CopyAs } from "@/parts/CopyAs";
import { Notice } from "@/parts/Notice";
import { Line } from "@/parts/Sanskrit";
import { useSay } from "@/text/language";
import { COLLECTIONS, SAYINGS, type Collection } from "./collections";
import { BookChip, Detail, Part, Proof, Quoted, SaveLine, Unchecked, UseLine } from "./Detail";
import css from "./Library.module.css";

/** One of a list, for what the program gives only in lists. Null when it is not there. */
export function one<T>(loaded: Loaded<T[]>, is: (item: T) => boolean): Loaded<T | null> {
  return { ...loaded, data: loaded.data && (loaded.data.find(is) ?? null) };
}
const collection = (key: string): Collection => COLLECTIONS.find(c => c.key === key)!;

const VERDICTS: Record<NonNullable<Saying["correction"]>["verdict"], Bi> = {
  real: { hi: "असली पंक्ति", en: "Genuine line" },
  misattributed: { hi: "गलत नाम से चलती है", en: "Credited to the wrong source" },
  altered: { hi: "शब्द बदले हुए हैं", en: "The wording was changed" },
  untraced: { hi: "मूल ग्रंथ नहीं मिला", en: "No original found" },
};

export function SayingPage({ id }: { id: string }) {
  const saying = one(useGet("/library/sayings"), s => s.id === id);
  const doubtful = !!saying.data?.correction && saying.data.correction.verdict !== "real";
  return (
    <Detail of={SAYINGS} loaded={saying} title={doubtful ? { hi: "उद्धरण की जाँच", en: "Quotation check" } : { hi: "उक्ति और प्रयोग", en: "Sayings in use" }}>
      {s => (doubtful ? <Misquoted saying={s} /> : <Genuine saying={s} />)}
    </Detail>
  );
}
function Genuine({ saying: s }: { saying: Saying }) {
  const say = useSay();
  return (
    <article className={`card ${css.detail}`}>
      <Top text={s.text} check={s.check} learned={s.readers === "learned"} source={s.source} />
      <Big of={s.text}>
        <Meaning literal={s.literal} meaning={s.meaning} hindi={s.hindi} />
        {s.speaker && <Part name={{ hi: "कौन कहता है?", en: "Who says it?" }}><p>{say(s.speaker)}</p></Part>}
      </Big>
      <hr />
      <Part name={{ hi: "कब कहें?", en: "When to use it" }}><p>{say(s.use)}</p></Part>
      {s.correction && <Notice tone="good" title={VERDICTS.real}><p>{say(s.correction.facts)}</p></Notice>}
      <Keep line={s.text} place={`/library/sayings/${encodeURIComponent(s.id)}`} about={s.meaning} />
      <Proof sources={s.source ? [s.source] : []} note={s.note} />
    </article>
  );
}
/** What people quote, what is wrong with it, and what the old text has: three things kept clearly apart. */
function Misquoted({ saying: s }: { saying: Saying }) {
  const say = useSay(), { verdict, belief, facts, instead } = s.correction!;
  return (
    <article className={`card ${css.detail}`}>
      <div className={css.top}><Chip tone="check">{say(VERDICTS[verdict])}</Chip><Unchecked check={s.check} /></div>
      <Part name={verdict === "misattributed" ? { hi: "प्रचलित उद्धरण", en: "As it is quoted" } : { hi: "प्रचलित पाठ", en: "Popular wording" }}>
        <Line of={s.text} size="emphasis" className={css.big} />
        <p className="muted">{say(s.meaning)}</p>
      </Part>
      <Part name={{ hi: "लोग क्या मानते हैं", en: "What people believe" }}><p>{say(belief)}</p></Part>
      <Notice tone="check" title={{ hi: "जाँच में क्या मिला", en: "What the texts show" }}><p>{say(facts)}</p></Notice>
      {instead && (
        <Part name={{ hi: "मूल पाठ", en: "Original line" }}>
          <div className={css.withLotus}>
            <Line of={instead.text} size="emphasis" className={`${css.big} ${css.strong} ${css.accent}`} />
            <img src={lotus} alt="" className={css.lotus} />
            <p>{say(instead.meaning)}</p>
          </div>
          <CopyAs text={instead.text.deva} />
        </Part>
      )}
      <hr />
      <Part name={{ hi: "लिखते समय", en: "In your writing" }}><p>{say(s.use)}</p></Part>
      {instead && <Keep line={instead.text} place={`/library/sayings/${encodeURIComponent(s.id)}`} about={instead.meaning} />}
      <Proof sources={[instead?.source, s.source].filter(x => !!x)} note={s.note} />
    </article>
  );
}

export function IdiomPage({ id }: { id: string }) {
  const say = useSay();
  return (
    <Detail of={collection("idioms")} loaded={one<Idiom>(useGet("/library/idioms"), i => i.id === id)}>
      {i => (
        <article className={`card ${css.detail}`}>
          <Top text={i.phrase} check={i.check} learned={i.readers === "learned"} />
          <Big of={i.phrase}><Meaning literal={i.literal} meaning={i.meaning} hindi={i.hindi} /></Big>
          {i.present && <Part name={{ hi: "आज की बात में", en: "Said of now" }}><Line of={i.present} size="form" /></Part>}
          <hr />
          <Part name={{ hi: "कब कहें?", en: "When to use it" }}><p>{say(i.use)}</p></Part>
          {i.example && <InUse example={i.example} />}
          <Keep line={i.example?.text ?? i.phrase} place={`/library/idioms/${encodeURIComponent(i.id)}`} name={i.phrase} about={i.meaning} />
          {i.note && <p className="small muted">{say(i.note)}</p>}
        </article>
      )}
    </Detail>
  );
}
export function MaximPage({ id }: { id: string }) {
  const say = useSay();
  return (
    <Detail of={collection("maxims")} loaded={one<Maxim>(useGet("/library/maxims"), m => m.id === id)}>
      {m => (
        <article className={`card ${css.detail}`}>
          <Top text={m.text} check={m.check} learned={m.readers === "learned"} source={m.source} />
          <Big of={m.text}><Meaning literal={m.literal} meaning={m.meaning} hindi={m.hindi} /></Big>
          <hr />
          <Part name={{ hi: "कब कहें?", en: "When to use it" }}><p>{say(m.use)}</p></Part>
          {m.example && <InUse example={m.example} />}
          <Keep line={m.example?.text ?? m.text} place={`/library/maxims/${encodeURIComponent(m.id)}`} name={m.text} about={m.literal} />
          <Proof sources={m.source ? [m.source] : []} note={m.note} />
        </article>
      )}
    </Detail>
  );
}

function Top({ text, check, learned, source }: { text: Sa; check: string; learned: boolean; source?: Source | null }) {
  const say = useSay();
  return (
    <div className={css.top}>
      {source && <BookChip source={source} />}
      <Unchecked check={check} />
      {learned && <Chip tone="calm">{say({ hi: "पढ़े-लिखे पाठकों के लिए", en: "For learned readers" })}</Chip>}
      <CopyAs short text={text.deva} className={css.end} />
    </div>
  );
}
/** The line itself and what it means, with the lotus beside them. */
const Big = ({ of, children }: { of: Sa; children: ReactNode }) => (
  <div className={css.withLotus}>
    <Line of={of} size="emphasis" className={`${css.big} ${css.strong} ${css.accent}`} />
    <img src={lotus} alt="" className={css.lotus} />
    <div className={css.main}>{children}</div>
  </div>
);
function Meaning({ literal, meaning, hindi }: { literal: Bi; meaning: Bi; hindi: string }) {
  const say = useSay();
  return (
    <>
      <Part name={{ hi: "अर्थ", en: "Meaning" }}><p>{say(meaning)}</p></Part>
      {say(literal) !== say(meaning) && <Part name={{ hi: "शब्दशः", en: "Word for word" }}><p>{say(literal)}</p></Part>}
      {hindi && <Part name={{ hi: "हिन्दी में ऐसे कहते हैं", en: "In Hindi one says" }}><p lang="hi">{hindi}</p></Part>}
    </>
  );
}
const InUse = ({ example }: { example: Example }) => <Part name={{ hi: "वाक्य में", en: "In a sentence" }}><Quoted example={example} /></Part>;
const Keep = ({ line, place, name = line, about }: { line: Sa; place: string; name?: Sa; about: Bi }) => (
  <div className={css.buttons}>
    <UseLine text={line.deva} />
    <SaveLine line={{ place, name, about }} />
  </div>
);
