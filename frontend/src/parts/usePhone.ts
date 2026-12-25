import { useSyncExternalStore } from "react";
/** The narrow layout: header in maroon, tabs below, panels as sheets from the bottom. The same width as in the styles. */
const narrow = window.matchMedia?.("(max-width: 899px)");
const subscribe = (tell: () => void) => (narrow?.addEventListener("change", tell), () => narrow?.removeEventListener("change", tell));
export const usePhone = (): boolean => useSyncExternalStore(subscribe, () => narrow?.matches ?? false);
