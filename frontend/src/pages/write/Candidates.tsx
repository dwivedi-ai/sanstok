/** Readings of what was typed in Latin letters. The text is only replaced when the person picks one. */
import { useEffect, useId, useImperativeHandle, useRef, useState, type Ref } from "react";
import { api } from "@/api/client";
import type { Sa } from "@/api/shapes";
import { useTell } from "@/parts/Toast";
import { count, useSay } from "@/text/language";
import css from "./Candidates.module.css";
import type { CandidateKey } from "./editor";

const PAUSE = 120, NUMBERED = 9;
interface CandidatesProps {
  typed: string;
  /** Beside the letters it belongs to, inside the text. */
  at: { left: number; top: number };
  keys: Ref<(key: CandidateKey) => boolean>;
  onPick: (reading: Sa) => void;
  onKeep: () => void;
}
export function Candidates({ typed, at, keys, onPick, onKeep }: CandidatesProps) {
  const say = useSay(), { announce } = useTell(), name = useId(), list = useRef<HTMLUListElement>(null);
  const [found, setFound] = useState<{ typed: string; readings: Sa[] }>({ typed: "", readings: [] });
  const [chosen, setChosen] = useState(0);
  useEffect(() => {
    const stop = new AbortController();
    // Without an answer the letters simply stay; the header says when the program is not there.
    const timer = window.setTimeout(() => void api.get("/text/readings", { query: { q: typed }, signal: stop.signal }).then(({ readings }) => (setFound({ typed, readings }), setChosen(0)), () => {}), PAUSE);
    return () => (clearTimeout(timer), stop.abort());
  }, [typed]);
  const readings = found.typed === typed ? found.readings : [], there = readings.length > 0;
  useEffect(() => {
    if (there) announce(count(readings.length, { hi: "{n} रूप मिले। नीचे के तीर से चुनें, Enter से रखें।", en: "{n} readings. Down arrow to choose, Enter to use." }, { hi: "1 रूप मिला। Enter से रखें।", en: "1 reading. Enter to use it." }));
  }, [there, readings.length, announce]);
  useEffect(() => list.current?.querySelector("[aria-selected=true]")?.scrollIntoView({ block: "nearest" }), [chosen]);

  useImperativeHandle(keys, () => key => {
    if (!there) return false;
    if (key === "close") onKeep();
    else if (key === "take") onPick(readings[chosen]!);
    else if (key === "up") setChosen((chosen - 1 + readings.length) % readings.length);
    else if (key === "down") setChosen((chosen + 1) % readings.length);
    else if (/[\s.|।॥]$/.test(typed) || !readings[key - 1]) return false;
    else onPick(readings[key - 1]!);
    return true;
  });
  if (!there) return null;
  return (
    // The caret stays in the text: a press here never takes it away.
    <div className={css.box} style={at} onMouseDown={e => e.preventDefault()}>
      <p id={name} className={css.name}>{say({ hi: "एक रूप चुनें", en: "Choose a reading" })}</p>
      <ul ref={list} role="listbox" aria-labelledby={name} className={css.list}>
        {readings.map((r, i) => (
          <li key={r.slp1} role="option" aria-selected={i === chosen} className={css.reading} onClick={() => onPick(r)}>
            <span lang="sa" className={css.deva}>{r.deva}</span>
            <span lang="sa-Latn" className={css.iast}>{r.iast}</span>
            <span className={css.number}>{i < NUMBERED && i + 1}</span>
          </li>
        ))}
      </ul>
      <button type="button" tabIndex={-1} className={css.keep} onClick={onKeep}>{say({ hi: "जैसा लिखा है, रखें", en: "Keep original" })}</button>
    </div>
  );
}
