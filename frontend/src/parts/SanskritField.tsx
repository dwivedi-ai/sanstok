/** A line for Sanskrit. Who types in Latin letters gets the Devanagari spellings it can stand for, to pick from. */
import { useEffect, useId, useState } from "react";
import { api } from "@/api/client";
import type { Sa } from "@/api/shapes";
import { hasDevanagari } from "@/text/iast";
import { useSay } from "@/text/language";
import css from "./Field.module.css";
import more from "./SanskritField.module.css";

interface Props {
  label: string;
  value: string;
  onType: (text: string) => void;
  help?: string;
  maxLength?: number;
  name?: string;
}
const OFFERED = 5;
/** What Latin letters may mean; nothing while Devanagari is typed, and nothing where the program cannot say. */
function useReadings(text: string): Sa[] {
  const latin = /[a-z]/i.test(text) && !hasDevanagari(text) ? text.trim() : "";
  const [found, setFound] = useState<{ of: string; readings: Sa[] }>({ of: "", readings: [] });
  useEffect(() => {
    if (!latin) return;
    const stop = new AbortController();
    const timer = window.setTimeout(() => {
      api.get("/text/readings", { query: { q: latin }, signal: stop.signal }).then(answer => setFound({ of: latin, readings: answer.readings.slice(0, OFFERED) }), () => {});
    }, 250);
    return () => {
      clearTimeout(timer);
      stop.abort();
    };
  }, [latin]);
  return latin && found.of === latin ? found.readings : [];
}
export function SanskritField({ label, value, onType, help, name, maxLength = 300 }: Props) {
  const id = useId(), say = useSay(), readings = useReadings(value);
  return (
    <div className={css.field}>
      <label htmlFor={id} className={css.label}>{label}</label>
      <input id={id} name={name} type="text" className={`${css.input} ${more.input}`} value={value} lang={value && !hasDevanagari(value) ? undefined : "sa"} maxLength={maxLength} spellCheck={false} autoComplete="off" aria-describedby={`${id}h`} onChange={e => onType(e.target.value)} />
      <div id={`${id}h`} role="status" className={more.below}>
        {readings.length > 0 ? (
          <>
            <span className="sr-only">{say({ hi: "देवनागरी में चुनें", en: "Choose in Devanagari" })}</span>
            {readings.map(r => <button key={r.deva} type="button" lang="sa" className={more.reading} onClick={() => onType(r.deva)}>{r.deva}</button>)}
          </>
        ) : help && <span className={css.help}>{help}</span>}
      </div>
    </div>
  );
}
