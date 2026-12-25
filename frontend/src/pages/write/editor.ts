/** The writing surface, built with CodeMirror. It knows the text, its marks, the chosen word and the lines of IAST, and nothing of React. */
import { history, historyKeymap, insertNewline, isolateHistory, redo, standardKeymap } from "@codemirror/commands";
import { Compartment, EditorSelection, EditorState, Prec, StateEffect, StateField, type Extension, type Text } from "@codemirror/state";
import { Decoration, EditorView, keymap, MatchDecorator, placeholder, ViewPlugin, WidgetType, type DecorationSet, type ViewUpdate } from "@codemirror/view";
import { hasDevanagari, iast } from "@/text/iast";
import { nextLetter } from "@/text/points";
import css from "./Editor.module.css";
import { carry, moved, type Mark } from "./marks";
import { latinAt, wordAt, type SentenceAt, type Span } from "./text";

export type CandidateKey = "up" | "down" | "take" | "close" | number;
/** What the page is told. Its functions may be replaced at any time. */
export interface Events {
  /** After every change of the text, the marks or the selection. `typed` is true when the person changed the text by hand. */
  update: (view: EditorView, typed: boolean) => void;
  open: (word: SentenceAt) => void;
  check: () => void;
  save: () => void;
  /** Whether the box of readings took the key. */
  candidate: (key: CandidateKey) => boolean;
}

const setMarks = StateEffect.define<readonly Mark[]>();
const setActive = StateEffect.define<string | null>();
const setChosen = StateEffect.define<Span | null>();
const keep = StateEffect.define<number>();

const marks = StateField.define<readonly Mark[]>({
  create: () => [],
  update(now, tr) {
    for (const e of tr.effects) if (e.is(setMarks)) return e.value;
    return tr.docChanged && now.length ? carry(now, tr.changes, tr.startState.doc, tr.newDoc) : now;
  },
});
const active = StateField.define<string | null>({
  create: () => null,
  update: (now, tr) => tr.effects.reduce((id, e) => (e.is(setActive) ? e.value : id), now),
});
const chosen = StateField.define<Span | null>({
  create: () => null,
  update(now, tr) {
    for (const e of tr.effects) if (e.is(setChosen)) return e.value;
    return now && tr.docChanged ? moved(now, tr.changes, tr.startState.doc, tr.newDoc) : now;
  },
});
/** Latin letters before this place stay as they are. */
const kept = StateField.define<number>({
  create: () => 0,
  update(now, tr) {
    for (const e of tr.effects) if (e.is(keep)) return e.value;
    return tr.docChanged ? tr.changes.mapPos(now, -1) : now;
  },
});

const tints = EditorView.decorations.compute([marks, active, chosen], state => {
  const now = state.field(active), word = state.field(chosen), out = [];
  for (const m of state.field(marks)) {
    const look = `${css.mark} ${css[m.level]} ${m.id === now ? css.active : ""}`;
    out.push(Decoration.mark({ class: look }).range(m.from, m.to));
    for (const r of m.related) out.push(Decoration.mark({ class: `${look} ${css.related}` }).range(r.from, r.to));
  }
  if (word) out.push(Decoration.mark({ class: css.chosen }).range(word.from, word.to));
  return Decoration.set(out, true);
});

const latinLetters = new MatchDecorator({ regexp: /[\p{Script=Latin}~^][\p{Script=Latin}\p{Mn}~^'’]*/gu, decoration: Decoration.mark({ class: css.latin }) });
const latin = ViewPlugin.fromClass(class {
  decorations: DecorationSet;
  constructor(view: EditorView) { this.decorations = latinLetters.createDeco(view); }
  update(u: ViewUpdate) { this.decorations = latinLetters.updateDeco(u, this.decorations); }
}, { decorations: v => v.decorations });

class Below extends WidgetType {
  constructor(readonly text: string) { super(); }
  eq(other: Below) { return other.text === this.text; }
  toDOM() {
    const line = document.createElement("div");
    line.className = css.below!;
    line.lang = "sa-Latn";
    line.setAttribute("aria-hidden", "true");
    line.textContent = this.text;
    return line;
  }
  get estimatedHeight() { return 48; }
  ignoreEvent() { return false; }
}
function linesBelow(doc: Text, from: number, to: number) {
  const out = [];
  for (let line = doc.lineAt(from); ; line = doc.line(line.number + 1)) {
    if (hasDevanagari(line.text)) out.push(Decoration.widget({ widget: new Below(iast(line.text)), block: true, side: 1 }).range(line.to));
    if (line.to >= to) return out;
  }
}
const iastLines = StateField.define<DecorationSet>({
  create: state => Decoration.set(linesBelow(state.doc, 0, state.doc.length)),
  update(lines, tr) {
    if (!tr.docChanged) return lines;
    let out = lines.map(tr.changes);
    tr.changes.iterChangedRanges((_from, _to, from, to) => {
      const first = tr.newDoc.lineAt(from).from, last = tr.newDoc.lineAt(to).to;
      out = out.update({ filterFrom: first, filterTo: last, filter: () => false, add: linesBelow(tr.newDoc, first, last) });
    });
    return out;
  },
  provide: f => EditorView.decorations.from(f),
});

/** Left and right go over whole joined letters. */
const step = (forward: boolean, extend: boolean) => (view: EditorView): boolean => {
  const { doc, selection: { main } } = view.state, line = doc.lineAt(main.head);
  let head = line.from + nextLetter(line.text, main.head - line.from, forward);
  if (!extend && !main.empty) head = forward ? main.to : main.from;
  else if (main.head === (forward ? line.to : line.from)) head = Math.max(0, Math.min(doc.length, main.head + (forward ? 1 : -1)));
  view.dispatch({ selection: extend ? EditorSelection.range(main.anchor, head) : EditorSelection.cursor(head), scrollIntoView: true, userEvent: "select" });
  return true;
};

/** The word under the pointer, not the one nearest to it. */
function wordUnder(view: EditorView, e: MouseEvent): SentenceAt | null {
  const at = view.posAtCoords({ x: e.clientX, y: e.clientY });
  const line = at === null ? null : view.state.doc.lineAt(at), word = line && wordAt(line.text, at! - line.from);
  if (!line || !word) return null;
  const found = { from: word.from + line.from, to: word.to + line.from, text: word.text };
  const first = view.coordsAtPos(found.from, 1), last = view.coordsAtPos(found.to, -1);
  if (!first || !last || e.clientY < first.top || e.clientY > last.bottom) return null;
  return first.top !== last.top || (e.clientX >= first.left - 3 && e.clientX <= last.right + 3) ? found : null;
}
/** With a finger, the first touch on a word opens it and leaves the keyboard down; while writing, a touch only sets the caret, and one more on the same word opens it. */
function pointing(events: Events): Extension {
  let opens = false, touch = false;
  return EditorView.domEventHandlers({
    pointerdown(e) {
      touch = e.pointerType === "touch";
      return false;
    },
    mousedown(e, view) {
      const word = wordUnder(view, e), { main } = view.state.selection;
      opens = e.button === 0 && !e.shiftKey && !e.ctrlKey && !e.metaKey && !e.altKey && e.detail < 2 && word !== null;
      if (!touch || !word) return false;
      if (view.hasFocus) opens &&= main.empty && main.head >= word.from && main.head <= word.to;
      else if (opens) e.preventDefault();
      return opens && !view.hasFocus;
    },
    click(e, view) {
      const word = opens && view.state.selection.main.empty ? wordUnder(view, e) : null;
      opens = false;
      if (word) events.open(word);
      return false;
    },
  });
}
const wordAtCaret = ({ state }: EditorView): SentenceAt | null => {
  const line = state.doc.lineAt(state.selection.main.head), word = wordAt(line.text, state.selection.main.head - line.from);
  return word && { from: word.from + line.from, to: word.to + line.from, text: word.text };
};

const words = new Compartment(), below = new Compartment(), locked = new Compartment();
export interface Words { label: string; placeholder: string }
const spoken = ({ label, placeholder: text }: Words): Extension => [placeholder(text), EditorView.contentAttributes.of({ "aria-label": label })];

export function createEditor(parent: HTMLElement, text: string, events: Events, said: Words, withIast: boolean): EditorView {
  const candidate = (key: CandidateKey) => () => events.candidate(key);
  return new EditorView({
    parent,
    state: EditorState.create({
      doc: text,
      selection: { anchor: text.length },
      extensions: [
        marks, active, chosen, kept, tints, latin, history(), EditorView.lineWrapping, pointing(events),
        words.of(spoken(said)), below.of(withIast ? iastLines : []), locked.of([]),
        EditorView.contentAttributes.of({ lang: "sa", spellcheck: "false", autocorrect: "off", autocapitalize: "off", translate: "no" }),
        Prec.high(keymap.of([
          { key: "ArrowDown", run: candidate("down") },
          { key: "ArrowUp", run: candidate("up") },
          { key: "Enter", run: candidate("take") },
          { key: "Escape", run: candidate("close"), stopPropagation: false },
          ...Array.from({ length: 9 }, (_, i) => ({ key: String(i + 1), run: candidate(i + 1) })),
        ])),
        keymap.of([
          { key: "ArrowLeft", run: step(false, false), shift: step(false, true) },
          { key: "ArrowRight", run: step(true, false), shift: step(true, true) },
          { key: "Alt-Enter", run: view => (events.open(wordAtCaret(view) ?? { from: 0, to: 0, text: "" }), true) },
          { key: "Mod-Enter", run: () => (events.check(), true) },
          { key: "Mod-s", run: () => (events.save(), true), preventDefault: true },
          { key: "Enter", run: insertNewline, shift: insertNewline },
          { key: "Mod-Shift-z", run: redo, preventDefault: true },
          ...historyKeymap,
          ...standardKeymap,
        ]),
        EditorView.updateListener.of(u => {
          if (!u.docChanged && !u.selectionSet && !u.geometryChanged && !u.focusChanged && !u.transactions.some(tr => tr.effects.length)) return;
          events.update(u.view, u.docChanged && u.transactions.some(tr => tr.isUserEvent("input.type") || tr.isUserEvent("delete")));
        }),
      ],
    }),
  });
}

export const marksOf = (view: EditorView): readonly Mark[] => view.state.field(marks);
export const chosenOf = (view: EditorView): Span | null => view.state.field(chosen);
export const show = {
  marks: (view: EditorView, now: readonly Mark[]) => view.dispatch({ effects: setMarks.of(now) }),
  active: (view: EditorView, id: string | null) => view.state.field(active) !== id && view.dispatch({ effects: setActive.of(id) }),
  chosen: (view: EditorView, word: Span | null) => view.state.field(chosen) !== word && view.dispatch({ effects: setChosen.of(word) }),
  words: (view: EditorView, said: Words) => view.dispatch({ effects: words.reconfigure(spoken(said)) }),
  iast: (view: EditorView, on: boolean) => view.dispatch({ effects: below.reconfigure(on ? iastLines : []) }),
  locked: (view: EditorView, on: boolean) => view.dispatch({ effects: locked.reconfigure(on ? EditorState.readOnly.of(true) : []) }),
};
export const reveal = (view: EditorView, { from, to }: Span, y: "nearest" | "start" = "nearest"): void => view.dispatch({ effects: EditorView.scrollIntoView(EditorSelection.range(from, to), { y, yMargin: y === "start" ? 14 : 64 }) });

/** The Latin letters at the caret that may be written in Devanagari. */
export function latinAtCaret({ state }: EditorView): SentenceAt | null {
  const { main } = state.selection, line = state.doc.lineAt(main.head);
  const found = main.empty ? latinAt(line.text, main.head - line.from, Math.max(0, state.field(kept) - line.from)) : null;
  return found && { from: found.from + line.from, to: found.to + line.from, text: line.text.slice(found.from, found.to) };
}
export const keepLatin = (view: EditorView, upTo: number): void => view.dispatch({ effects: keep.of(upTo) });

/** One change made for the person: a single step to undo, apart from what was typed. The caret goes to its end. */
export function replace(view: EditorView, changes: readonly { from: number; to: number; insert: string }[]): void {
  if (!changes.length) return;
  const set = view.state.changes(changes), last = changes.reduce((a, b) => (b.to > a.to ? b : a));
  view.dispatch({ changes: set, selection: { anchor: set.mapPos(last.to, 1) }, userEvent: "input.complete", annotations: isolateHistory.of("full"), scrollIntoView: true });
}
