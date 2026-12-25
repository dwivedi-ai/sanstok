/** The text of lessons, rules and explanations. In it bold means Sanskrit and nothing else, and ~~struck out~~ a mistake shown on purpose
    (content/lessons/README.md). Only what the content uses is understood: ###, tables, lists, paragraphs, bold, struck out. */
import { Fragment, useMemo, type ReactNode } from "react";
import type { Bi } from "@/api/shapes";
import { useSettings } from "@/settings/settings";
import { hasDevanagari, iast } from "@/text/iast";
import { useSay } from "@/text/language";
import { moveAlong } from "./roving";
import css from "./RichText.module.css";
import { Latin, Words } from "./Sanskrit";

export type Block =
  | { kind: "heading"; text: string }
  | { kind: "text"; text: string }
  | { kind: "list"; ordered: boolean; items: string[] }
  | { kind: "table"; head: string[]; rows: string[][] };

const cells = (line: string) => line.trim().replace(/^\||\|$/g, "").split("|").map(c => c.trim());
export function blocks(text: string): Block[] {
  const out: Block[] = [];
  const lines = text.split("\n");
  for (let i = 0; i < lines.length; ) {
    const line = lines[i]!;
    const run = (rule: RegExp) => {
      const from = i;
      while (i < lines.length && rule.test(lines[i]!)) i += 1;
      return lines.slice(from, i);
    };
    if (!line.trim()) i += 1;
    else if (/^#{1,6} /.test(line)) (out.push({ kind: "heading", text: line.replace(/^#+ /, "") }), (i += 1));
    else if (line.startsWith("|")) {
      const [head, ...rows] = run(/^\|/).filter(l => !/^\|[\s:|-]+\|?$/.test(l)).map(cells);
      out.push({ kind: "table", head: head!, rows });
    } else if (/^[-*] /.test(line)) out.push({ kind: "list", ordered: false, items: run(/^[-*] /).map(l => l.slice(2)) });
    else if (/^\d+\. /.test(line)) out.push({ kind: "list", ordered: true, items: run(/^\d+\. /).map(l => l.replace(/^\d+\. /, "")) });
    else out.push({ kind: "text", text: run(/^(?!\s*$|#{1,6} |\||[-*] |\d+\. )/).join("\n") });
  }
  return out;
}

/** Whether a text is Sanskrit and nothing else, or has none at all. */
export const unmixed = (text: string) => !text.includes("**") || /^\*\*[^*]+\*\*[।॥.?!]?$/.test(text.trim());

/** One line of such text, without blocks around it. `plain`: the words do not open, as inside a button. Sanskrit among other words is
    set like them; `within` says so for a line of Sanskrit alone too, where the lines beside it are mixed. */
export function RichLine({ text, plain = false, within = !unmixed(text) }: { text: string; plain?: boolean; within?: boolean }) {
  const { settings } = useSettings();
  return text.split(/(\*\*[^*]+\*\*|~~[^~]+~~|\n)/).map((part, i): ReactNode => {
    if (part === "\n") return <br key={i} />;
    const wrong = part.startsWith("~~"), sanskrit = part.startsWith("**");
    if (!wrong && !sanskrit) return <Fragment key={i}>{part}</Fragment>;
    const inner = part.slice(2, -2).replace(/^\*\*|\*\*$/g, "");
    if (wrong) return <s key={i} lang={hasDevanagari(inner) ? "sa" : undefined} className={`${css.wrong} within`}>{inner}</s>;
    // An ending such as -आमि is no word to look up.
    const fixed = plain || /^-|-$/.test(inner);
    return (
      <Fragment key={i}>
        <strong lang="sa" className={`${css.sanskrit} ${within ? "within" : css.alone}`}>{fixed ? inner : <Words line={inner} quiet />}</strong>
        {settings.latin && hasDevanagari(inner) && <> <Latin>{iast(inner)}</Latin></>}
      </Fragment>
    );
  });
}

export function RichText({ text, className = "" }: { text: Bi; className?: string }) {
  const say = useSay();
  const shown = say(text);
  const parts = useMemo(() => blocks(shown), [shown]);
  // The first word gets the tab stop; the arrow keys reach the others.
  const first = (root: HTMLDivElement | null) => {
    const stops = root?.querySelectorAll<HTMLElement>("[data-stop]");
    if (stops?.length && ![...stops].some(s => s.tabIndex === 0)) stops[0]!.tabIndex = 0;
  };
  return (
    <div className={`${css.rich} ${className}`} ref={first} onKeyDown={moveAlong}>
      {parts.map((b, i) => {
        if (b.kind === "heading") return <h3 key={i}><RichLine text={b.text} within /></h3>;
        if (b.kind === "text") return <p key={i}><RichLine text={b.text} within /></p>;
        if (b.kind === "list") {
          const List = b.ordered ? "ol" : "ul";
          return <List key={i}>{b.items.map((item, j) => <li key={j}><RichLine text={item} within /></li>)}</List>;
        }
        return (
          <div key={i} className={css.scroll}>
            <table>
              <thead><tr>{b.head.map((c, j) => <th key={j} scope="col"><RichLine text={c} within /></th>)}</tr></thead>
              <tbody>{b.rows.map((row, r) => <tr key={r}>{row.map((c, j) => <td key={j}><RichLine text={c} within /></td>)}</tr>)}</tbody>
            </table>
          </div>
        );
      })}
    </div>
  );
}
