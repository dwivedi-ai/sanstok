import { useState } from "react";
import { useLocation } from "wouter";
import { api } from "@/api/client";
import { Button, IconButton } from "@/parts/Button";
import { useCopy } from "@/parts/Copy";
import { isMissing, useProgram, without } from "@/shell/program";
import { fill, useSay } from "@/text/language";
import { Frame } from "./Frame";
import css from "./Start.module.css";

const COMMAND = "uv run sanstok setup";

export function Data() {
  const say = useSay(), copy = useCopy(), { health } = useProgram();
  const [, go] = useLocation();
  const [busy, setBusy] = useState(false);
  const [now, setNow] = useState(health);
  const again = async () => {
    setBusy(true);
    const answer = await api.get("/health").catch(() => null);
    setBusy(false);
    setNow(answer);
    if (answer && !isMissing(answer)) go("/", { replace: true });
  };
  const missing = now?.parts.filter(p => p.state === "missing").map(p => p.title) ?? [];
  return (
    <Frame title={{ hi: "भाषा का डेटा नहीं मिला", en: "Language data missing" }} text={say({ hi: "टर्मिनल में, संस्तोक के फ़ोल्डर में, यह कमांड चलाएँ। फिर दोबारा जाँचें।", en: "In a terminal, in the folder of sanstok, run this command. Then check again." })}>
      <div className={css.command}>
        <code translate="no">{COMMAND}</code>
        <IconButton icon="copy" label={say({ hi: "कमांड कॉपी करें", en: "Copy command" })} onClick={() => void copy(COMMAND)} />
      </div>
      <p className={css.missing} role="status">
        {missing.length > 0 && say(fill({ hi: "अभी नहीं है: {list}", en: "Not here yet: {list}" }, { list: missing.map(say).join(", ") }))}
      </p>
      <Button kind="main" icon="review" wide busy={busy} onClick={() => void again()}>{say({ hi: "फिर जाँचें", en: "Check again" })}</Button>
      <Button kind="quiet" wide onClick={() => ((without.data = true), go("/pieces"))}>{say({ hi: "इसके बिना अपनी रचनाएँ खोलें", en: "Open my writing without it" })}</Button>
    </Frame>
  );
}
