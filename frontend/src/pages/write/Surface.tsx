/** The text itself, with what floats over it: the readings of Latin letters and the bar for selected text. */
import type { EditorView } from "@codemirror/view";
import { useEffect, useImperativeHandle, useRef, useState, type Ref, type RefObject } from "react";
import type { Bi } from "@/api/shapes";
import { useSettings } from "@/settings/settings";
import { useSay } from "@/text/language";
import { Candidates } from "./Candidates";
import { createEditor, keepLatin, latinAtCaret, replace, show, type CandidateKey, type Events } from "./editor";
import css from "./Editor.module.css";
import { SelectionBar, type Clip } from "./SelectionBar";
import type { SentenceAt } from "./text";

const LABEL: Bi = { hi: "आपका पाठ", en: "Your text" };
const START: Bi = { hi: "यहाँ संस्कृत में लिखें…", en: "Start writing in Sanskrit…" };
interface Over {
  latin: (SentenceAt & { left: number; top: number }) | null;
  bar: { left: number; top: number; below: boolean } | null;
}
const NONE: Over = { latin: null, bar: null };
const BAR = 64, BOX = 350;

interface SurfaceProps extends Omit<Events, "candidate"> {
  /** What stands there at first; afterwards the editor itself holds the text. */
  text: string;
  editor: RefObject<EditorView | null>;
  /** Whether readings are offered for Latin letters. */
  offer: boolean;
  /** Offers them for the letters at the caret now. */
  offerNow?: Ref<() => void>;
  clip: Clip;
}
export function Surface({ text, editor, offer, offerNow, clip, ...events }: SurfaceProps) {
  const say = useSay(), { latin } = useSettings().settings;
  const host = useRef<HTMLDivElement>(null), keys = useRef<(key: CandidateKey) => boolean>(null);
  const wanted = useRef(false), pressed = useRef(false);
  const [over, setOver] = useState(NONE);
  const now = useRef({ events, offer });
  now.current = { events, offer };
  const words = { label: say(LABEL), placeholder: say(START) };

  const place = (view: EditorView) => view.requestMeasure({
    key: host,
    read(): Over {
      const typed = now.current.offer && wanted.current ? latinAtCaret(view) : null, { main } = view.state.selection;
      const box = host.current!.getBoundingClientRect(), seen = view.scrollDOM.ownerDocument.querySelector("[data-scroll]")?.getBoundingClientRect() ?? box;
      if (!typed) wanted.current = false;
      const start = view.coordsAtPos(typed?.from ?? main.from, 1), end = view.coordsAtPos(typed?.to ?? main.to, -1);
      if (typed && start && end) return { latin: { ...typed, left: Math.max(0, Math.min(end.top > start.top ? 0 : start.left - box.left, box.width - BOX)), top: end.bottom - box.top + 6 }, bar: null };
      if (main.empty || pressed.current || !view.hasFocus) return NONE;
      const left = start && end && start.top === end.top ? (start.left + end.right) / 2 - box.left : box.width / 2, top = start?.top ?? seen.top;
      const below = top - BAR < seen.top && !!end && end.bottom + BAR < seen.bottom;
      return { latin: null, bar: { left, below, top: (below ? end.bottom : Math.max(top, seen.top + BAR)) - box.top } };
    },
    write: next => setOver(old => (JSON.stringify(old) === JSON.stringify(next) ? old : next)),
  });

  useEffect(() => {
    const live: Events = {
      update(view, typed) {
        if (typed) wanted.current = true;
        now.current.events.update(view, typed);
        place(view);
      },
      open: word => now.current.events.open(word),
      check: () => now.current.events.check(),
      save: () => now.current.events.save(),
      candidate: key => keys.current?.(key) ?? false,
    };
    const view = (editor.current = createEditor(host.current!, text, live, words, latin));
    const release = () => {
      if (!pressed.current) return;
      pressed.current = false;
      place(view);
    };
    addEventListener("pointerup", release);
    addEventListener("pointercancel", release);
    live.update(view, false);
    return () => {
      removeEventListener("pointerup", release);
      removeEventListener("pointercancel", release);
      view.destroy();
      editor.current = null;
    };
    // The editor lives as long as the page; `text` is only its beginning, and the effects below follow the settings.
  }, [editor]); // eslint-disable-line
  useEffect(() => void (editor.current && show.words(editor.current, words)), [editor, words.label, words.placeholder]);
  useEffect(() => void (editor.current && show.iast(editor.current, latin)), [editor, latin]);
  useImperativeHandle(offerNow, () => () => {
    const view = editor.current;
    if (!view) return;
    wanted.current = true;
    view.focus();
    place(view);
  });

  const typed = over.latin;
  const close = (run: (view: EditorView) => void) => () => {
    wanted.current = false;
    if (editor.current) (run(editor.current), editor.current.focus());
  };
  return (
    <div className={`${css.surface} ${latin ? css.withIast : ""}`} onPointerDown={() => (pressed.current = true)}>
      <div ref={host} />
      {typed && <Candidates typed={typed.text} at={typed} keys={keys} onPick={r => close(view => replace(view, [{ from: typed.from, to: typed.to, insert: r.deva }]))()} onKeep={close(view => keepLatin(view, typed.to))} />}
      {over.bar && <SelectionBar at={over.bar} clip={clip} />}
    </div>
  );
}
