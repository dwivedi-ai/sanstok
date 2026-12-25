/** The same sentence in another tense, for another person, as a question: one press and a look before it is used. */
import { useState } from "react";
import { api } from "@/api/client";
import { Button } from "@/parts/Button";
import { Choice } from "@/parts/Choice";
import { Panel } from "@/parts/Panel";
import { RichText } from "@/parts/RichText";
import { Sanskrit } from "@/parts/Sanskrit";
import { Await } from "@/parts/States";
import { fill, useSay } from "@/text/language";
import { useAsk } from "../useAsk";
import { CopyIcon } from "./CopyIcon";
import css from "./panels.module.css";
import { NAMES, NoSentence, SentenceLine, type PanelProps } from "./shared";

export function Change({ desk }: PanelProps) {
  const say = useSay(), { sentence } = desk, [id, setId] = useState<string | null>(null);
  const changes = useAsk(sentence && `change·${sentence.text}`, signal => api.post("/compose/changes", { body: { sentence: sentence!.text }, signal }));
  const chosen = changes.data?.find(c => c.id === id);
  const apply = () => sentence && chosen && desk.edit(sentence.from, sentence.text, [{ start: 0, end: [...sentence.text].length, text: chosen.result.deva }], fill({ hi: "वाक्य बदल गया: {name}", en: "Sentence changed: {name}" }, { name: say(chosen.title) }));
  return (
    <Panel title={NAMES.change.name} icon="swap" look="word" onClose={desk.close} over={desk.over} actions={chosen && <CopyIcon text={chosen.result.deva} />}
      footer={chosen && <Button kind="main" icon="check" onClick={apply}>{say({ hi: "बदलाव लगाएँ", en: "Apply change" })}</Button>}>
      {!sentence ? <NoSentence desk={desk} /> : (
        <>
          <SentenceLine desk={desk} sentence={sentence} />
          <Await of={changes} small>
            {all => all.length ? (
              <>
                <div className={css.changes}><Choice look="chips" label={say(NAMES.change.name)} value={chosen?.id ?? null} onChange={setId} options={all.map(c => ({ value: c.id, label: say(c.title) }))} /></div>
                <div aria-live="polite" className={css.preview}>
                  {chosen ? (
                    <>
                      <h3 className="small muted">{say({ hi: "नया वाक्य", en: "Preview" })}</h3>
                      <Sanskrit of={chosen.result} size="emphasis" as="p" className={css.result} />
                      {chosen.changed.map((c, i) => <RichText key={i} text={c[2]!} />)}
                    </>
                  ) : <p className={css.lead}>{say({ hi: "किसी विकल्प को चुनें।", en: "Choose what to change." })}</p>}
                </div>
              </>
            ) : <p className={css.lead}>{say({ hi: "यह वाक्य एक क्लिक से नहीं बदला जा सकता।", en: "This sentence cannot be changed with one click." })}</p>}
          </Await>
        </>
      )}
    </Panel>
  );
}
