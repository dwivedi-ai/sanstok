import { ButtonLink } from "@/parts/Button";
import { useSay } from "@/text/language";
import { Frame } from "./Frame";
import css from "./Start.module.css";

export function Where() {
  const say = useSay();
  return (
    <Frame title={{ hi: "कहाँ से शुरू करें?", en: "Where to begin?" }} text={say({ hi: "आप जब चाहें अपना स्तर बदल सकते हैं।", en: "You can change your level at any time." })} local>
      <div className={css.ways}>
        <ButtonLink to="/learn/A01" kind="main" icon="learn" wide>{say({ hi: "पाठ 1 से शुरू करें", en: "Start lesson 1" })}</ButtonLink>
        <ButtonLink to="/start/level" icon="layers" wide>{say({ hi: "पहले स्तर जाँचें", en: "Take a placement check" })}</ButtonLink>
      </div>
    </Frame>
  );
}
