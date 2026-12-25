/** All marks of the last check, in the order of the text. */
import type { Bi } from "@/api/shapes";
import { Button } from "@/parts/Button";
import { Icon, type IconName } from "@/parts/Icon";
import { Panel } from "@/parts/Panel";
import { Loading, Trouble } from "@/parts/States";
import { count, useSay } from "@/text/language";
import { placesOf, type Level, type Mark } from "../marks";
import { marksText, type Check } from "../useCheck";
import css from "./panels.module.css";
import type { PanelProps } from "./shared";
import { Start, understoodText } from "./Start";

export const LEVELS: Record<Level, { name: Bi; short: Bi; icon: IconName }> = {
  error: { name: { hi: "गलती", en: "Error" }, short: { hi: "गलती", en: "Error" }, icon: "error" },
  check: { name: { hi: "इसे जाँचें", en: "Check this" }, short: { hi: "जाँचें", en: "Check" }, icon: "warn" },
  suggestion: { name: { hi: "सुझाव", en: "Suggestion" }, short: { hi: "सुझाव", en: "Tip" }, icon: "bulb" },
  unknown: { name: { hi: "अज्ञात शब्द", en: "Unknown word" }, short: { hi: "अज्ञात", en: "Unknown" }, icon: "unknown" },
};
export const errorsText = (n: number): Bi => count(n, { hi: "{n} गलतियाँ", en: "{n} errors" }, { hi: "1 गलती", en: "1 error" });
/** The words a mark speaks of; both ends of a pair. */
export const spokenOf = (mark: Mark, text: string): string => placesOf(mark).map(p => text.slice(p.from, p.to)).join(" … ");

export function Results({ desk, check, marks, text }: PanelProps & { check: Check; marks: readonly Mark[]; text: string }) {
  const say = useSay(), { last } = check, errors = marks.filter(m => m.level === "error").length;
  const fresh = last?.text === text;
  if (last && fresh && !marks.length && !check.busy && !check.problem) return <Start desk={desk} clean={last} />;
  return (
    <Panel title={{ hi: "जाँच के नतीजे", en: "Check results" }} icon="layers" onClose={desk.close} over={desk.over}>
      {check.problem ? <Trouble small problem={check.problem} onRetry={() => void check.run()} />
        : check.busy ? <Loading text={{ hi: "पाठ जाँचा जा रहा है…", en: "Checking your text…" }} lines={4} />
        : (
          <>
            <h3 className={css.counts}>{say(marksText(marks.length))}{errors > 0 && ` · ${say(errorsText(errors))}`}</h3>
            <p className={css.lead}>{say(marks.length ? { hi: "निशान चुनकर कारण देखें।", en: "Choose a mark to see why." } : { hi: "अब कोई निशान नहीं बचा।", en: "No marks are left." })}</p>
            <ul className={css.cards}>
              {marks.map(m => (
                <li key={m.id}>
                  <button type="button" className={`${css.card} ${css[m.level]}`} onClick={() => desk.go({ mark: m.id })}>
                    <span className={css.level}><Icon name={LEVELS[m.level].icon} size={20} />{say(LEVELS[m.level].name)}</span>
                    <span lang="sa" className={css.words}>{spokenOf(m, text)}</span>
                    <span className={css.why}>{say(m.level === "unknown" ? { hi: "यह गलती नहीं है।", en: "Not counted as an error." } : m.found.title)}</span>
                    <Icon name="next" size={20} className={css.next} />
                  </button>
                </li>
              ))}
            </ul>
            {!fresh && <div className={css.again}><p>{say({ hi: "जाँच के बाद पाठ बदला है।", en: "The text has changed since the check." })}</p><Button kind="soft" icon="review" onClick={() => void check.run()}>{say({ hi: "फिर जाँचें", en: "Check again" })}</Button></div>}
            {last && last.understood < 1 && <p className={css.lead}>{say(understoodText(last.understood))}</p>}
            {marks.length > 0 && <p className={css.lead}>{say({ hi: "बदलाव आप चुनेंगे।", en: "You choose which changes to apply." })}</p>}
          </>
        )}
    </Panel>
  );
}
