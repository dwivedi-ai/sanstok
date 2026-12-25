/** The panel beside a text while nothing else is open there, and after a check that found nothing. */
import river from "@/assets/art/river.webp";
import type { Bi } from "@/api/shapes";
import { Panel } from "@/parts/Panel";
import { count, fill, useSay } from "@/text/language";
import type { Checked } from "../check";
import css from "./panels.module.css";
import { Note, SentenceLine, ToolRows, type PanelProps } from "./shared";

const COMPLETE: Bi = { hi: "जाँच पूरी हुई", en: "Check complete" };
const checkedText = (n: number) => count(n, { hi: "आपने {n} वाक्य जाँचे। चाहें तो अब एक और वाक्य जोड़ें।", en: "You checked {n} sentences. You can keep writing." }, { hi: "आपने 1 वाक्य जाँचा। चाहें तो अब एक और वाक्य जोड़ें।", en: "You checked one sentence. You can keep writing." });
export const understoodText = (share: number): Bi => fill({ hi: "प्रोग्राम {n}% शब्द समझ पाया। जो वह नहीं समझा, वहाँ गलती हो भी सकती है।", en: "The program understood {n}% of the words. Where it did not, there may still be mistakes." }, { n: Math.floor(share * 100) });

export function Start({ desk, clean }: PanelProps & { clean?: Checked }) {
  const say = useSay();
  return (
    <Panel title={clean ? COMPLETE : { hi: "लेखन सहायक", en: "Writing tools" }} icon={clean ? "done" : "write"} onClose={desk.close} over={desk.over}>
      <img src={river} alt="" className={css.river} width={2172} height={724} />
      <h3 className="heading">{say(clean ? { hi: "कोई गलती नहीं मिली", en: "No issues found" } : { hi: "वाक्य से शुरुआत करें", en: "Start with a sentence" })}</h3>
      <p className={css.lead}>{say(clean ? checkedText(clean.sentences) : { hi: "किसी भी शब्द का अर्थ और उसके रूप जानने के लिए उसे चुनें।", en: "Select any word to see its meaning and forms." })}</p>
      {clean && clean.understood < 1 && <p className={css.lead}>{say(understoodText(clean.understood))}</p>}
      <ToolRows tools={["words", "add", "change", "build", "dictionary"]} onPick={desk.go} />
      <Note>{say({ hi: "आपकी रचना इसी कंप्यूटर पर सहेजी जाती है।", en: "Your writing stays on this computer." })}</Note>
    </Panel>
  );
}
export function SentenceTools({ desk }: PanelProps) {
  const say = useSay();
  return (
    <Panel title={{ hi: "वाक्य के औज़ार", en: "Sentence tools" }} icon="tools" onClose={desk.close} over={desk.over}>
      {desk.sentence && <SentenceLine desk={desk} sentence={desk.sentence} />}
      <p className={css.lead}>{say(desk.sentence ? { hi: "इस वाक्य के लिए एक औज़ार चुनें।", en: "Choose a tool for this sentence." } : { hi: "अभी कोई वाक्य नहीं है। एक वाक्य बनाकर शुरू कर सकते हैं।", en: "There is no sentence yet. You can start by building one." })}</p>
      <ToolRows tools={desk.sentence ? ["add", "change", "build", "words", "dictionary"] : ["build", "dictionary"]} onPick={desk.go} />
    </Panel>
  );
}
