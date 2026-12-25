/** The field for a typed answer. It never corrects what is typed. For Sanskrit it shows how Latin letters were understood, and has
    a small row of keys for the letters that are hard to find. */
import { useEffect, useLayoutEffect, useRef, useState } from "react";
import type { Bi, ExerciseCard } from "@/api/shapes";
import { useGet } from "@/api/useGet";
import { IconButton } from "@/parts/Button";
import { Sanskrit } from "@/parts/Sanskrit";
import { useSettings } from "@/settings/settings";
import { hasDevanagari } from "@/text/iast";
import { useSay } from "@/text/language";
import css from "./Exercise.module.css";

interface WritingProps {
  card: ExerciseCard;
  value: string;
  label: string;
  onChange: (value: string) => void;
  onSubmit: () => void;
}
export function Writing({ card: { kind }, value, label, onChange, onSubmit }: WritingProps) {
  const say = useSay(), field = useRef<HTMLTextAreaElement>(null);
  const [keys, setKeys] = useState(false);
  const sanskrit = kind !== "from_sanskrit", long = kind === "free_write", latin = !!value.trim() && !hasDevanagari(value);

  // As high as its text, so that a long answer is seen whole.
  useLayoutEffect(() => {
    const box = field.current!;
    box.style.height = "auto";
    box.style.height = `${box.scrollHeight + box.offsetHeight - box.clientHeight}px`;
  }, [value]);
  const type = (letter: string) => {
    const box = field.current!;
    box.setRangeText(letter, box.selectionStart, box.selectionEnd, "end");
    onChange(box.value);
  };
  return (
    <div className={css.writing}>
      <div className={css.fieldBox}>
        <textarea ref={field} data-answer rows={long ? 4 : 1} className={`${css.field} ${sanskrit ? css.letters : ""}`} value={value} aria-label={label} lang={!sanskrit ? undefined : latin ? "sa-Latn" : "sa"} spellCheck={false} autoCapitalize="off" autoCorrect="off" autoComplete="off" onChange={e => onChange(e.target.value)} onKeyDown={e => e.key === "Enter" && !long && !e.shiftKey && !e.ctrlKey && !e.metaKey && !e.nativeEvent.isComposing && (e.preventDefault(), onSubmit())} />
        {sanskrit && <IconButton icon="keyboard" size={20} label={say({ hi: "कठिन अक्षर", en: "Letters that are hard to type" })} aria-expanded={keys} className={css.keysButton} onClick={() => setKeys(!keys)} />}
      </div>
      {sanskrit && keys && <Keys latin={latin} onKey={type} />}
      {sanskrit && latin && <Understood text={value} onPick={deva => (onChange(deva), field.current?.focus())} />}
    </div>
  );
}

const DEVANAGARI = [..."ािीुूृेैोौंः्ऽ।", "ङ", "ञ", "ण", "श", "ष", "ऋ", "त्र", "ज्ञ", "क्ष"];
const LATIN = [..."āīūṛṝṃḥṅñṭḍṇśṣ"];
/** Letters go in where the cursor is; the field keeps the focus. */
function Keys({ latin, onKey }: { latin: boolean; onKey: (letter: string) => void }) {
  const say = useSay(), { settings } = useSettings();
  const [roman, setRoman] = useState(latin || settings.latin);
  useEffect(() => void (latin && setRoman(true)), [latin]);
  return (
    <div role="group" aria-label={say({ hi: "अक्षर", en: "Letters" })} className={css.keys} onPointerDown={e => e.preventDefault()}>
      {(roman ? LATIN : DEVANAGARI).map(k => <button key={k} type="button" lang={roman ? "sa-Latn" : "sa"} onClick={() => onKey(k)}>{/^\p{M}/u.test(k) ? `◌${k}` : k}</button>)}
      <button type="button" className={css.other} aria-label={say(roman ? { hi: "देवनागरी अक्षर", en: "Devanagari letters" } : { hi: "रोमन अक्षर", en: "Latin letters" })} onClick={() => setRoman(!roman)}>{roman ? "अ आ" : "ā ī"}</button>
    </div>
  );
}

const READ: Bi = { hi: "यह समझा गया", en: "Understood as" };
const MEANT: Bi = { hi: "आपका मतलब?", en: "Did you mean" };
/** Latin letters with marks have one reading. Plain ones may have many: the likeliest can be picked. */
function Understood({ text, onPick }: { text: string; onPick: (deva: string) => void }) {
  const say = useSay(), q = useLater(text.trim(), 250);
  const { data } = useGet(q ? "/text/readings" : null, { query: { q } });
  if (!data?.readings.length) return null;
  const plain = data.script === "plain" && data.readings.length > 1;
  return (
    <div className={css.understood}>
      <span>{say(plain ? MEANT : READ)}</span>
      {plain ? data.readings.slice(0, q.includes(" ") ? 2 : 4).map(r => <button key={r.deva} type="button" onClick={() => onPick(r.deva)}><Sanskrit of={r} latin="no" /></button>) : <Sanskrit of={data.readings[0]!} latin="no" />}
    </div>
  );
}
/** The value once it has stood still for a while. */
function useLater<T>(value: T, wait: number): T {
  const [later, setLater] = useState(value);
  useEffect(() => {
    const timer = window.setTimeout(() => setLater(value), wait);
    return () => clearTimeout(timer);
  }, [value, wait]);
  return later;
}
