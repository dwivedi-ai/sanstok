/** A line to type in, with its name above it. With `onSave` it is saved when the person leaves it, so half a word is never kept;
    with `onType` the page hears every letter and looks after the text itself. */
import { useEffect, useId, useState } from "react";
import css from "./Field.module.css";

interface FieldProps {
  label: string;
  value: string;
  /** Called on leaving the field or on Enter, only when the text changed. */
  onSave?: (value: string) => void;
  onType?: (value: string) => void;
  /** Room for several lines; it grows with the text. */
  rows?: number;
  name?: string;
  help?: string;
  placeholder?: string;
  maxLength?: number;
  /** The language of what is typed, where it is known. */
  lang?: string;
}
export function Field({ label, value, onSave, onType, rows, name, help, placeholder, maxLength = 200, lang }: FieldProps) {
  const id = useId();
  const [text, setText] = useState(value);
  useEffect(() => setText(value), [value]);
  const save = () => text.trim() !== value && onSave?.(text.trim());
  const type = (next: string) => {
    setText(next);
    onType?.(next);
  };
  const shared = { id, name, className: css.input, value: text, lang, placeholder, maxLength, spellCheck: false, "aria-describedby": help ? `${id}h` : undefined, onBlur: save };
  return (
    <div className={css.field}>
      <label htmlFor={id} className={css.label}>{label}</label>
      {rows ? <textarea {...shared} rows={rows} onChange={e => type(e.target.value)} />
        : <input {...shared} type="text" onChange={e => type(e.target.value)} onKeyDown={e => e.key === "Enter" && !e.nativeEvent.isComposing && save()} />}
      {help && <p id={`${id}h`} className={css.help}>{help}</p>}
    </div>
  );
}
