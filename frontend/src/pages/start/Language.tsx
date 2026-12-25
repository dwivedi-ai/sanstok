import { useState } from "react";
import { useLocation } from "wouter";
import { Button } from "@/parts/Button";
import { Icon } from "@/parts/Icon";
import { useTell } from "@/parts/Toast";
import { useSettings } from "@/settings/settings";
import { useSay, type Language as Lang } from "@/text/language";
import { Frame } from "./Frame";
import css from "./Start.module.css";

const NAMES: Record<Lang, string> = { hi: "हिन्दी", en: "English" };
export function Language() {
  const say = useSay(), { settings, change } = useSettings(), { tell } = useTell();
  const [, go] = useLocation();
  const [busy, setBusy] = useState(false);
  const on = async () => {
    setBusy(true);
    const problem = await change({ language: settings.language, started: true });
    setBusy(false);
    if (problem) tell({ hi: "यह सहेजा नहीं गया", en: "That was not saved" }, { bad: true, more: problem.say });
    else go("/start/where");
  };
  const other = settings.language === "hi" ? <span lang="en">Choose a language</span> : <span lang="hi">अपनी भाषा चुनें</span>;
  return (
    <Frame title={{ hi: "भाषा चुनें", en: "Choose a language" }} text={other} local>
      <div role="radiogroup" aria-label={say({ hi: "भाषा", en: "Language" })} className={css.choices}>
        {(["hi", "en"] as const).map(l => (
          <label key={l} lang={l} className={css.choice}>
            <input type="radio" name="language" value={l} checked={settings.language === l} onChange={() => void change({ language: l })} />
            {settings.language === l && <Icon name="done" size={21} />}
            <span>{NAMES[l]}</span>
          </label>
        ))}
      </div>
      <Button kind="main" after="arrow" wide busy={busy} onClick={() => void on()}>{say({ hi: "आगे बढ़ें", en: "Continue" })}</Button>
    </Frame>
  );
}
