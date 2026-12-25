/** Earlier versions of a piece: what one of them said beside what it says now, and the way back to it. */
import { useMemo, useState } from "react";
import { api, asProblem, type Problem } from "@/api/client";
import { changed } from "@/api/pieces";
import type { Bi, Piece } from "@/api/shapes";
import { useGet } from "@/api/useGet";
import { Button } from "@/parts/Button";
import { Icon } from "@/parts/Icon";
import { Notice } from "@/parts/Notice";
import { Row, Rows } from "@/parts/Rows";
import { Await, State } from "@/parts/States";
import { useTell } from "@/parts/Toast";
import { Page } from "@/shell/Page";
import { PIECES } from "@/shell/sections";
import { hasDevanagari } from "@/text/iast";
import { count, fill, useSay } from "@/text/language";
import { compare, differs, shortened, type Bit, type Row as Line } from "./compare";
import { NAMES } from "./Details";
import { FIELDS, inWords, same } from "./merge";
import { placeOf, useWhen, wordCount } from "./named";
import css from "./Pieces.module.css";
import { PieceSide } from "./Side";

const FEW = 12;
export function VersionsPage({ id }: { id: string }) {
  const say = useSay(), piece = useGet("/pieces/{piece_id}", { path: { piece_id: id } });
  return (
    <Page title={PIECES.name} back={placeOf(id)}>
      <h1 className={`display ${css.title}`}>{say({ hi: "पुराने संस्करण", en: "Earlier versions" })}</h1>
      <Await of={piece}>{now => <div className="columns"><History now={now} /><PieceSide piece={now} /></div>}</Await>
    </Page>
  );
}
function History({ now }: { now: Piece }) {
  const say = useSay(), when = useWhen(), { tell } = useTell();
  const versions = useGet("/pieces/{piece_id}/versions", { path: { piece_id: now.id } });
  const [picked, setPicked] = useState<number>(), [shown, setShown] = useState(FEW);
  const [busy, setBusy] = useState(false), [problem, setProblem] = useState<Problem>();
  const bringBack = async (version: number): Promise<Piece> => changed(await api.post("/pieces/{piece_id}/versions/{version}/restore", { path: { piece_id: now.id, version } }));
  const restore = async (version: number) => {
    setBusy(true);
    setProblem(undefined);
    const before = now.version;
    try {
      await bringBack(version);
      setPicked(undefined);
      tell({ hi: "पुराना संस्करण वापस आ गया", en: "The earlier version is back" }, { action: { label: { hi: "पहले जैसा करें", en: "Undo" }, run: () => void bringBack(before).catch((e: unknown) => tell(asProblem(e).say, { bad: true })) } });
    } catch (e) {
      setProblem(asProblem(e));
    } finally {
      setBusy(false);
    }
  };
  return (
    <section className={`card ${css.sheet}`} aria-label={say({ hi: "पुराने संस्करण", en: "Earlier versions" })}>
      <p className="muted">{say({ hi: "वापस लाने पर भी आज की प्रति सहेजी रहेगी।", en: "Restoring keeps a copy of today's version." })}</p>
      <Await of={versions}>
        {all => {
          const earlier = all.filter(v => v.version !== now.version), chosen = earlier.find(v => v.version === picked) ?? earlier[0];
          return (
            <>
              <Rows lines>
                {all.slice(0, shown).map(v => {
                  const current = v.version === now.version;
                  const more = [...(current ? [say({ hi: "अभी की प्रति", en: "Current" })] : []), say(wordCount(v.words)), ...(v.outside ? [say({ hi: "दूसरे प्रोग्राम में बदली गई", en: "Changed in another program" })] : [])].join(" · ");
                  return <Row key={v.version} icon={current ? "document" : "review"} title={when(v.saved, true)} more={more} chosen={current ? undefined : v.version === chosen?.version} onClick={current ? undefined : () => setPicked(v.version)} />;
                })}
              </Rows>
              {all.length > shown && <div><Button kind="soft" after="down" onClick={() => setShown(shown + 40)}>{say(fill({ hi: "और पुराने दिखाएँ ({n})", en: "Show earlier ones ({n})" }, { n: all.length - shown }))}</Button></div>}
              {chosen ? <Beside now={now} version={chosen.version} saved={when(chosen.saved, true)} />
                : <State small icon="review" title={{ hi: "अभी एक ही संस्करण है", en: "Only one version so far" }} text={{ hi: "आप लिखते जाएँगे तो हर बदलाव से पहले की प्रति यहाँ मिलेगी।", en: "As you go on writing, the copy from before each change will be here." }} />}
              {problem && <Notice tone="error" live><p>{say(problem.say)}</p></Notice>}
              {chosen && <Button kind="main" after="review" wide busy={busy} onClick={() => void restore(chosen.version)}>{say({ hi: "वापस लाएँ", en: "Restore selected" })}</Button>}
            </>
          );
        }}
      </Await>
    </section>
  );
}

function Beside({ now, version, saved }: { now: Piece; version: number; saved: string }) {
  const old = useGet("/pieces/{piece_id}/versions/{version}", { path: { piece_id: now.id, version } });
  return <Await of={old} small>{before => <Difference old={before} now={now} saved={saved} />}</Await>;
}
const THEN: Bi = { hi: "तब", en: "Then" }, NOW: Bi = { hi: "अब", en: "Now" };
function Difference({ old, now, saved }: { old: Piece; now: Piece; saved: string }) {
  const say = useSay(), [all, setAll] = useState(false);
  const rows = useMemo(() => compare(old.text, now.text), [old, now]), short = useMemo(() => shortened(rows), [rows]);
  const fields = FIELDS.filter(f => !same(old[f], now[f])), textDiffers = differs(rows);
  const licence = old.licence !== now.licence, status = old.status !== now.status;
  return (
    <section className={css.difference} aria-label={say({ hi: "क्या बदला", en: "What changed" })}>
      <div className={css.sides} aria-hidden="true"><span>{saved}</span><span>{say({ hi: "अभी", en: "Now" })}</span></div>
      {textDiffers ? (all ? rows : short).map((row, i) => <Compared key={i} row={row} onOpen={() => setAll(true)} />)
        : <p className={css.sameText}><Icon name="done" size={18} />{say({ hi: "पाठ वही है जो अभी है।", en: "The text is the same as now." })}</p>}
      {fields.map(f => <Compared key={f} name={NAMES[f]} sanskrit={f === "title"} row={{ kind: "changed", old: side(inWords(old[f])), now: side(inWords(now[f])) }} />)}
      {licence && <Compared name={{ hi: "लाइसेंस", en: "Licence" }} sanskrit={false} row={{ kind: "changed", old: side(old.licence), now: side(now.licence) }} />}
      {!textDiffers && !fields.length && !licence && status && <p className="muted">{say(now.status === "finished" ? { hi: "तब यह मसौदा था, अब पूरी है।", en: "It was a draft then and is finished now." } : { hi: "तब यह पूरी थी, अब मसौदा है।", en: "It was finished then and is a draft now." })}</p>}
    </section>
  );
}
const side = (text: string): Bit[] | null => (text ? [{ text, changed: false }] : null);

function Compared({ row, name, sanskrit = true, onOpen }: { row: Line; name?: Bi; sanskrit?: boolean; onOpen?: () => void }) {
  const say = useSay();
  if (row.kind === "skipped") return <button type="button" className={css.skipped} onClick={onOpen}>{say(count(row.lines.length, { hi: "{n} पंक्तियाँ वैसी ही हैं, दिखाएँ", en: "{n} lines are the same, show them" }, { hi: "1 पंक्ति वैसी ही है, दिखाएँ", en: "1 line is the same, show it" }))}</button>;
  if (row.kind === "same") return row.text.trim() ? <p lang={hasDevanagari(row.text) ? "sa" : undefined} className={css.sameLine}>{row.text}</p> : null;
  return (
    <div className={css.changed}>
      {name && <p className={css.label}>{say(name)}</p>}
      <Half tag={THEN} bits={row.old} mark="del" sanskrit={sanskrit} />
      <Half tag={NOW} bits={row.now} mark="ins" sanskrit={sanskrit} />
    </div>
  );
}
function Half({ tag, bits, mark: Mark, sanskrit }: { tag: Bi; bits: Bit[] | null; mark: "del" | "ins"; sanskrit: boolean }) {
  const say = useSay();
  return (
    <div className={css.half}>
      <span className={css.tag}>{say(tag)}</span>
      {bits ? <p lang={sanskrit && hasDevanagari(bits.map(b => b.text).join("")) ? "sa" : undefined}>{bits.map((b, i) => (b.changed ? <Mark key={i}>{b.text}</Mark> : <span key={i}>{b.text}</span>))}</p>
        : <p className="muted">{say({ hi: "यहाँ कुछ नहीं", en: "Nothing here" })}</p>}
    </div>
  );
}
