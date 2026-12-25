import { useLayoutEffect, useRef, useState } from "react";

const NEAR = 12;
/** The lotus stands beside a short text and gives way as soon as a line would touch it. */
export function useArt(text: string) {
  const scroll = useRef<HTMLDivElement>(null), picture = useRef<HTMLImageElement>(null), [hidden, setHidden] = useState(false);
  useLayoutEffect(() => {
    const look = () => {
      const place = scroll.current, box = picture.current?.getBoundingClientRect();
      if (!place || !box) return;
      const range = document.createRange();
      const touches = place.scrollHeight > place.clientHeight + 1 || [...place.querySelectorAll(".cm-line, button, [lang=sa-Latn], p")].some(line => {
        range.selectNodeContents(line);
        return [...range.getClientRects()].some(r => r.width > 0 && r.right > box.left - NEAR && r.left < box.right && r.bottom > box.top && r.top < box.bottom);
      });
      setHidden(touches);
    };
    const frame = requestAnimationFrame(look), watch = new ResizeObserver(look);
    if (scroll.current) watch.observe(scroll.current);
    return () => (cancelAnimationFrame(frame), watch.disconnect());
  }, [text]);
  return { scroll, picture, hidden };
}
