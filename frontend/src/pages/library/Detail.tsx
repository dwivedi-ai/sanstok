/** What the pages of single things share: the frame, where a thing comes from, its example, and the ways to keep and use it. */
import { useState, type ReactNode } from "react";
import type { Bi, Example, Source } from "@/api/shapes";
import { useGet, type Loaded } from "@/api/useGet";
import { Button, IconButton } from "@/parts/Button";
import { Chip } from "@/parts/Choice";
import { useCopy } from "@/parts/Copy";
import { Line } from "@/parts/Sanskrit";
import { Await, State } from "@/parts/States";
import { useTell } from "@/parts/Toast";
import { Page } from "@/shell/Page";
import { LIBRARY } from "@/shell/sections";
import { useSay } from "@/text/language";
import { Explore } from "./Browse";
import type { Collection } from "./collections";
import { InsertInDraft } from "./InsertInDraft";
import css from "./Library.module.css";
import { useSaved, type SavedLine } from "./saved";

export function Detail<T>({ of, title, back = `/library/${of.key}`, loaded, children }: { of: Collection; title?: Bi; back?: string; loaded: Loaded<T | null>; children: (found: T) => ReactNode }) {
  const say = useSay();
  return (
    <Page title={LIBRARY.name} back={back}>
      <h1 className={`display ${css.title}`}>{say(title ?? of.name)}</h1>
      <div className="columns">
        <div className={css.main}><Await of={loaded}>{found => (found ? children(found) : <Missing />)}</Await></div>
        <Explore besides={of} />
      </div>
    </Page>
  );
}
const Missing = () => <State icon="search" title={{ hi: "यह नहीं मिला", en: "This was not found" }} text={{ hi: "शायद इसका पता बदल गया है। पुस्तकालय में खोजकर देखें।", en: "Its address may have changed. Search for it in the library." }} />;

export function Part({ name, children }: { name: Bi; children: ReactNode }) {
  const say = useSay();
  return (
    <section className={css.part}>
      <h2 className={css.name}>{say(name)}</h2>
      {children}
    </section>
  );
}
export function Unchecked({ check }: { check: string }) {
  const say = useSay();
  return check === "unchecked" && <Chip tone="check">{say({ hi: "जाँचा नहीं गया", en: "Not yet reviewed" })}</Chip>;
}
/** A line with its meaning, and where it is from. */
export function Quoted({ example, size = "emphasis" }: { example: Example; size?: "emphasis" | "form" }) {
  const say = useSay();
  return (
    <div>
      <Line of={example.text} size={size} className={css.line} />
      <p className="muted">{say(example.meaning)}</p>
      <Origin sources={example.source ? [example.source] : []} composed={example.composed} />
    </div>
  );
}

/** The book and the place in it. Other parts of the program use some of the same books for something else and name them otherwise. */
function useNamed(asked: boolean): (source: Source) => string {
  const known = useGet(asked ? "/sources" : null).data;
  const book = (id: string) => known?.find(k => k.id === id && k.module.startsWith("library"))?.label.replace(/, by (sūtra number|section|headword|page)$/, "");
  return s => [book(s.id), s.where].filter(Boolean).join(", ");
}
export function BookChip({ source }: { source: Source }) {
  const text = useNamed(true)(source);
  return text && <Chip><span lang="en">{text}</span></Chip>;
}
/** Names the books behind something. Their names are kept in one language. */
export function Origin({ sources, composed = false }: { sources: readonly Source[]; composed?: boolean }) {
  const say = useSay(), named = useNamed(sources.length > 0);
  if (composed && !sources.length) return <p className="small muted">{say({ hi: "sanstok के लिए लिखा गया", en: "Written for sanstok" })}</p>;
  return (
    <ul className="small muted">
      {sources.map((s, i) => {
        const text = named(s);
        return <li key={i} lang="en">{s.url ? <a href={s.url} target="_blank" rel="noreferrer">{text || s.url}</a> : text}</li>;
      })}
    </ul>
  );
}
export function Proof({ sources, composed, note, children }: { sources: readonly Source[]; composed?: boolean; note?: Bi | null; children?: ReactNode }) {
  const say = useSay();
  return (
    <footer className={css.proof}>
      <h2 className={css.name}>{say({ hi: "स्रोत", en: "Source" })}</h2>
      {children}
      <Origin sources={sources} composed={composed} />
      {note && <p className="small muted">{say(note)}</p>}
    </footer>
  );
}

export function CopyLine({ text }: { text: string }) {
  const say = useSay(), copy = useCopy();
  return <IconButton icon="copy" size={20} className={css.act} label={say({ hi: "कॉपी करें", en: "Copy" })} onClick={() => void copy(text)} />;
}
/** `small`: only the picture, for beside a title. */
export function SaveLine({ line, small = false }: { line: SavedLine; small?: boolean }) {
  const say = useSay(), { tell } = useTell(), { has, add, remove } = useSaved();
  const kept = has(line.place);
  const change = () => {
    if (kept ? remove(line.place) : add(line)) tell(kept ? { hi: "सहेजे हुए से हटाया", en: "Removed from saved" } : { hi: "सहेज लिया, पुस्तकालय के पहले पृष्ठ पर मिलेगा", en: "Saved, you will find it on the library’s first page" });
    else tell({ hi: "यह ब्राउज़र कुछ सहेजने नहीं देता", en: "This browser does not keep anything" }, { bad: true });
  };
  const label = kept ? say({ hi: "सहेजा हुआ", en: "Saved" }) : say({ hi: "सहेजें", en: "Save" }), icon = kept ? "check" : "save";
  if (small) return <IconButton icon={icon} size={20} className={css.act} label={label} aria-pressed={kept} onClick={change} />;
  return <Button kind="soft" icon={icon} aria-pressed={kept} onClick={change}>{label}</Button>;
}
export function UseLine({ text, disabled, wide }: { text: string; disabled?: boolean; wide?: boolean }) {
  const say = useSay(), [open, setOpen] = useState(false);
  return (
    <>
      <Button kind="soft" icon="write" wide={wide} disabled={disabled} onClick={() => setOpen(true)}>{say({ hi: "रचना में डालें", en: "Insert in draft" })}</Button>
      {open && <InsertInDraft text={text} onClose={() => setOpen(false)} />}
    </>
  );
}
