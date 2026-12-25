/** How it was: a kind word, and the reason in the program's words. */
import { useState } from "react";
import type { Bi, Diagnostic, GradeResult } from "@/api/shapes";
import { Button } from "@/parts/Button";
import { Icon, type IconName } from "@/parts/Icon";
import { RichLine } from "@/parts/RichText";
import { Line } from "@/parts/Sanskrit";
import { useHints } from "@/settings/settings";
import { useSay } from "@/text/language";
import css from "./Exercise.module.css";

type Outcome = GradeResult["outcome"];
const LOOK: Record<Outcome, { icon: IconName; title: Bi }> = {
  right: { icon: "done", title: { hi: "सही है", en: "Correct" } },
  nearly: { icon: "bulb", title: { hi: "लगभग सही", en: "Nearly right" } },
  not_yet: { icon: "review", title: { hi: "फिर कोशिश करें", en: "Not yet" } },
  you_decide: { icon: "unknown", title: { hi: "आप तय करें", en: "You decide" } },
  saved: { icon: "save", title: { hi: "लिखा हुआ रख लिया", en: "Your text is kept" } },
};
const NO_MISTAKE: Bi = { hi: "कोई गलती नहीं मिली", en: "No mistakes found" };
/** The program begins with "Right."; the title has said so already. */
const without = (text: string) => text.replace(/^(सही।|Right\.|कोई गलती नहीं मिली।|No mistakes found\.)\s*/, "");

/** The title and the text of a result. In free writing nothing is called correct: no mistake was found, and no more is known. */
function words({ graded, outcome }: GradeResult, free: boolean, decided?: boolean): { title: Bi; text: Bi } {
  const title = free && outcome === "right" ? NO_MISTAKE : LOOK[outcome].title;
  if (decided === true) return { title, text: { hi: "आपका उत्तर भी ठीक माना गया।", en: "Your answer counts as well." } };
  if (decided === false) return { title, text: { hi: "अपने उत्तर को हमारे उत्तर से मिलाइए।", en: "Compare your answer with ours." } };
  return { title, text: outcome === "right" ? { hi: without(graded.message.hi), en: without(graded.message.en) } : graded.message };
}
/** The same for reading out. */
export function announced(result: GradeResult, free: boolean, decided?: boolean): Bi {
  const { title, text } = words(result, free, decided);
  return { hi: `${title.hi}। ${text.hi}`.replace(/\*\*/g, ""), en: `${title.en}. ${text.en}`.replace(/\*\*/g, "") };
}

interface ResultProps {
  result: GradeResult;
  free: boolean;
  decided?: boolean;
  /** Our spelling has to stand beside it. */
  compare: boolean;
}
export function Result({ result, free, decided, compare }: ResultProps) {
  const say = useSay(), { outcome, graded } = result;
  const { title, text } = words(result, free, decided);
  const ours = compare || outcome === "you_decide" || decided !== undefined ? graded.expected : [];
  // The first mark of a free text only repeats the message.
  const marks = free ? graded.diagnostics.filter(d => !d.code.startsWith("answer.")) : [];
  return (
    <>
      <div className={`${css.result} ${css[outcome]}`}>
        <p className={css.title}><Icon name={LOOK[outcome].icon} size={24} />{say(title)}</p>
        {say(text) && <p><RichLine text={say(text)} /></p>}
        {ours.length > 0 && (
          <div className={css.compared}>
            <p className={css.label}>{say({ hi: "हमारा उत्तर", en: "Our answer" })}</p>
            {ours.map(o => <Line key={o.deva} of={o} size="emphasis" />)}
          </div>
        )}
        {outcome === "you_decide" && <p>{say({ hi: "क्या दोनों का अर्थ एक ही है?", en: "Do they mean the same?" })}</p>}
      </div>
      {marks.length > 0 && <ul className={css.marks}>{marks.map((d, i) => <Mark key={i} of={d} />)}</ul>}
    </>
  );
}
const LEVEL: Record<Diagnostic["level"], { icon: IconName; tone: string }> = {
  error: { icon: "error", tone: css.not_yet! },
  check: { icon: "warn", tone: css.nearly! },
  suggestion: { icon: "bulb", tone: css.you_decide! },
  unknown: { icon: "unknown", tone: "" },
};
/** One place in a free text: what it is about, then the hints one after another, then the explanation. */
function Mark({ of: { level, title, hints, explain, fixes } }: { of: Diagnostic }) {
  const say = useSay(), wanted = Math.min(useHints(), hints.length);
  const [shown, setShown] = useState(0);
  const all = shown > wanted;
  return (
    <li>
      <Icon name={LEVEL[level].icon} size={20} className={LEVEL[level].tone} />
      <div>
        <p className={css.markTitle}><RichLine text={say(title)} /></p>
        <div aria-live="polite">
          {hints.slice(0, Math.min(shown, wanted)).map((h, i) => <p key={i}><RichLine text={say(h)} /></p>)}
          {all && <p><RichLine text={say(explain)} /></p>}
          {all && fixes[0] && <p className={css.fix}><RichLine text={say(fixes[0].label)} /></p>}
        </div>
        {!all && <Button kind="quiet" icon={shown < wanted ? "bulb" : "eye"} onClick={() => setShown(shown + 1)}>{say(shown < wanted ? { hi: "संकेत", en: "Hint" } : { hi: "समझाएँ", en: "Explain" })}</Button>}
      </div>
    </li>
  );
}
