/** Finishing a piece and making the lasting copy of it: what is there, who may use it, how it will look, and the folder. */
import { useEffect, useRef, useState, type ReactNode } from "react";
import { useSearchParams } from "wouter";
import { api, asProblem, type Problem } from "@/api/client";
import { changed, changePiece } from "@/api/pieces";
import type { Bi, Exported, Licence, Piece, Readiness } from "@/api/shapes";
import { forget, useGet } from "@/api/useGet";
import { Button, ButtonLink } from "@/parts/Button";
import { Choice } from "@/parts/Choice";
import { useCopy } from "@/parts/Copy";
import { CopyAs } from "@/parts/CopyAs";
import { Field } from "@/parts/Field";
import { Icon } from "@/parts/Icon";
import { Notice } from "@/parts/Notice";
import { Row, Rows } from "@/parts/Rows";
import { SideCard } from "@/parts/SideCard";
import { Await } from "@/parts/States";
import { browserShelf } from "@/pages/write/shelf";
import { unsaved } from "@/pages/write/saver";
import { useSettings } from "@/settings/settings";
import { Page } from "@/shell/Page";
import { PIECES } from "@/shell/sections";
import { count, fill, useDate, useSay } from "@/text/language";
import { placeOf, Title } from "./named";
import { explained, packagesOf } from "./package";
import css from "./Pieces.module.css";
import { unsavedIn } from "./unsaved";

const STEPS = ["check", "licence", "preview"] as const;
type Step = (typeof STEPS)[number];
const STEP_NAMES: Record<Step, Bi> = { check: { hi: "विवरण", en: "Check details" }, licence: { hi: "लाइसेंस", en: "Licence" }, preview: { hi: "पूर्वावलोकन", en: "Preview" } };
const isStep = (x: string | null): x is Step => STEPS.some(s => s === x);

export function PreservePage({ id }: { id: string }) {
  const say = useSay(), piece = useGet("/pieces/{piece_id}", { path: { piece_id: id } });
  const [asked, ask] = useSearchParams(), wanted = asked.get("step"), step = isStep(wanted) ? wanted : "check";
  const [made, setMade] = useState<Exported>(), top = useRef<HTMLHeadingElement>(null), first = useRef(true);
  const go = (next: Step) => ask(next === "check" ? {} : { step: next });
  const place = made ? "made" : step;
  // The next step begins at its top, also for someone who cannot see that the page changed.
  useEffect(() => {
    if (!first.current) top.current?.focus();
    first.current = false;
  }, [place]);
  return (
    <Page title={PIECES.name} back={step === "check" || made ? placeOf(id) : placeOf(id, step === "preview" ? "/preserve?step=licence" : "/preserve")}>
      <h1 ref={top} tabIndex={-1} className={`display ${css.title}`}>{say(made ? { hi: "रचना सुरक्षित है", en: "Package saved" } : { hi: "पूरा करके सहेजें", en: "Finish and preserve" })}</h1>
      <Await of={piece}>
        {p => (
          <div className="columns">
            <div className={css.main}>
              <section className={`card ${css.sheet}`}>
                {made ? <Made of={made} piece={p} onAgain={() => setMade(undefined)} /> : (
                  <>
                    <Progress step={step} />
                    {step === "check" && <Check piece={p} onNext={() => go("licence")} />}
                    {step === "licence" && <Terms piece={p} onNext={() => go("preview")} />}
                    {step === "preview" && <Look piece={p} onMade={setMade} onLicence={() => go("licence")} />}
                  </>
                )}
              </section>
              {step === "check" && !made && <Earlier piece={p} />}
            </div>
            <Included piece={p} />
          </div>
        )}
      </Await>
    </Page>
  );
}
function Progress({ step }: { step: Step }) {
  const say = useSay(), at = STEPS.indexOf(step) + 1;
  return (
    <div className={css.progress}>
      <p>{at} / {STEPS.length} · {say(STEP_NAMES[step])}</p>
      <div className={css.track} aria-hidden="true"><span style={{ width: `${(at / STEPS.length) * 100}%` }} /></div>
    </div>
  );
}

const ON_WORDS = ["translation_hi", "translation_en", "glosses", "explanation"];
/** Where each missing thing is filled in. */
const mend = (id: string, field: string) => (field === "text" ? `/write/${encodeURIComponent(id)}` : placeOf(id, `${ON_WORDS.includes(field) ? "/words" : ""}?preserve&field=${field}`));

function Check({ piece, onNext }: { piece: Piece; onNext: () => void }) {
  const say = useSay(), ready = useGet("/pieces/{piece_id}/readiness", { path: { piece_id: piece.id } });
  return (
    <>
      <h2><Title of={piece} size="emphasis" /></h2>
      <NotSaved piece={piece} />
      <Await of={ready}>
        {r => {
          const lines = r.lines.filter(l => l.field !== "licence"), missing = lines.filter(l => !l.filled), blocked = missing.some(l => l.needed);
          return (
            <>
              <p className="muted">{say(missing.length ? count(missing.length, { hi: "{n} विवरण अभी बाकी हैं।", en: "{n} details are missing." }, { hi: "एक विवरण अभी बाकी है।", en: "One detail is missing." }) : { hi: "सब कुछ भरा है।", en: "Everything is filled in." })}
                {!blocked && missing.length > 0 && ` ${say({ hi: "आप इनके बिना भी आगे बढ़ सकते हैं।", en: "You can also go on without." })}`}</p>
              {missing.length > 0 && <Rows>{missing.map(l => <CheckLine key={l.field} line={l} to={mend(piece.id, l.field)} />)}</Rows>}
              <div className={css.there}><Rows>{lines.filter(l => l.filled).map(l => <CheckLine key={l.field} line={l} to={mend(piece.id, l.field)} />)}</Rows></div>
              {blocked && <Notice tone="check"><p>{say({ hi: "पहले कुछ लिखें। खाली रचना से प्रति नहीं बनती।", en: "Write something first. No copy can be made of an empty piece." })}</p></Notice>}
              <Button kind="main" after="arrow" wide disabled={blocked} onClick={onNext}>{say({ hi: "लाइसेंस चुनें", en: "Choose licence" })}</Button>
            </>
          );
        }}
      </Await>
    </>
  );
}
function CheckLine({ line, to }: { line: Readiness; to: string }) {
  const say = useSay();
  return <Row icon={line.filled ? "done" : "warn"} tone={line.filled ? "good" : "check"} title={<>{say(line.title)}<span className="sr-only">: {say(line.filled ? { hi: "भरा है", en: "filled in" } : { hi: "बाकी है", en: "missing" })}</span></>} more={line.filled ? undefined : say(line.why)} after={line.filled ? "next" : "plus"} to={to} />;
}
/** What was typed but could not be saved would be missing in the copy. */
function NotSaved({ piece }: { piece: Piece }) {
  const say = useSay(), text = !!unsaved(browserShelf(), piece), details = unsavedIn(piece.id)[0];
  if (!text && !details) return null;
  return (
    <Notice tone="check" title={{ hi: "कुछ बदलाव अभी सहेजे नहीं गए", en: "Some changes are not saved yet" }}>
      <p>{say({ hi: "वे इस प्रति में नहीं आएँगे। पहले उन्हें सहेज लें।", en: "They would be missing in this copy. Save them first." })}</p>
      <div><ButtonLink to={mend(piece.id, text || !details ? "text" : details)} icon="write">{say({ hi: "बदलाव देखें", en: "See the changes" })}</ButtonLink></div>
    </Notice>
  );
}

const PRIVATE = "";
function Terms({ piece, onNext }: { piece: Piece; onNext: () => void }) {
  const say = useSay(), licences = useGet("/licences"), [licence, setLicence] = useState(piece.licence);
  const [busy, setBusy] = useState(false), [problem, setProblem] = useState<Problem>();
  const next = async () => {
    setBusy(true);
    setProblem(undefined);
    try {
      if (licence !== piece.licence) await changePiece(piece.id, now => ({ ...now, licence }));
      onNext();
    } catch (e) {
      setProblem(asProblem(e));
      setBusy(false);
    }
  };
  return (
    <>
      <div>
        <h2 className="heading">{say({ hi: "कौन इस्तेमाल कर सकता है?", en: "Who can use this?" })}</h2>
        <p className="muted">{say({ hi: "चुनें कि आज और आपके बाद लोग इस रचना के साथ क्या कर सकते हैं।", en: "Choose what people may do with this piece, today and after you." })}</p>
      </div>
      <Await of={licences}>
        {all => {
          const chosen = all.find(l => l.id === licence);
          return (
            <>
              <div className={css.licences}>
                <Choice look="chips" label={say({ hi: "शर्तें", en: "Terms" })} value={licence} onChange={setLicence} options={[
                  { value: PRIVATE, label: <Term chosen={licence === PRIVATE} name={say({ hi: "निजी · सभी अधिकार सुरक्षित", en: "Private · All rights reserved" })}
                    allows={say({ hi: "पढ़ना सबके लिए खुला है, पर नकल करने, छापने या अनुवाद करने से पहले आपसे, और बाद में आपके वारिसों से, पूछना होगा।", en: "Anyone you give it to may read it. To copy, print or translate it they must ask you, and later your heirs." })} /> },
                  ...all.map(l => ({ value: l.id, label: <Term chosen={licence === l.id} name={say(l.name)} id={l.id} allows={say(l.allows)} hard={!l.good_for_lasting} /> })),
                ]} />
              </div>
              {chosen ? (
                <Notice tone="check" live>
                  <p>{say({ hi: "सार्वजनिक लाइसेंस देने के बाद आप उसे वापस नहीं ले सकते।", en: "Once you grant a public licence, you cannot withdraw it." })}</p>
                  <p><a className={css.link} href={chosen.url} target="_blank" rel="noreferrer">{say({ hi: "पूरा लाइसेंस पढ़ें (इंटरनेट पर)", en: "Read the whole licence (online)" })}</a></p>
                </Notice>
              ) : <Notice tone="calm"><p>{say({ hi: "यह भी ठीक है, और बाद में बदला जा सकता है। पर ध्यान रहे: अगर आगे कोई पूछने के लिए न मिले, तो लोग शायद इसे दोबारा न छाप सकें।", en: "This is fine too, and you can change it later. But if one day nobody is left to ask, people may not be able to print it again." })}</p></Notice>}
            </>
          );
        }}
      </Await>
      {problem && <Notice tone="error" live><p>{say(problem.say)}</p></Notice>}
      <Button kind="main" after="arrow" wide busy={busy} onClick={() => void next()}>{say({ hi: "पूर्वावलोकन", en: "Preview" })}</Button>
    </>
  );
}
function Term({ chosen, name, id, allows, hard }: { chosen: boolean; name: string; id?: Licence["id"]; allows: string; hard?: boolean }) {
  const say = useSay();
  return (
    <span className={css.term}>
      <span className={css.termName}>{chosen && <Icon name="done" size={18} />}{name}{id && <span className="small muted">{id}</span>}</span>
      <span className={css.allows}>{allows}</span>
      {hard && <span className={css.hard}>{say({ hi: "लंबे समय के लिए कम अच्छा", en: "Less suited to lasting" })}</span>}
    </span>
  );
}

function Look({ piece, onMade, onLicence }: { piece: Piece; onMade: (made: Exported) => void; onLicence: () => void }) {
  const say = useSay(), date = useDate(), { settings } = useSettings();
  const preview = useGet("/pieces/{piece_id}/preview", { path: { piece_id: piece.id } }), ready = useGet("/pieces/{piece_id}/readiness", { path: { piece_id: piece.id } }).data;
  const [folder, setFolder] = useState(settings.export_folder), [open, setOpen] = useState(false);
  const [busy, setBusy] = useState(false), [problem, setProblem] = useState<Problem>();
  const make = async () => {
    setBusy(true);
    setProblem(undefined);
    try {
      changed(await api.post("/pieces/{piece_id}/finish", { path: { piece_id: piece.id }, body: { licence: null } }));
      const made = await api.post("/pieces/{piece_id}/export", { path: { piece_id: piece.id }, body: { folder: folder.trim() } });
      forget("/packages");
      onMade(made);
    } catch (e) {
      const found = asProblem(e);
      if (found.code === "export.bad_folder") setOpen(true);
      setProblem(found);
      setBusy(false);
    }
  };
  return (
    <>
      <div className={css.previewHead}>
        <div>
          <h2><Title of={piece} size="emphasis" /></h2>
          <p className="muted">{[piece.author, piece.place, date(piece.created)].filter(Boolean).join(" · ")}</p>
        </div>
        <CopyAs text={piece.text} short />
      </div>
      <Await of={preview} loading={{ hi: "पन्ना बन रहा है…", en: "Making the page…" }}>
        {p => (
          <>
            <iframe className={css.page} sandbox="" srcDoc={p.html} title={say({ hi: "पाठक इसे ऐसे देखेंगे", en: "How readers will see it" })} />
            {piece.status === "draft" && <p className="small muted">{say({ hi: "अभी इस पन्ने पर “मसौदा” लिखा है। पैकेज सहेजते ही रचना पूरी मानी जाएगी और पन्ने पर भी यही लिखा होगा। आप उसे बाद में भी बदल सकते हैं।", en: "The page still says “draft”. Saving the package marks the piece as finished, and the page will say so. You can still change the piece later." })}</p>}
            {p.left_out.map((note, i) => <Notice key={i} tone="check"><p>{say(note)}</p></Notice>)}
          </>
        )}
      </Await>
      <p className={css.licenceLine}><Icon name="lock" size={18} /><span>{piece.licence || say({ hi: "निजी · सभी अधिकार सुरक्षित", en: "Private · All rights reserved" })}</span><Button kind="quiet" onClick={onLicence}>{say({ hi: "बदलें", en: "Change" })}</Button></p>
      {ready?.without_pdf && (
        <Notice tone="check" title={{ hi: "इस बार PDF नहीं बनेगा", en: "There will be no PDF this time" }}>
          <p>{say(ready.without_pdf)}</p>
          <p>{say({ hi: "बाकी सब फ़ाइलें बनेंगी। छापने के लिए page.html को ब्राउज़र में खोलकर छापें।", en: "All the other files are made. To print, open page.html in a browser and print from there." })}</p>
        </Notice>
      )}
      {ready?.cautions.map((c, i) => <Notice key={i} tone="calm"><p>{say(c)}</p></Notice>)}
      <details className={css.more} open={open} onToggle={e => setOpen(e.currentTarget.open)}>
        <summary>{say({ hi: "कहाँ सहेजें", en: "Where it is saved" })}<Icon name="down" size={18} /></summary>
        <Field name="folder" label={say({ hi: "फ़ोल्डर", en: "Folder" })} value={folder} onType={setFolder} placeholder={ready?.folder} maxLength={1000}
          help={say({ hi: "खाली छोड़ें तो यहीं सहेजा जाएगा। दूसरी डिस्क का फ़ोल्डर भी लिख सकते हैं, जैसे पेन ड्राइव।", en: "Leave it empty to save it there. You can also give a folder on another disk, such as a USB stick." })} />
      </details>
      {problem && <Failed problem={problem} />}
      <Button kind="main" after="download" wide busy={busy} onClick={() => void make()}>{say(busy ? { hi: "सहेजा जा रहा है…", en: "Saving…" } : { hi: "पैकेज सहेजें", en: "Save package" })}</Button>
    </>
  );
}
const WHAT_TO_DO: Record<string, Bi> = {
  "export.bad_folder": { hi: "ऊपर दूसरा फ़ोल्डर लिखें, या जगह खाली छोड़ें।", en: "Give another folder above, or leave the field empty." },
  "storage.failed": { hi: "डिस्क पर जगह बनाएँ या ऊपर दूसरी डिस्क का फ़ोल्डर लिखें, फिर दोबारा सहेजें।", en: "Free some space, or give a folder on another disk above, and save again." },
};
function Failed({ problem }: { problem: Problem }) {
  const say = useSay(), todo = WHAT_TO_DO[problem.code];
  return <Notice tone="error" live title={{ hi: "पैकेज नहीं बना", en: "The package was not made" }}><p>{say(problem.say)}</p>{todo && <p>{say(todo)}</p>}<p>{say({ hi: "आपकी रचना सुरक्षित है।", en: "Your piece itself is safe." })}</p></Notice>;
}

function FolderPath({ folder }: { folder: string }) {
  const say = useSay(), copy = useCopy();
  return (
    <>
      <p className={css.path}><Icon name="folder" size={20} /><span>{folder}</span></p>
      <Button kind="main" icon="copy" wide onClick={() => void copy(folder, { hi: "फ़ोल्डर का पता कॉपी हो गया", en: "Folder path copied" })}>{say({ hi: "फ़ोल्डर का पता कॉपी करें", en: "Copy the folder path" })}</Button>
      <p className="small muted">{say({ hi: "इसे अपने कंप्यूटर के फ़ाइल मैनेजर में, ऊपर पते की जगह चिपकाएँ।", en: "Paste it into the address line of your computer's file manager." })}</p>
    </>
  );
}
function Made({ of: made, piece, onAgain }: { of: Exported; piece: Piece; onAgain: () => void }) {
  const say = useSay(), damaged = made.damaged.length > 0;
  return (
    <>
      <div className={css.progress}><p>{piece.licence || say({ hi: "निजी प्रति", en: "Private copy" })}</p><div className={css.track} aria-hidden="true"><span style={{ width: "100%" }} /></div></div>
      <div className={css.madeHead}>
        <span className={`${css.seal} ${damaged ? css.broken : ""}`}><Icon name={damaged ? "warn" : "done"} size={34} /></span>
        <div><h2><Title of={piece} size="emphasis" /></h2><p className="muted">{say(damaged ? { hi: "कुछ फ़ाइलें ठीक से नहीं लिखी गईं।", en: "Some files were not written properly." } : { hi: "सब फ़ाइलें लिखकर जाँच ली गई हैं। वे इसी कंप्यूटर पर हैं।", en: "All files were written and checked. They are on this computer." })}</p></div>
      </div>
      {damaged && <Notice tone="error"><p>{made.damaged.join(", ")}</p><p>{say({ hi: "यह फ़ोल्डर किसी को न दें। दोबारा बनाएँ, हो सके तो दूसरी डिस्क पर।", en: "Do not hand on this folder. Make it again, if possible on another disk." })}</p><div><Button icon="review" onClick={onAgain}>{say({ hi: "दोबारा बनाएँ", en: "Make it again" })}</Button></div></Notice>}
      <FolderPath folder={made.folder} />
      <Notice tone="calm" title={{ hi: "ताकि यह सचमुच बचा रहे", en: "So that it really lasts" }}><p>{say(made.keep_copies)}</p></Notice>
      {made.without_pdf && <Notice tone="check" title={{ hi: "PDF नहीं बना", en: "Without a PDF" }}><p>{say(made.without_pdf)}</p></Notice>}
      <section>
        <h3 className="heading">{say({ hi: "फ़ोल्डर में क्या है", en: "What is in the folder" })}</h3>
        <dl className={css.files}>{explained(made.files).map(f => <div key={f.name}><dt>{f.name}</dt><dd>{f.what && say(f.what)}</dd></div>)}</dl>
      </section>
      <ButtonLink to="/pieces" kind="quiet">{say({ hi: "मेरी रचनाएँ देखें", en: "Back to my writing" })}</ButtonLink>
    </>
  );
}

/** Copies made before, and whether they are still whole. */
function Earlier({ piece }: { piece: Piece }) {
  const say = useSay(), copy = useCopy(), all = useGet("/packages").data, mine = packagesOf(all ?? [], piece.id);
  if (!mine.length) return null;
  const old: ReactNode = mine[0]!.version < piece.version && <p className="muted">{say({ hi: "इसके बाद रचना बदली है; नई प्रति बनाना अच्छा रहेगा।", en: "The piece has changed since; a new copy is a good idea." })}</p>;
  return (
    <section className={`card ${css.sheet}`}>
      <div><h2 className="heading">{say({ hi: "पहले सहेजी गई प्रतियाँ", en: "Copies saved before" })}</h2>{old}</div>
      <Rows lines>
        {mine.map(p => <Row key={p.folder} icon={p.damaged.length ? "warn" : "done"} tone={p.damaged.length ? "check" : "good"} after="copy"
          title={say(p.damaged.length ? { hi: "कुछ फ़ाइलें बदली या बिगड़ी हैं", en: "Some files are changed or damaged" } : fill({ hi: "संस्करण {n}, सब फ़ाइलें ठीक हैं", en: "Version {n}, all files are whole" }, { n: p.version }))}
          more={<><span className={css.where}>{p.folder}</span>{p.damaged.length > 0 && <span className={css.where}>{p.damaged.join(", ")}</span>}</>} onClick={() => void copy(p.folder, { hi: "फ़ोल्डर का पता कॉपी हो गया", en: "Folder path copied" })} />)}
      </Rows>
    </section>
  );
}
function Included({ piece }: { piece: Piece }) {
  const say = useSay(), NONE: Bi = { hi: "अभी नहीं", en: "None yet" };
  const translations = [piece.translation_hi.trim() && "हिन्दी", piece.translation_en.trim() && "English"].filter(Boolean).join(" / "), notes = piece.glosses.length + (piece.explanation.trim() ? 1 : 0);
  return (
    <SideCard picture title={say({ hi: "पैकेज में शामिल", en: "Included in the package" })}>
      <Rows lines>
        <Row icon="document" title={say({ hi: "मूल रचना", en: "Original text" })} more={<Title of={piece} size="table" />} to={`/write/${encodeURIComponent(piece.id)}`} />
        <Row icon="globe" title={say({ hi: "अनुवाद", en: "Translations" })} more={translations || say(NONE)} to={mend(piece.id, "translation_hi")} />
        <Row icon="book" title={say({ hi: "लेखक की टिप्पणियाँ", en: "Author’s notes" })} more={notes ? say(count(notes, { hi: "{n} टिप्पणियाँ", en: "{n} notes" }, { hi: "1 टिप्पणी", en: "1 note" })) : say(NONE)} to={mend(piece.id, "glosses")} />
      </Rows>
    </SideCard>
  );
}
