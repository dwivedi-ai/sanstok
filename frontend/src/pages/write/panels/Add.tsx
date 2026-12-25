/** "What can I add?": the places of the sentence as questions, and for the empty ones words in their exact form. */
import { api } from "@/api/client";
import type { Advice, Slot, Suggestion } from "@/api/shapes";
import { Icon } from "@/parts/Icon";
import { Panel } from "@/parts/Panel";
import { Latin } from "@/parts/Sanskrit";
import { Await } from "@/parts/States";
import { useSettings } from "@/settings/settings";
import { fill, useSay } from "@/text/language";
import { points } from "@/text/points";
import { sentencesOf } from "../text";
import { useAsk } from "../useAsk";
import css from "./panels.module.css";
import { readingOf, useWords } from "./SentenceWords";
import { NAMES, NoSentence, SentenceLine, type PanelProps } from "./shared";

/** Each suggestion with the place it answers. The program names the question in its reason. */
export function answersOf({ slots, suggestions }: Advice): { slot: Slot | null; suggestion: Suggestion }[] {
  const asks = (s: Slot, { why, features }: Suggestion) => why.hi.includes(s.question.hi) && (!features.case || !s.cases.length || s.cases.includes(features.case));
  const open = slots.filter(s => (s.filled_by ?? null) === null);
  return suggestions.map(suggestion => ({ suggestion, slot: open.find(s => asks(s, suggestion)) ?? (suggestion.features.pos === "v" ? open.find(s => s.role === "verb") : undefined) ?? null }));
}

export function Add({ desk, before }: PanelProps & { before: string }) {
  const say = useSay(), { settings } = useSettings(), { sentence } = desk;
  // The sentence before this one matters: some words link the two.
  const last = sentencesOf(before).pop(), context = sentence && `${last ? `${before.slice(last.from)}` : ""}${sentence.text}`, from = context ? sentence.from + sentence.text.length - context.length : 0;
  const advice = useAsk<Advice>(context && `add·${sentence.text.length}·${context}`, signal => api.post("/compose/advice", { body: { text: context!, cursor: points(context!).fromJs(context!.length) }, signal }));
  const words = useWords(sentence?.text ?? null), all = sentence && words.data ? readingOf(sentence.text, words.data) : [];
  return (
    <Panel title={NAMES.add.name} icon="plus" onClose={desk.close} over={desk.over}>
      {!sentence ? <NoSentence desk={desk} /> : (
        <>
          <SentenceLine desk={desk} sentence={sentence} />
          <Await of={advice} small>
            {found => {
              const answers = answersOf(found), filled = found.slots.flatMap(s => { const w = all[s.filled_by ?? -1]; return w ? [{ question: s.question, surface: w.surface }] : []; }), waiting = found.slots.filter(s => s.required && (s.filled_by ?? null) === null && !answers.some(a => a.slot === s));
              return (
                <>
                  <p className={css.lead}>{say(answers.length ? { hi: "सही रूप जोड़ने के लिए उसे चुनें।", en: "Select a form to insert it." } : { hi: "इस वाक्य में जोड़ने के लिए अभी कोई सुझाव नहीं है।", en: "There is nothing to suggest for this sentence." })}</p>
                  <ul className={css.slots}>
                    {filled.map((s, i) => (
                      <li key={`f${i}`} className={`${css.slot} ${css.filled}`}>
                        <span className={css.question}>{say(s.question)}</span>
                        <span lang="sa" className={css.answer}>{s.surface}</span>
                        <Icon name="done" size={20} />
                      </li>
                    ))}
                    {waiting.map((s, i) => <li key={`w${i}`} className={css.slot}><span className={css.question}>{say(s.question)}</span><span className={css.answer}>–</span></li>)}
                    {answers.map(({ slot, suggestion: s }) => (
                      <li key={s.result}>
                        <button type="button" className={css.slot} onClick={() => desk.edit(from, context!, s.edits, fill({ hi: "“{word}” वाक्य में जुड़ गया", en: "“{word}” is now in the sentence" }, { word: s.text.deva }))}>
                          <span className={css.question}>{say(slot?.question ?? { hi: "और", en: "Also" })}</span>
                          <span className={css.answer}><span lang="sa">{s.text.deva}</span>{settings.latin && <Latin>{s.text.iast}</Latin>}</span>
                          <Icon name="plus" size={20} />
                          <span className={css.reasonLine}>{say(s.why)}</span>
                        </button>
                      </li>
                    ))}
                  </ul>
                </>
              );
            }}
          </Await>
        </>
      )}
    </Panel>
  );
}
