/** One mark: its hints one after another, then the reason with its rules, then the ways to change the text. */
import { useEffect, useRef, useState } from "react";
import { api } from "@/api/client";
import type { Bi, Diagnostic, Fix } from "@/api/shapes";
import { forget } from "@/api/useGet";
import { Button } from "@/parts/Button";
import { Icon } from "@/parts/Icon";
import { Panel } from "@/parts/Panel";
import { RichText } from "@/parts/RichText";
import { Latin, Sanskrit } from "@/parts/Sanskrit";
import { useHints, useSettings } from "@/settings/settings";
import { iast } from "@/text/iast";
import { fill, useSay } from "@/text/language";
import { changesOf, type Change, type Mark } from "../marks";
import css from "./panels.module.css";
import { LEVELS, spokenOf } from "./Results";
import { Rules } from "./Rules";
import type { PanelProps } from "./shared";

interface MarkPanelProps extends PanelProps {
  mark: Mark;
  marks: readonly Mark[];
  text: string;
  onFix: (changes: Change[], fix: Fix) => void;
  onLeave: (mark: Mark) => void;
}
const RULE: Bi = { hi: "नियम समझें", en: "Explain the rule" }, WHY: Bi = { hi: "कारण देखें", en: "See why" };
// Each mark the person looks into comes back as practice, once.
const told = new Set<string>();
function tellMistake({ id, level, sentence, found }: Mark) {
  if (level === "unknown" || told.has(id) || !sentence || sentence.length > 2000) return;
  told.add(id);
  api.post("/mistakes", { body: { diagnostic: found, sentence } }).then(() => forget("/home", "/progress"), () => void told.delete(id));
}

export function MarkPanel({ desk, mark, marks, text, onFix, onLeave }: MarkPanelProps) {
  const say = useSay(), { settings } = useSettings();
  const { found, level } = mark, hints = found.hints.slice(0, useHints());
  // How far the person has gone: so many hints, then the reason, then the ways to change it, if there are any.
  const [seen, setSeen] = useState(hints.length ? 1 : 0), [reason, setReason] = useState(!hints.length), [shown, setAnswer] = useState(!hints.length);
  const answer = shown || (reason && !found.fixes.length);
  useEffect(() => tellMistake(mark), [mark]);
  const words = spokenOf(mark, text), at = marks.indexOf(mark) + 1, name = LEVELS[level], why = found.rules.length ? RULE : WHY;
  const more = seen < hints.length, showAnswer = () => (setReason(true), setAnswer(true));
  return (
    <Panel
      title={{ hi: `${name.name.hi} · ${at} / ${marks.length}`, en: `${name.name.en} · ${at} of ${marks.length}` }} icon={name.icon} onClose={desk.close} over={desk.over}
      footer={!answer && (
        <>
          {more ? <Button kind="main" icon="bulb" onClick={() => setSeen(seen + 1)}>{say({ hi: "अगला संकेत", en: "Next hint" })}</Button>
            : !reason && <Button kind="main" icon="book" onClick={() => setReason(true)}>{say(why)}</Button>}
          {found.fixes.length > 0 && <Button kind={more || !reason ? "plain" : "main"} icon="eye" onClick={showAnswer}>{say({ hi: "उत्तर दिखाएँ", en: "Show me the answer" })}</Button>}
        </>
      )}
    >
      <p className={`${css.spoken} ${css[level]}`}><span lang="sa">{words}</span>{settings.latin && <Latin>{iast(words)}</Latin>}</p>
      <h3 className="heading">{say(found.title)}</h3>
      {level === "unknown" && <p className={css.lead}>{say({ hi: "यह गलती नहीं है। यह शब्द प्रोग्राम के शब्दकोश में नहीं है, या किसी और तरह लिखा गया है।", en: "This is not counted as an error. The program does not know the word, or it is spelt in another way." })}</p>}
      <div aria-live="polite">
        {!answer && hints.slice(0, seen).map((h, i) => (
          <div key={i} className={css.hint}>
            <h4><Icon name="bulb" size={20} />{say(fill({ hi: "संकेत {n}", en: "Hint {n}" }, { n: i + 1 }))}</h4>
            <RichText text={h} />
          </div>
        ))}
        {reason && <Reason found={found} />}
      </div>
      {!reason && more && <button type="button" className={css.tool} onClick={() => setReason(true)}><Icon name="book" /><span>{say(why)}</span><Icon name="next" size={20} className={css.next} /></button>}
      {answer && <Fixes mark={mark} text={text} onFix={onFix} />}
      {answer && <div className={css.last}>
        {level === "unknown" && <Button kind="soft" icon="dictionary" onClick={() => desk.go("dictionary")}>{say({ hi: "शब्दकोश में खोजें", en: "Look in the dictionary" })}</Button>}
        <button type="button" className={css.leave} onClick={() => onLeave(mark)}>{say({ hi: "ऐसे ही रहने दें", en: "Leave unchanged" })}</button>
      </div>}
    </Panel>
  );
}
function Reason({ found }: { found: Diagnostic }) {
  const say = useSay();
  return (
    <div className={css.reason}>
      <RichText text={found.explain} />
      {found.example && <p className={css.example}><Sanskrit of={found.example.text} size="form" /><span>{say(found.example.meaning)}</span></p>}
      {found.rules.length > 0 && <div className={css.rules}><h4>{say({ hi: "नियम", en: "Rule" })}</h4><Rules ids={found.rules.map(r => r.id)} /></div>}
    </div>
  );
}
function Fixes({ mark, text, onFix }: Pick<MarkPanelProps, "mark" | "text" | "onFix">) {
  const say = useSay(), { settings } = useSettings(), { fixes } = mark.found, title = useRef<HTMLHeadingElement>(null);
  // The button that was pressed is gone: go on where the answer is.
  useEffect(() => title.current?.focus(), []);
  if (!fixes.length) return null;
  return (
    <>
      <h3 ref={title} tabIndex={-1} className={`heading ${css.goOn}`}>{say({ hi: "एक बदलाव चुनें", en: "Choose one change" })}</h3>
      <ul className={css.fixes}>
        {fixes.map((fix, i) => {
          const changes = changesOf(mark, i, text), [one, second] = changes ?? [];
          // A change of one word shows the old and the new one, any other the sentence as it will be.
          const [before, after] = one && !second && one.insert && one.to > one.from ? [text.slice(one.from, one.to), one.insert] : ["", fix.result];
          return (
            <li key={i}>
              <button type="button" className={css.fix} disabled={!changes} onClick={() => changes && onFix(changes, fix)}>
                <span lang="sa" className={css.words}>{before && <>{before}<Icon name="arrow" size={18} /></>}<span>{after}</span></span>
                {settings.latin && <Latin>{iast(after)}</Latin>}
                <span className={css.why}>{say(fix.label)}</span>
                <Icon name="arrow" size={18} className={css.next} />
              </button>
            </li>
          );
        })}
      </ul>
      {fixes.some((_, i) => !changesOf(mark, i, text)) && <p className={css.lead}>{say({ hi: "वाक्य बदल गया है। नए सुझावों के लिए फिर जाँचें।", en: "The sentence has changed. Check again for new suggestions." })}</p>}
    </>
  );
}
