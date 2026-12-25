/** What is told about a piece, and its words and translations: two pages over the same unsaved changes. */
import { useEffect, useRef } from "react";
import { useLocation, useSearch } from "wouter";
import type { Bi, Gloss, Piece } from "@/api/shapes";
import { Button, IconButton } from "@/parts/Button";
import { Choice } from "@/parts/Choice";
import { Field } from "@/parts/Field";
import { Icon } from "@/parts/Icon";
import { Notice } from "@/parts/Notice";
import { Line } from "@/parts/Sanskrit";
import { SanskritField } from "@/parts/SanskritField";
import { Await } from "@/parts/States";
import { Page } from "@/shell/Page";
import { PIECES } from "@/shell/sections";
import { hasDevanagari, iast } from "@/text/iast";
import { fill, useDate, useSay } from "@/text/language";
import { ClashView } from "./Clash";
import type { Changes, Field as Name } from "./merge";
import { placeOf } from "./named";
import css from "./Pieces.module.css";
import { PieceSide } from "./Side";
import { useDetails, type EditedDetails } from "./unsaved";

export const NAMES: Record<Name, Bi> = {
  title: { hi: "शीर्षक", en: "Title" },
  author: { hi: "लेखक", en: "Author" },
  place: { hi: "स्थान", en: "Place" },
  audience: { hi: "किसके लिए?", en: "For whom?" },
  purpose: { hi: "क्यों लिखा?", en: "Purpose" },
  vikrama_date: { hi: "विक्रम संवत् की तिथि", en: "Vikrama date" },
  glosses: { hi: "शब्दों पर टिप्पणी", en: "Notes on words" },
  explanation: { hi: "अपनी व्याख्या", en: "My explanation" },
  translation_hi: { hi: "हिन्दी अनुवाद", en: "Hindi translation" },
  translation_en: { hi: "अंग्रेज़ी अनुवाद", en: "English translation" },
};

type Tab = "details" | "words";
export function DetailsPage({ id, tab }: { id: string; tab: Tab }) {
  const say = useSay(), [, go] = useLocation(), asked = new URLSearchParams(useSearch());
  const edited = useDetails(id);
  const preserving = asked.has("preserve"), wanted = asked.get("field"), form = useRef<HTMLFormElement>(null), there = !!edited.shown;
  // Someone who came to fill in one missing thing begins there.
  useEffect(() => {
    if (there && wanted) form.current?.querySelector<HTMLElement>(`[name="${CSS.escape(wanted)}"]`)?.focus();
  }, [there, wanted]);
  const saved = (ok: boolean) => ok && preserving && go(placeOf(id, "/preserve"));
  const save = async () => saved(await edited.save());
  return (
    <Page title={PIECES.name} back={preserving ? placeOf(id, "/preserve") : "/pieces"} status={<Status edited={edited} />}>
      <h1 className={`display ${css.title}`}>{say({ hi: "रचना का विवरण", en: "Piece details" })}</h1>
      <Await of={edited.loaded}>
        {piece => (
          <div className="columns">
            <form ref={form} className={`card ${css.sheet}`} noValidate onSubmit={e => (e.preventDefault(), void save())}>
              <Choice label={say({ hi: "भाग", en: "Part" })} value={tab} onChange={t => go(placeOf(id, (t === "words" ? "/words" : "") + (preserving ? "?preserve" : "")), { replace: true })}
                options={[{ value: "details", label: say({ hi: "परिचय", en: "Details" }) }, { value: "words", label: say({ hi: "शब्द और अनुवाद", en: "Notes and text" }) }]} />
              {edited.found && edited.state.at === "unsaved" && (
                <Notice tone="check" title={{ hi: "पिछली बार के बदलाव अभी सहेजे नहीं गए थे", en: "Changes from last time were not saved yet" }}>
                  <p>{say({ hi: "वे नीचे मौजूद हैं। सहेजें, या छोड़ दें।", en: "They are here below. Save them, or drop them." })}</p>
                  <div><Button icon="undo" onClick={edited.discard}>{say({ hi: "ये बदलाव छोड़ दें", en: "Drop these changes" })}</Button></div>
                </Notice>
              )}
              {edited.state.at === "clash" ? <ClashView clash={edited.state.clash} mine={edited.mine} onSettle={async chosen => saved(await edited.settle(chosen))} /> : (
                <>
                  {tab === "details" ? <About shown={edited.shown!} change={edited.change} /> : <Words shown={edited.shown!} change={edited.change} />}
                  <div className={`${css.save} ${edited.dirty ? css.near : ""}`}>
                    {edited.state.at === "failed" && (
                      <Notice tone="error" live>
                        <p>{say(edited.state.problem.say)}</p>
                        <p>{say({ hi: "आपका लिखा इसी ब्राउज़र में रखा है। थोड़ी देर में फिर सहेजें।", en: "What you typed is kept in this browser. Save again in a moment." })}</p>
                      </Notice>
                    )}
                    <Button type="submit" kind="main" after="check" wide busy={edited.state.at === "saving"} disabled={!edited.dirty}>{say({ hi: "सहेजें", en: "Save details" })}</Button>
                  </div>
                </>
              )}
            </form>
            <PieceSide piece={piece} />
          </div>
        )}
      </Await>
    </Page>
  );
}
const STATUS: Record<EditedDetails["state"]["at"], Bi> = {
  saved: { hi: "सहेजा हुआ", en: "Saved" },
  unsaved: { hi: "अभी सहेजा नहीं", en: "Not saved yet" },
  saving: { hi: "सहेजा जा रहा है…", en: "Saving…" },
  failed: { hi: "सहेजा नहीं गया", en: "Not saved" },
  clash: { hi: "आपका फ़ैसला चाहिए", en: "Waiting for your choice" },
};
function Status({ edited: { state, loaded } }: { edited: EditedDetails }) {
  const say = useSay();
  if (!loaded.data) return null;
  return <span className={`${css.status} ${state.at === "saved" || state.at === "saving" ? "" : css.open}`} role="status"><Icon name={state.at === "saved" ? "done" : state.at === "saving" ? "save" : "warn"} size={18} /><span>{say(STATUS[state.at])}</span></span>;
}

interface PartProps { shown: Piece; change: (what: Changes) => void }
function About({ shown, change }: PartProps) {
  const say = useSay(), date = useDate();
  return (
    <>
      <SanskritField name="title" label={say(NAMES.title)} value={shown.title} onType={title => change({ title })} />
      <Field name="author" label={say(NAMES.author)} value={shown.author} maxLength={300} onType={author => change({ author })} help={say({ hi: "पूरा नाम, जैसा आप सौ साल बाद भी पढ़ा जाना चाहें।", en: "Your full name, as it should be read in a hundred years." })} />
      <Field name="place" label={say(NAMES.place)} value={shown.place} maxLength={300} onType={place => change({ place })} help={say({ hi: "गाँव या शहर, राज्य और देश।", en: "Village or town, state and country." })} />
      <Field name="audience" label={say(NAMES.audience)} value={shown.audience} maxLength={300} onType={audience => change({ audience })} />
      <Field name="purpose" label={say(NAMES.purpose)} value={shown.purpose} rows={2} maxLength={2000} onType={purpose => change({ purpose })} />
      <Field name="vikrama_date" label={say(NAMES.vikrama_date)} value={shown.vikrama_date} maxLength={300} onType={vikrama_date => change({ vikrama_date })} help={say({ hi: "चाहें तो, जैसे पंचांग में लिखी है। प्रोग्राम इसे खुद नहीं निकालता।", en: "If you like, as your almanac gives it. The program does not work it out." })} />
      <p className="small muted">{say(fill({ hi: "शुरू {start} · बदला {last}", en: "Begun {start} · Changed {last}" }, { start: date(shown.created), last: date(shown.updated) }))}</p>
    </>
  );
}

const EMPTY: Gloss = { word: { slp1: "", deva: "", iast: "" }, meaning: { hi: "", en: "" } };
const typed = (text: string): Gloss["word"] => ({ slp1: "", deva: text, iast: hasDevanagari(text) ? iast(text) : text });
// The program keeps far longer texts; this only stops a paste gone wrong.
const LONGEST = 200_000;
function Words({ shown, change }: PartProps) {
  const say = useSay(), glosses = shown.glosses, list = useRef<HTMLDivElement>(null);
  const put = (at: number, gloss: Gloss) => change({ glosses: glosses.map((g, i) => (i === at ? gloss : g)) });
  const remove = (at: number) => {
    change({ glosses: glosses.filter((_, i) => i !== at) });
    list.current?.querySelector<HTMLElement>("[data-add]")?.focus();
  };
  const add = () => {
    change({ glosses: [...glosses, EMPTY] });
    requestAnimationFrame(() => list.current?.querySelector<HTMLElement>("fieldset:last-of-type input")?.focus());
  };
  return (
    <>
      <details className={css.more}>
        <summary>{say({ hi: "रचना का पाठ दिखाएँ", en: "Show the text of the piece" })}<Icon name="down" size={18} /></summary>
        <div className={css.text}>{shown.text.split("\n").map((line, i) => line.trim() && <Line key={i} of={line} size="form" />)}</div>
      </details>
      <div ref={list} className={css.glosses}>
        <h2 className={css.label}>{say(NAMES.glosses)}</h2>
        <p className="small muted">{say({ hi: "कठिन शब्द, लोगों के नाम और जगहें: आगे के पाठकों को इन्हीं में सबसे ज़्यादा मदद चाहिए होगी।", en: "Hard words, names of people and places: these are what later readers will need most help with." })}</p>
        {glosses.map((g, i) => (
          <fieldset key={i} className={css.gloss}>
            <legend className="sr-only">{say(fill({ hi: "शब्द {n}", en: "Word {n}" }, { n: i + 1 }))}</legend>
            <SanskritField label={say({ hi: "शब्द", en: "Word" })} value={g.word.deva} maxLength={200} onType={text => put(i, { ...g, word: typed(text) })} />
            <Field label={say({ hi: "हिन्दी अर्थ", en: "Meaning in Hindi" })} value={g.meaning.hi} lang="hi" maxLength={1000} onType={hi => put(i, { ...g, meaning: { ...g.meaning, hi } })} />
            <Field label={say({ hi: "अंग्रेज़ी अर्थ", en: "Meaning in English" })} value={g.meaning.en} lang="en" maxLength={1000} onType={en => put(i, { ...g, meaning: { ...g.meaning, en } })} />
            <IconButton icon="close" size={18} className={css.remove} label={say(fill({ hi: "{word} हटाएँ", en: "Remove {word}" }, { word: g.word.deva || say(fill({ hi: "शब्द {n}", en: "word {n}" }, { n: i + 1 })) }))} onClick={() => remove(i)} />
          </fieldset>
        ))}
        <div><Button kind="soft" icon="plus" name="glosses" data-add onClick={add}>{say({ hi: "शब्द जोड़ें", en: "Add a word" })}</Button></div>
      </div>
      <Field name="explanation" label={say(NAMES.explanation)} value={shown.explanation} rows={3} maxLength={LONGEST} onType={explanation => change({ explanation })} help={say({ hi: "जो पाठ में नहीं है पर समझने के लिए ज़रूरी है, जैसे उस समय क्या हो रहा था।", en: "What is not in the text but helps to understand it, such as what was happening then." })} />
      <Field name="translation_hi" label={say(NAMES.translation_hi)} value={shown.translation_hi} lang="hi" rows={3} maxLength={LONGEST} onType={translation_hi => change({ translation_hi })} />
      <Field name="translation_en" label={say(NAMES.translation_en)} value={shown.translation_en} lang="en" rows={3} maxLength={LONGEST} onType={translation_en => change({ translation_en })} />
    </>
  );
}
