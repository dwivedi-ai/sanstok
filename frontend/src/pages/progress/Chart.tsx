/** One number over the last sessions: the latest value large, the course of it as a line. */
import { useId, useState } from "react";
import type { Bi } from "@/api/shapes";
import { useDate, useSay } from "@/text/language";
import css from "./Chart.module.css";
import { span } from "./measured";

export interface ChartPoint { when: string; value: number }
interface ChartProps {
  name: Bi;
  unit: Bi;
  colour: "accent" | "good" | "check";
  points: readonly ChartPoint[];
  show: (value: number) => string;
}
const W = 296, H = 84;

export function Chart({ name, unit, colour, points, show }: ChartProps) {
  const say = useSay(), date = useDate(), id = useId();
  const [at, setAt] = useState<number | null>(null);
  const last = points.at(-1);
  if (!last) return null;
  const [low, high] = span(points.map(p => p.value));
  const x = (i: number) => (points.length === 1 ? W : (i * W) / (points.length - 1));
  const y = (v: number) => H - ((v - low) / (high - low)) * H;
  const day = (iso: string) => date(iso, { day: "numeric", month: "short" });
  const nearest = (e: React.PointerEvent<SVGSVGElement>) => {
    const box = e.currentTarget.getBoundingClientRect();
    setAt(Math.max(0, Math.min(points.length - 1, Math.round(((e.clientX - box.left) / box.width) * (points.length - 1)))));
  };
  const here = at === null ? null : points[at]!;
  return (
    <section className={`card ${css.chart} ${css[colour]}`} aria-labelledby={id}>
      <h2 id={id} className={css.name}>{say(name)}</h2>
      <p className={css.now}><strong>{show(last.value)}</strong> <span>{say(unit)}</span></p>
      <div className={css.plot}>
        <svg viewBox={`0 0 ${W} ${H}`} aria-hidden="true" onPointerMove={nearest} onPointerDown={nearest} onPointerLeave={() => setAt(null)}>
          {[0, H / 2, H].map(line => <path key={line} d={`M0 ${line}H${W}`} className={css.grid} />)}
          {at !== null && <path d={`M${x(at)} 0V${H}`} className={css.cross} />}
          <path d={`M${points.map((p, i) => `${x(i)} ${y(p.value)}`).join("L")}`} className={css.line} />
          {points.map((p, i) => <circle key={p.when} cx={x(i)} cy={y(p.value)} className={`${css.dot} ${i === at ? css.chosen : ""}`} />)}
        </svg>
        {here && <p className={css.tip} style={{ left: `${(x(at!) / W) * 100}%` }}><strong>{show(here.value)}</strong> {day(here.when)}</p>}
      </div>
      {points.length > 1 && <p className={css.ends} aria-hidden="true"><span>{day(points[0]!.when)}</span><span>{day(last.when)}</span></p>}
      <table className="sr-only">
        <caption>{say(name)}, {say(unit)}</caption>
        <tbody>{points.map(p => <tr key={p.when}><th scope="row">{date(p.when)}</th><td>{show(p.value)}</td></tr>)}</tbody>
      </table>
    </section>
  );
}
