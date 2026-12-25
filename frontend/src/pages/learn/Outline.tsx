/** "In this lesson": its parts, which are done, and the way back to them. */
import type { Bi } from "@/api/shapes";
import { Button } from "@/parts/Button";
import { Icon } from "@/parts/Icon";
import { useSay } from "@/text/language";
import css from "./Lesson.module.css";
import type { Part, PartName } from "./place";

export const PARTS: Record<PartName, Bi> = {
  start: { hi: "शुरुआत", en: "Introduction" },
  examples: { hi: "उदाहरण और रूप", en: "Examples and forms" },
  rule: { hi: "नियम", en: "Rule" },
  exercises: { hi: "अभ्यास", en: "Exercises" },
  reading: { hi: "पठन", en: "Reading" },
  writing: { hi: "लेखन", en: "Writing" },
  end: { hi: "समापन", en: "Wrap-up" },
};
interface OutlineProps {
  parts: Part[];
  at: number;
  far: number;
  onOpen: (step: number) => void;
  onLeave: () => void;
}
export function Outline({ parts, at, far, onOpen, onLeave }: OutlineProps) {
  const say = useSay();
  return (
    <nav className={css.outline} aria-label={say({ hi: "इस पाठ में", en: "In this lesson" })}>
      <h2 className="heading">{say({ hi: "इस पाठ में", en: "In this lesson" })}</h2>
      <ol>
        {parts.map(({ name, from, to }) => {
          const here = at >= from && at < to, done = !here && far >= to;
          return (
            <li key={from}>
              <button type="button" className={`${css.part} ${here ? css.here : ""}`} aria-current={here ? "step" : undefined} disabled={from > far} onClick={() => !here && onOpen(from)}>
                <Icon name={here ? "play" : done ? "done" : "book"} size={22} className={done ? css.done : ""} />
                {say(PARTS[name])}
                {done && <span className="sr-only">{say({ hi: "पूरा", en: "done" })}</span>}
              </button>
            </li>
          );
        })}
      </ol>
      <hr />
      <Button icon="save" wide onClick={onLeave}>{say({ hi: "बाद में जारी रखें", en: "Save and exit" })}</Button>
    </nav>
  );
}
