/** A sentence from its meaning: the verb first, then its questions one by one. */
import { useEffect, useId, useRef, useState } from "react";
import { api } from "@/api/client";
import type { Bi, Entry, Frame, SentenceSpec } from "@/api/shapes";
import { useGet } from "@/api/useGet";
import { Button } from "@/parts/Button";
import { Choice, Toggle } from "@/parts/Choice";
import { Icon } from "@/parts/Icon";
import { Panel } from "@/parts/Panel";
import { RichText } from "@/parts/RichText";
import { Sanskrit } from "@/parts/Sanskrit";
import { Loading, Trouble } from "@/parts/States";
import { useLanguage, useSay } from "@/text/language";
import { useAsk } from "../useAsk";
import { CopyIcon } from "./CopyIcon";
import css from "./panels.module.css";
import { NAMES, type PanelProps } from "./shared";
import { ADVERBS, DOERS, THINGS, VERBS, type Known } from "./starters";

type Tense = "lat" | "lan" | "lrt" | "lot" | "vidhilin";
type Number = "1" | "2" | "3";
const TENSES: Record<Tense, Bi> = {
  lat: { hi: "वर्तमान", en: "Present" }, lan: { hi: "भूतकाल", en: "Past" }, lrt: { hi: "भविष्य", en: "Future" },
  lot: { hi: "आज्ञा या प्रार्थना", en: "Command or request" }, vidhilin: { hi: "करना चाहिए", en: "Should" },
};
const NUMBERS: Record<Number, Bi> = { 1: { hi: "एक", en: "One" }, 2: { hi: "दो", en: "Two" }, 3: { hi: "कई", en: "Many" } };
const NAMING = ["n", "name", "pron"];
/** The questions of a verb that follow the rule; what is only found here and there in books is left out. */
const asked = (frames: readonly Frame[]) => frames.filter((f, i) => f.status === "rule" && (f.voice ?? "active") === "active" && frames.findIndex(o => o.question.en === f.question.en && o.role === f.role) === i);
const keyOf = (f: Frame) => `${f.role}·${f.question.en}`;
interface Filled { word: Known; number: Number }

export function Build({ desk }: PanelProps) {
  const say = useSay();
  const [verb, setVerb] = useState<Known | null>(null), [parts, setParts] = useState<Record<string, Filled>>({}), [adverb, setAdverb] = useState<Known | null>(null);
  const [tense, setTense] = useState<Tense>("lat"), [negative, setNegative] = useState(false), [question, setQuestion] = useState(false), [passive, setPassive] = useState(false);
  const [open, setOpen] = useState<string | null>("verb");
  const frames = useGet(verb && "/words/{entry_id}/frames", { path: { entry_id: verb?.id } }), rows = asked(frames.data ?? []);
  const spec: SentenceSpec | null = verb && frames.data ? {
    verb: verb.id, lakara: tense, voice: passive ? "passive" : "active", person: 3, negative, question, adverbs: adverb ? [adverb.id] : [],
    parts: rows.flatMap(f => { const p = parts[keyOf(f)]; return p ? [{ role: f.role, entry_id: p.word.id, number: Number(p.number) as 1 | 2 | 3, adjectives: [], case: f.cases.length === 1 && !passive ? f.cases[0] : null }] : []; }),
  } : null;
  const built = useAsk(spec && `build·${JSON.stringify(spec)}`, signal => api.post("/compose/build", { body: { spec: spec! }, signal }));
  const row = (key: string) => ({ open: open === key, onOpen: (on: boolean) => setOpen(on ? key : null) });
  const sentence = built.data && `${built.data.text.deva}${question ? "?" : "।"}`;
  return (
    <Panel title={NAMES.build.name} icon="layers" look="word" onClose={desk.close} over={desk.over} actions={sentence && <CopyIcon text={sentence} />}
      footer={sentence && <Button kind="main" icon="plus" onClick={() => desk.add(sentence)}>{say({ hi: "पाठ में डालें", en: "Insert in text" })}</Button>}>
      <div className={css.build}>
        <Pick label={{ hi: "क्रिया", en: "Verb" }} value={verb} from={VERBS} kinds={["v"]} {...row("verb")} onPick={v => (setVerb(v), setOpen(null))} />
        {frames.problem && <Trouble problem={frames.problem} onRetry={frames.reload} small />}
        {rows.map(f => {
          const key = keyOf(f), now = parts[key];
          return (
            <Pick key={key} label={f.question} note={f.note} value={now?.word ?? null} number={now?.number} from={f.role === "agent" ? DOERS : THINGS} kinds={NAMING} {...row(key)}
              onPick={word => (setParts({ ...parts, [key]: { word, number: now?.number ?? "1" } }), setOpen(null))}
              onNumber={number => now && setParts({ ...parts, [key]: { ...now, number } })}
              onClear={() => setParts(Object.fromEntries(Object.entries(parts).filter(([k]) => k !== key)))} />
          );
        })}
        {verb && (
          <>
            <Pick label={{ hi: "कब, कैसे?", en: "When, how?" }} value={adverb} from={ADVERBS} kinds={["ind"]} {...row("adverb")} onPick={a => (setAdverb(a), setOpen(null))} onClear={() => setAdverb(null)} />
            <Choice look="chips" label={say({ hi: "समय", en: "Time" })} value={tense} onChange={setTense} options={(Object.keys(TENSES) as Tense[]).map(t => ({ value: t, label: say(TENSES[t]) }))} />
            <div className={css.switches}>
              <Toggle on={negative} onChange={setNegative}>{say({ hi: "नहीं (नकार)", en: "Not (negative)" })}</Toggle>
              <Toggle on={question} onChange={setQuestion}>{say({ hi: "प्रश्न", en: "Question" })}</Toggle>
              <Toggle on={passive} onChange={setPassive}>{say({ hi: "किसी के द्वारा (कर्मवाच्य)", en: "Done by someone (passive)" })}</Toggle>
            </div>
          </>
        )}
      </div>
      <div aria-live="polite" className={css.preview}>
        {!verb ? <p className={css.lead}>{say({ hi: "क्रिया से शुरू करें: क्या हो रहा है? फिर बताएँ कि कौन, क्या और कब।", en: "Start with the verb: what happens? Then say who, what and when." })}</p>
          : built.problem ? <p className={css.lead}>{say(built.problem.say)}</p>
          : !built.data ? <Loading lines={2} />
          : <><Sanskrit of={built.data.text} size="emphasis" as="p" className={css.result} />{built.data.why.map((w, i) => <RichText key={i} text={w} />)}</>}
      </div>
    </Panel>
  );
}

interface PickProps {
  label: Bi;
  note?: Bi | null;
  value: Known | null;
  /** Shown until something is searched for. */
  from: readonly Known[];
  /** The kinds of words that fit here. */
  kinds: readonly string[];
  open: boolean;
  onOpen: (open: boolean) => void;
  onPick: (word: Known) => void;
  onClear?: () => void;
  number?: Number;
  onNumber?: (number: Number) => void;
}
const meant = ({ senses: [sense] }: Entry): Bi => ({ hi: sense?.hi ?? sense?.en ?? "", en: sense?.en ?? "" });
/** A place in the sentence. Opened, it searches the dictionary in Hindi, English or Sanskrit. */
function Pick({ label, note, value, from, kinds, open, onOpen, onPick, onClear, number, onNumber }: PickProps) {
  const say = useSay(), lang = useLanguage(), id = useId(), field = useRef<HTMLInputElement>(null);
  const [typed, setTyped] = useState(""), [asked, setAsked] = useState("");
  useEffect(() => {
    const timer = window.setTimeout(() => setAsked(typed.trim()), 200);
    return () => clearTimeout(timer);
  }, [typed]);
  useEffect(() => (open ? field.current?.focus({ preventScroll: true }) : setTyped("")), [open]);
  const found = useGet(open && asked ? "/dictionary/search" : null, { query: { q: asked, limit: 30, lang } });
  const words = asked ? found.data?.hits.filter(h => kinds.includes(h.entry.pos)).slice(0, 12).map(h => ({ id: h.entry.id, deva: h.entry.lemma.deva, meaning: meant(h.entry) })) : from;
  return (
    <div className={css.pick}>
      <button type="button" className={css.pickHead} aria-expanded={open} aria-controls={id} onClick={() => onOpen(!open)}>
        <span className={css.question}>{say(label)}</span>
        <span className={css.value}>{value ? <><b lang="sa">{value.deva}</b> · {say(value.meaning)}</> : <span className="muted">{say({ hi: "चुनें", en: "Choose" })}</span>}</span>
        <Icon name="down" size={18} />
      </button>
      {value && number && onNumber && !open && <Choice look="bar" label={say({ hi: "कितने?", en: "How many?" })} value={number} onChange={onNumber} options={(["1", "2", "3"] as const).map(n => ({ value: n, label: say(NUMBERS[n]) }))} />}
      {open && (
        <div id={id} className={css.pickBody} onKeyDown={e => e.key === "Escape" && (e.preventDefault(), onOpen(false))}>
          <input ref={field} type="search" className={css.search} value={typed} maxLength={100} onChange={e => setTyped(e.target.value)} placeholder={say({ hi: "हिन्दी, English या संस्कृत में खोजें", en: "Search in Hindi, English or Sanskrit" })} aria-label={say({ hi: "शब्द खोजें", en: "Search for a word" })} />
          {note && <p className={css.lead}>{say(note)}</p>}
          {found.problem && <Trouble problem={found.problem} onRetry={found.reload} small />}
          {words?.length === 0 && <p className={css.lead}>{say({ hi: "यहाँ बैठने वाला कोई शब्द नहीं मिला।", en: "No word was found that fits here." })}</p>}
          <ul className={css.hits}>
            {words?.map(w => <li key={w.id}><button type="button" aria-pressed={w.id === value?.id} onClick={() => onPick(w)}><b lang="sa">{w.deva}</b><span>{say(w.meaning)}</span></button></li>)}
            {value && onClear && <li><button type="button" className={css.leave} onClick={() => (onClear(), onOpen(false))}>{say({ hi: "यह हटाएँ", en: "Take this out" })}</button></li>}
          </ul>
        </div>
      )}
    </div>
  );
}
