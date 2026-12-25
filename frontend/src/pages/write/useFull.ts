import { useCallback, useEffect, useState } from "react";

/** The desk alone on the screen. Where the browser refuses the full screen, it still fills the window. */
export function useFull(): [full: boolean, toggle: () => void] {
  const [full, setFull] = useState(false);
  useEffect(() => {
    const left = () => !document.fullscreenElement && setFull(false);
    document.addEventListener("fullscreenchange", left);
    return () => {
      document.removeEventListener("fullscreenchange", left);
      if (document.fullscreenElement) void document.exitFullscreen();
    };
  }, []);
  const toggle = useCallback(() => {
    if (document.fullscreenElement) void document.exitFullscreen();
    else if (!full) document.documentElement.requestFullscreen?.().catch(() => {});
    setFull(!full);
  }, [full]);
  return [full, toggle];
}
