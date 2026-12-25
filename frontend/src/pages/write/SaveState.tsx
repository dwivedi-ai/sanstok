/** How the saving stands: a word in the header, and a line above the text when the person has to know more. */
import { useState } from "react";
import type { Bi } from "@/api/shapes";
import { Button } from "@/parts/Button";
import { Dialog } from "@/parts/Dialog";
import { Icon, type IconName } from "@/parts/Icon";
import { usePhone } from "@/parts/usePhone";
import { useProgram } from "@/shell/program";
import { useDate, useSay } from "@/text/language";
import css from "./SaveState.module.css";
import type { Saver, SaveState } from "./saver";

const SAID: Record<Exclude<SaveState["at"], "empty">, { text: Bi; icon: IconName; bad?: boolean }> = {
  saved: { text: { hi: "सहेजा गया", en: "Saved locally" }, icon: "done" },
  waiting: { text: { hi: "अभी सहेजना बाकी है", en: "Not saved yet" }, icon: "write" },
  saving: { text: { hi: "सहेजा जा रहा है…", en: "Saving…" }, icon: "review" },
  failed: { text: { hi: "सहेजा नहीं गया", en: "Not saved" }, icon: "warn", bad: true },
  clash: { text: { hi: "सहेजा नहीं गया", en: "Not saved" }, icon: "warn", bad: true },
  gone: { text: { hi: "सहेजा नहीं गया", en: "Not saved" }, icon: "warn", bad: true },
};
export function SaveWord({ state }: { state: SaveState }) {
  const say = useSay(), phone = usePhone();
  if (state.at === "empty") return null;
  const { text, icon, bad } = SAID[state.at];
  return <span className={`${css.word} ${bad ? css.bad : state.at === "saved" ? css.good : ""}`} role={bad ? "alert" : undefined}><Icon name={icon} size={20} /><span className={phone ? "sr-only" : ""}>{say(text)}</span></span>;
}

const RESTORED: Bi = { hi: "पिछली बार जो सहेजा नहीं जा सका था, वह यहाँ लौट आया है।", en: "What could not be saved last time is here again." };
export function SaveNotice({ saver, state, restored }: { saver: Saver; state: SaveState; restored: boolean }) {
  const say = useSay(), { there } = useProgram(), [seen, setSeen] = useState(!restored);
  if (state.at === "gone") return (
    <p className={css.notice} role="alert"><Icon name="warn" size={20} /><span>{say({ hi: "यह रचना कहीं और हटा दी गई है। आपका लिखा यहाँ है।", en: "This piece was deleted elsewhere. Your text is still here." })}</span><Button kind="plain" onClick={() => void saver.asNew()}>{say({ hi: "नई रचना के रूप में सहेजें", en: "Save as a new piece" })}</Button></p>
  );
  // While the program is silent, the page itself says so.
  if (state.at === "failed" && there) return (
    <p className={css.notice} role="alert"><Icon name="warn" size={20} /><span>{say(state.problem.say)} {say({ hi: "आपका लिखा इस ब्राउज़र में रखा है और फिर सहेजने की कोशिश अपने आप होती रहेगी।", en: "Your text is kept in this browser and saving is tried again by itself." })}</span><Button kind="plain" onClick={() => void saver.save()}>{say({ hi: "अभी सहेजें", en: "Save now" })}</Button></p>
  );
  if (!seen) return <p className={`${css.notice} ${css.calm}`} role="status"><Icon name="done" size={20} /><span>{say(RESTORED)}</span><Button kind="plain" onClick={() => setSeen(true)}>{say({ hi: "ठीक है", en: "All right" })}</Button></p>;
  return null;
}

/** The piece was changed in another window: both texts, and the choice. */
export function Clash({ saver, state, onTaken }: { saver: Saver; state: SaveState; onTaken: () => void }) {
  const say = useSay(), date = useDate(), [later, setLater] = useState<SaveState | null>(null), [busy, setBusy] = useState(false);
  if (state.at !== "clash") return null;
  if (later === state) return <p className={css.notice} role="alert"><Icon name="warn" size={20} /><span>{say({ hi: "यह रचना किसी और खिड़की में बदली गई है। चुनने तक कुछ सहेजा नहीं जाएगा।", en: "This piece was changed in another window. Nothing is saved until you choose." })}</span><Button kind="plain" onClick={() => setLater(null)}>{say({ hi: "चुनें", en: "Choose" })}</Button></p>;
  const { theirs } = state;
  const choose = (run: () => Promise<void>) => async () => {
    setBusy(true);
    await run();
    setBusy(false);
    onTaken();
  };
  const side = (name: Bi, title: string, text: string) => (
    <section className={css.side}>
      <h3 className="heading">{say(name)}</h3>
      <div lang="sa" className={css.text} tabIndex={0}>{title && <b>{title}</b>}<p>{text || "–"}</p></div>
    </section>
  );
  return (
    <Dialog title={{ hi: "यह रचना कहीं और भी बदली गई है", en: "This piece was also changed elsewhere" }} onClose={() => setLater(state)} buttons={
      <>
        <Button kind="main" busy={busy} onClick={() => void choose(() => saver.choose("mine"))()}>{say({ hi: "यहाँ वाला पाठ रखें", en: "Keep the text here" })}</Button>
        <Button busy={busy} onClick={() => void choose(() => saver.choose("theirs"))()}>{say({ hi: "दूसरा पाठ लें", en: "Take the other text" })}</Button>
        <Button busy={busy} onClick={() => void choose(() => saver.asNew())()}>{say({ hi: "दोनों रखें", en: "Keep both" })}</Button>
      </>
    }>
      <p>{say({ hi: "कुछ भी मिटाया नहीं गया। जो आप नहीं चुनेंगे, वह “पुराने संस्करण” में रहेगा। “दोनों रखें” यहाँ वाले पाठ की एक नई रचना बनाता है।", en: "Nothing was deleted. The text you do not choose stays in the version history. “Keep both” makes a new piece of the text here." })}</p>
      <div className={css.both}>
        {side({ hi: "यहाँ", en: "Here" }, saver.now.title, saver.now.text)}
        {side({ hi: `दूसरा, ${date(theirs.updated, { dateStyle: "medium", timeStyle: "short" })}`, en: `The other, ${date(theirs.updated, { dateStyle: "medium", timeStyle: "short" })}` }, theirs.title, theirs.text)}
      </div>
    </Dialog>
  );
}
