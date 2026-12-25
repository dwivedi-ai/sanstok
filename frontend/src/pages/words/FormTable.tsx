/** A table of forms: person or case by number. One tab stop, then the arrow keys. The first column stays while the rest scrolls sideways. */
import { useEffect, useRef } from "react";
import type { Bi, Form, Table } from "@/api/shapes";
import { useSettings } from "@/settings/settings";
import { moveInTable } from "@/parts/roving";
import { fill, useSay } from "@/text/language";
import { CASES, NUMBERS, PERSONS, sameForm } from "./forms";
import css from "./FormTable.module.css";

const SHOWN = 3;
const NONE: Bi = { hi: "यह रूप नहीं है।", en: "No form exists here." };
const CELL: Bi = { hi: "{what}: {forms}", en: "{what}: {forms}" };

/** Short names of the rows, as कर्ता or "He/she"; the table's own where there is none. */
export const rowName = (table: Table, row: number): Bi => {
  const f = table.cells[row]?.[0]?.features;
  return (f?.case ? CASES[f.case]?.short : table.columns.length > 1 && f?.person ? PERSONS[f.person] : undefined) ?? table.rows[row]!;
};
const columnName = (table: Table, column: number): Bi => {
  const number = table.cells[0]?.[column]?.features.number;
  return (table.columns.length > 1 && number ? NUMBERS[number]?.short : undefined) ?? table.columns[column]!;
};

export function FormTable({ table, chosen, onChoose }: { table: Table; chosen?: Form; onChoose: (form: Form) => void }) {
  const say = useSay(), { settings } = useSettings(), box = useRef<HTMLDivElement>(null);
  const first = table.cells[0]?.[0]?.features, cells = table.cells.flat();
  const holds = (forms: readonly Form[]) => !!chosen && forms.some(f => sameForm(f, chosen));
  const stop = cells.find(c => holds(c.forms)) ?? cells.find(c => c.forms.length);
  const empty = cells.some(c => !c.forms.length);
  // The chosen box is brought into sight on a narrow screen, where the table is wider than the sheet.
  useEffect(() => {
    const cell = box.current?.querySelector<HTMLElement>("[aria-pressed=true]")?.closest("td"), scroller = box.current;
    if (!cell || !scroller || scroller.scrollWidth <= scroller.clientWidth) return;
    const head = scroller.querySelector("th")!.offsetWidth;
    if (cell.offsetLeft - head < scroller.scrollLeft || cell.offsetLeft + cell.offsetWidth > scroller.scrollLeft + scroller.clientWidth) scroller.scrollLeft = cell.offsetLeft - head;
  }, [table]);

  return (
    <>
      <div className={css.scroll} ref={box}>
        <table className={css.table} onKeyDown={moveInTable}>
          <caption className="sr-only">{say(table.title)}</caption>
          <thead>
            <tr>
              <th scope="col">{first?.case ? say({ hi: "विभक्ति", en: "Case" }) : table.columns.length > 1 ? say({ hi: "पुरुष", en: "Person" }) : <span className="sr-only">{say({ hi: "काल", en: "Tense" })}</span>}</th>
              {table.columns.map((c, i) => <th key={i} scope="col" title={say(c)}>{say(columnName(table, i))}</th>)}
            </tr>
          </thead>
          <tbody>
            {table.cells.map((row, r) => (
              <tr key={r}>
                <th scope="row" title={say(table.rows[r]!)}>{say(rowName(table, r))}</th>
                {row.map((cell, c) => {
                  if (!cell.forms.length) return <td key={c} className={css.none}><span aria-hidden="true">—</span><span className="sr-only">{say(NONE)}</span></td>;
                  const here = holds(cell.forms), alike = !!chosen && cell.forms.some(f => f.text.deva === chosen.text.deva);
                  // The chosen one of several stands in the box even where it is the fifth.
                  const at = here ? cell.forms.findIndex(f => sameForm(f, chosen!)) : 0;
                  const shown = cell.forms.length <= SHOWN || at < SHOWN ? cell.forms.slice(0, SHOWN) : [...cell.forms.slice(0, SHOWN - 1), cell.forms[at]!];
                  return (
                    <td key={c}>
                      <button type="button" data-stop tabIndex={cell === stop ? 0 : -1} aria-pressed={here} className={`${css.cell} ${alike ? css.alike : ""}`} aria-label={say(fill(CELL, { what: say(cell.label), forms: cell.forms.map(f => f.text.deva).join(", ") }))} onClick={() => onChoose(here ? chosen! : cell.forms[0]!)}>
                        {shown.map((form, i) => (
                          <span key={i} className={`${css.form} ${form.text.deva === chosen?.text.deva ? css.chosen : ""} ${form.status === "rare" || form.status === "vedic" ? css.rare : ""}`}>
                            <span lang="sa">{form.text.deva}</span>
                            {settings.latin && <span lang="sa-Latn" className={css.latin}>{form.text.iast}</span>}
                          </span>
                        ))}
                        {cell.forms.length > shown.length && <span className={css.more}>+{cell.forms.length - shown.length}</span>}
                      </button>
                    </td>
                  );
                })}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {empty && <p className={css.legend} aria-hidden="true">— <span>{say(NONE)}</span></p>}
    </>
  );
}
