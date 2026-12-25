import { useLayoutEffect, useState, type RefObject } from "react";
import { usePhone } from "@/parts/usePhone";

const ROOM = 52;
/** Whether there is room for a panel beside the text. Measured in letters, so that large text counts too. */
export function useBeside(place: RefObject<HTMLElement | null>): boolean {
  const phone = usePhone(), [room, setRoom] = useState(true);
  useLayoutEffect(() => {
    const watch = new ResizeObserver(([entry]) => setRoom(entry!.contentRect.width / parseFloat(getComputedStyle(document.documentElement).fontSize) >= ROOM));
    if (place.current) watch.observe(place.current);
    return () => watch.disconnect();
  }, [place]);
  return !phone && room;
}
