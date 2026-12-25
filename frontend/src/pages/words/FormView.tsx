/** One kind of form: its table, where it has one, and what the chosen form says. */
import { useEffect, useRef } from "react";
import type { Bi, Form, Table, Transformation } from "@/api/shapes";
import { useGet } from "@/api/useGet";
import { Chip, Choice, type Tone } from "@/parts/Choice";
import { Latin, Sanskrit } from "@/parts/Sanskrit";
import { Await } from "@/parts/States";
import { useSay } from "@/text/language";
import css from "./FormView.module.css";
import { FormTable, rowName } from "./FormTable";
import { formsOf, inPlainWords, otherEndings, sameForm, startIn, tableText, tabsOf, tileOf } from "./forms";
import { PanelRow } from "./Said";
import type { OpenWord, Picked } from "./useOpenWord";
import type { View } from "./useTrail";

const STATUS: Record<NonNullable<Form["status"]>, { say: Bi; tone: Tone } | null> = {
  usual: null,
  permitted: { say: { hi: "यह भी सही", en: "Also right" }, tone: "good" },
  rare: { say: { hi: "कम मिलता है", en: "Rare" }, tone: "calm" },
  vedic: { say: { hi: "वैदिक", en: "Vedic" }, tone: "check" },
};

interface FormViewProps {
  word: OpenWord;
  tile: Transformation;
  /** The table shown now, where it is not the tile's own. */
  table?: string;
  forms: readonly Transformation[];
  go: (view: View) => void;
  show: (view: View) => void;
  change: (picked: Partial<Picked>) => void;
}
export function FormView({ word, tile, table = tile.table ?? undefined, forms, go, show, change }: FormViewProps) {
  const say = useSay(), id = word.panel.data!.entry.id, chosen = word.picked.form ?? word.own ?? undefined;
  const loaded = useGet(table ? "/words/{entry_id}/tables/{table_id}" : null, { path: { entry_id: id, table_id: table } });
  const data = loaded.data;

  // The table opens on the form it was opened for, or on the same person or case as before.
  useEffect(() => {
    if (!table) {
      if (!chosen || tileOf([tile], chosen) !== tile) change({ form: tile.sample });
    } else if (data && !(chosen && formsOf(data).some(f => sameForm(f, chosen)))) {
      const from = table === tile.table ? tile.sample : chosen;
      change({ form: startIn(data, chosen && tileOf([tile], chosen) === tile ? chosen : from) });
    }
    // Only when a table comes in: choosing in it must not run this again.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [data, table, tile]);

  // A row of ten tenses is wider than the panel.
  const tabsBox = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const row = tabsBox.current?.firstElementChild, tab = row?.querySelector(":checked")?.parentElement;
    if (!row || !tab) return;
    const outer = row.getBoundingClientRect(), inner = tab.getBoundingClientRect();
    row.scrollLeft += inner.left - outer.left - (outer.width - inner.width) / 2;
  }, [table]);
  const tabs = table ? tabsOf(table, forms, word.panel.data!.entry.nominal?.genders) : [];
  const other = table && otherEndings(table, forms);
  const form = chosen ?? tile.sample;
  return (
    <>
      {tabs.length > 1 && <div ref={tabsBox}><Choice look="lines" label={say({ hi: "कौन सी तालिका", en: "Which table" })} value={table} options={tabs.map(t => ({ value: t.id, label: say(t.title) }))} onChange={next => show({ at: "form", tile: tile.id, table: next })} /></div>}
      {table && (
        <Await of={loaded} small>
          {found => (
            <>
              <p className={css.hint}>{say({ hi: "कैसे बना, यह देखने के लिए कोई रूप चुनें।", en: "Pick a form to see how it was made." })}</p>
              <FormTable table={found} chosen={form} onChoose={next => change({ form: next })} />
              {other && <button type="button" className={css.other} onClick={() => show({ at: "form", tile: tile.id, table: other })}>{say(/\.P\./.test(table) ? { hi: "“-ते” वाले रूप भी देखें", en: "See the forms with other endings (-te)" } : { hi: "“-ति” वाले रूप भी देखें", en: "See the forms with other endings (-ti)" })}</button>}
              <Variants table={found} form={form} onChoose={next => change({ form: next })} />
            </>
          )}
        </Await>
      )}
      <ChosenForm form={form} tile={table ? tileOf(forms, form) : tile} />
      <p className={css.explain}>{say(data?.explain ?? tile.explain)}</p>
      <PanelRow icon="layers" onClick={() => go({ at: "made" })}>{say({ hi: "यह रूप कैसे बना?", en: "How was it made?" })}</PanelRow>
    </>
  );
}

export function ChosenForm({ form, tile }: { form: Form; tile?: Transformation }) {
  const say = useSay(), status = form.status && STATUS[form.status];
  return (
    <div className={css.chosen} aria-live="polite">
      <div className={css.chosenTop}>
        <Sanskrit of={form.text} size="editor" latin="no" className={css.form} />
        {status && <Chip tone={status.tone}>{say(status.say)}</Chip>}
      </div>
      <Latin>{form.text.iast}</Latin>
      <p className={css.says}>{say(inPlainWords(form, tile))}</p>
      {form.note && <p className={css.note}>{say(form.note)}</p>}
    </div>
  );
}

/** A box can hold several right forms. All stand here, with what sets them apart. */
function Variants({ table, form, onChoose }: { table: Table; form: Form; onChoose: (form: Form) => void }) {
  const say = useSay();
  const cell = table.cells.flat().find(c => c.forms.some(f => sameForm(f, form)));
  if (!cell || cell.forms.length < 2) return null;
  return (
    <section className={css.variants} aria-label={say({ hi: "एक से अधिक सही रूप", en: "More than one form" })}>
      <h4 className={css.variantsTitle}>{say({ hi: "एक से अधिक सही रूप", en: "More than one form" })}</h4>
      <ul>
        {cell.forms.map((f, i) => {
          const status = f.status && STATUS[f.status];
          return (
            <li key={i}>
              <button type="button" className={css.variant} aria-pressed={sameForm(f, form)} onClick={() => onChoose(f)}>
                <Sanskrit of={f.text} size="table" latin="beside" />
                {status && <span>{say(status.say)}</span>}
                {f.note && <small>{say(f.note)}</small>}
              </button>
            </li>
          );
        })}
      </ul>
    </section>
  );
}

/** For copying a table as text. */
export const useTableText = () => {
  const say = useSay();
  return (table: Table) => tableText(table, say, r => say(rowName(table, r)));
};
