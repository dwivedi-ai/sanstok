/** The details of a word: meaning, forms, tables, how a form was made. Going deeper stays in the panel and has a way back. */
import { useRef } from "react";
import type { Bi } from "@/api/shapes";
import { useGet } from "@/api/useGet";
import { Button, IconButton } from "@/parts/Button";
import { useCopy } from "@/parts/Copy";
import { Panel } from "@/parts/Panel";
import { Loading, Trouble } from "@/parts/States";
import { fill, useSay } from "@/text/language";
import { WordsOpen, type ChosenForm, type WordRef } from "@/word/word";
import css from "./WordPanel.module.css";
import { Details, NotFound } from "./Details";
import { Examples } from "./Examples";
import { FormView, useTableText } from "./FormView";
import { tileOf, tileTitle } from "./forms";
import { Made, Rule } from "./Made";
import { useOpenWord } from "./useOpenWord";
import { usePractice } from "./usePractice";
import { useTrail } from "./useTrail";

export interface WordPanelProps {
  word: WordRef;
  onClose: () => void;
  /** Lies over the page instead of standing in a column of it. */
  over?: boolean;
  /** Where a form can be put into a text: shows "Insert in sentence". */
  onInsert?: (form: ChosenForm) => void;
}
const capital = (text: string) => text.charAt(0).toUpperCase() + text.slice(1);

export default function WordPanel({ word, onClose, over, onInsert }: WordPanelProps) {
  const say = useSay(), copy = useCopy(), tableText = useTableText(), root = useRef<HTMLDivElement>(null);
  const trail = useTrail(word, root), { view } = trail;
  const open = useOpenWord(trail.picked), { panel, form, id } = open, data = panel.data, entry = data?.entry;
  // Rarer forms are fetched at once where there are any, so that every form in a text finds its button.
  const wider = useGet(data?.more ? "/words/{entry_id}/family" : null, { path: { entry_id: id }, query: { upto: 5 } });
  const forms = wider.data?.transformations ?? data?.family.transformations ?? [];
  const tile = view.at === "form" ? forms.find(t => t.id === view.tile) : undefined;
  const table = tile && (view.at === "form" ? (view.table ?? tile.table ?? undefined) : undefined);
  const shownTable = useGet(table && id ? "/words/{entry_id}/tables/{table_id}" : null, { path: { entry_id: id, table_id: table } }).data;
  const practice = usePractice(data);

  const name = entry && { hi: entry.lemma.deva, en: capital(entry.lemma.iast) };
  const title: Bi = view.at === "form" && tile && name ? fill({ hi: "{hi} · {t}", en: "{en} · {t2}" }, { hi: name.hi, en: name.en, t: tileTitle(tile).hi, t2: tileTitle(tile).en })
    : view.at === "made" ? { hi: "यह रूप कैसे बना", en: "How it was made" }
    : view.at === "rule" ? { hi: "नियम", en: "Rule" }
    : view.at === "examples" ? { hi: "उदाहरण", en: "Examples" }
    : { hi: "शब्द परिचय", en: "Word details" };

  const canInsert = onInsert && form && entry && (view.at === "word" || view.at === "form" || view.at === "made");
  const insertHere = view.at === "word" && !trail.picked.form;
  const footer = data && view.at !== "rule" && (
    <>
      {canInsert && <Button kind="main" icon="plus" wide onClick={() => onInsert({ entryId: entry.id, text: form.text, features: form.features, verb: entry.verb })}>{insertHere ? say({ hi: "वाक्य में डालें", en: "Insert in sentence" }) : <>{say({ hi: "डालें: ", en: "Insert " })}<span lang="sa">{form.text.deva}</span></>}</Button>}
      {(view.at === "word" || view.at === "examples") && <Button kind="plain" icon={practice.saved ? "check" : "save"} wide busy={practice.busy} aria-pressed={practice.saved} onClick={practice.toggle}>{say(practice.saved ? { hi: "अभ्यास से हटाएँ", en: "Remove from practice" } : { hi: "अभ्यास के लिए सहेजें", en: "Save to practise" })}</Button>}
    </>
  );
  const copied = view.at === "form" && shownTable ? tableText(shownTable) : view.at === "word" || view.at === "made" ? (trail.picked.form ?? open.own)?.text.deva ?? entry?.lemma.deva : undefined;

  return (
    <Panel title={title} icon={view.at === "form" ? "split" : view.at === "made" ? "layers" : "book"} look="word" onClose={onClose} onBack={trail.deeper ? trail.back : undefined} over={over}
      actions={copied && <IconButton icon="copy" label={say(view.at === "form" ? { hi: "तालिका कॉपी करें", en: "Copy the table" } : { hi: "कॉपी करें", en: "Copy" })} className={css.copy} onClick={() => void copy(copied)} />}
      footer={footer}>
      <WordsOpen open={trail.open}>
        <div ref={root} tabIndex={-1} className={css.body}>
          {panel.problem ? <Trouble problem={panel.problem} onRetry={panel.reload} small />
            : open.problem && !entry ? <Trouble problem={open.problem} onRetry={open.retry} small />
            : !data ? (open.looking || panel.loading ? <Loading /> : <NotFound text={trail.picked.ref.text} />)
            : view.at === "form" && tile ? <FormView word={open} tile={tile} table={view.table} forms={forms} go={trail.go} show={trail.show} change={trail.change} />
            : view.at === "form" && wider.loading ? <Loading />
            : view.at === "made" && form ? <Made id={data.entry.id} form={form} tile={tileOf(forms, form)} go={trail.go} />
            : view.at === "rule" ? <Rule id={view.id} />
            : view.at === "examples" ? <Examples entry={data.entry} />
            : <Details word={open} forms={forms} all={view.at === "word" && !!view.all} go={trail.go} show={trail.show} change={trail.change} />}
        </div>
      </WordsOpen>
    </Panel>
  );
}
