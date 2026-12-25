/** Fifteen minutes without help: only the text, the clock and copying. The clock is the program's, so it goes on over a reload. */
import { redo, redoDepth, undo, undoDepth } from "@codemirror/commands";
import type { EditorView } from "@codemirror/view";
import { useCallback, useEffect, useRef, useState } from "react";
import { api, asProblem, type Problem } from "@/api/client";
import type { Bi, RunningSample, Sample } from "@/api/shapes";
import { Button, ButtonLink } from "@/parts/Button";
import { Dialog } from "@/parts/Dialog";
import { Icon } from "@/parts/Icon";
import { useTell } from "@/parts/Toast";
import { Page } from "@/shell/Page";
import { useProgram } from "@/shell/program";
import { count, fill, useSay } from "@/text/language";
import css from "./Alone.module.css";
import { CopyMenu } from "./CopyMenu";
import { show } from "./editor";
import type { Saver } from "./saver";
import { Clash, SaveNotice } from "./SaveState";
import { Surface } from "./Surface";
import { Title } from "./Title";
import { UndoRedo } from "./Toolbar";
import { useDraft } from "./useDraft";
import { PrintSheet, useTake } from "./useTake";

const NAME: Bi = { hi: "अकेले लिखें", en: "Alone mode" };
const minutesText = (n: number): Bi => count(n, { hi: "{n} मिनट", en: "{n} minutes" }, { hi: "1 मिनट", en: "1 minute" });
const HIDDEN: Bi = { hi: "अभी मदद बंद है। यह 15 मिनट के बाद लौट आएगी।", en: "Help is off for now. It comes back when the time is over." };
const SOON = 120;
/** 754 → "12:34" */
export const clock = (seconds: number): string => `${Math.floor(seconds / 60)}:${String(seconds % 60).padStart(2, "0")}`;

export function Alone({ saver, running: { sample, seconds_left }, onDone }: { saver: Saver; running: RunningSample; onDone: () => void }) {
  const say = useSay(), { announce, tell } = useTell(), { there } = useProgram();
  const { state, title, change } = useDraft(saver);
  const editor = useRef<EditorView>(null), text = useRef(saver.now.text), take = useTake(editor, title);
  const [steps, setSteps] = useState({ undo: false, redo: false }), [asking, setAsking] = useState(false);
  const [deadline] = useState(() => Date.now() + seconds_left * 1000), [left, setLeft] = useState(seconds_left);
  const [phase, setPhase] = useState<{ at: "writing" | "ending" } | { at: "trouble"; problem: Problem } | { at: "done"; sample: Sample }>({ at: "writing" });
  const total = sample.minutes * 60, writing = phase.at === "writing";

  const end = useCallback(async () => {
    setAsking(false);
    setPhase({ at: "ending" });
    if (editor.current) show.locked(editor.current, true);
    await saver.save();
    try {
      const path = { piece_id: sample.piece_id }, ended = await api.post("/samples/{piece_id}/end", { path, body: { text: saver.now.text } });
      saver.adopt(await api.get("/pieces/{piece_id}", { path }));
      setPhase({ at: "done", sample: ended });
    } catch (e) {
      setPhase({ at: "trouble", problem: asProblem(e) });
    }
  }, [saver, sample.piece_id]);

  useEffect(() => {
    if (!writing) return;
    const timer = window.setInterval(() => setLeft(Math.max(0, Math.ceil((deadline - Date.now()) / 1000))), 250);
    return () => clearInterval(timer);
  }, [writing, deadline]);
  const soon = left <= SOON && left > 0;
  useEffect(() => {
    if (writing && soon) announce({ hi: "दो मिनट से कम बचे हैं", en: "Less than two minutes left" });
  }, [writing, soon, announce]);
  useEffect(() => {
    if (writing && left === 0) void end();
  }, [writing, left, end]);
  // When the program was away at the end, the numbers are asked for again as soon as it answers.
  const offline = phase.at === "trouble" && phase.problem.code === "offline";
  useEffect(() => {
    if (there && offline) void end();
  }, [there, offline, end]);

  const update = (view: EditorView) => {
    const now = view.state.doc.toString();
    if (now !== text.current) change({ text: (text.current = now) });
    setSteps({ undo: undoDepth(view.state) > 0, redo: redoDepth(view.state) > 0 });
  };
  return (
    <Page title={NAME} brand full>
      <section className={css.card} aria-label={say(NAME)} data-bare="">
        <header className={css.head}>
          <Icon name="timer" size={26} /><h1>{say(NAME)}</h1>
          <p role="timer" className={css.clock} aria-label={say(fill({ hi: "{n} बाकी", en: "{n} left" }, { n: clock(left) }))}>{clock(left)}</p>
          <span className={css.bar} aria-hidden="true"><span style={{ width: `${(100 * (total - left)) / total}%` }} /></span>
        </header>
        <SaveNotice saver={saver} state={state} restored={false} />
        <Clash saver={saver} state={state} onTaken={() => editor.current?.dispatch({ changes: { from: 0, to: editor.current.state.doc.length, insert: saver.now.text } })} />
        {phase.at === "done" ? <Numbers sample={phase.sample} onDone={onDone} /> : (
          <>
            <div className={css.scroll} data-scroll>
              <p className={css.about}>{writing && soon ? <b>{say({ hi: "दो मिनट से कम बचे हैं। अपना वाक्य पूरा कर लें।", en: "Less than two minutes left. Finish your sentence." })}</b> : <>{say(minutesText(sample.minutes))} · {say({ hi: "बिना मदद के", en: "Help hidden" })}</>}</p>
              <div className={css.title}><Title title={title} onChange={t => change({ title: t })} onDone={() => editor.current?.focus()} /></div>
              <div className={css.text}><Surface text={saver.now.text} editor={editor} offer={writing} clip={take.clip} update={update} open={() => tell(HIDDEN)} check={() => tell(HIDDEN)} save={() => void saver.save()} /></div>
              <div className={css.rest} onMouseDown={e => (e.preventDefault(), editor.current?.focus())} />
            </div>
            {phase.at === "trouble" && <p className={css.trouble} role="alert"><Icon name="warn" size={20} /><span>{say({ hi: "सत्र पूरा हुआ, पर गिनती अभी नहीं आई। आपका लिखा सुरक्षित है।", en: "The session is over, but the numbers have not come yet. Your text is safe." })} {say(phase.problem.say)}</span><Button onClick={() => void end()}>{say({ hi: "फिर कोशिश करें", en: "Try again" })}</Button></p>}
            <footer className={css.foot}>
              <div><UndoRedo undo={steps.undo && writing ? () => editor.current && undo(editor.current) : null} redo={steps.redo && writing ? () => editor.current && redo(editor.current) : null} /></div>
              <CopyMenu take={take} text={text.current} up />
              <Button icon="check" busy={phase.at === "ending"} disabled={!writing} onClick={() => setAsking(true)}>{say(phase.at === "ending" ? { hi: "गिनती हो रही है…", en: "Counting…" } : { hi: "सत्र पूरा करें", en: "End session" })}</Button>
            </footer>
          </>
        )}
      </section>
      {asking && writing && (
        <Dialog title={{ hi: "सत्र अभी पूरा करें?", en: "End the session now?" }} onClose={() => setAsking(false)} buttons={
          <>
            <Button onClick={() => setAsking(false)}>{say({ hi: "लिखना जारी रखें", en: "Go on writing" })}</Button>
            <Button kind="main" icon="check" onClick={() => void end()}>{say({ hi: "पूरा करें", en: "End session" })}</Button>
          </>
        }>
          <p>{say(fill({ hi: "अभी {n} बाकी हैं। पूरा करने के बाद घड़ी फिर नहीं चलेगी, पर आपका लिखा रहेगा।", en: "{n} are left. The clock does not start again after this, but your text stays." }, { n: clock(left) }))}</p>
        </Dialog>
      )}
      <PrintSheet title={title} text={() => text.current} />
    </Page>
  );
}

function Numbers({ sample, onDone }: { sample: Sample; onDone: () => void }) {
  const say = useSay(), { announce } = useTell();
  const kinds = Object.values(sample.range).reduce((a, b) => a + b, 0), words = sample.words ?? 0;
  useEffect(() => announce({ hi: "सत्र पूरा हुआ", en: "The session is over" }), [announce]);
  const figures: [string, Bi][] = [
    [String(sample.words_per_minute ?? 0), { hi: "शब्द हर मिनट", en: "words a minute" }],
    [sample.accuracy === null || sample.accuracy === undefined ? "–" : `${Math.round(sample.accuracy * 100)}%`, { hi: "बिना गलती के", en: "without a mistake" }],
    [String(kinds), { hi: "तरह के रूप", en: "kinds of forms" }],
  ];
  return (
    <div className={css.done}>
      <h2 className="display">{say({ hi: "सत्र पूरा हुआ", en: "The session is over" })}</h2>
      <p>{say(words ? count(words, { hi: "आपने अपने दम पर {n} शब्द लिखे। आपका लिखा सहेजा गया है।", en: "You wrote {n} words on your own. Your text is saved." }, { hi: "आपने अपने दम पर 1 शब्द लिखा। आपका लिखा सहेजा गया है।", en: "You wrote 1 word on your own. Your text is saved." }) : { hi: "इस बार कुछ लिखा नहीं गया। कोई बात नहीं, जब चाहें फिर शुरू करें।", en: "Nothing was written this time. That is all right; start again whenever you like." })}</p>
      {words > 0 && <dl className={css.figures}>{figures.map(([n, name]) => <div key={name.en}><dt>{say(name)}</dt><dd>{n}</dd></div>)}</dl>}
      {words > 0 && sample.accuracy == null && <p className="muted">{say({ hi: "गलतियों की गिनती अभी नहीं हो पाई; वह बाद में प्रगति में दिखेगी।", en: "The mistakes could not be counted yet; the number will appear in your progress." })}</p>}
      {sample.late && <p className="muted">{say({ hi: "जो समय के भीतर सहेजा गया था, वही गिना गया है। बाकी पाठ भी सुरक्षित है।", en: "Only what was saved in time was counted. The rest of the text is kept too." })}</p>}
      <div className={css.next}>
        <Button kind="main" after="arrow" onClick={onDone}>{say({ hi: "अब मदद के साथ देखें", en: "Go on with help" })}</Button>
        <ButtonLink to="/progress" icon="progress">{say({ hi: "अपनी प्रगति देखें", en: "See your progress" })}</ButtonLink>
      </div>
    </div>
  );
}
