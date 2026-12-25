/** The sentence word by word, and the choice between its readings where it can be understood in more than one way. */
import { useState } from "react";
import { api } from "@/api/client";
import type { LineWord } from "@/api/shapes";
import { Button } from "@/parts/Button";
import { CopyIcon } from "./CopyIcon";
import { Icon } from "@/parts/Icon";
import { Panel } from "@/parts/Panel";
import { Sanskrit, SanskritWord } from "@/parts/Sanskrit";
import { Await } from "@/parts/States";
import { useSettings } from "@/settings/settings";
import { fill, useSay } from "@/text/language";
import { useAsk } from "../useAsk";
import css from "./panels.module.css";
import { Rules } from "./Rules";
import { NAMES, NoSentence, SentenceLine, type PanelProps } from "./shared";

/** The reading picked for a sentence, for as long as the program is open. */
const picked = new Map<string, number>();
interface Read { readings: LineWord[][]; certain: boolean }
export const useWords = (sentence: string | null) => useAsk<Read>(sentence && `words·${sentence}`, async signal => {
  const { sentences } = await api.post("/read/words", { body: { text: sentence! }, signal }), [first, ...rest] = sentences;
  // What the program takes for several sentences is still one here.
  const others = rest.flatMap(s => s.readings[0]?.words ?? []);
  return { readings: (first?.readings ?? []).map(r => [...r.words, ...others]), certain: sentences.every(s => s.certain) };
});
export const readingOf = (sentence: string, { readings }: Read): LineWord[] => readings[picked.get(sentence) ?? 0] ?? readings[0] ?? [];
const partsOf = (w: LineWord) => (w.members.length > 1 ? w.members.map(m => m.deva).join(" + ") : w.surface);

export function SentenceWords({ desk }: PanelProps) {
  const say = useSay(), { settings } = useSettings(), { sentence } = desk, words = useWords(sentence?.text ?? null);
  return (
    <Panel title={NAMES.words.name} icon="split" look="word" onClose={desk.close} over={desk.over} actions={sentence && <CopyIcon text={sentence.text} />}>
      {!sentence ? <NoSentence desk={desk} /> : (
        <Await of={words} small>
          {read => {
            const all = readingOf(sentence.text, read), at = read.readings.indexOf(all) + 1;
            return (
              <>
                {read.readings.length > 1 && <Button kind="soft" wide after="next" className={css.reading} onClick={() => desk.go("readings")}>{say(fill({ hi: "अर्थ {n} / {all}", en: "Reading {n} / {all}" }, { n: at, all: read.readings.length }))}</Button>}
                <ul className={css.wordList}>{all.map(w => <Word key={w.index} word={w} sentence={sentence.text} desk={desk} />)}</ul>
                {settings.language === "hi" && all.some(w => w.word?.hindi_missing) && <p className={css.lead}>{say({ hi: "कुछ शब्दों का हिन्दी अर्थ अभी नहीं है; वहाँ अंग्रेज़ी अर्थ है।", en: "" })}</p>}
              </>
            );
          }}
        </Await>
      )}
    </Panel>
  );
}
function Word({ word: w, sentence, desk }: { word: LineWord; sentence: string } & PanelProps) {
  const say = useSay(), more = w.joined_by.length + w.others.length > 0, [shown, setShown] = useState(false);
  return (
    <li className={css.word}>
      <SanskritWord word={{ text: w.surface, line: sentence, at: w.start, id: w.word?.id }} onOpen={desk.open} className={css.surface}>{partsOf(w)}</SanskritWord>
      <span className={css.form}>{w.form ? say(w.form) : say({ hi: "अज्ञात शब्द", en: "Unknown word" })}</span>
      <span className={css.base}>{w.base && <><span className="muted">{say({ hi: "मूल", en: "Base" })}</span> <Sanskrit of={w.base} latin="beside" /></>}</span>
      <span className={css.meaning}>{w.word && say(w.word.meaning)}</span>
      {w.members.length > 1 && <span className={css.wide}>{say(fill({ hi: "“{word}” के {n} हिस्से हैं।", en: "“{word}” has {n} parts." }, { word: w.surface, n: w.members.length }))}</span>}
      {!w.sure && w.word && <span className={css.wide}>{say({ hi: "यह अनुमान है।", en: "This is a guess." })}</span>}
      {more && (
        <details className={css.wide} onToggle={e => setShown(e.currentTarget.open)}>
          <summary><Icon name="down" size={16} />{say({ hi: "और जानें", en: "More" })}</summary>
          {shown && w.joined_by.length > 0 && <div className={css.rules}><h4>{say({ hi: "जुड़ने का नियम", en: "How it was joined" })}</h4><Rules ids={w.joined_by.map(r => r.id)} /></div>}
          {w.others.length > 0 && <p>{say({ hi: "यह रूप ऐसे भी समझा जा सकता है:", en: "The form can also be:" })}</p>}
          <ul>{w.others.map((o, i) => <li key={i}><Sanskrit of={o.lemma} latin="beside" />{o.word && ` ${say(o.word.meaning)}`}<span className="muted"> · {say(o.form)}</span></li>)}</ul>
        </details>
      )}
    </li>
  );
}

const TWO = { hi: "यह वाक्य दो तरह से समझा जा सकता है।", en: "This sentence can be read in two ways." };
const MANY = { hi: "यह वाक्य {n} तरह से समझा जा सकता है।", en: "This sentence can be read in {n} ways." };
export function Readings({ desk }: PanelProps) {
  const say = useSay(), { settings } = useSettings(), { sentence } = desk, words = useWords(sentence?.text ?? null);
  const [chosen, setChosen] = useState<{ sentence: string; at: number } | null>(null);
  const at = sentence ? (chosen?.sentence === sentence.text ? chosen.at : (picked.get(sentence.text) ?? 0)) : 0;
  const use = () => {
    if (sentence) picked.set(sentence.text, at);
    desk.go("words");
  };
  const several = (words.data?.readings.length ?? 0) > 1;
  return (
    <Panel title={NAMES.readings.name} icon="split" onClose={desk.close} over={desk.over} footer={several && <Button kind="main" icon="check" onClick={use}>{say({ hi: "इसी अर्थ का प्रयोग करें", en: "Use this reading" })}</Button>}>
      {!sentence ? <NoSentence desk={desk} /> : (
        <>
          <SentenceLine desk={desk} sentence={sentence} />
          <Await of={words} small>
            {({ readings }) => (
              <>
                <p className={css.lead}>{say(!several ? { hi: "यह वाक्य एक ही तरह से समझा गया।", en: "This sentence has only one reading." } : readings.length === 2 ? TWO : fill(MANY, { n: readings.length }))}</p>
                {several && (
                  <div role="radiogroup" aria-label={say(NAMES.readings.name)} className={css.readings}>
                    {readings.map((r, i) => (
                      <label key={i} className={css.choice}>
                        <input type="radio" name="reading" checked={i === at} onChange={() => setChosen({ sentence: sentence.text, at: i })} />
                        <span className={css.differences}>{differing(r, readings).map(w => (
                          <span key={w.index}><b>{w.word ? say(w.word.meaning) : say({ hi: "अज्ञात शब्द", en: "Unknown word" })}</b><span><span lang="sa">{partsOf(w)}</span>{settings.latin && ` ${w.text.iast}`}{w.form && ` · ${say(w.form)}`}</span></span>
                        ))}</span>
                        <Icon name={i === at ? "done" : "next"} size={20} />
                      </label>
                    ))}
                  </div>
                )}
              </>
            )}
          </Await>
        </>
      )}
    </Panel>
  );
}
/** The words that make one reading different from the others. */
function differing(reading: LineWord[], all: LineWord[][]): LineWord[] {
  const key = (w: LineWord | undefined) => w && `${w.start}·${w.word?.id}·${w.form?.en}·${w.text.slp1}`;
  const out = reading.filter(w => all.some(r => r !== reading && !r.some(o => key(o) === key(w))));
  return out.length ? out : reading;
}
