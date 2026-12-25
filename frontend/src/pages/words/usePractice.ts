/** Saving a word for practice, and taking it out again. */
import { useState } from "react";
import { api, asProblem } from "@/api/client";
import type { WordPanel } from "@/api/shapes";
import { forget, keep } from "@/api/useGet";
import { useTell } from "@/parts/Toast";
import { useSay } from "@/text/language";

export function usePractice(panel: WordPanel | undefined): { saved: boolean; busy: boolean; toggle: () => void } {
  const say = useSay(), { tell } = useTell(), [busy, setBusy] = useState(false);
  const saved = !!panel?.in_practice;
  const toggle = async () => {
    if (!panel) return;
    const entry_id = panel.entry.id, path = { path: { entry_id } };
    setBusy(true);
    try {
      if (saved) await api.delete("/words/{entry_id}/practice", path);
      else await api.put("/words/{entry_id}/practice", path);
      keep(`/words/${encodeURIComponent(entry_id)}`, { ...panel, in_practice: !saved });
      forget("/home", "/review");
      tell(saved ? { hi: "अभ्यास से हटाया गया", en: "Removed from practice" } : { hi: "अभ्यास के लिए सहेजा गया", en: "Saved to practise" });
    } catch (e) {
      tell({ hi: "यह नहीं सहेजा जा सका", en: "Couldn’t save this" }, { bad: true, more: { hi: say(asProblem(e).say), en: say(asProblem(e).say) } });
    } finally {
      setBusy(false);
    }
  };
  return { saved, busy, toggle: () => void toggle() };
}
