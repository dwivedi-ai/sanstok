/** The drawn ornaments: the opening lotus of the name, the sun of the header, the lotus rules. All are decoration. */
import css from "./Ornament.module.css";

const LOTUS = "M19 28C8 28 2 22 0 10c8.667 0 15 6 19 18ZM21 28c11 0 17-6 19-18-8.667 0-15 6-19 18ZM20 25C10.667 14.333 10.667 6 20 0c9.333 6 9.333 14.333 0 25ZM13 12C7 10.667 4.333 6.667 5 0c5.333 2 8 6 8 12ZM27 12c6-1.333 8.667-5.333 8-12-5.333 2-8 6-8 12Z";
const PETALS = "M10.71 9C12.72 6.8 15.73 7.36 18 9 15.73 10.64 12.72 11.2 10.71 9ZM10.21 10.21c2.97-.14 4.71 2.39 5.15 5.15-2.76-.44-5.29-2.18-5.15-5.15ZM9 10.71C11.2 12.72 10.64 15.73 9 18c-1.64-2.27-2.2-5.28 0-7.29ZM7.79 10.21c.14 2.97-2.39 4.71-5.15 5.15.44-2.76 2.18-5.29 5.15-5.15ZM7.29 9C5.28 11.2 2.27 10.64 0 9 2.27 7.36 5.28 6.8 7.29 9ZM7.79 7.79C4.82 7.93 3.08 5.4 2.64 2.64c2.76.44 5.29 2.18 5.15 5.15ZM9 7.29C6.8 5.28 7.36 2.27 9 0c1.64 2.27 2.2 5.28 0 7.29ZM10.21 7.79c-.14-2.97 2.39-4.71 5.15-5.15-.44 2.76-2.18 5.29-5.15 5.15Z";
const SEEDS = "m4 0 4 2-4 2-4-2ZM36 0l-4 2 4 2 4-2Z";

export const Padma = ({ size = 18, className }: { size?: number; className?: string }) => (
  <svg className={className} viewBox="0 0 18 18" style={{ width: `${size / 16}rem`, height: `${size / 16}rem`, flexShrink: 0 }} fill="currentColor" aria-hidden="true">
    <path d={PETALS} />
  </svg>
);

/** The name with its lotus. Its colours are those on maroon; `--name-ink`, `--name-lotus` and `--name-sun` change them. */
export const Name = () => (
  <span className={css.name}>
    <svg viewBox="0 -6 40 34" aria-hidden="true">
      <path d={LOTUS} />
      <circle cx="20" cy="-3" r="3" />
    </svg>
    <span lang="en">sanstok</span>
  </span>
);

/** A hairline with a lotus in the middle. `small` is the one inside panels. */
export const LotusRule = ({ small = false, className = "" }: { small?: boolean; className?: string }) => (
  <div className={`${css.rule} ${className}`} aria-hidden="true">
    <svg viewBox={small ? "0 -7 40 18" : "-4 -8 48 20"} style={{ height: small ? "1.125rem" : "1.25rem" }} fill="currentColor">
      <path d={SEEDS} />
      <path d={PETALS} transform={small ? "translate(11 -7)" : "translate(10 -8) scale(1.111)"} />
    </svg>
  </div>
);

const RAYS = "M25 42v8M29.4 41.42l1.04 3.86M33.5 39.72l4 6.93M37.02 37.02l2.83 2.83M39.72 33.5l6.93 4M41.42 29.4l3.86 1.04M42 25h8M41.42 20.6l3.86-1.04M39.72 16.5l6.93-4M37.02 12.98l2.83-2.83M33.5 10.28l4-6.93M29.4 8.58l1.04-3.86M25 8V0M20.6 8.58l-1.04-3.86M16.5 10.28l-4-6.93M12.98 12.98l-2.83-2.83M10.28 16.5l-6.93-4M8.58 20.6l-3.86-1.04M8 25H0M8.58 29.4l-3.86 1.04M10.28 33.5l-6.93 4M12.98 37.02l-2.83 2.83M16.5 39.72l-4 6.93M20.6 41.42l-1.04 3.86";
const SCROLL = "M0 8.571h45c6.667 0 10-1.666 10-5C55 .238 53.667-.762 51 .571c-1.333 2-.667 3.334 2 4M180 8.571h-45c-6.667 0-10-1.666-10-5 0-3.333 1.333-4.333 4-3 1.333 2 .667 3.334-2 4M40 8.571c8.667.667 13.333 2.667 14 6 .667 2.667-.333 3.667-3 3-1.333-1.333-1-2.333 1-3M140 8.571c-8.667.667-13.333 2.667-14 6-.667 2.667.333 3.667 3 3 1.333-1.333 1-2.333-1-3";
const LEAVES = "M12 5.5c9.333-7.333 14.667-7.333 16 0ZM12 9.5c9.333 7.333 14.667 7.333 16 0ZM128 5.5c-9.333-7.333-14.667-7.333-16 0ZM128 9.5c-9.333 7.333-14.667 7.333-16 0ZM0 7.5l4-2 5 2-5 2ZM140 7.5l-4-2-5 2 5 2Z";
const PETALS_12 = Array.from({ length: 12 }, (_, i) => i * 30);
/** The sun of the header. */
export const Surya = ({ className = "" }: { className?: string }) => (
  <svg className={`${css.surya} ${className}`} viewBox="0 0 180 54" fill="none" stroke="currentColor" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
    <path d={SCROLL} transform="translate(0 18)" strokeWidth="1.05" />
    <path d={RAYS} transform="translate(65 2)" strokeWidth="1.1" />
    <g className={css.suryaPetals} stroke="none">
      {PETALS_12.map(turn => (
        <path key={turn} d="M2.28 0C5.4-2.01 9.12-1.47 12 0 9.12 1.47 5.4 2.01 2.28 0Z" transform={`translate(90 27) rotate(${turn})`} />
      ))}
    </g>
    <circle cx="90" cy="27" r="14.5" />
    <circle cx="90" cy="27" r="3.1" strokeWidth="1.75" className={css.suryaHeart} />
    <path d={LEAVES} transform="translate(20 20)" fill="currentColor" stroke="none" />
  </svg>
);
