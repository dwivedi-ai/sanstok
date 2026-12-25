import { useLayoutEffect, useRef, useState, type RefObject } from "react";
/** The same as `.room` in Dictionary.module.css: whether a second column fits beside the first, measured in letters. */
const ENOUGH = 48;
export function useRoom(): [RefObject<HTMLDivElement | null>, boolean] {
  const box = useRef<HTMLDivElement>(null), [enough, setEnough] = useState(true);
  useLayoutEffect(() => {
    const measure = () => setEnough(innerWidth >= 1100 && box.current!.clientWidth >= ENOUGH * parseFloat(getComputedStyle(document.documentElement).fontSize));
    measure();
    const watch = new ResizeObserver(measure);
    watch.observe(box.current!);
    return () => watch.disconnect();
  }, []);
  return [box, enough];
}
