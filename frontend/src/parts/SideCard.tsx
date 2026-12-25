/** A card in the narrow column beside the page's own, with the river above it where the design draws it. */
import type { ReactNode } from "react";
import river from "@/assets/art/river.webp";
import css from "./SideCard.module.css";

/** `label` names the card to a screen reader where the title is more than text. */
export function SideCard({ title, label, picture = false, children }: { title: string; label?: undefined; picture?: boolean; children: ReactNode } | { title: ReactNode; label: string; picture?: boolean; children: ReactNode }) {
  return (
    <section className={`card ${css.side}`} aria-label={label ?? (title as string)}>
      {picture && <img src={river} alt="" className={css.river} />}
      <h2 className="heading">{title}</h2>
      {children}
    </section>
  );
}
