/** The foot of a card: a hairline with a lotus, the way back at the left, the way on at the right. */
import type { ReactNode } from "react";
import { Padma } from "@/parts/Ornament";
import css from "./Exercise.module.css";

export const Foot = ({ left, children }: { left?: ReactNode; children?: ReactNode }) => (
  <div className={css.foot}>
    <div className={css.rule} aria-hidden="true"><Padma /></div>
    <div className={css.buttons}>{left}{children && <span className={css.on}>{children}</span>}</div>
  </div>
);
