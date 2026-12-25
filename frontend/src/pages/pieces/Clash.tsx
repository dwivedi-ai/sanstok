/** The same detail was changed here and elsewhere. Both stand side by side, and the person says which one stays. */
import { useState } from "react";
import type { Bi } from "@/api/shapes";
import { Button } from "@/parts/Button";
import { Choice } from "@/parts/Choice";
import { Notice } from "@/parts/Notice";
import { useSay } from "@/text/language";
import { NAMES } from "./Details";
import { canKeepBoth, inWords, together, type Changes, type Details, type Field } from "./merge";
import css from "./Pieces.module.css";
import type { Clash } from "./unsaved";

type Pick = "mine" | "theirs" | "both";
const PICKS: Record<Pick, Bi> = { mine: { hi: "यहाँ वाला", en: "This one here" }, theirs: { hi: "दूसरी जगह वाला", en: "The one from elsewhere" }, both: { hi: "दोनों", en: "Both" } };

export function ClashView({ clash: { theirs, fields }, mine, onSettle }: { clash: Clash; mine: Changes; onSettle: (chosen: Changes) => void }) {
  const say = useSay(), [picks, setPicks] = useState<Partial<Record<Field, Pick>>>({});
  const settle = () => onSettle(Object.fromEntries(fields.map(f => [f, picks[f] === "theirs" ? theirs[f] : picks[f] === "both" ? together(theirs[f], mine[f]!) : mine[f]])) as Changes);
  return (
    <>
      <Notice tone="check" live title={{ hi: "यह रचना दूसरी जगह भी बदली गई है", en: "This piece was also changed elsewhere" }}>
        <p>{say({ hi: "शायद दूसरी खिड़की में। कुछ भी मिटाया नहीं गया। नीचे दोनों हैं; चुनें कि क्या रहे।", en: "Perhaps in another window. Nothing was overwritten. Both are below; choose what stays." })}</p>
      </Notice>
      {fields.map(f => (
        <section key={f} className={css.clash} aria-label={say(NAMES[f])}>
          <h2 className="heading">{say(NAMES[f])}</h2>
          <div className={css.two}>
            <Value name={PICKS.mine} of={mine[f]!} />
            <Value name={PICKS.theirs} of={theirs[f]} />
          </div>
          <Choice look="chips" label={say({ hi: "क्या रहे?", en: "Which one stays?" })} value={picks[f]} onChange={pick => setPicks({ ...picks, [f]: pick })}
            options={(["mine", "theirs", ...(canKeepBoth(f) ? ["both" as const] : [])] as const).map(p => ({ value: p, label: say(PICKS[p]) }))} />
        </section>
      ))}
      <Button kind="main" after="check" wide disabled={fields.some(f => !picks[f])} onClick={settle}>{say({ hi: "यही रखें और सहेजें", en: "Keep these and save" })}</Button>
    </>
  );
}
function Value({ name, of }: { name: Bi; of: Details[Field] }) {
  const say = useSay(), text = inWords(of);
  return (
    <div className={css.value}>
      <p className={css.label}>{say(name)}</p>
      <p className={css.typed}>{text || <span className="muted">{say({ hi: "खाली", en: "Empty" })}</span>}</p>
    </div>
  );
}
