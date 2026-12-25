import { useMemo } from "react";
import type { Bi, SourceCard } from "@/api/shapes";
import { useGet } from "@/api/useGet";
import { Await } from "@/parts/States";
import { Page } from "@/shell/Page";
import { SETTINGS } from "@/shell/sections";
import { useSay } from "@/text/language";
import css from "./Settings.module.css";
import { grouped } from "./grouped";

const NAMES: Record<string, Bi> = {
  licence: { hi: "अनुमति-पत्र के साथ", en: "Under a licence" },
  old: { hi: "पुराने ग्रंथ, सबके लिए खुले", en: "Old works, free for everyone" },
  cited: { hi: "केवल तथ्य और संदर्भ", en: "Cited for facts" },
  own: { hi: "हमारे अपने", en: "Our own" },
};
export function Sources() {
  const say = useSay(), sources = useGet("/sources");
  return (
    <Page title={SETTINGS.name} back="/settings">
      <h1 className="display">{say({ hi: "स्रोत और अनुमतियाँ", en: "Sources and licences" })}</h1>
      <p className={css.lead}>{say({ hi: "यह प्रोग्राम इन लोगों और ग्रंथों के काम पर बना है।", en: "This program stands on the work of these people and books." })}</p>
      <p className={css.lead}>{say({ hi: "अंग्रेज़ी अर्थ ज़्यादातर इन्हीं स्रोतों से हैं, और कई हिन्दी अर्थ प्रोग्राम ने लिखे हैं। किसी संस्कृत विद्वान ने अभी शब्दकोश और पाठ नहीं जाँचे हैं, इसलिए किसी ज़रूरी बात पर शिक्षक से भी पूछ लें।", en: "The English meanings come mostly from these sources; many Hindi meanings were written by the program. No Sanskrit scholar has checked the dictionary and the lessons yet, so ask a teacher too when something matters." })}</p>
      <Await of={sources}>{list => <List all={list} />}</Await>
    </Page>
  );
}
function List({ all }: { all: SourceCard[] }) {
  const say = useSay();
  const groups = useMemo(() => grouped(all), [all]);
  return (
    <div className="stack">
      {groups.map(([kind, list]) => (
        <section key={kind} className="card">
          <h2 className="heading">{say(NAMES[kind]!)}</h2>
          <ul className={css.sources}>
            {list.map(s => (
              <li key={s.label}>
                <p lang="en">{s.url ? <a href={s.url} target="_blank" rel="noreferrer">{s.label}</a> : s.label}</p>
                <p className={css.help} lang="en">{s.licence}</p>
              </li>
            ))}
          </ul>
        </section>
      ))}
    </div>
  );
}
