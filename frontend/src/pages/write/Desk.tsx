/** The writing desk: the text in the middle, its tools around it, and beside it one panel at a time. */
import { redo, redoDepth, undo, undoDepth } from "@codemirror/commands";
import type { EditorView } from "@codemirror/view";
import { useEffect, useLayoutEffect, useRef, useState } from "react";
import { Link, useLocation } from "wouter";
import lotus from "@/assets/art/lotus.webp";
import type { Bi, Edit, Fix } from "@/api/shapes";
import { Button } from "@/parts/Button";
import { Dialog } from "@/parts/Dialog";
import { Icon } from "@/parts/Icon";
import { LotusRule } from "@/parts/Ornament";
import { useTell } from "@/parts/Toast";
import { usePhone } from "@/parts/usePhone";
import SideDictionary from "@/pages/dictionary/SideDictionary";
import WordPanel from "@/pages/words/WordPanel";
import { Page } from "@/shell/Page";
import { WRITE } from "@/shell/sections";
import { count, fill, useSay } from "@/text/language";
import { points } from "@/text/points";
import { useDockedWord, type ChosenForm, type WordRef } from "@/word/word";
import { CopyMenu } from "./CopyMenu";
import css from "./Desk.module.css";
import { chosenOf, latinAtCaret, marksOf, replace, reveal, show } from "./editor";
import { withForm } from "./insert";
import type { Change, Level, Mark } from "./marks";
import { Add } from "./panels/Add";
import { Build } from "./panels/Build";
import { Change as ChangePanel } from "./panels/Change";
import { MarkPanel } from "./panels/MarkPanel";
import { LEVELS, Results } from "./panels/Results";
import { Readings, SentenceWords } from "./panels/SentenceWords";
import { NAMES, type Desk as Around, type Place } from "./panels/shared";
import { SentenceTools, Start } from "./panels/Start";
import type { Saver } from "./saver";
import { Clash, SaveNotice, SaveWord } from "./SaveState";
import { Surface } from "./Surface";
import { countsOf, sentenceAt, type SentenceAt, type Span } from "./text";
import { KindMenu, Title } from "./Title";
import { Toolbar, type Script } from "./Toolbar";
import { useArt } from "./useArt";
import { useBeside } from "./useBeside";
import { marksText, useCheck } from "./useCheck";
import { useDraft } from "./useDraft";
import { useFull } from "./useFull";
import { useSentence } from "./useSentence";
import { PrintSheet, useTake } from "./useTake";

interface Now { text: string; head: number; marks: readonly Mark[]; undo: boolean; redo: boolean; latin: boolean }
const ORDER: Level[] = ["error", "check", "suggestion", "unknown"];
const isMark = (p: Place | undefined): p is { mark: string } => typeof p === "object";
export const countsText = ({ words, sentences }: { words: number; sentences: number }) => ({
  words: count(words, { hi: "{n} शब्द", en: "{n} words" }, { hi: "1 शब्द", en: "1 word" }),
  sentences: count(sentences, { hi: "{n} वाक्य", en: "{n} sentences" }, { hi: "1 वाक्य", en: "1 sentence" }),
});

export function Desk({ saver, restored }: { saver: Saver; restored: boolean }) {
  const say = useSay(), { tell, announce } = useTell(), [, go] = useLocation();
  const { state, title, kind, change } = useDraft(saver);
  const editor = useRef<EditorView>(null), room = useRef<HTMLDivElement>(null), offerNow = useRef<() => void>(null);
  const beside = useBeside(room), phone = usePhone(), [full, toggleFull] = useFull();
  const [now, setNow] = useState<Now>(() => ({ text: saver.now.text, head: saver.now.text.length, marks: [], undo: false, redo: false, latin: false }));
  const { text, marks } = now, empty = !text.trim(), counts = countsOf(text);
  const check = useCheck(editor, true), take = useTake(editor, title);
  const { word, open: openPanel, close: closeWord } = useDockedWord(), tinted = useRef<WordRef>(null);
  const [offer, setOffer] = useState(true), [script, setScript] = useState<Script>("deva"), [asking, setAsking] = useState(false);
  // The panels opened one from another. On a wide screen the last one closed shows the one before.
  const [places, setPlaces] = useState<Place[]>(["start"]), place = places[places.length - 1], sentence = useSentence(text, now.head, place);
  const art = useArt(text), scrolled = useRef(0);
  const lastDoc = useRef<EditorView["state"]["doc"]>(null), lastText = useRef(text);

  const update = (view: EditorView, typed: boolean) => {
    const { doc, selection } = view.state, same = doc === lastDoc.current, letters = same ? lastText.current : doc.toString();
    if (!same) {
      [lastDoc.current, lastText.current] = [doc, letters];
      if (letters !== saver.now.text) (change({ text: letters }), check.rest());
    }
    const latin = latinAtCaret(view) !== null;
    if (typed && latin) setScript("latin");
    else if (typed && /[\u0900-\u097f]/.test(letters.slice(Math.max(0, selection.main.head - 1), selection.main.head))) setScript("deva");
    setNow({ text: letters, head: selection.main.head, marks: marksOf(view), undo: undoDepth(view.state) > 0, redo: redoDepth(view.state) > 0, latin });
  };

  // -------------------------------------------------------------- the panels
  useEffect(() => setPlaces(old => (beside ? (old.length ? old : ["start"]) : [])), [beside]);
  const goTo = (to: Place) => {
    closeWord();
    setPlaces(old => {
      const at = old.findIndex(p => p === to || (isMark(p) && isMark(to)));
      return [...(at < 0 ? old : old.slice(0, at)), to];
    });
  };
  /** From the buttons around the text, not from another panel. */
  const openPlace = (to: Place) => (closeWord(), setPlaces(beside ? ["start", to] : [to]));
  const close = () => setPlaces(old => (beside ? old.slice(0, -1) : []));
  const mark = isMark(place) ? marks.find(m => m.id === place.mark) : undefined;
  useEffect(() => {
    if (isMark(place) && !mark) setPlaces(old => old.filter(p => !isMark(p)));
  }, [place, mark]);
  const active = word ? null : (mark?.id ?? null);
  useEffect(() => {
    if (!editor.current) return;
    show.active(editor.current, active);
    if (mark && active && !phone) reveal(editor.current, mark);
  }, [active]); // eslint-disable-line -- the mark moves while the person types; the page must not follow it
  useEffect(() => {
    if (word !== tinted.current && editor.current) show.chosen(editor.current, null);
  }, [word]);

  const openWord = (ref: WordRef, at: Span) => {
    tinted.current = ref;
    openPanel(ref);
    if (editor.current) (show.chosen(editor.current, at), reveal(editor.current, at));
  };
  /** A word of the text itself: its mark, if it has one, or else its details. */
  const openInText = (at: SentenceAt) => {
    if (!at.text) return announce({ hi: "कर्सर किसी शब्द पर नहीं है", en: "The cursor is not on a word" });
    const marked = marks.filter(m => [m, ...m.related].some(p => p.from < at.to && p.to > at.from)).sort((a, b) => ORDER.indexOf(a.level) - ORDER.indexOf(b.level))[0];
    if (marked && marked.id !== mark?.id) return openPlaces(["results", { mark: marked.id }]);
    const around = sentenceAt(lastText.current, at.from);
    if (around) openWord({ text: at.text, line: around.text, at: points(around.text).fromJs(at.from - around.from) }, at);
  };
  const openPlaces = (to: Place[]) => (closeWord(), setPlaces(beside ? ["start", ...to] : to.slice(-1)));
  /** A word of the sentence a panel speaks of. */
  const openInSentence = (ref: WordRef) => {
    const from = sentence && ref.line === sentence.text && ref.at !== undefined ? sentence.from + points(sentence.text).toJs(ref.at) : null;
    if (from === null) openPanel(ref);
    else openWord(ref, { from, to: from + ref.text.length });
  };

  // -------------------------------------------------------------- changing the text
  const done = (said: Bi) => (beside ? announce(said) : (setPlaces([]), closeWord(), tell(said)));
  const changed: Bi = { hi: "पाठ इस बीच बदल गया। फिर कोशिश करें।", en: "The text has changed meanwhile. Try again." };
  const edit: Around["edit"] = (from, context, edits: readonly Edit[], said) => {
    const view = editor.current, at = points(context);
    if (!view) return;
    if (view.state.sliceDoc(from, from + context.length) !== context) return tell(changed);
    replace(view, edits.map(e => ({ from: from + at.toJs(e.start), to: from + at.toJs(e.end), insert: e.text })));
    done(said);
  };
  const add: Around["add"] = built => {
    const view = editor.current;
    if (!view) return;
    const { doc, selection: { main } } = view.state, here = sentenceAt(doc.toString(), main.head), line = doc.lineAt(main.head);
    const at = here && line.text.trim() ? here.to : main.head;
    // Someone who gives each sentence a line of its own gets one here too.
    const alone = here && doc.lineAt(here.from).text.trim() === here.text && doc.lines > 1;
    replace(view, [{ from: at, to: at, insert: !line.text.trim() ? built : `${alone ? "\n" : " "}${built}` }]);
    change({ helped: true });
    done({ hi: "वाक्य पाठ में जुड़ गया", en: "The sentence is in your text" });
  };
  const onFix = (changes: Change[], fix: Fix) => {
    if (!editor.current) return;
    replace(editor.current, changes);
    if (beside) setPlaces(["start", "results"]);
    done(fill({ hi: "बदल दिया: {what}", en: "Changed: {what}" }, { what: say(fix.label) }));
  };
  const onLeave = (left: Mark) => {
    check.dismiss(left);
    if (editor.current) show.marks(editor.current, marksOf(editor.current).filter(m => m.id !== left.id));
  };
  const insertForm = async (form: ChosenForm) => {
    const view = editor.current;
    if (!view) return;
    const before = view.state.doc, all = before.toString(), at = word === tinted.current ? chosenOf(view) : null, caret = at?.to ?? view.state.selection.main.head;
    const line = before.lineAt(caret), around = line.text.trim() ? sentenceAt(all, caret) : null, from = around?.from ?? caret, was = around?.text ?? "";
    const { text: made, replaced } = await withForm(was, caret - from, form, at ? { from: at.from - from, to: at.to - from } : undefined);
    if (!view.state.doc.eq(before)) return tell(changed);
    // Only what differs is replaced, so that marks elsewhere in the sentence stay.
    let start = 0, end = 0;
    while (start < made.length && made[start] === was[start]) start += 1;
    while (end < Math.min(made.length, was.length) - start && made[made.length - 1 - end] === was[was.length - 1 - end]) end += 1;
    replace(view, [{ from: from + start, to: from + was.length - end, insert: made.slice(start, made.length - end) }]);
    done(fill(replaced ? { hi: "अब यहाँ “{word}” है", en: "“{word}” now stands here" } : { hi: "“{word}” वाक्य में जुड़ गया", en: "“{word}” is now in the sentence" }, { word: form.text.deva }));
  };
  const runCheck = async () => {
    if (empty) return;
    if (beside) openPlace("results");
    const finished = await check.run();
    if (!finished && !beside) setPlaces([]);
  };

  const desk: Around = { sentence, go: goTo, open: openInSentence, edit, add, close, over: !beside };
  const clean = check.last !== null && check.last.text === text && !marks.length && !check.busy;
  const levels = ORDER.filter(l => marks.some(m => m.level === l));
  const taken = () => {
    const view = editor.current;
    if (view && view.state.doc.toString() !== saver.now.text) replace(view, [{ from: 0, to: view.state.doc.length, insert: saver.now.text }]);
    change({ title: saver.now.title });
  };
  const panel = word ? <WordPanel word={word} onClose={closeWord} over={!beside} onInsert={form => void insertForm(form)} />
    : mark ? <MarkPanel key={mark.id} desk={desk} mark={mark} marks={marks} text={text} onFix={onFix} onLeave={onLeave} />
    : place === "start" ? <Start desk={desk} />
    : place === "tools" ? <SentenceTools desk={desk} />
    : place === "results" ? <Results desk={desk} check={check} marks={marks} text={text} />
    : place === "words" ? <SentenceWords desk={desk} />
    : place === "readings" ? <Readings desk={desk} />
    : place === "add" ? <Add desk={desk} before={sentence ? text.slice(0, sentence.from) : ""} />
    : place === "change" ? <ChangePanel desk={desk} />
    : place === "build" ? <Build desk={desk} />
    : place === "dictionary" ? <SideDictionary onClose={close} onPick={openPanel} />
    : null;
  const { words, sentences } = countsText(counts), covered = !beside && !!panel && !empty;
  // On a phone only a strip of the text shows above a sheet: the line it speaks of. Afterwards the page stands where it was.
  useLayoutEffect(() => {
    const view = editor.current, place = art.scroll.current;
    if (!phone || !view || !place) return;
    if (covered) reveal(view, chosenOf(view) ?? mark ?? sentence ?? { from: now.head, to: now.head }, "start");
    else place.scrollTop = scrolled.current;
  }, [covered, phone, place, word]); // eslint-disable-line -- only when another panel opens, not while the text changes

  return (
    <Page title={WRITE.name} status={<SaveWord state={state} />} full>
      <div ref={room} className={`${css.desk} ${beside && panel ? css.two : ""} ${beside ? "" : css.small} ${covered ? css.covered : ""}`} data-bare={full ? "all" : undefined}>
        <section className={css.sheet} aria-label={say({ hi: "लिखने की मेज़", en: "Writing desk" })}>
          <h1 className="sr-only">{title || say(WRITE.name)}</h1>
          <Toolbar small={!beside} piece={saver.piece} text={text} take={take} script={offer ? script : "deva"} full={full} onFull={toggleFull}
            undo={now.undo ? () => editor.current && undo(editor.current) : null} redo={now.redo ? () => editor.current && redo(editor.current) : null}
            onScript={s => (setScript(s), setOffer(s === "latin"), editor.current?.focus())} onConvert={now.latin ? () => (setOffer(true), offerNow.current?.()) : null}
            onAlone={() => setAsking(true)} onDictionary={() => openPlace("dictionary")} />
          <SaveNotice saver={saver} state={state} restored={restored} />
          <Clash saver={saver} state={state} onTaken={taken} />
          <div className={css.paper}>
            <div className={css.scroll} data-scroll ref={art.scroll} onScroll={e => { if (!covered) scrolled.current = e.currentTarget.scrollTop; }}>
              <div className={css.head}>
                <Title title={title} onChange={t => change({ title: t })} onDone={() => editor.current?.focus()} />
                <KindMenu kind={kind} piece={saver.piece} onChange={k => change({ kind: k })} />
              </div>
              <LotusRule small={!beside} className={css.rule} />
              <div className={css.text}>
                <Surface text={saver.now.text} editor={editor} offer={offer} offerNow={offerNow} clip={take.clip} update={update} open={openInText} check={() => void runCheck()} save={() => void saver.save()} />
                {empty && <p className={css.start}>{say({ hi: "देवनागरी या अंग्रेज़ी अक्षरों में लिख सकते हैं।", en: "Type in Devanagari or Latin letters." })}</p>}
                {empty && !beside && <div className={css.begin}><Button kind="soft" icon="plus" onClick={() => openPlace("build")}>{say(NAMES.build.name)}</Button><Button kind="soft" icon="paste" onClick={() => void take.paste()}>{say({ hi: "पेस्ट करें", en: "Paste" })}</Button></div>}
              </div>
              {/* A press on the empty paper goes on where the text ends. */}
              <div className={css.rest} onMouseDown={e => {
                e.preventDefault();
                editor.current?.focus();
                editor.current?.dispatch({ selection: { anchor: editor.current.state.doc.length } });
              }} />
            </div>
            <img ref={art.picture} src={lotus} alt="" className={`${css.art} ${art.hidden || (!beside && levels.length > 0) ? css.gone : ""}`} width={620} height={930} />
          </div>
          {!beside && (levels.length > 0 || clean) && (
            <div className={css.found}>
              {clean ? <p className={css.clean} role="status"><Icon name="done" size={20} />{say({ hi: "कोई गलती नहीं मिली", en: "No issues found" })}</p> : (
                <>
                  <div className={css.levels}>{levels.map(l => <button key={l} type="button" className={css[l]} onClick={() => openPlaces(["results", { mark: marks.find(m => m.level === l)!.id }])}><Icon name={LEVELS[l].icon} size={18} />{say(LEVELS[l].short)}</button>)}</div>
                  <Button kind="soft" icon="layers" onClick={() => openPlace("results")}>{say(fill({ hi: "{marks} देखें", en: "See {marks}" }, { marks: say(marksText(marks.length)) }))}</Button>
                  <img src={lotus} alt="" className={css.twig} width={620} height={930} />
                </>
              )}
            </div>
          )}
          <div className={css.counts}>
            <p>{say(words)}{counts.sentences > 0 && ` · ${say(sentences)}`}</p>
            {beside && marks.length > 0 && place !== "results" && !mark && <button type="button" className={css.quiet} onClick={() => openPlace("results")}>{say(marksText(marks.length))}</button>}
            {beside ? saver.piece && <Link href={`/pieces/${saver.piece.id}/versions`} className={`${css.quiet} ${css.first}`}><Icon name="review" size={20} /><span>{say({ hi: "पुराने संस्करण", en: "Version history" })}</span></Link> : !empty && <CopyMenu take={take} text={text} up />}
          </div>
          <footer className={css.foot}>
            <button type="button" className={css.quiet} onClick={() => openPlace("words")}><Icon name="split" size={20} /><span>{say(beside ? NAMES.words.name : { hi: "शब्दार्थ", en: "Words" })}</span></button>
            <button type="button" className={css.quiet} aria-expanded={place === "tools"} onClick={() => openPlace("tools")}><Icon name="tools" size={20} /><span>{say(beside ? { hi: "वाक्य के औज़ार", en: "Sentence tools" } : { hi: "वाक्य", en: "Sentence" })}</span><Icon name="down" size={18} /></button>
            <Button kind="main" icon="done" className={css.checkButton} busy={check.busy} disabled={empty} onClick={() => void runCheck()}>{say(check.busy ? { hi: "जाँच रहा है…", en: "Checking…" } : { hi: "जाँचें", en: "Check" })}</Button>
          </footer>
        </section>
        {panel && (beside ? <div className={css.panel}>{panel}</div> : <div className={css.over}>{panel}</div>)}
      </div>
      {asking && (
        <Dialog title={{ hi: "15 मिनट, बिना मदद के", en: "15 minutes, without help" }} onClose={() => setAsking(false)} buttons={
          <>
            <Button onClick={() => setAsking(false)}>{say({ hi: "अभी नहीं", en: "Not now" })}</Button>
            <Button kind="main" icon="timer" onClick={() => go("/write?alone=1")}>{say({ hi: "अभी शुरू करें", en: "Start now" })}</Button>
          </>
        }>
          <p>{say({ hi: "एक नया खाली पन्ना खुलेगा और घड़ी तुरंत चलने लगेगी। तब तक जाँच, शब्दकोश और सुझाव बंद रहेंगे। जो लिखेंगे, वह हमेशा की तरह सहेजा जाएगा, और अंत में आप देखेंगे कि अपने दम पर कितना लिख पाते हैं।", en: "A new empty page opens and the clock starts at once. Until it ends, checking, the dictionary and suggestions are off. What you write is saved as always, and at the end you see how much you can write on your own." })}</p>
        </Dialog>
      )}
      <PrintSheet title={title} text={() => lastText.current} />
    </Page>
  );
}
