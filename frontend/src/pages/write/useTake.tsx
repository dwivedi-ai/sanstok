/** Copying, pasting, saving as a file and printing: what goes in and out of the draft besides typing. */
import type { EditorView } from "@codemirror/view";
import { useEffect, useState } from "react";
import { createPortal, flushSync } from "react-dom";
import type { Bi } from "@/api/shapes";
import { copyText, useCopy } from "@/parts/Copy";
import { useTell } from "@/parts/Toast";
import { useSettings } from "@/settings/settings";
import { hasDevanagari, iast } from "@/text/iast";
import { inBoth, saveFile } from "./output";
import type { Clip } from "./SelectionBar";
import css from "./print.module.css";

type Way = "deva" | "iast" | "both";
export interface Take {
  copy: (way: Way) => void;
  paste: () => Promise<void>;
  selectAll: () => void;
  file: () => void;
  print: () => void;
  clip: Clip;
}
const COPIED: Record<Way, Bi> = {
  deva: { hi: "देवनागरी पाठ कॉपी हुआ", en: "Copied in Devanagari" },
  iast: { hi: "IAST पाठ कॉपी हुआ", en: "Copied in IAST" },
  both: { hi: "पाठ दोनों लिपियों में कॉपी हुआ", en: "Copied in both scripts" },
};
const PASTE_BY_HAND: Bi = { hi: "पाठ में क्लिक करें और Ctrl+V (Mac पर ⌘V) दबाएँ। फ़ोन पर उँगली देर तक दबाकर “पेस्ट करें” चुनें।", en: "Click in the text and press Ctrl+V (⌘V on a Mac). On a phone, press and hold, then choose Paste." };

export function useTake(view: { current: EditorView | null }, title: string): Take {
  const copy = useCopy(), { tell } = useTell();
  const text = () => view.current?.state.doc.toString() ?? "";
  const selectAll = () => {
    view.current?.focus();
    view.current?.dispatch({ selection: { anchor: 0, head: view.current.state.doc.length }, userEvent: "select" });
  };
  const paste = async () => {
    const editor = view.current;
    if (!editor) return;
    const pasted = await navigator.clipboard?.readText().catch(() => null);
    editor.focus();
    if (pasted === null || pasted === undefined) return tell({ hi: "पेस्ट नहीं हो पाया", en: "Couldn’t paste" }, { bad: true, more: PASTE_BY_HAND });
    editor.dispatch(editor.state.replaceSelection(pasted.replace(/\r\n?/g, "\n")), { userEvent: "input.paste", scrollIntoView: true });
  };
  const selected = () => {
    const { main } = view.current!.state.selection;
    return view.current!.state.sliceDoc(main.from, main.to);
  };
  const cut = async () => {
    const editor = view.current!, before = editor.state, was = selected();
    if (!(await copyText(was))) return void copy(was);          // tells how to do it by hand
    if (editor.state.doc.eq(before.doc)) editor.dispatch(editor.state.replaceSelection(""), { userEvent: "delete.cut" });
    editor.focus();
  };
  return {
    copy: way => void copy(way === "deva" ? text() : way === "iast" ? iast(text()) : inBoth(text()), COPIED[way], selectAll),
    paste, selectAll,
    file: () => saveFile(title, text()),
    print: () => window.print(),
    clip: { cut: () => void cut(), copy: () => void copy(selected()), paste: () => void paste(), all: selectAll },
  };
}

/** The piece alone on white paper, made at the moment of printing, also by Ctrl+P. */
export function PrintSheet({ title, text }: { title: string; text: () => string }) {
  const { latin } = useSettings().settings, [now, setNow] = useState<string | null>(null);
  useEffect(() => {
    const before = () => flushSync(() => setNow(text())), after = () => setNow(null);
    addEventListener("beforeprint", before);
    addEventListener("afterprint", after);
    return () => {
      removeEventListener("beforeprint", before);
      removeEventListener("afterprint", after);
    };
  }, [text]);
  if (now === null) return null;
  return createPortal(
    <article className={css.sheet} data-print>
      {title && <h1 lang="sa">{title}</h1>}
      {now.split("\n").map((line, i) => <div key={i} className={css.line}><p lang="sa">{line || "\u00a0"}</p>{latin && hasDevanagari(line) && <p lang="sa-Latn">{iast(line)}</p>}</div>)}
    </article>,
    document.body,
  );
}
